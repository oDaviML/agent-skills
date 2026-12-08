# Especificação de Formatação Híbrida (Modelo + ABNT Atual)

Este documento define as medidas exatas, estilos tipográficos e regras das
normas **ABNT NBR 14724:2024**, **NBR 6024:2012**, **NBR 10520:2023** e
**NBR 6023:2025**, integradas ao padrão visual do documento modelo.

---

## 1. Configuração da Página e Tipografia Base

| Parâmetro | Especificação | Medida em Pontos (pt) |
| :--- | :--- | :--- |
| **Tamanho do papel** | A4 (`21,0 × 29,7 cm`) | `595,28 × 841,89 pt` |
| **Margem superior** | `3,0 cm` | `85,04 pt` |
| **Margem esquerda** | `3,0 cm` | `85,04 pt` |
| **Margem inferior** | `2,0 cm` | `56,69 pt` |
| **Margem direita** | `2,0 cm` | `56,69 pt` |
| **Largura útil do texto** | `16,0 cm` | `453,54 pt` |
| **Fonte padrão** | **Arial**, cor preta (`#000000`) | — |
| **Tamanho (texto e títulos)** | `12 pt` | `12 pt` |
| **Tamanho (citações longas, rodapé, paginação, tabelas, fontes)** | `10 pt` (`11 pt` nas legendas superiores conforme modelo) | `10 pt` / `11 pt` |
| **Idioma de revisão** | Português (Brasil) | `pt-BR` |

---

## 2. Corpo do Texto (Parágrafos Padrão)

- **Alinhamento**: Justificado (`justify`).
- **Espaçamento entrelinhas**: `1,5`.
- **Recuo de primeira linha**: `1,25 cm` (`35,43 pt`).
- **Espaçamento antes / depois**: `0 pt` / `0 pt` (sem linha em branco entre
  parágrafos).

---

## 3. Estrutura do Documento (Modo Flexível)

### 3.1 Modo Enxuto (Padrão para trabalhos acadêmicos de disciplina e estudos)
Ordem: `Capa → INTRODUÇÃO → Seções 1..N → CONSIDERAÇÕES FINAIS → REFERÊNCIAS`.

- **Capa** (página 1, não contada e sem número de página):
  - Todo o texto em **Arial 12 pt, negrito, CAIXA ALTA, centralizado**.
  - Topo: `INSTITUIÇÃO` (linha 1) e `CURSO / UNIDADE` (linha 2).
  - Autor: ~2 cm abaixo do topo (`NOME COMPLETO DO AUTOR`).
  - Título: centralizado verticalmente na página (`TÍTULO: SUBTÍTULO`, sem ponto final).
  - Rodapé: próximo à margem inferior (`CIDADE DA INSTITUIÇÃO` na linha 1 e
    `ANO DE ENTREGA` na linha 2, conforme NBR 14724:2024).

### 3.2 Modo Completo ABNT (Opcional para TCCs, dissertações e monografias)
Ativado quando o usuário solicitar TCC, monografia, dissertação ou estrutura
completa. Acrescenta após a Capa:
1. **Folha de Rosto** (página contada como `1`, sem exibir número):
   - Autor no topo; Título ao centro; Natureza do trabalho (tipo, objetivo,
     instituição, área de concentração e nome do orientador) com **recuo
     esquerdo de 8,0 cm** (`226,77 pt`), Arial **10 pt**, espaçamento simples
     (`1,0`), alinhamento justificado ou à esquerda; Cidade e Ano no rodapé.
2. **Ficha Catalográfica** (opcional): em documentos digitais (PDF), vai em página
   própria imediatamente após a Folha de Rosto (NBR 14724:2024).
3. **Resumo e Abstract** (opcionais, em páginas próprias, não exibem número):
   - Título `RESUMO` centralizado, negrito, caixa alta, Arial 12 pt.
   - Texto em **parágrafo único**, sem recuo de primeira linha (`0 cm`),
     espaçamento `1,5` (ou `1,0` conforme manual institucional; padrão NBR 6028
     adota 1,5 ou simples consistente), seguido de linha em branco e
     `Palavras-chave: termo 1. termo 2. termo 3.` (conforme NBR 6028:2021, a
     separação padronizada entre termos utiliza **ponto** seguido de ponto
     final, evitando `;`).
4. **Listas de Ilustrações / Tabelas** (opcionais, em páginas próprias).
5. **Sumário** (opcional, NBR 6027): título `SUMÁRIO` centralizado, negrito,
   caixa alta; entradas geradas automaticamente com alinhamento de números de
   página à direita e preenchimento pontilhado.

---

## 4. Paginação (ABNT NBR 14724:2024)

- **Padrão adotado**: algarismos arábicos no **canto superior direito**, Arial
  **10 pt**, na área de cabeçalho (a ~2 cm da borda superior).
