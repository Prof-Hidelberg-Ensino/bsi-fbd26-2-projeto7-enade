# Projeto conceitual ER e dicionário de dados

**Projeto:** Educação Superior sob o olhar do ENADE.  
**Recorte proposto para conciliar os anexos:** condições de formação no Nordeste, comparadas entre categorias administrativas de IES; ENADE 2022 como primeira edição; notas como módulo complementar.  
**Situação:** proposta conceitual documentada. A implementação depende de conferir os arquivos públicos, seus cabeçalhos e o dicionário oficial da versão utilizada. Este documento não declara que o banco foi criado ou carregado.

## 1. O que o banco representa

O banco representa **cursos avaliados em uma edição do ENADE**, suas características institucionais e territoriais, distribuições agregadas das respostas ao questionário e, quando incluído o módulo complementar, resultados agregados por componente da prova.

A unidade que permite relacionar os blocos é **curso + edição**. A unidade das frequências é **curso + edição + questão + alternativa**. A unidade dos resumos de questionário é **curso + edição + questão**. A unidade dos resultados da prova é **curso + edição + componente**.

Essa distinção impede interpretar uma frequência como pessoa identificada, repetir o denominador de uma questão para cada alternativa ou juntar as linhas de arquivos diferentes como se pertencessem ao mesmo estudante. Mesmo quando um arquivo contém várias questões na mesma linha, este escopo publica apenas distribuições por questão e curso; qualquer análise conjunta dentro de um mesmo arquivo exigiria uma especificação adicional.

O código de curso identifica uma oferta cadastrada no contexto da fonte. Dois cursos com nomes semelhantes ou de uma mesma área não se tornam a mesma entidade. Nome de curso ou de IES só será acrescentado se uma fonte oficial efetivamente o fornecer e a vinculação pelo código tiver sido documentada.

## 2. Diagrama do núcleo

O arquivo `03_der_conceitual.mmd` contém o núcleo em formato Mermaid editável. As figuras da versão PDF são sínteses didáticas que agrupam alguns domínios para facilitar a leitura; o código Mermaid e o dicionário explicitam as entidades e relações completas. As chaves compostas e as restrições entre edições são explicadas neste documento; as linhas do diagrama, isoladamente, não expressam todas essas regras.

```mermaid
erDiagram
    EDICAO ||--o{ IES_EDICAO : contextualiza
    IES ||--o{ IES_EDICAO : possui_perfil
    CATEGORIA_ADMINISTRATIVA ||--o{ IES_EDICAO : classifica
    ORGANIZACAO_ACADEMICA ||--o{ IES_EDICAO : caracteriza
    EDICAO ||--o{ CURSO_EDICAO : avalia
    CURSO ||--o{ CURSO_EDICAO : participa
    IES_EDICAO ||--o{ CURSO_EDICAO : vincula
    AREA_EDICAO ||--o{ CURSO_EDICAO : enquadra
    MODALIDADE ||--o{ CURSO_EDICAO : caracteriza
    REGIAO ||--|{ UF : contem
    UF ||--o{ CURSO_EDICAO : localiza
    EDICAO ||--o{ AREA_EDICAO : define_dominio
    EDICAO ||--o{ QUESTAO_EDICAO : possui
    QUESTAO_EDICAO ||--|{ ALTERNATIVA_QUESTAO : admite
    CURSO_EDICAO ||--o{ RESUMO_QUESTAO_CURSO : apresenta
    QUESTAO_EDICAO ||--o{ RESUMO_QUESTAO_CURSO : e_resumida
    RESUMO_QUESTAO_CURSO ||--o{ CONTAGEM_RESPOSTA : detalha
    ALTERNATIVA_QUESTAO ||--o{ CONTAGEM_RESPOSTA : recebe
    CURSO_EDICAO ||--o{ RESULTADO_CURSO : apresenta
    COMPONENTE_NOTA ||--o{ RESULTADO_CURSO : especifica
```

**Legenda:** `||` = exatamente um; `o|` = zero ou um; `o{` = zero a muitos; `|{` = um a muitos. O recorte territorial do núcleo é UF: cada CURSO_EDICAO publicado possui exatamente uma UF validada, e cada UF pertence a uma região. As ligações obrigatórias com classificações exigem uma classificação oficial válida; registros que não a tiverem ficam em staging/quarentena até resolução, sem código arbitrário.

A região é derivada da UF validada; não precisa ser repetida no contexto tratado do curso. O município não é necessário para preservar uma UF conhecida ou responder às perguntas iniciais. Seu código original permanece na staging para verificação, e um catálogo municipal pode ser mantido como enriquecimento opcional, fora do núcleo. A inclusão futura de análises municipais exige revisar a representação da localização e sua consistência com a UF, sem criar uma dependência de município ausente nem vínculos territoriais contraditórios.

