"""Diagrama editável que compara a decisão dos híbridos global e local para uma nova amostra."""
from .pptxkit import *

# Caixas em unidades de um quadro de 900 de largura: (x, y, largura, altura, linhas, estilo).
# A primeira linha de cada caixa é o título; as demais, o complemento.
CLASSIFICADORES = ['SVM linear', 'SVM-RBF', 'MLP', 'GaussianNB', 'KNN']
NODES = [
    (0, 135, 95, 70, ['Nova amostra', 'só atributos'], 'entrada'),
    *[(125, 20 + 42 * i, 120, 30, [nome], 'modelo') for i, nome in enumerate(CLASSIFICADORES)],
    (275, 100, 105, 60, ['5 votos', 'de classe'], 'modelo'),
    (125, 272, 135, 55, ['Roteador', 'pré-processamento'], 'roteador'),
    (285, 272, 125, 55, ['K-Means', 'região r (1 de 3)'], 'roteador'),
    (440, 30, 165, 50, ['Pesos globais', 'acurácia fora da amostra'], 'peso'),
    (440, 270, 180, 58, ['Pesos da região r', 'reserva: pesos globais'], 'peso'),
    (630, 40, 160, 70, ['Híbrido global', 'soma dos votos em 1', '> 0,5 → classe 1'], 'decisao'),
    (630, 170, 160, 70, ['Híbrido local', 'soma dos votos em 1', '> 0,5 → classe 1'], 'decisao'),
    (822, 50, 78, 50, ['Classe', 'global'], 'saida'),
    (822, 180, 78, 50, ['Classe', 'local'], 'saida'),
]
# Polilinhas; só o último segmento de cada uma recebe a ponta de seta.
EDGES = [
    [(95, 170), (110, 170)],
    [(110, 35), (110, 299)],
    *[[(110, 35 + 42 * i), (125, 35 + 42 * i)] for i in range(5)],
    [(110, 299), (125, 299)],
    *[[(245, 35 + 42 * i), (260, 35 + 42 * i)] for i in range(5)],
    [(260, 35), (260, 203)],
    [(260, 130), (275, 130)],
    [(380, 130), (410, 130)],
    [(410, 130), (410, 97), (630, 97)],
    [(410, 130), (410, 190), (630, 190)],
    [(605, 55), (630, 55)],
    [(260, 299), (285, 299)],
    [(410, 299), (440, 299)],
    [(620, 299), (710, 299), (710, 240)],
    [(790, 75), (822, 75)],
    [(790, 205), (822, 205)],
]
# Índices de EDGES que só chegam a um barramento e, por isso, não têm ponta de seta.
BUSES = {0, 1, 8, 9, 10, 11, 12, 13, 15}
FRAMES = [(425, 18, 375, 107), (425, 150, 375, 188)]
LABELS = [(125, 8, 'TRILHA DOS CLASSIFICADORES'), (425, 8, 'HÍBRIDO GLOBAL'),
          (425, 140, 'HÍBRIDO LOCAL'), (125, 262, 'TRILHA DA REGIÃO · SÓ NO HÍBRIDO LOCAL')]
STYLE = {  # preenchimento, contorno, cor do título, cor do complemento, tracejado, forma
    'entrada': (WHITE, NAVY, NAVY, TXT, 'solid', 'roundRect'),
    'modelo': (BLUETINT, NAVY, NAVY, TXT, 'solid', 'rect'),
    'roteador': (WHITE, NAVY, NAVY, TXT, 'solid', 'rect'),
    'peso': (LGRAY, GRAY, NAVY, TXT, 'dash', 'rect'),
    'decisao': (NAVY, NAVY, WHITE, WHITE, 'solid', 'rect'),
    'saida': (REDTINT, RED, RED, TXT, 'solid', 'roundRect'),
}


def shapes():
    s = []
    scale = MW / 900

    def x(v):
        return round(MX + v * scale)

    def y(v):
        return round(1470000 + v * scale)

    for fx, fy, fw, fh in FRAMES:
        s.append(rect(x(fx), y(fy), round(fw * scale), round(fh * scale), None, LINEG))
    for k, points in enumerate(EDGES):
        for i, (a, b) in enumerate(zip(points, points[1:])):
            head = k not in BUSES and i == len(points) - 2
            s.append(seta(x(a[0]), y(a[1]), x(b[0]), y(b[1]), head=head, lw=15000))
    for nx, ny, w, h, lines, style in NODES:
        fill, line, title, body, dash, prst = STYLE[style]
        s.append(rect(x(nx), y(ny), round(w * scale), round(h * scale), fill, line, prst=prst,
                      dash=dash, lw=19050 if style in ('entrada', 'saida') else 12700))
        paragraphs = [para([run(t, sz=round((15 if j else 17) * scale / 127), b=int(j == 0),
                                 color=body if j else title)], algn='ctr', lnspc=105000)
                      for j, t in enumerate(lines)]
        s.append(tbox(x(nx + 3), y(ny + 3), round((w - 6) * scale), round((h - 6) * scale),
                      paragraphs, ins=(0, 0, 0, 0)))
    for lx, ly, label in LABELS:
        s.append(tbox(x(lx), y(ly - 8), round(380 * scale), round(16 * scale),
                      [para([run(label, sz=850, b=1, color=GRAY)])], ins=(0, 0, 0, 0)))
    return s
