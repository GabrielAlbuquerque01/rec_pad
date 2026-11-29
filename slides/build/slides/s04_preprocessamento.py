from .. import presentation
ID="s04_preprocessamento"
TITULO=presentation.TITLES[3]
NOTAS=["Tempo: "+presentation.TIMES[3]]+presentation.NOTES[3]
def build(page="01"):
    return presentation.build(3,page)
