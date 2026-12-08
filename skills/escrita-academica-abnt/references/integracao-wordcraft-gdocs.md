# Integração com WordCraft (CLI / MCP) e Google Docs

Este guia documenta os comandos verificados para gerar, validar e inspecionar
documentos acadêmicos no **WordCraft** (via CLI ou MCP) e no **Google Docs**.

---

## 1. WordCraft CLI (Fluxo Determinístico Recomendado)

Executável padrão no Windows (descoberto automaticamente pelo script gerador):
`%LOCALAPPDATA%\Programs\ArtCraft\WordCraft\wordcraft-cli.exe`
*(Também pode ser informado via variável `WORDCRAFT_CLI`, no `PATH` ou pelo parâmetro `--wordcraft-cli`.)*

Python 3.10+ para executar o gerador da skill:
`python` / `py -3` (ou `%USERPROFILE%\.local\bin\python3.12.exe`).
*(No Windows, caso `python` sem caminho acione o atalho da Microsoft Store, utilize `py -3` ou o caminho direto do executável Python.)*

### 1.1 Uso do script gerador da skill
Crie um arquivo JSON descrevendo os metadados, seções, parágrafos, figuras,
tabelas, quadros e referências seguindo o esquema de
[exemplo-minimo-wordcraft.json](../examples/exemplo-minimo-wordcraft.json) e
execute:

```powershell
python "$env:USERPROFILE\.gemini\config\skills\escrita-academica-abnt\scripts\gerar_documento_wordcraft.py" `
  --input "caminho\trabalho.json" `
  --out-docx "caminho\trabalho.docx" `
  --out-pdf "caminho\trabalho.pdf" `
  --render-dir "caminho\preview"
```

O script executa automaticamente:
1. Compilação para um script de comandos nativos do WordCraft (`run --script`).
2. Salvamento simultâneo de `.docx` e `.pdf`.
3. Validação estrutural (`wordcraft-cli.exe validate <arquivo>.docx --json`) exigindo `"verdict": "Pass"`.
4. Renderização das páginas em PNG (`wordcraft-cli.exe render ... --scale 2`) quando `--render-dir` for informado, permitindo inspeção visual com `read_file`.

### 1.2 Peculiaridades Verificadas da Engine WordCraft
Caso escreva scripts JSON manuais ou chame ferramentas via **WordCraft MCP**,
observe rigorosamente estas regras testadas na engine:

1. **Sempre passar comandos via `--script arquivo.json`** no Windows PowerShell 5.1 (aspas internas em `--cmd` inline quebram o parser do PowerShell).
2. **Campo de caixa alta em estilos (`styles.modify`)**: usar `"caps": true` (nunca `"allCaps"`).
3. **Limpeza de formatação direta após aplicar estilo**: após cada `para.style`, executar `para.reset` e `format.resetChar`. Sem isso, espaçamentos (`spaceBefore`) ou alinhamentos do parágrafo anterior vazam após quebras de página ou de seção.
4. **Manter `Normal` limpo**: deixar `Normal` com `indentFirst: 0.0`, `spaceAfter: 0.0`, `lineSpacing: {"rule": "multiple", "value": 1.0}`, Arial 12 pt. Aplicar um estilo próprio `CorpoTexto` (`indentFirst: 35.43`, `lineSpacing: 1.5`, `align: "justify"`) apenas nos parágrafos do corpo. Se `Normal` tiver `indentFirst: 35.43`, células de tabelas e legendas herdarão o recuo indevidamente.
5. **Paginação isolada após a Capa / Pré-textuais**:
   - Inserir `layout.break` com `{"kind": "nextPage"}` ao encerrar a Capa (ou ao encerrar os Pré-textuais no modo completo).
   - Posicionar o cursor no corpo da nova seção (`caret.docEnd`) e chamar `insert.createHeader` com `{}` **sem passar `"page"`**.
   - **Não chamar `layout.linkToPrevious`** após `insert.createHeader {}`, pois ele funciona como toggle e re-vincula a seção textual à Capa.
   - Chamar `layout.pageNumberFormat` (`start: 1` no modo enxuto; `start: null` no modo completo após seção pré-textual já contada desde `1`), alinhar à direita (`para.align: "right"`), aplicar Arial 10 pt (`format.set`), inserir `insert.pageField` e encerrar com `insert.closeHeader`.
6. **Cursor após inserir tabela (`insert.spreadsheet`)**: `insert.spreadsheet` deixa o cursor dentro da célula `(0, 0)`. Sempre chamar `caret.docEnd` antes de inserir a linha `Fonte:` abaixo da tabela.
7. **Quebra de página em `REFERÊNCIAS` e pré-textuais**: usar `para.pageBreakBefore: {"value": true}` no título ou `text.pageBreak` antes do parágrafo.

---

## 2. WordCraft MCP

Se o servidor MCP do WordCraft estiver configurado em `mcp_config.json`:
```json
"wordcraft": {
  "command": "%LOCALAPPDATA%\\Programs\\ArtCraft\\WordCraft\\wordcraft-cli.exe",
  "args": ["mcp"]
}
```
Use as ferramentas equivalentes expostas pelo MCP para executar a mesma
sequência de comandos de estilo (`styles.modify`, `styles.create`, `table.newStyle`),
configuração de página (`layout.size`, `layout.margins`), inserção de blocos e
validação. Caso o MCP do WordCraft não esteja conectado na sessão atual,
utilize diretamente o fluxo **WordCraft CLI** descrito na Seção 1.

