---
name: escrita-academica-abnt
description: >-
  Escreve, estrutura e formata trabalhos e documentos acadêmicos em português
  seguindo o tom analítico-crítico, a semântica discursiva e o layout híbrido
  do modelo de referência combinado às normas ABNT atuais (NBR 14724:2024,
  NBR 6024, NBR 10520:2023 e NBR 6023:2025), gerando saída via WordCraft
  (CLI ou MCP) ou Google Docs. Use sempre que o usuário pedir para redigir,
  estruturar, revisar ou formatar um trabalho acadêmico, artigo, estudo de caso,
  relatório técnico-científico, monografia ou TCC nesse padrão.
---

# Escrita e Formatação Acadêmica (Modelo Híbrido + ABNT Atual)

Esta skill orienta a redação e diagramação de trabalhos acadêmicos mantendo o
**tom sóbrio, analítico-crítico e impessoal**, a **semântica argumentativa** e o
**layout visual** do modelo de referência, integrados às atualizações vigentes da
**ABNT** (**NBR 14724:2024**, **NBR 6024:2012**, **NBR 10520:2023** e
**NBR 6023:2025**).

## Princípio de Operação (Modo Híbrido)

1. **Identidade visual e estrutural do modelo**:
   - Fonte **Arial** (12 pt no corpo; 10–11 pt em elementos menores), papel A4,
     margens **3,0 cm** (superior e esquerda) e **2,0 cm** (inferior e direita).
   - Corpo do texto **justificado**, espaçamento **1,5**, recuo de primeira linha
     **1,25 cm**, sem espaço extra entre parágrafos (`0 pt`).
   - `INTRODUÇÃO` centralizada em negrito e caixa alta (sem número); seções
     primárias numeradas com ponto (`1. TÍTULO`), em caixa alta, negrito e
     recuo inicial de 1,25 cm, em fluxo contínuo (sem quebra de página obrigatória
     no modo enxuto).
   - Legendas de figuras, tabelas e quadros **acima**, centralizadas e em
     *itálico* com dois-pontos (`*Figura 1: Título*`, `*Tabela 1: Título*`);
     indicação de fonte **abaixo**, centralizada e em *itálico*
     (`*Fonte: Elaborado pelo autor*`).
2. **Rigor normativo da ABNT atual**:
   - **Citações (NBR 10520:2023)**: autor em caixa mista dentro e fora dos
     parênteses (`(Silva, 2023)` e `Pacheco e Faustino (2013)`); citações diretas
     com mais de 3 linhas com recuo de 4 cm, Arial 10 pt e espaço simples.
   - **Referências (NBR 6023:2025)**: em página própria (`REFERÊNCIAS`
     centralizada), **alinhadas à esquerda** (nunca justificadas), ordem
     alfabética, espaçamento simples com 1 linha em branco entre entradas, e
     negrito exclusivamente no título da obra ou periódico.
   - **Subseções (NBR 6024)** e **Tabelas/Quadros (NBR 14724:2024 + IBGE)**:
     hierarquia de subseções `1.1`, `1.1.1` conforme NBR 6024; tabelas com
     laterais abertas, fonte 10 pt e espaço simples; quadros fechados nos quatro
     lados.
   - **Paginação (NBR 14724:2024)**: por padrão, numeração arábica (Arial 10 pt)
     no canto superior direito a partir da `INTRODUÇÃO` (Capa nunca conta nem
     exibe número; pré-textuais opcionais contam sem exibir). Pode ser omitida
     apenas se o usuário pedir explicitamente documento sem paginação.

## Fluxo de Execução

### 1. Definir escopo e modo estrutural
Antes de redigir, confirme ou deduza do pedido:
- **Metadados da Capa**: instituição, curso/unidade, autor, título (e subtítulo
  após `:`), cidade da instituição e ano de entrega.
- **Modo estrutural (flexível)**:
  - **Enxuto (padrão para trabalhos de disciplina/estudos)**:
    `Capa → Introdução → Seções Numeradas → Considerações Finais → Referências`.
  - **Completo ABNT (opcional para TCCs/monografias)**: inclui `Folha de Rosto`,
    `Resumo`/`Abstract`, `Listas` e `Sumário` antes da `Introdução`, com quebra
    de página opcional antes das seções primárias.
