"""Course-aligned slides, with actual results from the hard-voting experiment."""
import json
from pathlib import Path
from .pptxkit import *
from .layout import cards, text
ROOT=Path(__file__).resolve().parents[2]
TITLES=['Por que combinar classificadores?', 'Por que estas dez bases?', 'O que varia entre as bases?', 'Preparação dos dados', 'Cinco técnicas de classificação', 'Arquitetura do híbrido', 'Da competência ao voto ponderado', 'Como avaliar sem usar o teste?', 'Comparação por Friedman–Nemenyi', 'O que os resultados mostram?', 'Conclusão e relação com as aulas']
TIMES=['1:00','2:00','1:30','1:15','2:00','2:00','1:45','1:30','1:30','1:30','0:45']
NOTES=[
['Pergunta: ponderar a contribuição dos classificadores por região melhora a combinação global? Não presumimos que o híbrido será superior. O projeto compara cinco classificadores e dois híbridos.'],
['As bases foram definidas no escopo. São públicas, binárias e têm atributos numéricos, permitindo um protocolo comum. A diversidade de domínios, dimensões e proporções das classes justifica o conjunto, mas não constitui amostragem aleatória de problemas.'],
['Contrastar Sonar, com poucos exemplos e muitos atributos, com Spambase, de maior volume. Blood e Climate mostram o problema do desbalanceamento. Raisin é balanceada. Não ler toda a tabela.'],
['Identificadores são removidos e o alvo é codificado. Duplicatas permanecem na mesma partição. Mediana, remoção de constantes e padronização são ajustadas no treinamento. O cache não apresenta células ausentes.'],
['SVM linear e RBF usam margens; MLP aprende por backpropagation; GaussianNB estima classes por probabilidades condicionais; KNN usa vizinhos. Todos entregam classes à fusão. Configurações fixas evitam uma busca adicional de parâmetros.'],
['Partir da nova amostra, sem rótulo conhecido. Na trilha superior, os cinco modelos aplicam seu pré-processamento aprendido e fornecem classes previstas. Na trilha inferior, a padronização do roteador e o K-Means identificam um dos três clusters. A região consulta os pesos estimados pela acurácia de validação fora da amostra, representados no quadro tracejado. A votação soma os pesos por classe; vence a maior soma, com empate para classe 0. Sem competência local válida, usar pesos globais. Os modelos são treinados globalmente; a região altera sua contribuição. No próximo slide, detalhar a fórmula dos pesos.'],
['Competência é acurácia em previsões de validação fora da amostra. Dividir cada acurácia pela soma gera pesos. Somamos os pesos dos modelos que votam em cada classe. A classe de maior soma vence; empate favorece zero. Sem competência local válida, usar pesos globais.'],
['Cinco folds externos, repetidos com três sementes. Dentro de cada treino externo, três folds produzem previsões de validação para estimar competência. Após isso, modelos finais são reajustados no treino externo. O teste não participa de nenhum ajuste. K=3 é fixo.'],
['Acurácia foi escolhida antes da execução, comum aos sete métodos de decisão por classes. Cada base fornece a média dos quinze folds. Friedman testa diferenças globais; se rejeitar a hipótese nula, Nemenyi compara pares. Dez bases, não 150 folds, são os blocos.'],
['Apresentar os resultados efetivamente obtidos. Global e local produziram as mesmas classes nos 44.208 casos avaliados, contando repetições; os pesos são diferentes, mas não mudaram as decisões. Isso não prova equivalência geral dos métodos. A MLP atingiu o limite de 1.000 iterações sem convergência em 73 ajustes (60 em QSAR e 13 em Retinopathy), uma limitação sob a configuração fixa. Os resultados continuam calculados corretamente, mas não representam MLP plenamente convergida em todos os ajustes. Sensibilidade e especificidade ajudam a interpretar bases desbalanceadas. As dez bases já foram exploradas.'],
['O híbrido integra classificação supervisionada, agrupamento e ponderação por competência. O projeto atende à exigência de modelo híbrido e teste de hipótese. As conclusões ficam restritas às dez bases, já usadas no desenvolvimento.']]

