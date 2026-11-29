from .. import presentation
ID="s06_arquitetura"
TITULO=presentation.TITLES[5]
NOTAS=["Tempo: "+presentation.TIMES[5]]+presentation.NOTES[5]
def build(page="01"):
    return presentation.build(5,page)