- **Regra de contagem**:
  - **Capa**: nunca é contada nem numerada.
  - **Modo Enxuto** (sem Folha de Rosto): `INTRODUÇÃO` inicia na **página 1**
    com numeração visível `1, 2, 3...` até `REFERÊNCIAS`.
  - **Modo Completo**: `Folha de Rosto` conta como `1` (mas todos os pré-textuais
    têm o número oculto); a numeração visível aparece a partir da `INTRODUÇÃO`
    com o número sequencial acumulado (ex.: se houver Folha de Rosto + Resumo +
    Sumário, a `INTRODUÇÃO` exibe `4`).
- *(Exceção)*: se o usuário solicitar explicitamente reprodução literal sem
  paginação como no PDF modelo, desativar o cabeçalho (`paginacao: false`).

---

## 5. Títulos e Seções (Híbrido Modelo + NBR 6024:2012)

| Tipo de Título | Formato | Caixa / Peso / Estilo | Alinhamento & Recuo | Quebra de Página |
| :--- | :--- | :--- | :--- | :--- |
| **Elementos sem número** (`INTRODUÇÃO`, `RESUMO`, `SUMÁRIO`, `REFERÊNCIAS`) | Sem algarismo | **CAIXA ALTA, Negrito**, 12 pt | **Centralizado**, recuo `0` | `INTRODUÇÃO` e `REFERÊNCIAS` iniciam em **nova página** |
| **Seção Primária** (Modelo) | `1. TÍTULO` *(com ponto após o algarismo)* | **CAIXA ALTA, Negrito**, 12 pt | Alinhado à esquerda, **recuo de 1ª linha `1,25 cm`** (linhas seguintes na margem esquerda) | Contínuo no modo enxuto; nova página opcional no modo TCC |
| **Seção Secundária** (NBR 6024) | `1.1 TÍTULO` *(sem ponto final no número)* | **CAIXA ALTA, Sem negrito**, 12 pt | Alinhado à esquerda, recuo `0 cm` | Contínuo |
| **Seção Terciária** (NBR 6024) | `1.1.1 Título` | **Caixa mista, Negrito**, 12 pt | Alinhado à esquerda, recuo `0 cm` | Contínuo |
| **Seção Quaternária** (NBR 6024) | `1.1.1.1 Título` | **Caixa mista, *Itálico***, sem negrito, 12 pt | Alinhado à esquerda, recuo `0 cm` | Contínuo |
| **Seção Quinária** (NBR 6024) | `1.1.1.1.1 Título` | **Caixa mista, Regular**, sem negrito/itálico, 12 pt | Alinhado à esquerda, recuo `0 cm` | Contínuo |

> **Observação**: Todos os títulos devem ter `keepNext = true` (`manter com o próximo`) para evitar títulos órfãos no final da página, e espaçamento de `18 pt` antes / `12–18 pt` depois (equivalente a 1 linha em branco de espaçamento 1,5). No caso de títulos de duas ou mais linhas, usar espaçamento `1,5` entre as linhas do título.

---

## 6. Figuras, Tabelas e Quadros

### 6.1 Identificação e Fonte (Padrão Visual do Modelo)
- **Numeração sequencial independente** por tipo em ordem estrita de aparição
  no texto (`Figura 1`, `Figura 2`...; `Tabela 1`, `Tabela 2`...; `Quadro 1`...).
- **Legenda acima do elemento**: centralizada, **itálico**, Arial **11 pt**,
  espaçamento `1,15`, separada por dois-pontos (`:`), sem ponto final,
  `keepNext = true`:
  - `*Figura 1: Localização de Ibirité na RMBH*`
  - `*Tabela 1: Distribuição Demográfica e de Renda por Setor Censitário*`
  - `*Quadro 1: Síntese das Políticas Públicas Analisadas*`
- **Fonte abaixo do elemento**: centralizada, **itálico**, Arial **10 pt**,
  espaçamento simples (`1,0`), sem ponto final:
  - `*Fonte: Elaborado pelo autor*`
  - `*Fonte: Elaborado pelo autor, com dados do Censo 2022*`
  - `*Fonte: IBGE (2022)*`
  - Se houver notas explicativas ou legendas de siglas específicas da tabela,
    inserir logo abaixo da linha `Fonte:` em Arial **10 pt**, alinhamento
    centralizado ou alinhado à tabela, espaçamento simples.

### 6.2 Imagens / Mapas / Gráficos (`Figuras`)
- Centralizadas, largura ajustada à largura útil (`16,0 cm = 453,54 pt` para
  mapas amplos, ou proporcional mantendo legibilidade de legendas internas).

### 6.3 Tabelas (Padrão ABNT NBR 14724:2024 + IBGE)
Usadas para **dados numéricos/estatísticos**:
- **Bordas**: **laterais esquerda e direita abertas** (sem linhas verticais
  externas nem internas); linha horizontal fina (`0,75 pt`, preta) acima do
  cabeçalho, abaixo do cabeçalho e no fechamento inferior da tabela.
