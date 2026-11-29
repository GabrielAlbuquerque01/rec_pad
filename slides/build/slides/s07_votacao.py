from .. import presentation
ID="s07_votacao"
TITULO=presentation.TITLES[6]
NOTAS=["Tempo: "+presentation.TIMES[6]]+presentation.NOTES[6]
def build(page="01"):
    return presentation.build(6,page)
