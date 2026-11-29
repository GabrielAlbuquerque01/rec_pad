from .. import presentation
ID="s10_resultados"
TITULO=presentation.TITLES[9]
NOTAS=["Tempo: "+presentation.TIMES[9]]+presentation.NOTES[9]
def build(page="01"):
    return presentation.build(9,page)
