# Instruções do projeto

Seguir [PROTOCOLO.md](PROTOCOLO.md).

- Utilizar as técnicas das aulas e incluir modelos híbridos na comparação.
- Aplicar Friedman–Nemenyi com dez bases como blocos e acurácia como medida principal.
- Manter bases, classificadores e hiperparâmetros definidos no protocolo.
- Isolar o teste externo dos ajustes e preservar grupos de duplicatas nas partições.
- Preservar fontes, versões, sementes, hashes e previsões para reprodução e auditoria.
- Fixar alterações de protocolo antes da execução; não ajustar pelo resultado do teste.
- Não presumir superioridade do híbrido nem interpretar ausência de significância como equivalência.
- Manter uma única versão de entrega, sem arquivos de testes de desenvolvimento ou históricos.

Execução: `main.py`. Auditoria científica: `python -m scripts.validate_results`.
Resultados: `results/`. Apresentação: `slides/exports/presentation.pptx`.
Diagrama vetorial e PowerPoint com formas editáveis.
