from .. import presentation
ID="s05_classificadores"
TITULO=presentation.TITLES[4]
NOTAS=["Tempo: "+presentation.TIMES[4]]+presentation.NOTES[4]
def build(page="01"):
    return presentation.build(4,page)
