from .. import presentation
ID="s02_bases"
TITULO=presentation.TITLES[1]
NOTAS=["Tempo: "+presentation.TIMES[1]]+presentation.NOTES[1]
def build(page="01"):
    return presentation.build(1,page)
