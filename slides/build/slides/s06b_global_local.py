from ..pptxkit import *
from ..layout import text
from ..comparacao_hibridos import shapes

ID = "s06b_global_local"
TITULO = "Híbrido global × híbrido local"
TEMPO = "1:30"
NOTAS = [
    "Tempo: " + TEMPO,
    "A nova amostra segue duas trilhas. Na de cima, os cinco classificadores, treinados no treino "
    "externo, votam 0 ou 1. Na de baixo, o roteador aplica o mesmo pré-processamento e o K-Means "
    "indica em qual das três regiões a amostra está.",
    "O híbrido global usa um único conjunto de pesos: a acurácia de cada modelo em previsões fora "
    "da amostra, dividida pela soma. Se a soma dos pesos que votam 1 passar de 0,5, a classe é 1; "
    "caso contrário, 0, inclusive no empate.",
    "O híbrido local aplica a mesma regra, mas com os pesos calculados só nas amostras da região. "
    "Se nenhum modelo acertou naquela região, usa os pesos globais.",
    "Os modelos e os votos são os mesmos nos dois híbridos; só os pesos mudam. Comparar os dois "
    "responde à pergunta do projeto: considerar a região melhora a combinação?",
]


def build(page="01"):
    reset_ids()
    s = chrome("TÉCNICAS DAS AULAS · " + TEMPO, TITULO,
               "Cinco classificadores · dois híbridos · Friedman–Nemenyi", page)
    s.extend(shapes())
    text(s, MX, 4740000, MW, 180000,
         "Mesmos modelos e mesmos votos nos dois híbridos: só os pesos mudam. Empate favorece a classe 0.",
         1050, False, TXT)
    s = [shape.replace('<a:bodyPr wrap="square"', '<a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" wrap="square"')
         if f'>{page}</a:t>' in shape else shape for shape in s]
    return sld(s)
