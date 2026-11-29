from .. import presentation
ID="s03_dados"
TITULO=presentation.TITLES[2]
NOTAS=["Tempo: "+presentation.TIMES[2]]+presentation.NOTES[2]
def build(page="01"):
    return presentation.build(2,page)
