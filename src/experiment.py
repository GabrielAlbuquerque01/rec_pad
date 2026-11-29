"""Course-only experiment: fixed classifiers, OOF accuracy weights and hard voting."""
import argparse
import hashlib
import json
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import scikit_posthocs as sp
from scipy.stats import friedmanchisquare, rankdata, studentized_range
from sklearn.cluster import KMeans
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits

from .config import DATASETS, REPETITION_SEEDS, OUTER_FOLDS, INNER_FOLDS, KMEANS_INIT
from .preprocessing import make_preprocessor
from .datasets import acquire, load_dataset

MODELS = ['SVM linear', 'SVM-RBF', 'MLP', 'GaussianNB', 'KNN', 'Hibrido global', 'Hibrido local']
K = 3
METRICS = ['accuracy', 'precision', 'sensitivity', 'specificity', 'tn', 'fp', 'fn', 'tp']

def splits(y, groups, count, seed):
    grouped = len(np.unique(groups)) < len(groups)
    splitter = (StratifiedGroupKFold if grouped else StratifiedKFold)(count, shuffle=True, random_state=seed)
    parts = list(splitter.split(np.zeros(len(y)), y, groups if grouped else None))
    for a, b in parts:
        assert not set(groups[a]) & set(groups[b])
        assert len(np.unique(y[a])) == len(np.unique(y[b])) == 2
    return parts

def models(seed):
    return [make_pipeline(make_preprocessor(), m) for m in [
        SVC(kernel='linear', C=1, probability=False), SVC(kernel='rbf', C=1, gamma='scale', probability=False),
        MLPClassifier(hidden_layer_sizes=(32,), activation='tanh', solver='sgd', momentum=.9,
                      learning_rate_init=.01, alpha=.0001, max_iter=1000, random_state=seed),
        GaussianNB(), KNeighborsClassifier(n_neighbors=5, weights='distance', metric='euclidean')]]

def predict(x, y, query, seed, logs):
    result=[]
    for name, model in zip(MODELS, models(seed)):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            model.fit(x,y)
            result.append(model.predict(query))
        logs.extend({'model': name, 'message':str(w.message)} for w in caught)
    return np.array(result).T

def weights(correct, regions, k):
    competence=correct.mean(axis=0)
    global_w=competence/competence.sum() if competence.sum() else np.full(correct.shape[1],1/correct.shape[1])
    local=np.tile(global_w,(k,1))
    for r in range(k):
        members=correct[regions==r]
        if len(members):
            c=members.mean(axis=0)
            if c.sum(): local[r]=c/c.sum()
    return global_w,local

def vote(predictions, w):
    score=np.sum(predictions*w,axis=1)
    return (score>.5).astype(int)

def measures(y, pred):
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(accuracy=float((tn+tp)/len(y)), precision=float(tp/(tp+fp)) if tp+fp else np.nan,
                sensitivity=float(tp/(tp+fn)),specificity=float(tn/(tn+fp)),
                tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))

def fold_run(x,y,g,seed,train,test):
    logs=[]
    tx=x.iloc[train]; ty=y[train]; tg=g[train]
    oof=np.empty((len(train),5),dtype=int); assignment=np.empty(len(train),dtype=int)
    for i,(a,b) in enumerate(splits(ty,tg,INNER_FOLDS,seed)):
        oof[b]=predict(tx.iloc[a],ty[a],tx.iloc[b],seed,logs); assignment[b]=i
    prep=make_preprocessor()
    points=prep.fit_transform(tx)
    router=KMeans(n_clusters=K,n_init=KMEANS_INIT,random_state=seed).fit(points)
    regions=router.labels_; query_regions=router.predict(prep.transform(x.iloc[test]))
    gw,lw=weights(oof==ty[:,None],regions,K)
    base=predict(tx,ty,x.iloc[test],seed,logs)
    predictions=np.column_stack([base,vote(base,gw),vote(base,lw[query_regions])])
    return dict(train=train,test=test,train_labels=ty,test_labels=y[test],train_groups=tg,
                test_groups=g[test],oof=oof,assignment=assignment,regions=regions,
                query_regions=query_regions,global_weights=gw,local_weights=lw,predictions=predictions),logs

def dataset_run(task):
    name,out=task; x,y,g,_=load_dataset(name); rows=[]; logs=[]
    dest=out/'folds'/name; dest.mkdir(parents=True,exist_ok=True)
    with threadpool_limits(limits=1):
        for rep,seed in enumerate(REPETITION_SEEDS,1):
            for f,(train,test) in enumerate(splits(y,g,OUTER_FOLDS,seed),1):
                start=time.perf_counter()
                saved,ww=fold_run(x,y,g,seed,train,test)
                np.savez_compressed(dest/f'r{rep}_f{f}.npz',**saved)
                for j,m in enumerate(MODELS):
                    rows.append(dict(dataset=name,repetition=rep,fold=f,model=m,**measures(y[test],saved['predictions'][:,j])))
                logs.extend(dict(dataset=name,repetition=rep,fold=f,**w) for w in ww)
                print(f'{name} repetition {rep} fold {f}: {time.perf_counter()-start:.1f}s',flush=True)
    (out/'checkpoints').mkdir(exist_ok=True)
    (out/'checkpoints'/f'{name}.json').write_text(json.dumps(dict(rows=rows,warnings=logs)),encoding='utf-8')
    return rows,logs

