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
    compared_predictions=0
    different_predictions=0
    expected_weights=[]
    expected_clusters=[]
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
                    compared_predictions+=len(pred)
                    different_predictions+=int(np.sum(pred[:,5]!=pred[:,6]))
                    for region, w in [('global',gw), *[(str(i),lw[i]) for i in range(3)]]:
                        mask=np.ones(len(correct),bool) if region=='global' else a['regions']==int(region)
                        competence=correct[mask].mean(axis=0)
                        for j,m in enumerate(MODELS[:5]):
                            expected_weights.append(dict(dataset=d,repetition=rep,fold=f,region=region,model=m,weight=w[j],competence=competence[j]))
                    for region in range(3):
                        expected_clusters.append(dict(dataset=d,repetition=rep,fold=f,region=region,training_count=int(np.sum(a['regions']==region)),test_count=int(np.sum(a['query_regions']==region))))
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
    np.testing.assert_allclose(pd.read_csv(out/'accuracy_matrix.csv',index_col=0).loc[matrix.index,MODELS],matrix)
    summary=frame.reset_index().groupby(['dataset','model'])[['accuracy','precision','sensitivity','specificity','tn','fp','fn','tp']].agg(['mean','std'])
    summary.columns=['_'.join(c) for c in summary.columns]
    actual_summary=pd.read_csv(out/'summary.csv').set_index(['dataset','model']).loc[summary.index,summary.columns]
    np.testing.assert_allclose(actual_summary,summary,equal_nan=True)
    for filename,records,keys in [('weights.csv',expected_weights,['dataset','repetition','fold','region','model']),('clusters.csv',expected_clusters,['dataset','repetition','fold','region'])]:
        expected_table=pd.DataFrame(records).set_index(keys).sort_index()
        actual_table=pd.read_csv(out/filename).set_index(keys).sort_index()
        pd.testing.assert_frame_equal(actual_table,expected_table,check_exact=False,rtol=1e-12,atol=1e-12)
    stat=json.loads((out/'statistics.json').read_text())
    s,p=friedmanchisquare(*matrix.to_numpy().T)
    np.testing.assert_allclose([s,p],[stat['statistic'],stat['pvalue']])
    assert stat['reject_null']==bool(p<.05) and stat['blocks']==10
    ranks=rankdata(-matrix,axis=1).mean(axis=0)
    np.testing.assert_allclose(pd.read_csv(out/'ranks_by_dataset.csv',index_col=0).loc[matrix.index,MODELS],rankdata(-matrix,axis=1))
    np.testing.assert_allclose(ranks,[stat['mean_ranks'][m] for m in MODELS])
    if p<.05:
        saved=pd.read_csv(out/'nemenyi_pvalues.csv',index_col=0).loc[MODELS,MODELS]
        np.testing.assert_allclose(saved,sp.posthoc_nemenyi_friedman(matrix.to_numpy()))
        distances=np.abs(ranks[:,None]-ranks[None,:]) / np.sqrt(7*8/(6*10))
        np.testing.assert_allclose(saved,studentized_range.sf(distances*np.sqrt(2),7,np.inf),atol=1e-12)
        cd=studentized_range.ppf(.95,7,np.inf)/np.sqrt(2)*np.sqrt(7*8/(6*10))
        np.testing.assert_allclose(cd,stat['critical_difference'])
        expected={(MODELS[i],MODELS[j]) for i in range(7) for j in range(i+1,7) if saved.iloc[i,j]<.05}
        assert {(p['first'],p['second']) for p in stat['significant_pairs']}==expected
        for pair in stat['significant_pairs']:
            np.testing.assert_allclose(pair['pvalue'],saved.loc[pair['first'],pair['second']])
    warnings=json.loads((out/'warnings.json').read_text())
    convergence=[w for w in warnings if "hasn't converged" in w['message']]
    by_dataset={d:sum(w['dataset']==d for w in convergence) for d in DATASETS if any(w['dataset']==d for w in convergence)}
    result=dict(status='passed',records=count,external_folds=150,datasets=10,
                global_local_prediction_comparison=dict(predictions_including_repetitions=compared_predictions,different_classes=different_predictions),
                warnings=dict(total=len(warnings),mlp_iteration_limit=len(convergence),mlp_iteration_limit_by_dataset=by_dataset),
                undefined_precision_records=int(frame.precision.isna().sum()),
                checks=['source hashes','group separation','OOF coverage','weights and voting','external coverage','all metrics','summary means and standard deviations','accuracy and rank matrices','weight and cluster tables','Friedman','independent Nemenyi probabilities and critical difference','global/local prediction identity','training warnings'])
    (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':validate()
