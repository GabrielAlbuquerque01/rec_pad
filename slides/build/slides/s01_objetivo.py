from .. import presentation
ID="s01_objetivo"
TITULO=presentation.TITLES[0]
NOTAS=["Tempo: "+presentation.TIMES[0]]+presentation.NOTES[0]
def build(page="01"):
    return presentation.build(0,page)
