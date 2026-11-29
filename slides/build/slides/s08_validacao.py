from .. import presentation
ID="s08_validacao"
TITULO=presentation.TITLES[7]
NOTAS=["Tempo: "+presentation.TIMES[7]]+presentation.NOTES[7]
def build(page="01"):
    return presentation.build(7,page)
