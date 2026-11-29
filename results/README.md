# Resultados do experimento

- `metrics_by_fold.csv`: 1.050 registros, sete métodos e 150 folds externos.
- `summary.csv`: médias e desvios por base/método.
- `accuracy_matrix.csv`: matriz usada em Friedman–Nemenyi.
- `statistics.json`, `nemenyi_pvalues.csv`: inferência estatística.
- `folds/`: partições, previsões, regiões e pesos para auditoria.
- `figures/`: acurácias e matrizes de confusão dos híbridos.
- `validation.json`: resultado da auditoria independente dos artefatos.

As matrizes somam três avaliações por amostra. Não são observações independentes adicionais.
Executar `python -m scripts.validate_results` na raiz do repositório.

`environment.json`, `data_sha256.json` e `execution_sources.zip` registram a proveniência da execução.