---

## 3. Google Docs (`gdocs` Plugin / CLI)

Com o plugin oficial do Google Docs (`gdocs`) instalado e autenticado (verificar
com `list_plugin_accounts`), utilize a CLI `gdocs` diretamente (sem passar
caminho de script) seguindo este fluxo verificado:

1. **Criar documento paginado (obrigatório `--pageless=false`)**:
   ```powershell
   gdocs mutate create --title "Título do Trabalho" --pageless=false
   ```
   *(Sem `--pageless=false`, o Google Docs cria documentos contínuos sem quebra de página.)*

2. **Configurar A4 e margens ABNT (3/3/2/2 cm) + estilos via `gdocs mutate batch DOC_ID -f ops.json`**:
   - Incluir operação `"op": "raw"` com `updateDocumentStyle`:
     ```json
     {
       "op": "raw",
       "raw_request": {
         "updateDocumentStyle": {
           "documentStyle": {
             "pageSize": {"width": {"magnitude": 595.28, "unit": "PT"}, "height": {"magnitude": 841.89, "unit": "PT"}},
             "marginTop": {"magnitude": 85.04, "unit": "PT"},
             "marginLeft": {"magnitude": 85.04, "unit": "PT"},
             "marginBottom": {"magnitude": 56.69, "unit": "PT"},
             "marginRight": {"magnitude": 56.69, "unit": "PT"}
           },
           "fields": "pageSize,marginTop,marginLeft,marginBottom,marginRight"
         }
       }
     }
     ```
   - Definir padrão base com `"op": "set-default-style"`: `"font_family": "Arial"`, `"font_size": 12`, `"text_color": "#000000"`, `"line_spacing": 150` (`150` = entrelinhas 1,5; `100` = simples).
   - **Corpo do texto**: `"op": "rich-text"` (ou `"append"`) com `"alignment": "JUSTIFIED"`, `"indent_first_line": 35.43`, `"line_spacing": 150`, `"space_above": 0`, `"space_below": 0`. *(Em `rich-text`, declarar explicitamente `"bold": false, "italic": false` nos trechos normais após trechos estilizados para não vazar formatação.)*
   - **Títulos sem número (`INTRODUÇÃO`, `REFERÊNCIAS`, `RESUMO`)**: `"alignment": "CENTER"`, `"bold": true`, `"font_size": 12`, `"space_below": 18`.
   - **Seção Primária (`1. TÍTULO`)**: `"alignment": "START"`, `"bold": true`, `"indent_first_line": 35.43`, `"space_above": 18`, `"space_below": 18`; **Subseções NBR 6024 (`1.1`, `1.1.1`)**: `"indent_first_line": 0`.
   - **Citação Longa (>3 linhas)**: `"alignment": "JUSTIFIED"`, `"indent_start": 113.39`, `"indent_first_line": 0`, `"font_size": 10`, `"line_spacing": 100`, `"space_above": 12`, `"space_below": 12`.
   - **Referências (NBR 6023:2025)**: `"op": "page-break"` antes de `REFERÊNCIAS`, depois cada entrada em `"op": "rich-text"` com `"alignment": "START"`, `"indent_first_line": 0`, `"line_spacing": 100`, `"space_below": 12`, ordem alfabética e `bold: true` apenas no título da obra/periódico.
   - **Legendas e Fontes**: legenda acima com `"alignment": "CENTER"`, `"italic": true`, `"font_size": 11`; fonte abaixo com `"alignment": "CENTER"`, `"italic": true`, `"font_size": 10`.
   - **Imagens locais**: inserir com `gdocs mutate insert-image-from-file DOC_ID <caminho>` (não usar `import-md` para o documento inteiro se precisar de margens/recuos exatos).
   - **Tabelas ABNT/IBGE**: inserir com `"op": "insert-table"` (`"table_font_family": "Arial"`, `"table_font_size": 10`, `"table_header_bold": true`) e aplicar `"op": "raw"` com `updateTableCellStyle` (obtendo `tableStartLocation.index` via `gdocs readonly dump-body DOC_ID`) para remover bordas verticais e internas (`width: 0`) e manter bordas horizontais `0.75 pt` pretas (`#000000`) no cabeçalho e fechamento inferior. Reduzir o parágrafo vazio de 1 caractere inserido automaticamente antes da tabela para `fontSize: 1 PT` e `keepWithNext: true`.
   - **Quebra de página e órfãos**: usar `keepWithNext: true, keepLinesTogether: true` (nota: na API do Google Docs o campo chama-se `keepLinesTogether`, não `keepLines`) em títulos e legendas.
   - **Paginação**: a API `batchUpdate` do Google Docs não cria campo dinâmico `AutoText` (`PAGE_NUMBER`) do zero; para numeração dinâmica automática a partir da Introdução, copie um documento-base com numeração pré-configurada ou ative em 1 clique na interface web (*Inserir → Números de página* com opção *Primeira página diferente*).

3. **Inspeção visual e link para o usuário**:
   - Exportar o PDF para conferência visual com `gdocs readonly export DOC_ID --format pdf --output <scratch>/doc.pdf` e inspecionar cada página (no Windows, `--format png` depende do binário externo `pdftoppm`; o PDF exportado pode ser lido diretamente). Fornecer sempre ao usuário o link clicável obtido via `gdocs readonly get-url DOC_ID`.
