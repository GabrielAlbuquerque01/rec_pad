# Diagrama da arquitetura

- [Inferência: decisão do híbrido](hibrido_inferencia.mmd)
- [Treinamento e avaliação](hibrido_treinamento.mmd)

Na ferramenta **Diagram as code** do Lucidchart, crie um diagrama e cole o conteúdo de um
arquivo `.mmd`, sem cercas Markdown. Os rótulos estão em inglês para seguir a compatibilidade
documentada; o PowerPoint contém um diagrama resumido em português e editável.
[Instruções oficiais do Lucidchart](https://help.lucid.co/hc/en-us/articles/29549366940948-Diagram-as-code-with-Mermaid-in-Lucidchart).

## Fala sugerida

A amostra percorre duas trilhas. Os cinco modelos fornecem classes previstas. O K-Means
identifica a região da amostra, após a padronização aprendida no treinamento. Cada região
possui pesos proporcionais à acurácia dos modelos nas previsões de validação. Somamos os
pesos dos votos em cada classe e escolhemos a maior soma. Os modelos foram treinados
globalmente: os clusters alteram os pesos, não criam novos classificadores.

O híbrido global usa as mesmas previsões, mas pesos estimados em toda a referência de
validação. Essa comparação permite investigar o papel da região. Não usamos probabilidades
calibradas, transformação Yeo-Johnson, suavização ou otimização de limiar.

No treinamento, cada previsão de competência vem de um modelo que não viu aquela amostra
nem suas duplicatas. O roteador é ajustado nos atributos do treino externo. Nenhum componente
é ajustado no teste externo. Os sete métodos são comparados por Friedman–Nemenyi.

## Diagrama gerado

[SVG vetorial](../slides/exports/arquitetura_hibrido.svg), gerado junto com o PowerPoint.
Integrado ao slide 7 do [PowerPoint](../slides/exports/presentation.pptx), após os classificadores e antes da explicação dos pesos. As formas e os textos permanecem editáveis.
