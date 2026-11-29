# Classificação híbrida por competência local

Projeto de Reconhecimento de Padrões que compara SVM linear, SVM-RBF, MLP, GaussianNB e KNN
com dois híbridos de votação ponderada: global e local por K-Means. Os pesos são proporcionais
à acurácia de validação. A avaliação usa dez bases públicas e o teste **Friedman–Nemenyi**.

## Estrutura

```text
main.py                 Entrada da execução
src/                    Experimento, configuração, dados e pré-processamento
scripts/                Relatório e auditoria dos resultados
data/raw/              Bases originais e metadados UCI
results/                Métricas, gráficos e registros de reprodução
slides/                 Gerador, template, diagrama e apresentação
docs/                  Método, protocolo, bases e roteiro
```

## Ambiente

Python 3.12, ambiente Conda `rec_pad`. Para instalar as dependências em um ambiente limpo:

```powershell
python -m pip install -r requirements-lock.txt
```

`requirements.txt` lista as bibliotecas principais; `requirements-lock.txt` fixa o ambiente.

## Executar e conferir

Na raiz do projeto:

```powershell
conda activate rec_pad
$env:PYTHONNOUSERSITE="1"
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:MPLCONFIGDIR="$PWD/.cache/matplotlib"
python main.py --jobs 3
python -m scripts.validate_results
```

Os dados são obtidos do UCI apenas quando ausentes em `data/raw/`. A execução gera resultados
em `results/`, incluindo as previsões e os pesos necessários à auditoria.

- `python main.py --acquire-only`: obter as bases.
- `python main.py --resume --jobs 3`: retomar uma execução interrompida, com as mesmas fontes.
- `python main.py --report-only`: regenerar relatórios a partir das métricas salvas.

A acurácia é a medida principal, fixada antes da execução. São sete métodos, três repetições
de cinco folds externos e 1.050 registros. Três folds internos estimam a competência.
Precisão, sensibilidade, especificidade e matrizes de confusão complementam a análise.
O teste externo não participa dos ajustes. Cada base é um bloco no teste estatístico.

## Apresentação

[PowerPoint](slides/exports/presentation.pptx): 12 slides, cerca de 17 minutos, com notas e
diagrama editável. Para gerar novamente:

```powershell
cd slides
python -m build.deck decks/presentation.json
```

## Documentação

- [Guia do avaliador — PDF](docs/guia_avaliador.pdf)
- [Roteiro da equipe, com três apresentadores — PDF](docs/roteiro_apresentacao.pdf)
- [Guia de estudo do Gabriel e cobertura dos colegas — PDF](docs/guia_gabriel.pdf)

Os arquivos HTML correspondentes em `docs/` são as fontes editáveis dos PDFs.
Para reexportar, abrir no navegador e imprimir em A4 como PDF, sem cabeçalhos/rodapés do navegador.

- [Protocolo experimental](docs/PROTOCOLO.md)
- [Funcionamento do híbrido](docs/METODO.md)
- [Bases e fontes](docs/BASES.md)
- [Resultados e testes de hipótese](results/ANALISE.md)
- [Roteiro da apresentação](docs/APRESENTACAO.md)
- [Diagrama e código para Lucidchart](docs/DIAGRAMA_ARQUITETURA.md)

Sementes, versões e hashes estão em `results/environment.json`. Os dados têm hashes em
`results/data_sha256.json`; `results/execution_sources.zip` preserva as fontes da execução.
A auditoria verifica fontes, dados, partições, pesos, votos, métricas e inferência estatística.

As dez bases já foram exploradas no desenvolvimento; os resultados não constituem confirmação
em dados inéditos. Ausência de significância não demonstra equivalência entre métodos.
