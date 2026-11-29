# Resultados — versão alinhada às aulas

Sete métodos: cinco classificadores individuais e dois híbridos de votação ponderada. Medida principal fixada antes da execução: acurácia. São dez bases como blocos; cada célula resume 15 folds externos.

| Base | SVM linear | SVM-RBF | MLP | GaussianNB | KNN | Hibrido global | Hibrido local |
|---|---:|---:|---:|---:|---:|---:|---:|
| banknote | 0.9842 | 1.0000 | 0.9886 | 0.8387 | 0.9981 | 0.9920 | 0.9920 |
| blood | 0.7616 | 0.7749 | 0.7825 | 0.7491 | 0.7503 | 0.7789 | 0.7789 |
| climate | 0.9574 | 0.9235 | 0.9531 | 0.9451 | 0.9265 | 0.9494 | 0.9494 |
| ionosphere | 0.8804 | 0.9402 | 0.8956 | 0.8833 | 0.8490 | 0.9089 | 0.9089 |
| qsar | 0.8695 | 0.8765 | 0.8711 | 0.6793 | 0.8550 | 0.8815 | 0.8815 |
| raisin | 0.8704 | 0.8693 | 0.8663 | 0.8359 | 0.8463 | 0.8681 | 0.8681 |
| retinopathy | 0.7191 | 0.7000 | 0.7362 | 0.6226 | 0.6177 | 0.7229 | 0.7229 |
| rice | 0.9307 | 0.9294 | 0.9281 | 0.9168 | 0.9191 | 0.9306 | 0.9306 |
| sonar | 0.7497 | 0.8379 | 0.8060 | 0.6810 | 0.8332 | 0.8236 | 0.8236 |
| spambase | 0.9186 | 0.9309 | 0.9368 | 0.8179 | 0.9110 | 0.9400 | 0.9400 |

## Teste de hipótese

Friedman: estatística = 27.2291; p = 0.000131174; alfa = 0,05.

H0 rejeitada; aplicação de Nemenyi.

| Método | Ranking médio |
|---|---:|
| Hibrido global | 2.70 |
| Hibrido local | 2.70 |
| SVM-RBF | 3.20 |
| MLP | 3.50 |
| SVM linear | 4.00 |
| KNN | 5.40 |
| GaussianNB | 6.50 |

Diferença crítica: 2.8483.

| Par significativo por Nemenyi | p |
|---|---:|
| SVM-RBF × GaussianNB | 0.011349 |
| MLP × GaussianNB | 0.031322 |
| GaussianNB × Hibrido global | 0.001625 |
| GaussianNB × Hibrido local | 0.001625 |

Local × global: p de Nemenyi = 1.000000. Ausência de significância não demonstra equivalência.

## Limites

Acurácia pode esconder erros na classe minoritária; consultar sensibilidade, especificidade e matrizes. Precisão é indefinida quando não há predições positivas. As matrizes somam três avaliações por amostra. Folds não são blocos independentes. As bases já foram exploradas; esta execução não é confirmação em dados novos.

Competência fora da amostra transfere desempenho de modelos treinados em subconjuntos aos modelos finais. K=3 é fixo, sem otimização. Os votos ponderados não são probabilidades calibradas.
