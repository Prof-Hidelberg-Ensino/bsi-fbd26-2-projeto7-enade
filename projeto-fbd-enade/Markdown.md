# Ficha Técnica da Fonte — Microdados do ENADE

## 1. Identificação

- Nome da fonte: Microdados do Exame Nacional de Desempenho dos Estudantes — ENADE.
- Instituição responsável: Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira — Inep.
- Vinculação institucional: Ministério da Educação — MEC.
- URL oficial: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enade
- Tema do projeto: Educação Superior sob o olhar do ENADE.
- Subtema do projeto: Condições de formação no ensino superior da Região Nordeste: análise comparativa entre categorias administrativas de instituições, considerando infraestrutura percebida, organização didático-pedagógica, oportunidades de formação e perfil socioeconômico agregado dos concluintes, a partir dos microdados públicos do ENADE.

## 2. Tipo de acesso

Os microdados são disponibilizados em portal oficial de dados abertos, por meio de pacotes de arquivos para download.

- Tipo de acesso principal: download de arquivos abertos.
- Formato principal dos microdados: arquivos texto .txt.
- Documentação complementar: manual do usuário, questionário do estudante e dicionário de arquivos e variáveis em .xlsx e .ods.
- Autenticação: não identificada como necessária nos manuais analisados.
- API: [VALIDAR NO PORTAL OFICIAL].
- Justificativa do download: os manuais descrevem a disponibilização dos microdados como conjunto de arquivos .txt, acompanhados por dicionário de variáveis e questionários. Não será inventado endpoint de API sem documentação oficial verificável.

## 3. Cobertura

- Cobertura temporal disponível para análise inicial: 2018, 2019, 2021, 2022 e 2023.
- Edição inicial selecionada: 2022.
- Cobertura geográfica do recorte: Região Nordeste.
- Estados do Nordeste: MA, PI, CE, RN, PB, PE, AL, SE e BA.
- Critério principal para filtro geográfico: COREGIAOCURSO = 2.
- Critério alternativo: COUFCURSO IN (21, 22, 23, 24, 25, 26, 27, 28, 29).

## 4. Estrutura da edição de 2022

A edição de 2022 possui 33 arquivos de microdados em formato .txt.

Os arquivos incluem:
- caracterização do curso e da IES;
- informações acadêmicas;
- resultados e informações de prova;
- avaliação do processo formativo;
- perfil socioeconômico;
- bolsas, financiamento e permanência;
- trajetória educacional;
- questionário complementar sobre pandemia.

## 5. Regras de importação

- Delimitador: ponto e vírgula (;).
- Cabeçalho: primeira linha do arquivo.
- Separador decimal: ponto (.).
- Valores ausentes: aspas duplas, conforme manual.
- Campos DSVTACEOFG e DSVTACEOCE: importar como texto.
- Staging: preservar os valores originais antes de conversão de tipos ou limpeza.
- Validação: confirmar encoding, cabeçalhos, quantidade de colunas e representação efetiva de nulos nos arquivos reais.

## 6. Limitações e cuidados éticos

Os arquivos públicos foram separados e ordenados por variáveis diferentes como medida de proteção de dados pessoais.

- Não é permitido assumir que uma mesma linha de arquivos diferentes representa o mesmo estudante.
- Não é permitido criar uma tabela única de estudantes combinando respostas de arquivos distintos.
- Não é permitido tentar reidentificar participantes.
- COCURSO permite agrupamentos por curso, mas não relacionamento individual.
- Resultados de cursos com apenas um estudante válido e respostas de questionários com apenas um respondente podem ser suprimidos.
- A infraestrutura disponível é percebida pelos concluintes; não representa auditoria física da IES.
- As análises devem indicar associação, diferença ou padrão, e não causalidade.

## 7. Justificativa de uso

A fonte é oficial, pública, documentada e possui variáveis sobre características de cursos e IES, localização, modalidade, categoria administrativa, organização acadêmica, percepção do processo formativo, infraestrutura, oportunidades acadêmicas e perfil socioeconômico. Essas informações são compatíveis com o subtema escolhido e permitem construir um banco de dados relacional normalizado com rastreabilidade.

## 8. Fluxo de Trabalho Realizado
 - Divisão do arquivo 1, delimitando os cursos da região NE
