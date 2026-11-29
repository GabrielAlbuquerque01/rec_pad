"""Editable PowerPoint diagram and standalone SVG from the same layout."""
from html import escape
from .pptxkit import *
NODES=[(0,90,105,65,['Nova amostra','atributos'],0),(140,25,265,70,['5 classificadores','SVMs · MLP · NB · KNN','Pré-processamento ajustado'],0),(445,25,135,70,['5 previsões','de classe'],0),(620,25,145,70,['Votação','ponderada'],0),(800,25,100,70,['Classe','final'],0),(140,170,170,65,['Padronização','do roteador'],0),(345,170,175,65,['K-Means','1 de 3 clusters'],0),(560,170,205,65,['Consultar pesos','da região'],0),(550,270,225,55,['Pesos aprendidos','na validação fora da amostra'],1)]
EDGES=[[(105,108),(122,108),(122,60),(140,60)],[(105,137),(122,137),(122,202),(140,202)],[(405,60),(445,60)],[(580,60),(620,60)],[(765,60),(800,60)],[(310,202),(345,202)],[(520,202),(560,202)],[(692,170),(692,95)],[(662,270),(662,235)]]
LABELS=[(140,7,'TRILHA DOS CLASSIFICADORES'),(140,151,'TRILHA DA REGIÃO')]
def shapes():
    s=[];scale=MW/900
    def x(v):return round(MX+v*scale)
    def y(v):return round(1470000+v*scale)
    s.append(rect(x(537),y(255),round(251*scale),round(82*scale),None,GRAY,dash='dash'))
    for points in EDGES:
        for i,(a,b) in enumerate(zip(points,points[1:])):s.append(seta(x(a[0]),y(a[1]),x(b[0]),y(b[1]),head=i==len(points)-2,lw=15000))
    for xx,yy,w,h,lines,learned in NODES:
        s.append(rect(x(xx),y(yy),round(w*scale),round(h*scale),LGRAY if learned else BLUETINT,GRAY if learned else NAVY))
        paragraphs=[para([run(line,sz=round((14 if j else 17)*scale/127),b=int(j==0),color=NAVY if j==0 else TXT)],algn='ctr',lnspc=110000) for j,line in enumerate(lines)]
        s.append(tbox(x(xx+4),y(yy+4),round((w-8)*scale),round((h-8)*scale),paragraphs,ins=(0,0,0,0)))
    for xx,yy,label in LABELS:s.append(tbox(x(xx),y(yy-10),round(420*scale),round(20*scale),[para([run(label,sz=850,b=1,color=GRAY)])],ins=(0,0,0,0)))
    return s

def export_svg(path):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1350" height="510" viewBox="-8 -8 916 346">','<rect x="-8" y="-8" width="916" height="346" fill="white"/>','<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#555555"/></marker></defs>','<rect x="537" y="255" width="251" height="82" fill="none" stroke="#888888" stroke-dasharray="5 5"/>']
    for points in EDGES:
        coords=' '.join(f'{x},{y}' for x,y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="#555555" stroke-width="1.5" marker-end="url(#arrow)"/>')
    for x,y,w,h,lines,learned in NODES:
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{LGRAY if learned else BLUETINT}" stroke="#{GRAY if learned else NAVY}"/>')
        start=y+h/2-(len(lines)-1)*10
        for j,line in enumerate(lines):parts.append(f'<text x="{x+w/2}" y="{start+j*20}" dominant-baseline="middle" text-anchor="middle" font-family="Calibri,Arial,sans-serif" font-size="{17 if j==0 else 14}" font-weight="{700 if j==0 else 400}" fill="#{NAVY if j==0 else TXT}">{escape(line)}</text>')
    for x,y,label in LABELS:parts.append(f'<text x="{x}" y="{y}" font-family="Calibri,Arial,sans-serif" font-size="11" font-weight="700" fill="#{GRAY}">{label}</text>')
    parts.append('</svg>');path.parent.mkdir(parents=True,exist_ok=True);path.write_text('\n'.join(parts),encoding='utf-8')
