# Protocolo experimental

Requisitos do trabalho: comparar modelos incluindo pelo menos um híbrido e aplicar teste de hipótese. O projeto utiliza dois híbridos e Friedman–Nemenyi, com técnicas das aulas.

Decisões fixadas antes da execução: dez bases existentes; sementes 11, 22, 33; cinco folds externos; três folds internos apenas para estimar competência fora da amostra; K-Means com K=3 e 20 inicializações. Sem busca de parâmetros. Os hiperparâmetros dos classificadores são fixos; as SVMs fornecem classes, sem calibração. Pré-processamento: mediana, remoção de constantes e padronização ajustadas exclusivamente no treinamento de cada modelo.

Cada treino externo produz previsões de classe fora da amostra. O roteador é ajustado nos atributos do treino externo, sem rótulos; as regiões repartem essa referência de competência. Os pesos são acurácias normalizadas, globais ou por cluster. Modelos finais são reajustados no treino externo. O teste recebe a votação ponderada das classes desses modelos. Empate em 0,5 favorece classe 0. Região sem competência positiva usa pesos globais; se necessário, pesos uniformes. Duplicatas permanecem agrupadas em todas as partições.

A referência OOF estima competência de modelos treinados em subconjuntos; sua transferência aos modelos finais é uma aproximação comum do procedimento, não medição de competência no teste. O roteador usa todos os atributos do treinamento externo; não há estimativa de desempenho final nas dobras internas. O teste externo permanece completamente separado.

Métrica principal: acurácia, comum aos sete métodos de decisão por classes. Precisão, sensibilidade, especificidade e matrizes são descritivas; precisão sem positivos previstos é indefinida. Friedman usa dez bases como blocos e a média de 15 folds por método/base. Nemenyi é aplicado se Friedman rejeitar H0, alfa 0,05. Sem Holm, Wilcoxon, otimização de limiar, Yeo-Johnson, Platt, excesso majoritário ou suavização. Não interpretar folds como bases independentes.

Aulas: 02 MLP; 03 pré-processamento; 04 Naive Bayes; 05 SVM; 06 avaliação e Friedman/Nemenyi; 07 KNN; 08 K-Means; 09 votação ponderada e competência regional; 01 generalização. A escolha de K=3 é uma configuração do projeto, não um valor prescrito nas aulas.

Os votos de classe não são probabilidades calibradas; a medida principal é acurácia. As bases já foram exploradas; não se trata de confirmação independente.

Execução: `python main.py --jobs 3`. Resultados: `results/`.
Código: `src/experiment.py`. Auditoria: `python -m scripts.validate_results`.
