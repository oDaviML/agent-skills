# Skill `escrita-academica-abnt`

Skill para o Google Antigravity que escreve, estrutura e formata trabalhos e
documentos acadêmicos em português mantendo tom analítico-crítico, semântica
discursiva, layout híbrido de referência e as normas ABNT vigentes
(**NBR 14724:2024**, **NBR 6024:2012**, **NBR 10520:2023** e **NBR 6023:2025**).

## Conteúdo do pacote

- `SKILL.md` — instruções principais da skill e fluxo de trabalho.
- `references/estilo-e-semantica.md` — tom, voz impessoal, estrutura de parágrafos e leitura guiada.
- `references/formatacao-hibrida-abnt.md` — medidas, estilos, tabelas/quadros, citações e referências.
- `references/integracao-wordcraft-gdocs.md` — guia de uso com WordCraft (CLI/MCP) e Google Docs (`gdocs`).
- `scripts/gerar_documento_wordcraft.py` — gerador determinístico de `.docx` e `.pdf` via WordCraft CLI.
- `examples/exemplo-minimo-wordcraft.json` — exemplo mínimo de entrada JSON.

## Como instalar (para quem receber o `.zip`)

### Opção 1: Instalação global (todos os projetos)
Extraia a pasta `escrita-academica-abnt` diretamente para o diretório global
de skills do Antigravity:

- **Windows (PowerShell)**:
  ```powershell
  New-Item -ItemType Directory -Force "$env:USERPROFILE\.gemini\config\skills" | Out-Null
  Expand-Archive -Path "$env:USERPROFILE\Downloads\escrita-academica-abnt.zip" -DestinationPath "$env:USERPROFILE\.gemini\config\skills" -Force
  ```
- **macOS / Linux**:
  ```bash
  mkdir -p ~/.gemini/config/skills
  unzip -o ~/Downloads/escrita-academica-abnt.zip -d ~/.gemini/config/skills
  ```

Caminho final esperado: `~/.gemini/config/skills/escrita-academica-abnt/SKILL.md`

### Opção 2: Instalação em um projeto específico
Extraia a pasta `escrita-academica-abnt` para `.agents/skills/` na raiz do
repositório/workspace:

Caminho final esperado: `.agents/skills/escrita-academica-abnt/SKILL.md`

## Integrações opcionais para geração de documentos

- **WordCraft (`.docx` e `.pdf`)**: instale o WordCraft para usar o script
  `scripts/gerar_documento_wordcraft.py` (Python 3.10+ necessário). O script
  localiza automaticamente o `wordcraft-cli` no sistema.
- **Google Docs**: instale e conecte o plugin oficial **Google Docs (`gdocs`)**
  no Gerenciador de Plugins do Antigravity.
