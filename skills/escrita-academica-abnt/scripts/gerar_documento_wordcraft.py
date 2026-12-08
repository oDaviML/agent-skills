"""Gerador deterministico de documentos academicos no padrao hibrido (Modelo + ABNT).

Converte uma especificacao JSON estruturada em comandos nativos do WordCraft CLI,
gera arquivos .docx e .pdf, executa validacao estrutural e renderiza paginas PNG
para inspecao visual.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from typing import Any


def resolve_wordcraft_cli(explicit_path: str | None = None) -> str:
    """Localiza o executavel wordcraft-cli em qualquer maquina."""
    candidates: list[Path] = []
    if explicit_path:
        candidates.append(Path(explicit_path))
    env_cli = os.environ.get("WORDCRAFT_CLI")
    if env_cli:
        candidates.append(Path(env_cli))
    which_cli = shutil.which("wordcraft-cli") or shutil.which("wordcraft-cli.exe")
    if which_cli:
        candidates.append(Path(which_cli))

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(Path(local_app_data) / "Programs" / "ArtCraft" / "WordCraft" / "wordcraft-cli.exe")
    candidates.extend([
        Path.home() / "AppData" / "Local" / "Programs" / "ArtCraft" / "WordCraft" / "wordcraft-cli.exe",
        Path.home() / ".local" / "bin" / "wordcraft-cli",
        Path("/Applications/WordCraft.app/Contents/MacOS/wordcraft-cli"),
    ])

    for cand in candidates:
        if cand.is_file():
            return str(cand)
    raise FileNotFoundError(
        "wordcraft-cli nao encontrado. Instale o WordCraft, adicione-o ao PATH, "
        "defina WORDCRAFT_CLI ou informe --wordcraft-cli."
    )

# Conversoes exatas de cm -> pontos tipograficos (1 cm = 28.3464567 pt)
PT_MARGEM_3CM = 85.04
PT_MARGEM_2CM = 56.69
PT_RECUO_1_25CM = 35.43
PT_RECUO_4CM = 113.39
PT_RECUO_8CM = 226.77
PT_LARGURA_UTIL_A4 = 453.54

HEADING_STYLES: dict[int, tuple[str, dict[str, Any], dict[str, Any]]] = {
    1: (
        "Heading1",
        {"font": "Arial", "size": 12.0, "bold": True, "caps": True, "color": "000000"},
        {
            "align": "left",
            "indentFirst": PT_RECUO_1_25CM,
            "indentLeft": 0.0,
            "lineSpacing": {"rule": "multiple", "value": 1.5},
            "spaceBefore": 18.0,
            "spaceAfter": 18.0,
            "keepNext": True,
        },
    ),
    2: (
        "Heading2",
        {"font": "Arial", "size": 12.0, "bold": False, "caps": True, "color": "000000"},
        {
            "align": "left",
            "indentFirst": 0.0,
            "indentLeft": 0.0,
            "lineSpacing": {"rule": "multiple", "value": 1.5},
            "spaceBefore": 18.0,
            "spaceAfter": 12.0,
            "keepNext": True,
        },
    ),
    3: (
        "Heading3",
        {"font": "Arial", "size": 12.0, "bold": True, "caps": False, "color": "000000"},
        {
            "align": "left",
            "indentFirst": 0.0,
            "indentLeft": 0.0,
            "lineSpacing": {"rule": "multiple", "value": 1.5},
            "spaceBefore": 12.0,
            "spaceAfter": 12.0,
            "keepNext": True,
        },
    ),
    4: (
        "Heading4",
        {"font": "Arial", "size": 12.0, "bold": False, "italic": True, "caps": False, "color": "000000"},
        {
            "align": "left",
            "indentFirst": 0.0,
            "indentLeft": 0.0,
            "lineSpacing": {"rule": "multiple", "value": 1.5},
            "spaceBefore": 12.0,
            "spaceAfter": 12.0,
            "keepNext": True,
        },
    ),
    5: (
        "Heading5",
        {"font": "Arial", "size": 12.0, "bold": False, "italic": False, "caps": False, "color": "000000"},
        {
            "align": "left",
            "indentFirst": 0.0,
            "indentLeft": 0.0,
            "lineSpacing": {"rule": "multiple", "value": 1.5},
            "spaceBefore": 12.0,
            "spaceAfter": 12.0,
            "keepNext": True,
        },
    ),
}

_INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*?\*)")


def parse_inline_runs(text: str) -> list[dict[str, Any]]:
    """Divide texto com marcacoes **negrito** e *italico* em runs ordenados."""
    runs: list[dict[str, Any]] = []
    pos = 0
    for match in _INLINE_TOKEN_RE.finditer(text):
        if match.start() > pos:
            runs.append({"text": text[pos : match.start()], "bold": False, "italic": False})
        token = match.group(0)
        if token.startswith("**") and token.endswith("**"):
            runs.append({"text": token[2:-2], "bold": True, "italic": False})
        else:
            runs.append({"text": token[1:-1], "bold": False, "italic": True})
        pos = match.end()
    if pos < len(text):
        runs.append({"text": text[pos:], "bold": False, "italic": False})
    return runs or [{"text": text, "bold": False, "italic": False}]


def _sort_key_abnt(entry: str | list[dict[str, Any]]) -> str:
    """Normaliza entrada bibliografica para ordenacao alfabetica sem acentos/marcadores."""
    if isinstance(entry, list):
        plain = "".join(r.get("text", "") for r in entry)
    else:
        plain = re.sub(r"\*\*|\*", "", entry)
    nfkd = unicodedata.normalize("NFKD", plain.strip().casefold())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


class WordCraftDocBuilder:
    """Construtor incremental de comandos WordCraft CLI para documentos academicos."""

    def __init__(self, doc: dict[str, Any], base_dir: Path) -> None:
        self.doc = doc
        self.base_dir = base_dir
        self.cmds: list[dict[str, Any]] = []
        self.has_started_body = False
        self.fig_counter = 0
        self.tab_counter = 0
        self.quad_counter = 0

    def _emit(self, command: str, params: dict[str, Any] | None = None) -> None:
        entry: dict[str, Any] = {"command": command}
        if params is not None:
            entry["params"] = params
        self.cmds.append(entry)

    def _start_paragraph(self, style: str, page_break_before: bool = False) -> None:
        if self.has_started_body:
            self._emit("text.newParagraph")
        else:
            self.has_started_body = True
        self._emit("para.style", {"style": style})
        self._emit("para.reset")
        self._emit("format.resetChar")
        if page_break_before:
            self._emit("para.pageBreakBefore", {"value": True})

    def _insert_rich_text(self, content: str | list[dict[str, Any]]) -> None:
        runs = content if isinstance(content, list) else parse_inline_runs(content)
        for run in runs:
            txt = run.get("text", "")
            if not txt:
                continue
            bold = bool(run.get("bold", False))
            italic = bool(run.get("italic", False))
            if bold:
                self._emit("format.bold", {"value": True})
            if italic:
                self._emit("format.italic", {"value": True})
            self._emit("text.insert", {"text": txt})
            if italic:
                self._emit("format.italic", {"value": False})
            if bold:
                self._emit("format.bold", {"value": False})

    def _setup_page_and_styles(self) -> None:
        self._emit("layout.size", {"name": "A4"})
        self._emit(
            "layout.margins",
            {
                "top": PT_MARGEM_3CM,
                "left": PT_MARGEM_3CM,
                "bottom": PT_MARGEM_2CM,
                "right": PT_MARGEM_2CM,
            },
        )
        # Normal limpo (sem recuo nem espaco extra) para nao vazar em tabelas/legendas
        self._emit(
            "styles.modify",
            {
                "style": "Normal",
                "chr": {"font": "Arial", "size": 12.0, "color": "000000", "lang": "pt-BR"},
                "para": {
                    "align": "left",
                    "indentFirst": 0.0,
                    "indentLeft": 0.0,
                    "indentRight": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 0.0,
                    "spaceAfter": 0.0,
                },
            },
        )

        custom_styles: list[tuple[str, dict[str, Any], dict[str, Any]]] = [
            (
                "CorpoTexto",
                {"font": "Arial", "size": 12.0, "color": "000000"},
                {
                    "align": "justify",
                    "indentFirst": PT_RECUO_1_25CM,
                    "lineSpacing": {"rule": "multiple", "value": 1.5},
                    "spaceBefore": 0.0,
                    "spaceAfter": 0.0,
                },
            ),
            (
                "TituloCentralizado",
                {"font": "Arial", "size": 12.0, "bold": True, "caps": True, "color": "000000"},
                {
                    "align": "center",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.5},
                    "spaceBefore": 0.0,
                    "spaceAfter": 18.0,
                    "keepNext": True,
                },
            ),
            (
                "TituloPreTextual",
                {"font": "Arial", "size": 12.0, "bold": True, "caps": True, "color": "000000"},
                {
                    "align": "center",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.5},
                    "spaceBefore": 0.0,
                    "spaceAfter": 18.0,
                    "keepNext": True,
                },
            ),
            (
                "LegendaElemento",
                {"font": "Arial", "size": 11.0, "italic": True, "color": "000000"},
                {
                    "align": "center",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.15},
                    "spaceBefore": 12.0,
                    "spaceAfter": 6.0,
                    "keepNext": True,
                },
            ),
            (
                "FonteElemento",
                {"font": "Arial", "size": 10.0, "italic": True, "color": "000000"},
                {
                    "align": "center",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 6.0,
                    "spaceAfter": 18.0,
                },
            ),
            (
                "CitacaoLonga",
                {"font": "Arial", "size": 10.0, "color": "000000"},
                {
                    "align": "justify",
                    "indentLeft": PT_RECUO_4CM,
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 12.0,
                    "spaceAfter": 12.0,
                },
            ),
            (
                "ResumoTexto",
                {"font": "Arial", "size": 12.0, "color": "000000"},
                {
                    "align": "justify",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.5},
                    "spaceBefore": 0.0,
                    "spaceAfter": 12.0,
                },
            ),
            (
                "ReferenciaABNT",
                {"font": "Arial", "size": 12.0, "color": "000000"},
                {
                    "align": "left",
                    "indentLeft": 0.0,
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 0.0,
                    "spaceAfter": 12.0,
                },
            ),
        ]

        for name, chr_props, para_props in custom_styles:
            self._emit("styles.create", {"name": name, "basedOn": "Normal"})
            self._emit("styles.modify", {"style": name, "chr": chr_props, "para": para_props})

        for style_id, chr_props, para_props in HEADING_STYLES.values():
            self._emit("styles.modify", {"style": style_id, "chr": chr_props, "para": para_props})

        # Estilos de TOC para modo completo
        for level in range(1, 6):
            self._emit(
                "styles.modify",
                {
                    "style": f"TOC{level}",
                    "chr": {"font": "Arial", "size": 12.0, "color": "000000"},
                    "para": {
                        "indentLeft": float((level - 1) * 14),
                        "lineSpacing": {"rule": "multiple", "value": 1.5},
                        "spaceAfter": 2.0,
                    },
                },
            )
        self._emit(
            "styles.modify",
            {
                "style": "TOCHeading",
                "chr": {"font": "Arial", "size": 12.0, "bold": True, "caps": True, "color": "000000"},
                "para": {
                    "align": "center",
                    "indentFirst": 0.0,
                    "lineSpacing": {"rule": "multiple", "value": 1.5},
                    "spaceBefore": 0.0,
                    "spaceAfter": 18.0,
                },
            },
        )

        # Tabela ABNT/IBGE (laterais abertas) e Quadro ABNT (4 lados fechados)
        self._emit(
            "table.newStyle",
            {
                "name": "Tabela ABNT",
                "wholeTable": {
                    "font": "Arial",
                    "size": 10.0,
                    "color": "000000",
                    "borders": [
                        {"edges": "all", "style": "none"},
                        {"edges": "top", "style": "single", "width": 0.75, "color": "000000"},
                        {"edges": "bottom", "style": "single", "width": 0.75, "color": "000000"},
                    ],
                },
                "headerRow": {
                    "bold": True,
                    "borders": [
                        {"edges": "top", "style": "single", "width": 0.75, "color": "000000"},
                        {"edges": "bottom", "style": "single", "width": 0.75, "color": "000000"},
                    ],
                },
                "para": {
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 3.0,
                    "spaceAfter": 3.0,
                    "indentFirst": 0.0,
                },
            },
        )
        self._emit(
            "table.newStyle",
            {
                "name": "Quadro ABNT",
                "wholeTable": {
                    "font": "Arial",
                    "size": 10.0,
                    "color": "000000",
                    "borders": [
                        {"edges": "all", "style": "single", "width": 0.5, "color": "000000"}
                    ],
                },
                "headerRow": {
                    "bold": True,
                    "fill": "F2F2F2",
                    "borders": [
                        {"edges": "all", "style": "single", "width": 0.5, "color": "000000"}
                    ],
                },
                "para": {
                    "lineSpacing": {"rule": "multiple", "value": 1.0},
                    "spaceBefore": 3.0,
                    "spaceAfter": 3.0,
                    "indentFirst": 0.0,
                },
            },
        )

    def _add_cover_block(self, lines: list[str], space_before: float) -> None:
        self._start_paragraph("Normal")
        self._emit("para.align", {"value": "center"})
        self._emit("para.lineSpacing", {"value": 1.15})
        if space_before > 0:
            self._emit("para.spacing", {"before": space_before, "after": 0.0})
        self._emit(
            "format.set",
            {"props": {"font": "Arial", "size": 12.0, "bold": True, "caps": True, "color": "000000"}},
        )
        for idx, line in enumerate(lines):
            if idx > 0:
                self._emit("text.lineBreak")
            self._emit("text.insert", {"text": line})

    def _build_capa(self) -> None:
        capa = self.doc.get("capa")
        if not capa:
            return
        topo = [x for x in [capa.get("instituicao", ""), capa.get("curso", "")] if x]
        if topo:
            self._add_cover_block(topo, 0.0)
        autor = capa.get("autor", "")
        if autor:
            self._add_cover_block([autor], 56.0)
        titulo_full = capa.get("titulo", "")
        if capa.get("subtitulo"):
            titulo_full = f"{titulo_full}: {capa['subtitulo']}"
        if titulo_full:
            self._add_cover_block([titulo_full], 190.0)
        rodape = [x for x in [capa.get("cidade", ""), str(capa.get("ano", ""))] if x]
        if rodape:
            self._add_cover_block(rodape, 250.0)

    def _build_front_matter(self) -> bool:
        """Constroi elementos pre-textuais opcionais apos a Capa (modo completo).

        Retorna True se houve elementos pre-textuais alem da Capa.
        """
        folha = self.doc.get("folha_de_rosto")
        resumo = self.doc.get("resumo")
        abstract = self.doc.get("abstract")
        incluir_sumario = bool(self.doc.get("sumario", False))

        if not any([folha, resumo, abstract, incluir_sumario]):
            return False

        # Secao 1 = pre-textuais contados a partir de 1, mas sem numero exibido
        self._emit("layout.break", {"kind": "nextPage"})
        self.has_started_body = False
        first_pre_started = False

        if folha:
            capa = self.doc.get("capa", {})
            autor = folha.get("autor", capa.get("autor", ""))
            titulo = folha.get("titulo", capa.get("titulo", ""))
            if capa.get("subtitulo") and not folha.get("titulo"):
                titulo = f"{titulo}: {capa['subtitulo']}"
            if autor:
                self._add_cover_block([autor], 0.0)
                first_pre_started = True
            if titulo:
                self._add_cover_block([titulo], 170.0 if first_pre_started else 0.0)
                first_pre_started = True
            natureza = folha.get("natureza", "")
            if natureza:
                self._start_paragraph("Normal")
                self._emit("para.align", {"value": "justify"})
                self._emit("para.indents", {"left": PT_RECUO_8CM, "firstLine": 0.0})
                self._emit("para.lineSpacing", {"value": 1.0})
                self._emit("para.spacing", {"before": 56.0, "after": 0.0})
                self._emit("format.set", {"props": {"font": "Arial", "size": 10.0, "color": "000000"}})
                self._emit("text.insert", {"text": natureza})
            cidade = folha.get("cidade", capa.get("cidade", ""))
            ano = str(folha.get("ano", capa.get("ano", "")))
            rodape = [x for x in [cidade, ano] if x]
            if rodape:
                self._add_cover_block(rodape, 180.0)

        for titulo_sec, bloco, label_kw in [
            ("RESUMO", resumo, "Palavras-chave"),
            ("ABSTRACT", abstract, "Keywords"),
        ]:
            if not bloco:
                continue
            self._start_paragraph("TituloPreTextual", page_break_before=first_pre_started)
            first_pre_started = True
            self._emit("text.insert", {"text": titulo_sec})
            self._start_paragraph("ResumoTexto")
            self._insert_rich_text(bloco.get("texto", ""))
            kws = bloco.get("palavras_chave") or bloco.get("keywords") or []
            if kws:
                self._start_paragraph("ResumoTexto")
                self._emit("format.bold", {"value": True})
                self._emit("text.insert", {"text": f"{label_kw}: "})
                self._emit("format.bold", {"value": False})
                self._emit("text.insert", {"text": ". ".join(kws) + "."})

        if incluir_sumario:
            self._start_paragraph("TituloPreTextual", page_break_before=first_pre_started)
            self._emit("text.insert", {"text": "SUMÁRIO"})
            self._start_paragraph("Normal")
            self._emit(
                "references.toc",
                {
                    "levels": 5,
                    "title": "",
                    "pageNumbers": True,
                    "rightAlign": True,
                    "tabLeader": "dot",
                    "hyperlinks": True,
                    "headingStyles": True,
                    "styleLevels": {
                        "TituloCentralizado": 1,
                        "Heading1": 1,
                        "Heading2": 2,
                        "Heading3": 3,
                        "Heading4": 4,
                        "Heading5": 5,
                    },
                },
            )

        self._emit("layout.pageNumberFormat", {"format": "decimal", "start": 1})
        return True

    def _add_element_caption(self, label: str, num: int, item: dict[str, Any]) -> None:
        legenda_custom = item.get("legenda")
        titulo = item.get("titulo", "")
        texto = legenda_custom if legenda_custom else f"{label} {num}: {titulo}"
        self._start_paragraph("LegendaElemento")
        self._emit("text.insert", {"text": texto})

    def _add_element_source(self, fonte: str, nota: str | None = None) -> None:
        if fonte:
            texto = fonte if fonte.lower().startswith("fonte:") else f"Fonte: {fonte}"
            self._start_paragraph("FonteElemento")
            self._emit("text.insert", {"text": texto})
        if nota:
            self._start_paragraph("Normal")
            self._emit("para.align", {"value": "center"})
            self._emit("para.lineSpacing", {"value": 1.0})
            self._emit("para.spacing", {"before": 0.0, "after": 12.0})
            self._emit("format.set", {"props": {"font": "Arial", "size": 10.0, "color": "000000"}})
            self._emit("text.insert", {"text": nota})

    def _process_block(self, block: dict[str, Any]) -> None:
        btype = block.get("tipo")
        if btype == "paragrafo":
            self._start_paragraph("CorpoTexto")
            self._insert_rich_text(block.get("texto", ""))
        elif btype == "citacao_longa":
            self._start_paragraph("CitacaoLonga")
            self._insert_rich_text(block.get("texto", ""))
        elif btype == "figura":
            self.fig_counter += 1
            self._add_element_caption("Figura", self.fig_counter, block)
            raw_path = block.get("caminho", "")
            img_path = Path(raw_path)
            if not img_path.is_absolute():
                img_path = (self.base_dir / img_path).resolve()
            width_pt = float(block.get("largura_pt", PT_LARGURA_UTIL_A4))
            self._start_paragraph("Normal")
            self._emit("para.align", {"value": "center"})
            self._emit(
                "insert.picture",
                {
                    "path": str(img_path),
                    "width": width_pt,
                    "alt": block.get("alt") or block.get("titulo") or f"Figura {self.fig_counter}",
                },
            )
            self._add_element_source(block.get("fonte", "Elaborado pelo autor"), block.get("nota"))
        elif btype in ("tabela", "quadro"):
            is_quadro = btype == "quadro"
            if is_quadro:
                self.quad_counter += 1
                num = self.quad_counter
                label = "Quadro"
                style_name = "Quadro ABNT"
            else:
                self.tab_counter += 1
                num = self.tab_counter
                label = "Tabela"
                style_name = "Tabela ABNT"

            self._add_element_caption(label, num, block)
            linhas = block.get("linhas") or []
            if not linhas:
                raise ValueError(f"{label} {num} nao possui 'linhas'.")
            cabecalho = block.get("cabecalho")
            values = ([cabecalho] + linhas) if cabecalho else linhas
            self._start_paragraph("Normal")
            self._emit(
                "insert.spreadsheet",
                {
                    "values": [[str(c) for c in row] for row in values],
                    "header": bool(cabecalho),
                    "style": style_name,
                },
            )
            self._emit("caret.docEnd")
            self._add_element_source(block.get("fonte", "Elaborado pelo autor"), block.get("nota"))
        else:
            raise ValueError(f"Tipo de bloco desconhecido: {btype!r}")

    def _build_textual_and_references(self, has_front_matter: bool) -> None:
        cfg = self.doc.get("config", {})
        paginacao = bool(cfg.get("paginacao", True))
        quebra_primaria = bool(cfg.get("quebra_secao_primaria", False))

        # Secao textual sempre inicia em nova pagina apos Capa/Pre-textuais
        if self.doc.get("capa") or has_front_matter:
            self._emit("layout.break", {"kind": "nextPage"})
            self.has_started_body = False

        intro = self.doc.get("introducao")
        if intro:
            titulo_intro = intro.get("titulo", "INTRODUÇÃO")
            self._start_paragraph("TituloCentralizado")
            self._emit("text.insert", {"text": titulo_intro})
            for p in intro.get("paragrafos", []):
                if isinstance(p, str):
                    self._process_block({"tipo": "paragrafo", "texto": p})
                else:
                    self._process_block(p)

        for idx, sec in enumerate(self.doc.get("secoes", [])):
            nivel = int(sec.get("nivel", 1))
            style_id = HEADING_STYLES.get(nivel, HEADING_STYLES[5])[0]
            need_break = bool(sec.get("quebra_pagina", nivel == 1 and quebra_primaria and (intro or idx > 0)))
            self._start_paragraph(style_id, page_break_before=need_break)
            self._emit("text.insert", {"text": sec.get("titulo", "")})
            for block in sec.get("blocos", []):
                if isinstance(block, str):
                    self._process_block({"tipo": "paragrafo", "texto": block})
                else:
                    self._process_block(block)

        refs = self.doc.get("referencias", [])
        if refs:
            self._start_paragraph("TituloCentralizado", page_break_before=True)
            self._emit("text.insert", {"text": "REFERÊNCIAS"})
            if cfg.get("ordenar_referencias", True):
                refs = sorted(refs, key=_sort_key_abnt)
            for ref in refs:
                self._start_paragraph("ReferenciaABNT")
                self._insert_rich_text(ref)

        if self.doc.get("sumario"):
            self._emit("references.updateToc")

        if paginacao:
            # Posiciona cursor na ultima secao (textual) para criar cabecalho isolado
            self._emit("caret.docEnd")
            self._emit("insert.createHeader", {})
            start_val = None if has_front_matter else 1
            self._emit("layout.pageNumberFormat", {"format": "decimal", "start": start_val})
            self._emit("para.align", {"value": "right"})
            self._emit("format.set", {"props": {"font": "Arial", "size": 10.0, "color": "000000"}})
            self._emit("insert.pageField", {})
            self._emit("insert.closeHeader", {})

        self._emit("references.updateFields", {"all": True})

    def build_commands(self) -> list[dict[str, Any]]:
        self._setup_page_and_styles()
        self._build_capa()
        has_front = self._build_front_matter()
        self._build_textual_and_references(has_front)
        return self.cmds


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera documento academico ABNT via WordCraft CLI.")
    parser.add_argument("--input", required=True, help="Caminho do JSON estruturado de entrada.")
    parser.add_argument("--out-docx", required=True, help="Caminho de saida .docx.")
    parser.add_argument("--out-pdf", help="Caminho opcional de saida .pdf.")
    parser.add_argument("--render-dir", help="Pasta opcional para renderizar paginas PNG.")
    parser.add_argument("--scale", type=float, default=2.0, help="Escala do PNG (padrao: 2).")
    parser.add_argument("--wordcraft-cli", help="Caminho opcional do executavel wordcraft-cli.")
    args = parser.parse_args()

    wordcraft_cli = resolve_wordcraft_cli(args.wordcraft_cli)
    input_path = Path(args.input).resolve()
    doc = json.loads(input_path.read_text(encoding="utf-8"))

    out_docx = Path(args.out_docx).resolve()
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    saves = [str(out_docx)]
    if args.out_pdf:
        out_pdf = Path(args.out_pdf).resolve()
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        saves.append(str(out_pdf))

    builder = WordCraftDocBuilder(doc, input_path.parent)
    commands = builder.build_commands()

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump({"commands": commands, "save": saves}, tmp, ensure_ascii=False, indent=2)
        script_path = Path(tmp.name)

    try:
        run_res = subprocess.run(
            [wordcraft_cli, "run", "--script", str(script_path)],
            capture_output=True,
            text=True,
        )
        if run_res.returncode != 0:
            raise RuntimeError(f"WordCraft run falhou ({run_res.returncode}): {run_res.stderr}\n{run_res.stdout}")
        if run_res.stdout.strip():
            print(run_res.stdout.strip())
    finally:
        script_path.unlink(missing_ok=True)

    val_res = subprocess.run(
        [wordcraft_cli, "validate", str(out_docx), "--json"],
        capture_output=True,
        text=True,
    )
    print("VALIDATE:", val_res.stdout.strip())
    if val_res.returncode != 0:
        raise RuntimeError(f"Validacao falhou ({val_res.returncode}): {val_res.stderr}")

    info_res = subprocess.run([wordcraft_cli, "info", str(out_docx)], capture_output=True, text=True)
    info = json.loads(info_res.stdout)
    print(f"INFO: {info.get('pages')} paginas, {info.get('words')} palavras, {info.get('paragraphs')} paragrafos")

    if args.render_dir:
        rdir = Path(args.render_dir).resolve()
        rdir.mkdir(parents=True, exist_ok=True)
        total_pages = int(info.get("pages", 1))
        for page in range(1, total_pages + 1):
            out_png = rdir / f"pagina_{page:02d}.png"
            rnd = subprocess.run(
                [wordcraft_cli, "render", str(out_docx), str(out_png), "--page", str(page), "--scale", str(args.scale)],
                capture_output=True,
                text=True,
            )
            if rnd.returncode != 0:
                raise RuntimeError(f"Render pagina {page} falhou: {rnd.stderr}")
        print(f"RENDER: {total_pages} paginas salvas em {rdir}")


if __name__ == "__main__":
    main()
