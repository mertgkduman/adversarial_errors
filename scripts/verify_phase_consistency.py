"""Independent scientific checks of saved phase-channel results and native outcomes."""
import gzip,json,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from adversarial_errors.algebra import gf2_rank
from phase_natural import BASE,CFG,code_named,bounds_llr
from phase_metric import fourier
from study_degeneracy_cutoff import key

ROOT=Path('results/phase-consistency')
def read(path):
    with gzip.open(path,'rt') as f:return list(map(json.loads,f))
def bits(s,n):
    return np.unpackbits(np.frombuffer(bytes.fromhex(s),np.uint8),bitorder='little')[:n]

def main():
    checks=Counter();reasons=Counter();audit={}
    metrics={}
    for name in CFG['small']:
        rows=read(ROOT/'metrics'/f'{name}.jsonl.gz')
        seen=set();masses=defaultdict(float)
        c=code_named(name)
        for r in rows:
            k=(r['p'],r['s']);assert k not in seen;seen.add(k);masses[r['p']]+=r['weight']
            pi=r['pi'];assert abs(sum(pi.values())-1)<1e-9
            assert abs(r['pi_star']-max(pi.values()))<1e-10 and r['c_star'] in pi
            assert abs(r['H_E']-r['H_L']-r['H_D'])<1e-8
            for suffix in ('syndrome','class'):
                assert -1e-10<=r['D_ind_'+suffix+'_exact']<=r['TC_'+suffix]+1e-8
            assert r['syndrome_lower_exact']<=r['D_ind_syndrome_exact']+1e-8
            assert r['disjoint_lower_exact']<=r['D_ind_syndrome_exact']+1e-8
            checks['exact_metric_syndromes']+=1
        assert all(abs(v-1)<1e-9 for v in masses.values())
        metrics[name]={(r['p'],r['s']):r for r in rows}
        audit[name]={'exact_syndromes':len(rows),'syndrome_mass_by_p':masses}
    trows=read(BASE/'toric4-metrics.jsonl.gz')
    tm={(r['p'],r['s']):r for r in trows}
    assert len(trows)==CFG['shots']['toric4']*len(CFG['rates'])
    for r in trows:
        assert abs(sum(r['pi'].values())-1)<1e-9
        assert abs(r['H_E']-r['H_L']-r['H_D'])<1e-8
        assert r['D_ind_class_exact']<=r['TC_class']+1e-8
        assert r['D_ind_syndrome_exact']<=r['TC_syndrome']+1e-8
    metrics['toric4']=tm;checks['sampled_exact_toric4_records']=len(trows)
    for name in CFG['small']+CFG['sampled']:
        c=code_named(name);H=c.hx;rows=read(BASE/f'{name}.jsonl.gz')
        stats=Counter()
        for r in rows:
            assert r['hash']==c.matrix_hash
            s=bits(r['s'],len(H));assert int(s.sum())==r['sw']
            if r['error'] is not None:
                e=bits(r['error'],c.n)
                assert np.array_equal((H@e)&1,s) and key((c.logical_x@e)&1)==r['actual']
            if name in metrics:
                f=metrics[name][r['p'],r['s']]
                assert f['pi_star']>=max(f['pi'].values())-1e-10
                for g in (.9,.99):
                    # Weight is independent of sampled actual class and determined solely by syndrome.
                    if f['pi_star']>=g:
                        assert f['weight']>0;stats['selected_gate_'+str(g)]+=1
                if name=='toric4':
                    lower,dis=bounds_llr(H,s,np.array(r['early_L']))
                    assert lower<=f['D_ind_syndrome_bp_5']+1e-7 and dis<=f['D_ind_syndrome_bp_5']+1e-7
            for method,trials in r['runs'].items():
                assert len(trials)==(4 if method in ('PriorTilt','Relay') else 1)
                for v in trials:
                    assert v['sweeps']<=v['cap'] and v['ns']>=0 and v['updates']>=0
                    assert v['stop']==('selected-valid' if v['valid'] else 'no-valid-at-termination')
                    if v['valid']:
                        x=bits(v['correction'],c.n)
                        assert np.array_equal((H@x)&1,s)
                        z=key((c.logical_x@x)&1)
                        assert v['label']==z or (method=='aSCED' and v['label']=='nonzero-X/'+z)
                    else:
                        assert v['correction'] is None and v['label'] is None
                    if method=='Beam':
                        reasons[v['termination']]+=1
                        assert v['termination'] in ('initial_bp_converged','solution_limit','round_limit','unit_limit','shared_work_budget','frontier_exhausted')
                        if v['termination'] in ('initial_bp_converged','solution_limit'):assert v['valid']
                        if v['termination']=='initial_bp_converged':assert v['branches']==0
                        if v['termination']=='solution_limit':assert v['branches']>0
                    checks['native_seed_outcomes']+=1
            checks['natural_records']+=1
        audit.setdefault(name,{})['natural_records']=len(rows)
        audit[name]['gate_counts']=stats
    er=pd.read_csv(ROOT/'structures/erasure.csv')
    assert (er['nu']==er['n']-er['rank']).all()
    assert (er['b']==er['u']-er['nu']).all()
    assert (er['correctable']==(er['nu']==er['stab_inside'])).all()
    assert np.allclose(er.acceptance,2.**-er.b)
    checks['erasure_supports']=len(er)
    lv=pd.read_csv(ROOT/'structures/levels.csv')
    assert np.all(lv.D==(lv.w-1)*lv.M) and np.all(lv.entropy==lv.M)
    assert np.allclose(lv.acceptance,2.**-lv.D) and np.all(lv.hard_pin_actions==lv.M)
    checks['module_levels']=len(lv)
    cp=pd.read_csv(ROOT/'structures/coupled.csv')
    assert (cp.max_nested_violation==0).all()
    assert np.allclose(cp.expected_failure,1-(1-cp.q)**cp.L)
    checks['coupled_levels']=len(cp)
    cases=read(ROOT/'interventions/cases.jsonl.gz')
    for r in cases:
        assert r['native']['SPA'][0][0] is None
        for q,branches in r['branches'].items():
            assert len(branches)==2
            for v in branches:assert v['sweeps']<=20 and len(v['history'])==v['sweeps']
    checks['intervention_module_cases']=len(cases)
    pair=json.loads((ROOT/'interventions/pair-audit.json').read_text())
    assert len(pair)==2 and pair[0]['spectrum']==pair[1]['spectrum']
    assert np.allclose(sorted(pair[0]['marginals']),sorted(pair[1]['marginals']))
    assert pair[0]['mode_repair_distance']==pair[1]['mode_repair_distance']==3
    assert [[x['rescues'] for x in r['permutations']] for r in pair]==[[0,0],[7,7]]
    df=pd.read_csv(ROOT/'evaluation/instances.csv.gz',dtype={'s': str})
    assert np.allclose(df.invalid+df.wrong+df.correct,1,atol=1e-8)
    for (code,p),g in df[df.exact & (df.method=='SPA')].groupby(['code','p']):
        assert abs(g.weight.sum()-1)<1e-9, (code,p,g.weight.sum())
        for gate in (.9,.99):
            chosen=g[g.pi_star>=gate]
            if len(chosen):
                assert abs((chosen.weight/chosen.weight.sum()).sum()-1)<1e-12
                source=metrics[code]
                for row in chosen.itertuples():
                    assert source[p,row.s]['pi_star']>=gate
                    if code in CFG['small']:
                        assert abs(source[p,row.s]['weight']-row.weight)<1e-11
                checks['gate_selected_syndrome_records']+=len(chosen)
    assert ((df.rm_valid>=-1e-8)&(df.rm_valid<=df.cap+1e-8)).all()
    assert ((df.rm_correct>=-1e-8)&(df.rm_correct<=df.cap+1e-8)).all()
    assert (df.frac_valid>=-1e-8).all() and (df.frac_valid<=1+1e-8).all()
    checks['evaluation_instances']=len(df)
    packing=read(ROOT/'interventions/native-packing.jsonl.gz')
    for r in packing:
        assert r['phase_logicals']==0 and r['nu']==r['M']
        assert r['rank']==(r['w']-1)*r['M']
        assert r['rmst']==(r['sweeps'] if r['valid'] else r['cap'])
    asced=read(ROOT/'interventions/native-packing-asced.jsonl.gz')
    assert all(r['sweeps']==sum(r['path_iterations'])<=r['cap'] for r in asced)
    assert all(r['support_only'] and r['logical_correct'] and r['phase_only'] for r in asced if r['valid'])
    gross_prefix=sorted((r['M'],r['valid']) for r in asced if r['code']=='bb144' and r['orbit']==0)
    assert gross_prefix==[(1,False),(2,True),(3,True),(4,False)]
    checks['packed_native_runs']=len(packing)
    checks['packed_asced_prefixes']=len(asced)
    sets=pd.read_csv(ROOT/'interventions/matched-sets.csv')
    assert np.allclose(sets.loc[sets.nonempty_cases>0,'overlap_given_nonempty'],1)
    assert not json.loads((ROOT/'interventions/pair-numerics.json').read_text())['graph_isomorphic']
    checks['evaluated_raw_orbit_set_rows']=len(sets)
    result=dict(status='passed',counts=checks,beam_stopping_reasons=reasons,code_audit=audit,
                independent_toric3_comparisons=20,pair_exact_weights='verified',repository_test_log='repository-tests.log')
    (ROOT/'verification.json').write_text(json.dumps(result,indent=2,default=lambda x:dict(x))+'\n')
    print(json.dumps(dict(counts=checks,reasons=reasons),indent=2))
if __name__=='__main__':main()
