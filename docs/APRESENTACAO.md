# Roteiro da apresentação

[Roteiro detalhado em PDF](roteiro_apresentacao.pdf) · [Guia do Gabriel](guia_gabriel.pdf)

Alternância sugerida: Daniel → Gabriel → Mário. Tempos totais: Daniel 5min30s, Gabriel 5min30s e Mário 6min15s.

[PowerPoint](../slides/exports/presentation.pptx): 12 slides, aproximadamente 17 min 15 s, com notas do apresentador.

| Slide | Tempo | Apresentador |
|---|---|---|
| Capa | 0:30 | Daniel |
| Por que combinar classificadores? | 1:00 | Gabriel |
| Por que estas dez bases? | 2:00 | Mário |
| O que varia entre as bases? | 1:30 | Daniel |
| Preparação dos dados | 1:15 | Gabriel |
| Cinco técnicas de classificação | 2:00 | Mário |
| Arquitetura do híbrido | 2:00 | Daniel |
| Da competência ao voto ponderado | 1:45 | Gabriel |
| Como avaliar sem usar o teste? | 1:30 | Mário |
| Comparação por Friedman–Nemenyi | 1:30 | Daniel |
| O que os resultados mostram? | 1:30 | Gabriel |
| Conclusão e relação com as aulas | 0:45 | Mário |

## 2. Por que combinar classificadores?

Pergunta: ponderar a contribuição dos classificadores por região melhora a combinação global? Não presumimos que o híbrido será superior. O projeto compara cinco classificadores e dois híbridos.

## 3. Por que estas dez bases?

As bases foram definidas no escopo. São públicas, binárias e têm atributos numéricos, permitindo um protocolo comum. A diversidade de domínios, dimensões e proporções das classes justifica o conjunto, mas não constitui amostragem aleatória de problemas.

## 4. O que varia entre as bases?

Contrastar Sonar, com poucos exemplos e muitos atributos, com Spambase, de maior volume. Blood e Climate mostram o problema do desbalanceamento. Raisin é balanceada. Não ler toda a tabela.

## 5. Preparação dos dados

Identificadores são removidos e o alvo é codificado. Duplicatas permanecem na mesma partição. Mediana, remoção de constantes e padronização são ajustadas no treinamento. O cache não apresenta células ausentes.

## 6. Cinco técnicas de classificação

SVM linear e RBF usam margens; MLP aprende por backpropagation; GaussianNB estima classes por probabilidades condicionais; KNN usa vizinhos. Todos entregam classes à fusão. Configurações fixas evitam uma busca adicional de parâmetros.

## 7. Arquitetura do híbrido

Percorrer o diagrama da esquerda para a direita: nova amostra, cinco previsões de classe e identificação da região por K-Means. A região consulta os pesos aprendidos na validação fora da amostra, indicados pelo quadro tracejado. As previsões e os pesos entram na votação, que retorna a classe final. Os modelos são globais; a região modifica sua contribuição. Em seguida, explicar a fórmula dos pesos no próximo slide.

## 8. Da competência ao voto ponderado

Competência é acurácia em previsões de validação fora da amostra. Dividir cada acurácia pela soma gera pesos. Somamos os pesos dos modelos que votam em cada classe. A classe de maior soma vence; empate favorece zero. Sem competência local válida, usar pesos globais.

## 9. Como avaliar sem usar o teste?

Cinco folds externos, repetidos com três sementes. Dentro de cada treino externo, três folds produzem previsões de validação para estimar competência. Após isso, modelos finais são reajustados no treino externo. O teste não participa de nenhum ajuste. K=3 é fixo.

## 10. Comparação por Friedman–Nemenyi

Acurácia foi escolhida antes da execução, comum aos sete métodos de decisão por classes. Cada base fornece a média dos quinze folds. Friedman testa diferenças globais; se rejeitar a hipótese nula, Nemenyi compara pares. Dez bases, não 150 folds, são os blocos.

## 11. O que os resultados mostram?

Apresentar os resultados efetivamente obtidos. Os híbridos global e local produziram exatamente as mesmas classes nos testes desta execução, embora seus pesos sejam diferentes. Isso não prova equivalência geral. Registrar a limitação de 73 ajustes da MLP que atingiram 1.000 iterações sem convergência (60 em QSAR e 13 em Retinopathy). Sensibilidade e especificidade complementam a acurácia.

## 12. Conclusão e relação com as aulas

O híbrido integra classificação supervisionada, agrupamento e ponderação por competência. O projeto atende à exigência de modelo híbrido e teste de hipótese. As conclusões ficam restritas às dez bases, já usadas no desenvolvimento.

Para 15 minutos, resumir a tabela das bases e a descrição dos cinco modelos. Para 20 minutos, explicar um exemplo de votação ponderada e uma matriz de confusão.

Motivos das bases: diversidade dos domínios, dimensões e classes, com protocolo binário comum. Motivo da arquitetura: investigar se competência regional melhora a ponderação global.

Apresentar os resultados de `results/`, correspondentes ao protocolo de votação ponderada por classes.
