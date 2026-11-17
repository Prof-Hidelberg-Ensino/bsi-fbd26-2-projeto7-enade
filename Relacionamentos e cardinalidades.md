

| Relacionamento                           | Mínimo e máximo                                                                                    |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------- |
| EDICAO - IES_EDICAO                      | Uma edição pode ter 0..N perfis; cada perfil pertence a 1 edição.                                  |
| IES - IES_EDICAO                         | Uma IES pode ter 0..N perfis; cada perfil pertence a 1 IES.                                        |
| Categoria/organização - IES_EDICAO       | Uma classificação pode servir a 0..N perfis; cada perfil validado usa 1 categoria e 1 organização. |
| CURSO - CURSO_EDICAO                     | Um curso pode ter 0..N participações; cada participação refere-se a 1 curso.                       |
| IES_EDICAO - CURSO_EDICAO                | Um perfil de IES pode vincular 0..N cursos; cada participação validada se vincula a 1 perfil.      |
| EDICAO - CURSO_EDICAO                    | Uma edição possui 0..N cursos; cada participação pertence a 1 edição.                              |
| AREA_EDICAO/MODALIDADE - CURSO_EDICAO    | Cada classificação possui 0..N cursos; cada participação validada possui 1 área e 1 modalidade.    |
| Região - UF                              | Região contém 1..N UFs; cada UF pertence a 1 região no domínio utilizado.                          |
| UF - CURSO_EDICAO                        | UF localiza 0..N cursos; cada participação publicada possui 1 UF validada.                         |
| UF - MUNICIPIO, extensão                 | Uma UF pode ter 0..N municípios no catálogo opcional; cada município catalogado pertence a 1 UF.   |
| EDICAO - QUESTAO_EDICAO                  | Edição possui 0..N questões; cada questão pertence a 1 edição.                                     |
| QUESTAO_EDICAO - ALTERNATIVA_QUESTAO     | Questão de resposta categórica possui 1..N alternativas; alternativa pertence a 1 questão/edição.  |
| CURSO_EDICAO - RESUMO_QUESTAO_CURSO      | Curso/edição possui 0..N resumos; cada resumo pertence a 1 curso/edição.                           |
| QUESTAO_EDICAO - RESUMO_QUESTAO_CURSO    | Questão possui 0..N resumos; cada resumo corresponde a 1 questão.                                  |
| RESUMO_QUESTAO_CURSO - CONTAGEM_RESPOSTA | Resumo possui 0..N contagens; cada contagem pertence a 1 resumo.                                   |
| ALTERNATIVA_QUESTAO - CONTAGEM_RESPOSTA  | Alternativa recebe 0..N contagens; cada contagem refere-se a 1 alternativa.                        |
| CURSO_EDICAO - RESULTADO_CURSO           | Curso/edição possui 0..N resultados; cada resultado pertence a 1 curso/edição.                     |
| COMPONENTE_NOTA - RESULTADO_CURSO        | Componente possui 0..N resultados; cada resultado corresponde a 1 componente.                      |

Uma IES precisa poder existir no catálogo antes de ter um perfil validado, razão das cardinalidades mínimas zero no desenho. O mesmo vale para curso e edição durante implantação. Depois da carga, consultas de qualidade devem verificar os vínculos exigidos pelo recorte ativo.