def build(index,page):
    reset_ids();s=chrome('TÉCNICAS DAS AULAS · '+TIMES[index],TITLES[index],'Cinco classificadores · dois híbridos · Friedman–Nemenyi',page)
    content={
    0:[('Hipótese',['Competência pode variar por região.','Comparar ponderação global e local.']),('Comparação',['Cinco classificadores individuais.','Dois híbridos de votação ponderada.']),('Contribuição',['Integrar modelos, regiões e pesos.','Medir a hipótese em dados reservados.']),('Escopo',['Técnicas abordadas nas aulas.','Sem pressupor vantagem do híbrido.'])],
    1:[('Comparabilidade',['Dez problemas de duas classes.','Mesmo protocolo e mesmas métricas.']),('Reprodutibilidade',['Bases públicas do UCI.','Fontes e tratamentos registrados.']),('Diversidade',['Sinais, saúde, imagens, química e texto.','Geometrias de atributos diferentes.']),('Variação',['208 a 4.601 exemplos.','4 a 60 atributos; classes desbalanceadas.'])],
    3:[('Auditoria',['Remover identificadores e codificar alvo.','Manter duplicatas na mesma partição.']),('Tratamento',['Mediana para eventuais ausências.','Remover atributos constantes.']),('Padronização',['Média zero e desvio unitário.','Importante para distâncias e margens.']),('Isolamento',['Ajustar transformações só no treino.','Aplicar os parâmetros ao teste.'])],
    4:[('SVM linear e SVM-RBF',['Margens; fronteira linear ou não linear.','C=1; RBF com gamma=scale.']),('MLP',['32 neurônios; tanh; SGD e momentum.','Aprendizagem por backpropagation.']),('GaussianNB',['Modelo probabilístico por classe.','Independência condicional dos atributos.']),('KNN',['Cinco vizinhos; distância euclidiana.','Vizinhos próximos têm maior peso.'])],
    6:[('Estimar competência',['Acurácia em previsões de validação.','Global ou dentro de cada cluster.']),('Normalizar',['Peso = acurácia / soma das acurácias.','Pesos não negativos; soma igual a 1.']),('Votar',['Cada modelo indica uma classe.','Somar os pesos por classe.']),('Decidir',['Vence a classe de maior soma.','Empate: classe 0; fallback global.'])],
    7:[('Teste externo',['3 repetições × 5 folds.','Teste reservado para avaliação.']),('Validação interna',['3 folds para estimar competência.','Previsões fora da amostra.']),('Ajuste final',['Treinar modelos no treino externo.','K-Means com K=3 fixo.']),('Avaliação',['7 métodos; 1.050 registros.','Mesmas partições para todos.'])],
    8:[('Medida principal',['Acurácia média por base e método.','Fixada antes da execução.']),('Friedman',['H0: desempenho sem diferença sistemática.','Dez bases como blocos; alfa=0,05.']),('Nemenyi',['Comparar pares se Friedman rejeitar H0.','Rankings e diferença crítica.']),('Interpretação',['Folds não são bases independentes.','Sem significância não implica equivalência.'])],
    10:[('Modelos',['MLP, NB, SVM e KNN.','Aulas 02, 04, 05 e 07.']),('Arquitetura',['Padronização e K-Means.','Aulas 03 e 08.']),('Híbrido',['Votos ponderados por competência.','Aula 09.']),('Avaliação',['Generalização, validação e hipóteses.','Aulas 01 e 06.'])]}
    if index in content:cards(s,content[index])
    elif index==2:
        import pandas as pd
        info=pd.read_csv(ROOT/'results/datasets.csv')
        for j,row in enumerate(info.itertuples()):
            y=1450000+j*285000
            text(s,MX,y,2000000,280000,row.dataset,1300,True,NAVY)
            text(s,MX+2100000,y,2800000,280000,f'{row.samples} exemplos; {row.attributes} atributos',1250)
            text(s,MX+5200000,y,2900000,280000,f'Classe menor: {min(row.class_0,row.class_1)/row.samples:.1%}',1250)
    elif index==5:
        from .architecture import shapes, export_svg
        s.extend(shapes())
        export_svg(ROOT/'slides/exports/arquitetura_hibrido.svg')
        text(s,MX,4740000,MW,180000,'A região define os pesos; os modelos são globais. Sem competência local válida, usar pesos globais.',1050,False,TXT)
    elif index==9:
        result=json.loads((ROOT/'results/statistics.json').read_text())
        ranks=result['mean_ranks'];best=min(ranks,key=ranks.get)
        import numpy as np
        total=different=0
        for path in (ROOT/'results/folds').glob('*/*.npz'):
            with np.load(path) as saved:
                predictions=saved['predictions']
                total+=len(predictions)
                different+=int(np.sum(predictions[:,5]!=predictions[:,6]))
        warning_records=json.loads((ROOT/'results/warnings.json').read_text())
        limit_count=sum("hasn't converged" in warning['message'] for warning in warning_records)
        significant={frozenset((pair['first'],pair['second'])) for pair in result.get('significant_pairs',[])}
        beat_nb=all(frozenset((hybrid,'GaussianNB')) in significant and ranks[hybrid]<ranks['GaussianNB'] for hybrid in ['Hibrido global','Hibrido local'])
        identity='Global e local: mesmas classes.' if total and different==0 else f'Global/local: {different} decisões distintas.'

        cards(s,[('Friedman',[f'p = {result["pvalue"]:.5g}.','Rejeita H0.' if result['reject_null'] else 'Não rejeita H0.']),('Rankings médios',['Menor ranking: global e local.' if ranks['Hibrido global']==ranks['Hibrido local']==min(ranks.values()) else f'Menor ranking: {best}.',f'Global: {ranks["Hibrido global"]:.2f}; local: {ranks["Hibrido local"]:.2f}.']),('Nemenyi',[f'{len(result.get("significant_pairs",[]))} pares com diferença significativa.','Híbridos superam GaussianNB.' if beat_nb else 'Consultar os pares na análise.']),('Limites',[identity,f'MLP: {limit_count} ajustes no limite.'])])
    s=[shape.replace('<a:bodyPr wrap="square"','<a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" wrap="square"') if f'>{page}</a:t>' in shape else shape for shape in s]
    return sld(s)
