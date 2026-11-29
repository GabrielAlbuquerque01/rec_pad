from .. import presentation
ID="s09_estatistica"
TITULO=presentation.TITLES[8]
NOTAS=["Tempo: "+presentation.TIMES[8]]+presentation.NOTES[8]
def build(page="01"):
    return presentation.build(8,page)
