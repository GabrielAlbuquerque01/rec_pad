"""Recompute course experiment metrics, voting, partitions and inference."""
import json
import hashlib
from zipfile import ZipFile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, rankdata, studentized_range
import scikit_posthocs as sp
from src.experiment import MODELS, hashes
from src.config import DATASETS
from src.datasets import load_dataset

def validate(out=Path('results')):
    env=json.loads((out/'environment.json').read_text())
    assert env['source_sha256']==hashes()
    for name, expected in json.loads((out/'data_sha256.json').read_text()).items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==expected, name
    with ZipFile(out/'execution_sources.zip') as archive:
        for name, expected in env['source_sha256'].items():
            data=archive.read(name.replace('\\','/'))
            assert hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()==expected
    frame=pd.read_csv(out/'metrics_by_fold.csv').set_index(['dataset','repetition','fold','model'])
    assert len(frame)==1050 and frame.index.is_unique
    count=0
    for d in DATASETS:
        _,y,g,audit=load_dataset(d)
        saved_audit=pd.read_csv(out/'datasets.csv').set_index('dataset').loc[d]
        assert audit['sha256']==saved_audit.sha256
        for rep in range(1,4):
            coverage=np.zeros(len(y),int)
            for f in range(1,6):
                with np.load(out/'folds'/d/f'r{rep}_f{f}.npz') as a:
                    tr,te=a['train'],a['test'];coverage[te]+=1
                    assert not set(g[tr])&set(g[te])
                    np.testing.assert_array_equal(np.sort(np.r_[tr,te]),np.arange(len(y)))
                    np.testing.assert_array_equal(y[tr],a['train_labels'])
                    np.testing.assert_array_equal(y[te],a['test_labels'])
                    for fold in range(3):
                        held=a['assignment']==fold
                        assert held.any() and not set(g[tr][held])&set(g[tr][~held])
                    correct=a['oof']==y[tr,None]
                    gc=correct.mean(axis=0);gw=gc/gc.sum() if gc.sum() else np.full(5,.2)
                    lw=np.tile(gw,(3,1))
                    for r in range(3):
                        c=correct[a['regions']==r]
                        if len(c) and c.mean(axis=0).sum():lw[r]=c.mean(axis=0)/c.mean(axis=0).sum()
                    np.testing.assert_allclose(gw,a['global_weights'])
                    np.testing.assert_allclose(lw,a['local_weights'])
                    pred=a['predictions'];assert np.isin(pred,[0,1]).all()
                    np.testing.assert_array_equal(pred[:,5],(pred[:,:5]@gw>.5).astype(int))
                    np.testing.assert_array_equal(pred[:,6],((pred[:,:5]*lw[a['query_regions']]).sum(axis=1)>.5).astype(int))
                    for j,m in enumerate(MODELS):
                        truth=y[te];p=pred[:,j]
                        tn=np.sum((truth==0)&(p==0));fp=np.sum((truth==0)&(p==1));fn=np.sum((truth==1)&(p==0));tp=np.sum((truth==1)&(p==1))
                        expected=[(tn+tp)/len(te),tp/(tp+fp) if tp+fp else np.nan,tp/(tp+fn),tn/(tn+fp),tn,fp,fn,tp]
                        np.testing.assert_allclose(frame.loc[(d,rep,f,m),['accuracy','precision','sensitivity','specificity','tn','fp','fn','tp']].to_numpy(float),expected,equal_nan=True)
                        count+=1
            np.testing.assert_array_equal(coverage,1)
    matrix=frame.reset_index().groupby(['dataset','model']).accuracy.mean().unstack()[MODELS]
    stat=json.loads((out/'statistics.json').read_text())
    s,p=friedmanchisquare(*matrix.to_numpy().T)
    np.testing.assert_allclose([s,p],[stat['statistic'],stat['pvalue']])
    assert stat['reject_null']==bool(p<.05) and stat['blocks']==10
    ranks=rankdata(-matrix,axis=1).mean(axis=0)
    np.testing.assert_allclose(ranks,[stat['mean_ranks'][m] for m in MODELS])
    if p<.05:
        saved=pd.read_csv(out/'nemenyi_pvalues.csv',index_col=0).loc[MODELS,MODELS]
        np.testing.assert_allclose(saved,sp.posthoc_nemenyi_friedman(matrix.to_numpy()))
        cd=studentized_range.ppf(.95,7,np.inf)/np.sqrt(2)*np.sqrt(7*8/(6*10))
        np.testing.assert_allclose(cd,stat['critical_difference'])
        expected={(MODELS[i],MODELS[j]) for i in range(7) for j in range(i+1,7) if saved.iloc[i,j]<.05}
        assert {(p['first'],p['second']) for p in stat['significant_pairs']}==expected
    result=dict(status='passed',records=count,external_folds=150,datasets=10,checks=['source hashes','group separation','OOF coverage','weights and voting','external coverage','all metrics','Friedman','Nemenyi and critical difference'])
    (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':validate()
