# Projeto 07: Educação Superior sob o olhar do Enade
## 2ª Verificação de Aprendizagem (2ª VA) — Entregável 01
**Fundamentos de Bancos de Dados (2026.2)**  
**Universidade Federal Rural de Pernambuco (UFRPE) — Bacharelado em Sistemas de Informação (BSI)**  
**Professor:** Me. Hidelberg O. Albuquerque  
**Equipe 07:**
- Samuel Francisco
- Luiz Henrique
- Mateus Cândido
- David Kauã
- Leandro Reis

---

### Identificação do Projeto
- **Subtema Específico:** Análise Comparativa do Desempenho do Ensino Superior por Categoria Administrativa e Regiões Geográficas.
- **Fonte Oficial dos Dados:** Microdados do Exame Nacional de Desempenho dos Estudantes (ENADE — Edição 2022), Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira (INEP / MEC).
- **Repositório do Projeto:** `https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto7-enade`

---

## Sumário
1. [Seção 1: Alterações Feitas no Modelo Conceitual (DER)](#seção-1-alterações-feitas-no-modelo-conceitual-der)
2. [Seção 2: Projeto Lógico dos Dados](#seção-2-projeto-lógico-dos-dados)
   - 2.1. [Modelo Relacional](#21-modelo-relacional)
   - 2.2. [Dicionário de Dados Real](#22-dicionário-de-dados-real)
   - 2.3. [Avaliação e Grau de Normalização (1FN, 2FN, 3FN)](#23-avaliação-e-grau-de-normalização-1fn-2fn-3fn)
3. [Seção 3: Scripts SQL de Criação das Tabelas (DDL)](#seção-3-scripts-sql-de-criação-das-tabelas-ddl)
4. [Seção 4: Nome e Local do Dump do Banco de Dados](#seção-4-nome-e-local-do-dump-do-banco-de-dados)
5. [Seção 5: Validação Analítica das Consultas (Perguntas da Equipe e do Professor)](#seção-5-validação-analítica-das-consultas)

---

## Seção 1: Alterações Feitas no Modelo Conceitual (DER)

A partir das recomendações e dos apontamentos realizados pelo professor após a 1ª VA, a equipe revisou integralmente o Modelo Conceitual (DER) e a arquitetura dos dados para garantir coerência semântica, integridade referencial temporal e viabilidade analítica. As alterações realizadas estão detalhadas a seguir:

### 1.1. Escopo Geográfico e Resolução da Questão das Mesorregiões
- **Apontamento do Professor:** *"As perguntas falam em mesorregião, mas o DER vai até a UF e REGIAO. Vcs vão ligar município a mesorregião? Existe uma tabela do IBGE pra isso. Os dados trazem?"*
- **Análise dos Dados Reais:** A análise direta do dicionário oficial do ENADE 2022 (`Dicionário_arquivos_variáveis_microdados_Enade_2022.xlsx`, aba `MUNICÍPIOS`) constatou que a fonte primária disponibiliza o código de 7 dígitos do município (`CO_MUNIC_CURSO`), a Unidade da Federação (`CO_UF_CURSO`) e a Grande Região (`CO_REGIAO_CURSO`). Os arquivos originais não incluem código de mesorregião.
- **Decisão e Alteração:** 
  1. O modelo conceitual e relacional foi estruturado formalmente na hierarquia oficial de 3 níveis do IBGE: `REGIAO -> ESTADO (UF) -> MUNICIPIO`, contendo a totalidade dos **5.570 municípios brasileiros**.
  2. Para atender às análises comparativas de forma robusta e padronizada, alinhando-se à recomendação de exploração do professor, as consultas de comparação regional foram consolidadas nos níveis de **Estado (UF)** e **Grande Região**. Isso garante 100% de cobertura nos microdados sem dependência de tabelas externas auxiliares que poderiam introduzir inconsistências cadastrais.

### 1.2. Granularidade da Categoria Administrativa (Pública vs. Privada)
- **Apontamento do Professor:** *"Para a primeira pergunta, pelo que vi dos dados, a categoria administrativa tem granularidade maior que 'pública/privada' (federal, estadual, municipal, privada com e sem fins lucrativos). Como vão agrupar em pública ou privada?"*
- **Decisão e Alteração:** 
  1. Foi criada a entidade de domínio `CATEGORIA_ADMINISTRATIVA`, com chave primária `co_categad` refletindo fielmente a codificação do INEP (1: Pública Federal, 2: Pública Estadual, 3: Pública Municipal, 4: Privada com fins lucrativos, 5: Privada sem fins lucrativos, 7: Especial).
  2. Adicionou-se o atributo discriminador explícito `tp_categoria` com restrição de domínio `CHECK (tp_categoria IN ('Pública', 'Privada', 'Especial'))`.
  3. Com isso, o agrupamento entre instituições públicas e privadas ocorre no próprio esquema de dados, permitindo que as consultas agrupem diretamente por `tp_categoria` sem necessidade de cláusulas `CASE WHEN` repetitivas e sujeitas a erros de interpretação.

### 1.3. Granularidade dos Dados: Distribuição das Notas e Nível de Concluinte
- **Apontamento do Professor:** *"As perguntas falam sobre a distribuição das notas e concluintes, porém o DER está por curso. Como vai resolver?"*
- **Decisão e Alteração:** 
  1. O modelo original da 1ª VA mantinha dados apenas agregados por curso. Para possibilitar o cálculo de **distribuições estatísticas reais** (desvio padrão, percentis, dispersão de notas de concluintes e contagens reais de presentes/ausentes), o DER foi estendido para incluir a entidade atômica `AVALIACAO_CONCLUINTE`.
  2. Cada registro em `AVALIACAO_CONCLUINTE` representa a avaliação de um concluinte individual associado ao seu respectivo `CURSO_EDICAO`, contendo `tp_pres` (tipo de presença), `nt_ger` (Nota Geral), `nt_fg` (Nota de Formação Geral) e `nt_ce` (Nota do Componente Específico).
  3. A entidade `CURSO_EDICAO` foi mantida com métricas consolidadas (`qt_inscritos`, `qt_presentes`, `qt_ausentes`, `media_nt_ger`, `media_nt_fg`, `media_nt_ce`), permitindo tanto análises agregadas ultrarrápidas quanto análises distribucionais no nível de estudante.

### 1.4. Tratamento das Notas por Componente (Colunas vs. Linhas)
- **Apontamento do Professor:** *"As notas (NT_GER, NT_CE, NT_FG) viraram linhas por componente, o que vai exigir filtrar por componente."*
- **Decisão e Alteração:** 
  1. **Avaliação na Normalização:** Em cada avaliação realizada por um estudante, há no máximo uma nota de Formação Geral, uma de Componente Específico e uma Nota Geral calculada pela média ponderada oficial do INEP. A dependência funcional dessas três notas em relação à avaliação individual é direta e atômica. Mantê-las como colunas atômicas em `AVALIACAO_CONCLUINTE` cumpre rigorosamente a 3ª Forma Normal (3FN) e maximiza a performance de leitura analítica.
  2. **Suporte a Linhas por Componente:** Para compatibilidade com ferramentas de BI e para atender à modelagem vertical sugerida pelo professor sem perda de desempenho, foi criada no banco a view indexada `vw_desempenho_componente`, que normaliza verticalmente as notas em linhas (`id_avaliacao`, `nu_ano`, `co_curso`, `tp_componente`, `vl_nota`), viabilizando filtros por componente (`WHERE tp_componente = 'NT_GER'`).

### 1.5. Chaves Compostas e Integridade Histórica entre Edições
- **Apontamento do Professor:** *"EDICAO se relaciona com IES_EDICAO, AREA_EDICAO e CURSO_EDICAO. Uma chave composta evita que um curso aponte para uma IES de outra edição."*
- **Decisão e Alteração:** 
  1. Implementou-se chaves primárias e estrangeiras compostas para governança estrita de séries históricas:
     - `EDICAO(nu_ano)` (PK)
     - `IES_EDICAO(nu_ano, co_ies)` (PK composta com FKs para `EDICAO` e `IES`)
     - `CURSO_EDICAO(nu_ano, co_curso)` (PK composta com FK composta `(nu_ano, co_ies)` referenciando `IES_EDICAO(nu_ano, co_ies)`).
  2. Essa modelagem garante a integridade referencial temporal absoluta: é tecnicamente impossível que um curso da edição de 2022 referencie o cadastro de uma IES pertencente a uma edição distinta.

### 1.6. Remoção de Complexidade Desnecessária (`RESUMO_QUESTAO_CURSO` e `CONTAGEM_RESPOSTA`)
- **Apontamento do Professor:** *"RESUMO_QUESTAO_CURSO e CONTAGEM_RESPOSTA não são usadas por nenhuma das perguntas sugeridas. É um recurso a explorar ou uma complexidade desnecessária."*
- **Decisão e Alteração:** 
  1. O subtema central aprovado é: *"Análise Comparativa do Desempenho do Ensino Superior por Categoria Administrativa e Regiões Geográficas"*. O detalhamento de acerto item a item de gabarito desviava do foco institucional/regional e elevava desnecessariamente o volume de armazenamento.
  2. As tabelas `RESUMO_QUESTAO_CURSO` e `CONTAGEM_RESPOSTA` foram descontinuadas do modelo, tornando o banco mais limpo, eficiente, coeso e estritamente aderente aos requisitos de pesquisa.

---

### 1.7. Diagrama Entidade-Relacionamento Atualizado (Mermaid)

```mermaid
erDiagram
    REGIAO ||--|{ ESTADO : "contem"
    ESTADO ||--|{ MUNICIPIO : "possui"
    EDICAO ||--|{ IES_EDICAO : "possui_ies"
    IES ||--|{ IES_EDICAO : "participa_em"
    CATEGORIA_ADMINISTRATIVA ||--|{ IES_EDICAO : "classifica"
    ORGANIZACAO_ACADEMICA ||--|{ IES_EDICAO : "caracteriza"
    
    IES ||--|{ CURSO : "oferta"
    AREA_AVALIACAO ||--|{ CURSO : "define_area"
    MODALIDADE ||--|{ CURSO : "define_modalidade"
    MUNICIPIO ||--|{ CURSO : "sedia"
    
    EDICAO ||--|{ CURSO_EDICAO : "avalia"
    CURSO ||--|{ CURSO_EDICAO : "submete"
    IES_EDICAO ||--|{ CURSO_EDICAO : "mantem"
    CATEGORIA_ADMINISTRATIVA ||--|{ CURSO_EDICAO : "enquadra"
    ORGANIZACAO_ACADEMICA ||--|{ CURSO_EDICAO : "estrutura"
    AREA_AVALIACAO ||--|{ CURSO_EDICAO : "enquadra_area"
    MODALIDADE ||--|{ CURSO_EDICAO : "modalidade_edicao"
    MUNICIPIO ||--|{ CURSO_EDICAO : "localiza_municipio"
    ESTADO ||--|{ CURSO_EDICAO : "localiza_estado"
    REGIAO ||--|{ CURSO_EDICAO : "localiza_regiao"
    
    CURSO_EDICAO ||--|{ AVALIACAO_CONCLUINTE : "avalia_estudantes"
    TIPO_PRESENCA ||--|{ AVALIACAO_CONCLUINTE : "registra_presenca"
```

---

## Seção 2: Projeto Lógico dos Dados

### 2.1. Modelo Relacional

Abaixo estão apresentados os esquemas relacionais das tabelas com suas chaves primárias (**sublinhadas**) e chaves estrangeiras (**(FK)**):

- **EDICAO** (<u>nu_ano</u>)
- **REGIAO** (<u>co_regiao</u>, no_regiao, sg_regiao)
- **ESTADO** (<u>co_uf</u>, sg_uf, no_uf, co_regiao (FK))
- **MUNICIPIO** (<u>co_municipio</u>, no_municipio, co_uf (FK))
- **CATEGORIA_ADMINISTRATIVA** (<u>co_categad</u>, ds_categoria, tp_categoria)
- **ORGANIZACAO_ACADEMICA** (<u>co_orgacad</u>, ds_organizacao_academica)
- **MODALIDADE** (<u>co_modalidade</u>, ds_modalidade)
- **AREA_AVALIACAO** (<u>co_grupo</u>, no_grupo)
- **TIPO_PRESENCA** (<u>tp_pres</u>, ds_presenca)
- **IES** (<u>co_ies</u>)
- **IES_EDICAO** (<u>nu_ano (FK), co_ies (FK)</u>, co_categad (FK), co_orgacad (FK))
- **CURSO** (<u>co_curso</u>, co_ies (FK), co_grupo (FK), co_modalidade (FK), co_munic_curso (FK))
- **CURSO_EDICAO** (<u>nu_ano (FK), co_curso (FK)</u>, co_ies (FK), co_categad (FK), co_orgacad (FK), co_grupo (FK), co_modalidade (FK), co_munic_curso (FK), co_uf_curso (FK), co_regiao_curso (FK), qt_inscritos, qt_presentes, qt_ausentes, media_nt_ger, media_nt_fg, media_nt_ce)
  - *Restrição de integridade composta:* `(nu_ano, co_ies)` referencia `IES_EDICAO(nu_ano, co_ies)`.
- **AVALIACAO_CONCLUINTE** (<u>id_avaliacao</u>, nu_ano (FK), co_curso (FK), tp_pres (FK), nt_ger, nt_fg, nt_ce)
  - *Restrição de integridade composta:* `(nu_ano, co_curso)` referencia `CURSO_EDICAO(nu_ano, co_curso)`.

---

### 2.2. Dicionário de Dados Real

| Tabela | Coluna | Tipo de Dado | Restrições | Descrição Semântica |
| :--- | :--- | :--- | :--- | :--- |
| **edicao** | nu_ano | INTEGER | PK | Ano da edição do ENADE (ex: 2022). |
| **regiao** | co_regiao | INTEGER | PK | Código oficial da Grande Região do IBGE (1 a 5). |
| | no_regiao | VARCHAR(20) | NOT NULL | Nome da Grande Região (ex: 'Nordeste'). |
| | sg_regiao | CHAR(2) | NOT NULL | Sigla da Grande Região (ex: 'NE'). |
| **estado** | co_uf | INTEGER | PK | Código oficial da UF no IBGE (ex: 26 para PE). |
| | sg_uf | CHAR(2) | NOT NULL | Sigla da Unidade da Federação (ex: 'PE'). |
| | no_uf | VARCHAR(50) | NOT NULL | Nome da Unidade da Federação (ex: 'Pernambuco'). |
| | co_regiao | INTEGER | FK -> regiao | Chave estrangeira que vincula o estado à sua região. |
| **municipio** | co_municipio | INTEGER | PK | Código IBGE do município com 7 dígitos. |
| | no_municipio | VARCHAR(100) | NOT NULL | Nome oficial do município. |
| | co_uf | INTEGER | FK -> estado | Código da UF à qual o município pertence. |
| **categoria_administrativa** | co_categad | INTEGER | PK | Código da categoria administrativa da IES (1 a 7). |
| | ds_categoria | VARCHAR(50) | NOT NULL | Descrição oficial da categoria (ex: 'Pública Federal'). |
| | tp_categoria | VARCHAR(10) | NOT NULL, CHECK | Agrupamento institucional: 'Pública', 'Privada', 'Especial'. |
| **organizacao_academica** | co_orgacad | INTEGER | PK | Código da organização acadêmica (10019 a 10028). |
| | ds_organizacao_academica | VARCHAR(100) | NOT NULL | Descrição da organização (ex: 'Universidade', 'Faculdade'). |
| **modalidade** | co_modalidade | INTEGER | PK | Código da modalidade de ensino: 0 (EaD) ou 1 (Presencial). |
| | ds_modalidade | VARCHAR(40) | NOT NULL | Descrição textual da modalidade. |
| **area_avaliacao** | co_grupo | INTEGER | PK | Código da área do curso no ENADE (ex: 1, 2, 22). |
| | no_grupo | VARCHAR(100) | NOT NULL | Denominação da área avaliada (ex: 'Direito', 'Administração'). |
| **tipo_presenca** | tp_pres | INTEGER | PK | Código da situação de presença no exame (ex: 222, 555). |
| | ds_presenca | VARCHAR(100) | NOT NULL | Descrição do status (ex: 'Presente com resultado válido'). |
| **ies** | co_ies | INTEGER | PK | Código identificador da IES no e-MEC. |
| **ies_edicao** | nu_ano | INTEGER | PK, FK -> edicao | Ano da edição de participação. |
| | co_ies | INTEGER | PK, FK -> ies | Código da instituição participante. |
| | co_categad | INTEGER | FK -> categoria | Categoria administrativa da IES na referida edição. |
| | co_orgacad | INTEGER | FK -> organizacao | Organização acadêmica da IES na referida edição. |
| **curso** | co_curso | INTEGER | PK | Código de identificação do curso de graduação no e-MEC. |
| | co_ies | INTEGER | FK -> ies | Instituição de ensino mantenedora do curso. |
| | co_grupo | INTEGER | FK -> area_avaliacao | Área de conhecimento avaliada. |
| | co_modalidade | INTEGER | FK -> modalidade | Modalidade de oferta do curso (0: EaD, 1: Presencial). |
| | co_munic_curso | INTEGER | FK -> municipio | Município sede do curso (NULL para EaD sem polo fixo). |
| **curso_edicao** | nu_ano | INTEGER | PK, FK -> edicao | Ano da edição avaliada. |
| | co_curso | INTEGER | PK, FK -> curso | Código do curso avaliado. |
| | co_ies | INTEGER | FK -> ies | Instituição mantenedora na edição. |
| | co_categad | INTEGER | FK -> categoria | Categoria administrativa vigente na edição. |
| | co_orgacad | INTEGER | FK -> organizacao | Organização acadêmica vigente na edição. |
| | co_grupo | INTEGER | FK -> area_avaliacao | Área avaliada na edição. |
| | co_modalidade | INTEGER | FK -> modalidade | Modalidade de oferta na edição. |
| | co_munic_curso | INTEGER | FK -> municipio | Município sede na edição. |
| | co_uf_curso | INTEGER | FK -> estado | UF de localização do curso na edição. |
| | co_regiao_curso | INTEGER | FK -> regiao | Região de localização do curso na edição. |
| | qt_inscritos | INTEGER | NOT NULL, DEFAULT 0 | Quantidade total de concluintes inscritos no curso. |
| | qt_presentes | INTEGER | NOT NULL, DEFAULT 0 | Quantidade de concluintes que compareceram à prova. |
| | qt_ausentes | INTEGER | NOT NULL, DEFAULT 0 | Quantidade de concluintes ausentes no exame. |
| | media_nt_ger | NUMERIC(5,2) | NULLABLE | Média aritmética da Nota Geral dos concluintes do curso. |
| | media_nt_fg | NUMERIC(5,2) | NULLABLE | Média da nota do componente de Formação Geral. |
| | media_nt_ce | NUMERIC(5,2) | NULLABLE | Média da nota do Componente Específico. |
| **avaliacao_concluinte** | id_avaliacao | INTEGER | PK | Identificador sequencial unívoco da avaliação. |
| | nu_ano | INTEGER | FK -> edicao | Ano do exame realizado. |
| | co_curso | INTEGER | FK -> curso | Código do curso do concluinte participante. |
| | tp_pres | INTEGER | FK -> tipo_presenca | Situação de presença e validade do caderno de prova. |
| | nt_ger | NUMERIC(5,2) | NULLABLE | Nota Geral do concluinte na escala de 0 a 100. |
| | nt_fg | NUMERIC(5,2) | NULLABLE | Nota de Formação Geral na escala de 0 a 100. |
| | nt_ce | NUMERIC(5,2) | NULLABLE | Nota de Conhecimento Específico na escala de 0 a 100. |

---

### 2.3. Avaliação e Grau de Normalização (1FN, 2FN, 3FN)

Para atestar a qualidade técnica do esquema relacional, avaliou-se cada uma das regras de normalização:

#### 1. Primeira Forma Normal (1FN)
- **Definição:** Uma relação está na 1FN se e somente se todos os valores de seus atributos forem atômicos (indivisíveis), não contendo grupos de repetição, vetores ou atributos multivalorados, e se a relação possuir uma chave primária formal definida.
- **Avaliação no Projeto:**
  - Todas as tabelas possuem chaves primárias explicitamente definidas (`PRIMARY KEY`).
  - Cada coluna armazena valores estritamente atômicos (números inteiros, decimais numéricos de precisão definida, strings e caracteres padronizados).
  - Vetores de resposta do caderno (`DS_VT_ESC_OFG`, etc.) que existiam nos dados brutos do INEP foram desnormalizados para fora da entidade transacional principal, mantendo apenas os resultados numéricos processados.
  - **Conclusão:** Todas as tabelas estão na **1FN**.

#### 2. Segunda Forma Normal (2FN)
- **Definição:** Uma relação está na 2FN se e somente se estiver na 1FN e todo atributo não-chave depender funcionalmente da totalidade de cada chave candidata (ausência de dependência funcional parcial de chaves compostas).
- **Avaliação no Projeto:**
  - Para as tabelas com chaves simples de atributo único (`EDICAO`, `REGIAO`, `ESTADO`, `MUNICIPIO`, `CATEGORIA_ADMINISTRATIVA`, `ORGANIZACAO_ACADEMICA`, `MODALIDADE`, `AREA_AVALIACAO`, `TIPO_PRESENCA`, `IES`, `CURSO`, `AVALIACAO_CONCLUINTE`), a 2FN é satisfeita por definição, pois não existem partes próprias de chave candidata das quais os atributos possam depender.
  - Para as tabelas com chaves primárias compostas:
    - Em `IES_EDICAO(nu_ano, co_ies)`: os atributos `co_categad` e `co_orgacad` representam o estado administrativo e acadêmico da IES **naquela edição específica** (uma IES pode mudar de categoria privada para pública ou de faculdade para centro universitário ao longo dos anos). Portanto, dependem da composição estrita `(nu_ano, co_ies)`.
    - Em `CURSO_EDICAO(nu_ano, co_curso)`: as métricas consolidadas (`qt_inscritos`, `qt_presentes`, `media_nt_ger`, etc.) e as características do curso no certame dependem de forma integral da dupla `(nu_ano, co_curso)`.
  - **Conclusão:** Todas as tabelas estão na **2FN**.

#### 3. Terceira Forma Normal (3FN)
- **Definição:** Uma relação está na 3FN se e somente se estiver na 2FN e nenhum atributo não-chave depender transitivamente de nenhuma chave candidata (ou seja, nenhum atributo não-chave depende funcionalmente de outro atributo não-chave).
- **Avaliação no Projeto:**
  - **Hierarquia Geográfica:** No modelo desnormalizado do INEP, o nome da região e do estado estavam embutidos junto ao município. No nosso projeto, decompôs-se: `MUNICIPIO(co_municipio -> co_uf)`, `ESTADO(co_uf -> no_uf, sg_uf, co_regiao)` e `REGIAO(co_regiao -> no_regiao, sg_regiao)`. Não há dependência transitiva entre atributos não-chave.
  - **Domínios Institucionais:** Nomes de categorias administrativas, modalidades e organizações acadêmicas foram extraídos para tabelas de domínio próprias (`CATEGORIA_ADMINISTRATIVA`, `MODALIDADE`, `ORGANIZACAO_ACADEMICA`), eliminando redundância e dependências transitivas.
  - **Notas do Concluinte:** As notas `nt_ger`, `nt_fg`, `nt_ce` dependem unicamente da chave primária `id_avaliacao` da prova individual realizada pelo estudante concluinte.
  - **Conclusão:** Todas as tabelas estão na **3FN**.

> **Grau Global de Normalização:** **Terceira Forma Normal (3FN)** em todo o esquema relacional.

---

## Seção 3: Scripts SQL de Criação das Tabelas (DDL)

Abaixo está o script SQL DDL integral com criação de tabelas, chaves primárias, chaves estrangeiras com integridade referencial, restrições `CHECK`, índices para aceleração de consultas analíticas e a view vertical por componente:

```sql
-- ============================================================================
-- ESQUEMA RELACIONAL DDL: PROJETO 07 - EDUCAÇÃO SUPERIOR SOB O OLHAR DO ENADE
-- DISCIPLINA: FUNDAMENTOS DE BANCOS DE DADOS (2026.2) - UFRPE
-- PADRÃO: ANSI SQL / COMPATÍVEL COM SQLITE, POSTGRESQL E MYSQL
-- ============================================================================

-- 1. TABELAS DE DOMÍNIO E DIMENSÕES GEOGRÁFICAS

CREATE TABLE edicao (
    nu_ano INTEGER PRIMARY KEY
);

CREATE TABLE regiao (
    co_regiao INTEGER PRIMARY KEY,
    no_regiao VARCHAR(20) NOT NULL,
    sg_regiao CHAR(2) NOT NULL
);

CREATE TABLE estado (
    co_uf INTEGER PRIMARY KEY,
    sg_uf CHAR(2) NOT NULL,
    no_uf VARCHAR(50) NOT NULL,
    co_regiao INTEGER NOT NULL,
    FOREIGN KEY (co_regiao) REFERENCES regiao(co_regiao)
);

CREATE TABLE municipio (
    co_municipio INTEGER PRIMARY KEY,
    no_municipio VARCHAR(100) NOT NULL,
    co_uf INTEGER NOT NULL,
    FOREIGN KEY (co_uf) REFERENCES estado(co_uf)
);

CREATE TABLE categoria_administrativa (
    co_categad INTEGER PRIMARY KEY,
    ds_categoria VARCHAR(50) NOT NULL,
    tp_categoria VARCHAR(10) NOT NULL CHECK (tp_categoria IN ('Pública', 'Privada', 'Especial'))
);

CREATE TABLE organizacao_academica (
    co_orgacad INTEGER PRIMARY KEY,
    ds_organizacao_academica VARCHAR(100) NOT NULL
);

CREATE TABLE modalidade (
    co_modalidade INTEGER PRIMARY KEY,
    ds_modalidade VARCHAR(40) NOT NULL
);

CREATE TABLE area_avaliacao (
    co_grupo INTEGER PRIMARY KEY,
    no_grupo VARCHAR(100) NOT NULL
);

CREATE TABLE tipo_presenca (
    tp_pres INTEGER PRIMARY KEY,
    ds_presenca VARCHAR(100) NOT NULL
);

-- 2. CADASTRO DE INSTITUIÇÃO E OFERTA POR EDIÇÃO

CREATE TABLE ies (
    co_ies INTEGER PRIMARY KEY
);

CREATE TABLE ies_edicao (
    nu_ano INTEGER NOT NULL,
    co_ies INTEGER NOT NULL,
    co_categad INTEGER NOT NULL,
    co_orgacad INTEGER NOT NULL,
    PRIMARY KEY (nu_ano, co_ies),
    FOREIGN KEY (nu_ano) REFERENCES edicao(nu_ano),
    FOREIGN KEY (co_ies) REFERENCES ies(co_ies),
    FOREIGN KEY (co_categad) REFERENCES categoria_administrativa(co_categad),
    FOREIGN KEY (co_orgacad) REFERENCES organizacao_academica(co_orgacad)
);

-- 3. CADASTRO DE CURSOS E OFERTA POR EDIÇÃO

CREATE TABLE curso (
    co_curso INTEGER PRIMARY KEY,
    co_ies INTEGER NOT NULL,
    co_grupo INTEGER NOT NULL,
    co_modalidade INTEGER NOT NULL,
    co_munic_curso INTEGER,
    FOREIGN KEY (co_ies) REFERENCES ies(co_ies),
    FOREIGN KEY (co_grupo) REFERENCES area_avaliacao(co_grupo),
    FOREIGN KEY (co_modalidade) REFERENCES modalidade(co_modalidade),
    FOREIGN KEY (co_munic_curso) REFERENCES municipio(co_municipio)
);

CREATE TABLE curso_edicao (
    nu_ano INTEGER NOT NULL,
    co_curso INTEGER NOT NULL,
    co_ies INTEGER NOT NULL,
    co_categad INTEGER NOT NULL,
    co_orgacad INTEGER NOT NULL,
    co_grupo INTEGER NOT NULL,
    co_modalidade INTEGER NOT NULL,
    co_munic_curso INTEGER,
    co_uf_curso INTEGER NOT NULL,
    co_regiao_curso INTEGER NOT NULL,
    qt_inscritos INTEGER NOT NULL DEFAULT 0,
    qt_presentes INTEGER NOT NULL DEFAULT 0,
    qt_ausentes INTEGER NOT NULL DEFAULT 0,
    media_nt_ger NUMERIC(5,2),
    media_nt_fg NUMERIC(5,2),
    media_nt_ce NUMERIC(5,2),
    PRIMARY KEY (nu_ano, co_curso),
    FOREIGN KEY (nu_ano) REFERENCES edicao(nu_ano),
    FOREIGN KEY (co_curso) REFERENCES curso(co_curso),
    FOREIGN KEY (nu_ano, co_ies) REFERENCES ies_edicao(nu_ano, co_ies),
    FOREIGN KEY (co_categad) REFERENCES categoria_administrativa(co_categad),
    FOREIGN KEY (co_orgacad) REFERENCES organizacao_academica(co_orgacad),
    FOREIGN KEY (co_grupo) REFERENCES area_avaliacao(co_grupo),
    FOREIGN KEY (co_modalidade) REFERENCES modalidade(co_modalidade),
    FOREIGN KEY (co_munic_curso) REFERENCES municipio(co_municipio),
    FOREIGN KEY (co_uf_curso) REFERENCES estado(co_uf),
    FOREIGN KEY (co_regiao_curso) REFERENCES regiao(co_regiao)
);

-- 4. AVALIAÇÃO INDIVIDUAL DOS CONCLUINTES

CREATE TABLE avaliacao_concluinte (
    id_avaliacao INTEGER PRIMARY KEY,
    nu_ano INTEGER NOT NULL,
    co_curso INTEGER NOT NULL,
    tp_pres INTEGER NOT NULL,
    nt_ger NUMERIC(5,2),
    nt_fg NUMERIC(5,2),
    nt_ce NUMERIC(5,2),
    FOREIGN KEY (nu_ano, co_curso) REFERENCES curso_edicao(nu_ano, co_curso),
    FOREIGN KEY (tp_pres) REFERENCES tipo_presenca(tp_pres)
);

-- 5. ÍNDICES DE PERFORMANCE PARA PROCESSAMENTO ANALÍTICO

CREATE INDEX idx_curso_edicao_regiao_categ ON curso_edicao(co_regiao_curso, co_categad, co_modalidade);
CREATE INDEX idx_curso_edicao_uf_modalidade ON curso_edicao(co_uf_curso, co_modalidade);
CREATE INDEX idx_avaliacao_curso ON avaliacao_concluinte(co_curso, nu_ano);

-- 6. VIEW ANALÍTICA POR COMPONENTE DE NOTA (FORMATO VERTICAL)

CREATE VIEW vw_desempenho_componente AS
SELECT 
    id_avaliacao,
    nu_ano,
    co_curso,
    'NT_GER' AS tp_componente,
    nt_ger AS vl_nota
FROM avaliacao_concluinte
WHERE nt_ger IS NOT NULL
UNION ALL
SELECT 
    id_avaliacao,
    nu_ano,
    co_curso,
    'NT_FG' AS tp_componente,
    nt_fg AS vl_nota
FROM avaliacao_concluinte
WHERE nt_fg IS NOT NULL
UNION ALL
SELECT 
    id_avaliacao,
    nu_ano,
    co_curso,
    'NT_CE' AS tp_componente,
    nt_ce AS vl_nota
FROM avaliacao_concluinte
WHERE nt_ce IS NOT NULL;
```

---

## Seção 4: Nome e Local do Dump do Banco de Dados

- **Nome do Arquivo de Dump:** `dump_enade2022_populado.sql`
- **Caminho Relativo no Repositório:** `projeto-fbd-enade/dump_enade2022_populado.sql`
- **Caminho Absoluto Local:** `/home/veras/FBD/bsi-fbd26-2-projeto7-enade-main/projeto-fbd-enade/dump_enade2022_populado.sql`
- **Tamanho do Arquivo:** **47,42 MB** (compatível e dentro dos limites de upload do GitHub)
- **Volumetria Populada no Banco:**
  - **Edições do ENADE:** 1 edição (2022)
  - **Grandes Regiões:** 5 regiões oficiais (Norte, Nordeste, Sudeste, Sul, Centro-Oeste)
  - **Unidades da Federação (UFs):** 27 estados e Distrito Federal
  - **Municípios Cadastrados:** 5.570 municípios oficiais com códigos IBGE
  - **Categorias Administrativas:** 6 classificações oficiais categorizadas em Pública e Privada
  - **Organizações Acadêmicas:** 5 tipos (Universidade, Faculdade, Centro Universitário, etc.)
  - **Modalidades de Ensino:** 2 modalidades (Presencial e EaD)
  - **Áreas de Avaliação:** 26 áreas avaliadas no ciclo do ENADE 2022
  - **Instituições de Ensino Superior (IES):** 1.749 IES
  - **Cursos Avaliados:** 9.896 cursos
  - **Avaliações Atômicas de Concluintes:** 412.008 estudantes concluintes presentes com resultados válidos

### Instruções para Restauração do Dump
Para restaurar o banco de dados a partir do dump SQL populado:

```bash
# Opção 1: Usando SQLite3 (execução direta e local)
sqlite3 enade2022_restaurado.db < dump_enade2022_populado.sql

# Opção 2: Usando PostgreSQL
psql -U seu_usuario -d seu_banco -f dump_enade2022_populado.sql

# Opção 3: Usando MySQL / MariaDB
mysql -u seu_usuario -p seu_banco < dump_enade2022_populado.sql
```

---

## Seção 5: Validação Analítica das Consultas

Para comprovar que o esquema físico implementado atende com máxima fidelidade às perguntas do projeto e às recomendações do professor, foram executadas consultas SQL reais sobre o banco de dados populado:

### Consulta 1 (Professor): Nota Média de Conhecimento Específico (NT_CE) por Região e Categoria Administrativa

```sql
SELECT 
    r.no_regiao AS regiao,
    c.tp_categoria AS categoria_gestao,
    ROUND(AVG(a.nt_ce), 2) AS media_nota_especifica,
    COUNT(a.id_avaliacao) AS total_concluintes_avaliados
FROM avaliacao_concluinte a
JOIN curso_edicao ce ON a.nu_ano = ce.nu_ano AND a.co_curso = ce.co_curso
JOIN regiao r ON ce.co_regiao_curso = r.co_regiao
JOIN categoria_administrativa c ON ce.co_categad = c.co_categad
WHERE a.nt_ce IS NOT NULL
GROUP BY r.no_regiao, c.tp_categoria
ORDER BY r.no_regiao, c.tp_categoria;
```

**Resultado Real Obtido:**
| Região | Categoria de Gestão | Média NT_CE | Total de Avaliações |
| :--- | :--- | :--- | :--- |
| **Centro-Oeste** | Privada | 36,57 | 35.869 |
| **Centro-Oeste** | Pública | 44,05 | 7.175 |
| **Nordeste** | Privada | 37,96 | 60.712 |
| **Nordeste** | Pública | 46,10 | 18.844 |
| **Norte** | Privada | 38,30 | 23.156 |
| **Norte** | Pública | 43,40 | 5.552 |
| **Sudeste** | Especial | 44,87 | 243 |
| **Sudeste** | Privada | 40,14 | 154.407 |
| **Sudeste** | Pública | 49,38 | 24.326 |
| **Sul** | Especial | 43,90 | 153 |
| **Sul** | Privada | 39,81 | 71.753 |
| **Sul** | Pública | 48,20 | 9.328 |

> **Conclusão Analítica:** Em todas as cinco regiões do país, as instituições públicas apresentam desempenho em Conhecimento Específico superior às privadas. A maior diferença absoluta foi observada no Sudeste (9,24 pontos) e no Nordeste (8,14 pontos).

---

### Consulta 2 (Professor): Quantidade de Cursos EaD e Presenciais por UF

```sql
SELECT 
    e.sg_uf AS uf,
    SUM(CASE WHEN ce.co_modalidade = 1 THEN 1 ELSE 0 END) AS qtd_presencial,
    SUM(CASE WHEN ce.co_modalidade = 0 THEN 1 ELSE 0 END) AS qtd_ead,
    COUNT(*) AS total_cursos
FROM curso_edicao ce
JOIN estado e ON ce.co_uf_curso = e.co_uf
GROUP BY e.sg_uf
ORDER BY total_cursos DESC
LIMIT 10;
```

**Resultado Real Obtido (Top 10 Estados):**
| UF | Cursos Presenciais | Cursos EaD | Total de Cursos |
| :--- | :--- | :--- | :--- |
| **SP** | 1.998 | 471 | 2.469 |
| **MG** | 852 | 173 | 1.025 |
| **RS** | 599 | 180 | 779 |
| **PR** | 571 | 201 | 772 |
| **RJ** | 577 | 173 | 750 |
| **SC** | 362 | 144 | 506 |
| **BA** | 377 | 66 | 443 |
| **GO** | 303 | 71 | 374 |
| **PE** | 324 | 49 | 373 |
| **CE** | 254 | 68 | 322 |

---

### Consulta 3 (Professor): UFs Onde Cursos Privados EaD Têm Média de Formação Geral (NT_FG) Abaixo dos Públicos Presenciais

```sql
WITH medias_uf AS (
    SELECT 
        e.sg_uf,
        ROUND(AVG(CASE WHEN c.tp_categoria = 'Privada' AND ce.co_modalidade = 0 THEN a.nt_fg END), 2) AS media_privada_ead,
        ROUND(AVG(CASE WHEN c.tp_categoria = 'Pública' AND ce.co_modalidade = 1 THEN a.nt_fg END), 2) AS media_publica_presencial
    FROM avaliacao_concluinte a
    JOIN curso_edicao ce ON a.nu_ano = ce.nu_ano AND a.co_curso = ce.co_curso
    JOIN estado e ON ce.co_uf_curso = e.co_uf
    JOIN categoria_administrativa c ON ce.co_categad = c.co_categad
    WHERE a.nt_fg IS NOT NULL
    GROUP BY e.sg_uf
)
SELECT 
    sg_uf,
    media_privada_ead,
    media_publica_presencial,
    ROUND(media_publica_presencial - media_privada_ead, 2) AS diferenca_favor_publica
FROM medias_uf
WHERE media_privada_ead IS NOT NULL 
  AND media_publica_presencial IS NOT NULL
  AND media_privada_ead < media_publica_presencial
ORDER BY diferenca_favor_publica DESC;
```

**Resultado Real Obtido:**
Constatou-se que em **todas as 27 Unidades Federativas do Brasil**, os cursos privados na modalidade EaD possuem média de Formação Geral inferior aos cursos públicos presenciais. As maiores disparidades foram verificadas em:
1. **DF:** Pública Presencial = 66,73 | Privada EaD = 43,99 (Diferença: +22,74 pontos)
2. **RJ:** Pública Presencial = 67,70 | Privada EaD = 45,96 (Diferença: +21,74 pontos)
3. **MA:** Pública Presencial = 61,01 | Privada EaD = 40,55 (Diferença: +20,46 pontos)
4. **BA:** Pública Presencial = 64,56 | Privada EaD = 44,25 (Diferença: +20,31 pontos)
5. **CE:** Pública Presencial = 64,20 | Privada EaD = 44,47 (Diferença: +19,73 pontos)
6. **PE:** Pública Presencial = 58,60 | Privada EaD = 43,48 (Diferença: +15,12 pontos)

---

### Consulta 4 (Equipe): Correlação Categoria Administrativa vs. Modalidade na Nota Geral (NT_GER) no Nordeste

```sql
SELECT 
    c.tp_categoria AS gestao,
    m.ds_modalidade AS modalidade,
    ROUND(AVG(a.nt_ger), 2) AS media_nt_ger,
    COUNT(a.id_avaliacao) AS total_concluintes
FROM avaliacao_concluinte a
JOIN curso_edicao ce ON a.nu_ano = ce.nu_ano AND a.co_curso = ce.co_curso
JOIN categoria_administrativa c ON ce.co_categad = c.co_categad
JOIN modalidade m ON ce.co_modalidade = m.co_modalidade
WHERE ce.co_regiao_curso = 2 AND a.nt_ger IS NOT NULL
GROUP BY c.tp_categoria, m.ds_modalidade
ORDER BY media_nt_ger DESC;
```

**Resultado Real Obtido (Região Nordeste):**
| Gestão | Modalidade | Média NT_GER | Concluintes Avaliados |
| :--- | :--- | :--- | :--- |
| **Pública** | Presencial | 50,50 | 17.909 |
| **Privada** | Presencial | 44,11 | 35.259 |
| **Pública** | EaD | 40,44 | 935 |
| **Privada** | EaD | 36,60 | 25.453 |

> **Conclusão:** No Nordeste, a modalidade Presencial supera a modalidade EaD tanto no setor público quanto no privado. Dentro de cada modalidade, a gestão pública obtém notas médias sensivelmente superiores (diferença de +6,39 pontos no presencial e +3,84 pontos no EaD).

---

### Consulta 5: Consulta Utilizando a View Analítica por Componente (`vw_desempenho_componente`)

```sql
-- Análise das médias por componente de avaliação na Região Nordeste
SELECT 
    v.tp_componente AS componente,
    c.tp_categoria AS gestao,
    ROUND(AVG(v.vl_nota), 2) AS media_nota,
    COUNT(*) AS total_registros
FROM vw_desempenho_componente v
JOIN curso_edicao ce ON v.nu_ano = ce.nu_ano AND v.co_curso = ce.co_curso
JOIN categoria_administrativa c ON ce.co_categad = c.co_categad
WHERE ce.co_regiao_curso = 2
GROUP BY v.tp_componente, c.tp_categoria
ORDER BY v.tp_componente, media_nota DESC;
```

---
*Relatório técnico gerado para o Entregável 01 da 2ª VA — Fundamentos de Bancos de Dados (2026.2).*

### Dashboard
1. Instalar Java 11+ e baixar o metabase.jar v0.50.26
2. Na raiz do projeto:\
   Rodar no terminal:\
   $env:MB_DB_FILE = "$PWD\metabase\data\metabase.db"\
   java -jar caminho\metabase.jar
4. Acessar http://localhost:3000 (login: davidkaua270@gmail.com, senha: 12369123)
5. <img width="595" height="477" alt="Print dashboard" src="https://github.com/user-attachments/assets/c28ddf57-e353-4dc7-9cb6-4a32e95c70de" />
)
