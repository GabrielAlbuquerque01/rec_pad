from .. import presentation
ID="s11_conclusao"
TITULO=presentation.TITLES[10]
NOTAS=["Tempo: "+presentation.TIMES[10]]+presentation.NOTES[10]
def build(page="01"):
    return presentation.build(10,page)
