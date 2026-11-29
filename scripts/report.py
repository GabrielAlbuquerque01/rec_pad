"""Finish the course report using saved results only; never fit models."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.experiment import MODELS
from src.config import DATASETS

def main(out=Path('results')):
    stat=json.loads((out/'statistics.json').read_text())
    mat=pd.read_csv(out/'accuracy_matrix.csv',index_col=0)
    lines=['# Resultados — versão alinhada às aulas','','Sete métodos: cinco classificadores individuais e dois híbridos de votação ponderada. Medida principal fixada antes da execução: acurácia. São dez bases como blocos; cada célula resume 15 folds externos.','', '| Base | '+' | '.join(MODELS)+' |','|---|'+'---:|'*7]
    for name,row in mat.iterrows():lines.append('| '+name+' | '+' | '.join(f'{row[m]:.4f}' for m in MODELS)+' |')
    lines+=['','## Teste de hipótese','',f'Friedman: estatística = {stat["statistic"]:.4f}; p = {stat["pvalue"]:.6g}; alfa = 0,05.','', 'H0 rejeitada; aplicação de Nemenyi.' if stat['reject_null'] else 'H0 não rejeitada; Nemenyi não aplicado.','','| Método | Ranking médio |','|---|---:|']
    ranks=sorted(stat['mean_ranks'].items(),key=lambda item:item[1])
    for m,v in ranks:lines.append(f'| {m} | {v:.2f} |')
    if stat['reject_null']:
        lines+=['',f'Diferença crítica: {stat["critical_difference"]:.4f}.','', '| Par significativo por Nemenyi | p |','|---|---:|']
        for pair in stat['significant_pairs']:lines.append(f'| {pair["first"]} × {pair["second"]} | {pair["pvalue"]:.6f} |')
        pv=pd.read_csv(out/'nemenyi_pvalues.csv',index_col=0)
        lines+=['',f'Local × global: p de Nemenyi = {pv.loc["Hibrido local","Hibrido global"]:.6f}. Ausência de significância não demonstra equivalência.']
    lines+=['','## Limites','', 'Acurácia pode esconder erros na classe minoritária; consultar sensibilidade, especificidade e matrizes. Precisão é indefinida quando não há predições positivas. As matrizes somam três avaliações por amostra. Folds não são blocos independentes. As bases já foram exploradas; esta execução não é confirmação em dados novos.','', 'Competência fora da amostra transfere desempenho de modelos treinados em subconjuntos aos modelos finais. K=3 é fixo, sem otimização. Os votos ponderados não são probabilidades calibradas.']
    (out/'ANALISE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    fig,ax=plt.subplots(figsize=(9,5))
    for i,(m,v) in enumerate(ranks):ax.plot(v,i,'o',color='#003F7F');ax.text(v+.08,i,f'{v:.2f}',va='center')
    ax.set_yticks(range(7),[m for m,v in ranks]);ax.invert_yaxis();ax.set_xlim(.5,8);ax.set_xlabel('Ranking médio — menor é melhor');ax.grid(axis='x',alpha=.2)
    if stat['reject_null']:
        cd=stat['critical_difference'];ax.plot([1,1+cd],[-.8,-.8],color='#C0152B',linewidth=3);ax.text(1,-1.1,f'Diferença crítica = {cd:.3f}',color='#C0152B')
    ax.set_ylim(6.5,-1.6)
    ax.set_title('Nemenyi: pares diferem quando a distância excede a diferença crítica',pad=14)
    fig.tight_layout();fig.savefig(out/'figures/critical_difference.png',dpi=160);plt.close(fig)
    rows=[];clusters=[]
    for d in DATASETS:
        for rep in range(1,4):
            for f in range(1,6):
                with np.load(out/'folds'/d/f'r{rep}_f{f}.npz') as z:
                    for r,w in [('global',z['global_weights']),*[(str(i),z['local_weights'][i]) for i in range(3)]]:
                        mask=np.ones(len(z['oof']),bool) if r=='global' else z['regions']==int(r)
                        competence=(z['oof'][mask]==z['train_labels'][mask,None]).mean(axis=0)
                        for j,m in enumerate(MODELS[:5]):rows.append(dict(dataset=d,repetition=rep,fold=f,region=r,model=m,weight=w[j],competence=competence[j]))
                    for r in range(3):clusters.append(dict(dataset=d,repetition=rep,fold=f,region=r,training_count=int(np.sum(z['regions']==r)),test_count=int(np.sum(z['query_regions']==r))))
    pd.DataFrame(rows).to_csv(out/'weights.csv',index=False)
    pd.DataFrame(clusters).to_csv(out/'clusters.csv',index=False)

if __name__=='__main__':main()