- **Mídia de saída**: **WordCraft** (CLI ou MCP, padrão para `.docx` e `.pdf`)
  ou **Google Docs** (quando o plugin `gdocs` estiver conectado e selecionado).

### 2. Planejar e redigir seguindo o estilo do modelo
Consulte [estilo-e-semantica.md](./references/estilo-e-semantica.md) antes de
escrever o texto. Garanta rigorosamente:
- 3ª pessoa impessoal (`observa-se`, `evidencia-se`, `o presente trabalho`).
- Progressão lógica escalar (fundamentação teórica → contextualização territorial
  → recorte empírico → cruzamento de variáveis → síntese crítica →
  considerações finais).
- Parágrafos densos e coesos (6–10 linhas), cautela epistêmica e enquadramento
  dialético (`não apenas X, mas também Y`).
- **Ancoragem dupla** de toda Figura, Tabela ou Quadro: chamada prévia no texto
  antes do elemento + leitura interpretativa imediatamente após.
- Numeração estritamente sequencial de figuras, tabelas e quadros (nunca pular
  ou fora de ordem).
- **Pontuação sem travessões nem ponto e vírgula**: nunca usar travessões
  (`—`, `–`) nem ponto e vírgula (`;`) no corpo do texto, títulos, legendas,
  notas, quadros ou tabelas, **exceto na seção de `REFERÊNCIAS`**. Para
  citações múltiplas ou com vários autores no corpo do texto, utilizar a forma
  narrativa (`Autor 1, Autor 2 e Autor 3 (ano)`) ou períodos separados em vez
  de `;` entre parênteses.

### 3. Aplicar regras tipográficas e normativas completas
Consulte [formatacao-hibrida-abnt.md](./references/formatacao-hibrida-abnt.md)
para medidas exatas em cm/pt, modelos de referência bibliográfica (NBR 6023:2025),
citações diretas/indiretas (NBR 10520:2023) e estrutura de elementos pré-textuais.

### 4. Gerar o documento formatado
Consulte [integracao-wordcraft-gdocs.md](./references/integracao-wordcraft-gdocs.md):
- **Via WordCraft CLI (recomendado)**: monte um arquivo JSON estruturado seguindo
  o esquema de [exemplo-minimo-wordcraft.json](./examples/exemplo-minimo-wordcraft.json)
  e execute o gerador determinístico:
  ```powershell
  python "$env:USERPROFILE\.gemini\config\skills\escrita-academica-abnt\scripts\gerar_documento_wordcraft.py" --input trabalho.json --out-docx trabalho.docx --out-pdf trabalho.pdf --render-dir preview
  ```
  *(Caso `python` acione o atalho da Microsoft Store no Windows, use `py -3` ou `"$env:USERPROFILE\.local\bin\python3.12.exe"`.)*
- **Via WordCraft MCP**: se o servidor MCP do WordCraft estiver ativo na sessão,
  execute os mesmos comandos equivalentes descritos no guia de integração.
- **Via Google Docs (`gdocs`)**: se o plugin estiver conectado e o usuário pedir
  criação/edição no Google Docs, aplique o mapeamento de formatação equivalente.

### 5. Verificar qualidade estrutural e visual
Antes de entregar o arquivo ao usuário, confirme:
1. `wordcraft-cli.exe validate <arquivo>.docx --json` retornou `"verdict": "Pass"`.
2. Páginas renderizadas (`--render-dir`) inspecionadas visualmente:
   - Capa centralizada e sem número de página.
   - Numeração visível no canto superior direito a partir da `INTRODUÇÃO` (se
     paginação habilitada).
   - `INTRODUÇÃO` e `REFERÊNCIAS` centralizadas; seções primárias `1. ...` com
     recuo inicial de 1,25 cm; subseções `1.1`, `1.1.1` na margem esquerda.
   - Figuras e tabelas com legenda em itálico acima, fonte em itálico abaixo,
     numeração sequencial correta e tabelas com bordas laterais abertas.
   - `REFERÊNCIAS` em página nova, alinhadas à esquerda (sem URL esticada),
     espaçamento simples com 1 linha em branco entre itens e em ordem alfabética.
   - Ausência total de travessões (`—`, `–`) e de ponto e vírgula (`;`) fora da
     seção `REFERÊNCIAS`.