def report(out):
    frame=pd.read_csv(out/'metrics_by_fold.csv')
    expected={(d,r,f,m) for d in DATASETS for r in range(1,4) for f in range(1,6) for m in MODELS}
    actual=list(frame[['dataset','repetition','fold','model']].itertuples(index=False,name=None))
    assert len(actual)==len(expected) and set(actual)==expected
    summary=frame.groupby(['dataset','model'])[METRICS].agg(['mean','std'])
    summary.columns=['_'.join(c) for c in summary.columns]; summary.to_csv(out/'summary.csv')
    matrix=frame.groupby(['dataset','model']).accuracy.mean().unstack()[MODELS]
    matrix.to_csv(out/'accuracy_matrix.csv')
    ranks=pd.DataFrame(rankdata(-matrix,axis=1),index=matrix.index,columns=MODELS)
    ranks.to_csv(out/'ranks_by_dataset.csv')
    stat,p=friedmanchisquare(*matrix.to_numpy().T)
    result=dict(metric='accuracy',statistic=float(stat),pvalue=float(p),alpha=.05,
                blocks=len(matrix),models=MODELS,reject_null=bool(p<.05),mean_ranks=ranks.mean().to_dict())
    if p<.05:
        pv=sp.posthoc_nemenyi_friedman(matrix.to_numpy());pv.index=pv.columns=MODELS
        pv.to_csv(out/'nemenyi_pvalues.csv')
        result['critical_difference']=float(studentized_range.ppf(.95,len(MODELS),np.inf)/np.sqrt(2)*np.sqrt(len(MODELS)*(len(MODELS)+1)/(6*len(matrix))))
        result['significant_pairs']=[dict(first=MODELS[i],second=MODELS[j],pvalue=float(pv.iloc[i,j])) for i in range(7) for j in range(i+1,7) if pv.iloc[i,j]<.05]
    (out/'statistics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    (out/'figures').mkdir(exist_ok=True)
    fig,ax=plt.subplots(figsize=(10,5)); matrix.plot.bar(ax=ax);ax.set_ylabel('Acuracia media');ax.legend(fontsize=7,ncol=4);fig.tight_layout();fig.savefig(out/'figures/accuracy.png',dpi=160);plt.close(fig)
    for d in DATASETS:
        fig,axes=plt.subplots(1,2,figsize=(8,3))
        for ax,m in zip(axes,MODELS[-2:]):
            r=frame[(frame.dataset==d)&(frame.model==m)][['tn','fp','fn','tp']].sum().to_numpy().reshape(2,2)
            ax.imshow(r,cmap='Blues');ax.set_title(m);ax.set_xlabel('Classe prevista');ax.set_ylabel('Classe real');ax.set_xticks([0,1]);ax.set_yticks([0,1])
            for (i,j),v in np.ndenumerate(r): ax.text(j,i,str(int(v)),ha='center',va='center',color='red')
        fig.suptitle(d+' - soma de 3 repeticoes por amostra');fig.tight_layout();fig.savefig(out/'figures'/f'{d}_confusion.png',dpi=150);plt.close(fig)
    lines=['# Resultados da versao alinhada as aulas','', 'Metrica principal fixada antes da execucao: acuracia. Dez bases como blocos; medias de 15 folds por base. Os folds nao sao blocos independentes.','',f'Friedman: estatistica={stat:.6f}; p={p:.6g}.', '',matrix.round(4).to_csv(), '', 'Rankings medios (menor e melhor):',ranks.mean().sort_values().to_string(),'','Nemenyi: '+json.dumps(result.get('significant_pairs',[]),ensure_ascii=False),'','A falta de significancia nao demonstra equivalencia. Bases ja exploradas; esta execucao nao e confirmacao em dados novos.']
    (out/'ANALISE.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)

def hashes():
    paths=[Path('main.py'),Path('src/experiment.py'),Path('src/config.py'),Path('src/datasets.py'),Path('src/preprocessing.py'),Path('scripts/report.py')]
    return {str(p):hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in paths}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('results'))
    parser.add_argument('--jobs',type=int,default=3)
    parser.add_argument('--report-only',action='store_true')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--acquire-only',action='store_true')
    args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
    if args.report_only: report(out);return
    acquire()
    if args.acquire_only:return
    env=out/'environment.json'
    if args.resume: assert json.loads(env.read_text())['source_sha256']==hashes(), 'Sources changed'
    import importlib.metadata as md
    env.write_text(json.dumps(dict(protocol='weighted-voting-v1',source_sha256=hashes(),seeds=REPETITION_SEEDS,K=K,primary_metric='accuracy',packages={n:md.version(n) for n in ['numpy','scipy','scikit-learn','pandas','scikit-posthocs']}),indent=2),encoding='utf-8')
    rows=[];logs=[];tasks=[]
    for d in DATASETS:
        path=out/'checkpoints'/f'{d}.json'
        if args.resume and path.exists():
            saved=json.loads(path.read_text());rows.extend(saved['rows']);logs.extend(saved['warnings'])
        else:tasks.append((d,out))
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for rr,ww in pool.map(dataset_run,tasks):
            rows.extend(rr);logs.extend(ww)
            pd.DataFrame(rows).to_csv(out/'metrics_by_fold.csv',index=False)
    pd.DataFrame(rows).to_csv(out/'metrics_by_fold.csv',index=False)
    (out/'warnings.json').write_text(json.dumps(logs,indent=2),encoding='utf-8')
    report(out)
