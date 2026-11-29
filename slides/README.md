# Apresentação

[PowerPoint alinhado às aulas](exports/presentation.pptx): 12 slides, cerca de 17 min 15 s,
com notas. Foco nos motivos das bases, técnicas e arquitetura. Resultados em `results/`.

```powershell
conda activate rec_pad
cd slides
python -m build.deck decks/presentation.json
```

Conteúdo em `build/presentation.py`; manifesto `decks/presentation.json`. Diagrama com formas editáveis.
Validação estrutural não substitui conferir a renderização no PowerPoint.

O slide 7 contém o diagrama atualizado em formas editáveis, gerado por `build/architecture.py`.
[Diagrama vetorial](exports/arquitetura_hibrido.svg), regenerado junto com o PowerPoint.

A numeração do rodapé inclui a capa e coincide com o índice do PowerPoint e o roteiro da equipe.