- **Cabeçalho**: texto em **negrito**, repetido automaticamente se a tabela
  quebrar de página (`headerRow` / `repeatHeader`).
- **Conteúdo interno**: Arial **10 pt**, espaçamento simples (`1,0`), recuo de
  primeira linha **`0 cm`** (nunca herdar `1,25 cm`!), espaçamento interno
  discreto (`2–3 pt` antes/depois ou padding celular).

### 6.4 Quadros (Padrão ABNT)
Usados para **dados textuais, comparativos ou qualitativos**:
- **Bordas**: **fechadas nos quatro lados** e grade interna fina (`0,5 pt`,
  preta).
- **Cabeçalho e conteúdo**: Arial **10 pt**, espaçamento simples (`1,0`), recuo
  `0 cm`, cabeçalho em negrito (opcionalmente com preenchimento cinza muito
  claro `#F2F2F2` para contraste sóbrio).

---

## 7. Citações (ABNT NBR 10520:2023)

- **Caixa mista obrigatória** dentro e fora dos parênteses (abolida a CAIXA ALTA
  para sobrenomes entre parênteses):
  - No texto (forma narrativa preferencial para evitar `;`): `Acselrad, Mello e Bezerra (2009) e Pacheco e Faustino (2013) destacam que...`; `Filgueira (2021, p. 190) argumenta...`
  - Entre parênteses (preferir apenas 1 obra ou usar forma narrativa para múltiplos autores, pois esta skill evita `;` fora das Referências): `(Filgueira, 2021, p. 190)` ou `(IBGE, 2022)`
  - 4 ou mais autores: `(Silva et al., 2022)` ou `Silva et al. (2022)`
  - Pessoa jurídica: `(Instituto Brasileiro de Geografia e Estatística, 2022)` ou `(IBGE, 2022)`
  - Citação de citação: `(Pacheco, 2010 apud Filgueira, 2021, p. 188)`
- **Pontuação**: o ponto final da oração vai sempre **após** os parênteses da
  citação (`...distribuição desigual dos riscos (Filgueira, 2021).`).
- **Citação direta curta (até 3 linhas)**: incorporada ao parágrafo entre aspas
  duplas (`"..."`), com página obrigatória `(Autor, Ano, p. X)`.
- **Citação direta longa (mais de 3 linhas)**: parágrafo independente, sem
  aspas, **recuo esquerdo de `4,0 cm` (`113,39 pt`)**, recuo de primeira linha
  `0 cm`, Arial **10 pt**, espaçamento simples (`1,0`), alinhamento justificado,
  espaçamento `12 pt` antes e depois.

---

## 8. Referências (ABNT NBR 6023:2025)

- **Seção `REFERÊNCIAS`**: inicia em **nova página**, título centralizado,
  negrito, caixa alta, Arial 12 pt.
- **Formatação dos parágrafos**:
  - **Alinhamento à esquerda** (`left` — **NUNCA justificado**, evitando
    espaçamento esticado em URLs).
  - Sem recuo de primeira linha (`0 cm`).
  - Fonte Arial **12 pt**, espaçamento simples (`1,0`) dentro de cada entrada e
    **1 linha em branco de espaço simples** (`12 pt` depois) separando cada
    referência.
- **Ordenação**: estritamente **alfabética** pelo primeiro elemento (sobrenome
  do autor ou nome da entidade/título).
- **Padrões por tipo de fonte (negrito apenas no título da obra/periódico)**:
  - **Livro no todo**:
    SOBRENOME, Nome. **Título da obra**: subtítulo (sem negrito). Edição. Local: Editora, Ano.
  - **Capítulo de livro (`In:`)**:
    SOBRENOME, Nome. Título do capítulo. In: SOBRENOME_ORG, Nome (org.). **Título do livro**: subtítulo. Local: Editora, Ano. p. inicial-final.
  - **Artigo de periódico**:
    SOBRENOME, Nome. Título do artigo: subtítulo. **Título do Periódico**, Local, v. X, n. Y, p. inicial-final, mês abreviado Ano. DOI (opcional). Disponível em: URL. Acesso em: D mês abreviado AAAA.
  - **Documento institucional / base de dados / mapa**:
    ENTIDADE. **Título**: subtítulo. Local: Editora/Órgão, Ano. Descrição física (opcional). Disponível em: URL. Acesso em: D mês abreviado AAAA.
  - **Matéria jornalística / portal online com autor institucional ou título**:
    VEÍCULO OU AUTOR. Título da matéria. **Nome do Portal/Jornal**, Local (se houver), dia mês abreviado Ano. Disponível em: URL. Acesso em: D mês abreviado AAAA.
