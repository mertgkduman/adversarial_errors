"""Tabulate every similarity atom, fixed-cutoff slices and generalized inverse slices."""
import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta, binom

from size_channel import leading


def write(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def sample_bounds(bounds, g):
    # Simultaneous within a code/rate. Up to 2 strata x 4 cutoffs x 2 one-sided tests.
    n = len(bounds)
    if not n:
        return np.array([0.,1.,0.,1.])
    a = np.count_nonzero(bounds[:,1] <= g)
    b = np.count_nonzero(bounds[:,0] <= g)
    tail = .05/16
    return np.array([a/n,b/n, beta.ppf(tail,a,n-a+1) if a else 0.,
                     beta.ppf(1-tail,b+1,n-b) if b<n else 1.])


def hybrid(shell, errors, bounds, p, g):
    w = errors.sum(axis=1)
    n = shell['n']
    pmf = binom.pmf([0,1,2,3], n, p)
    pair = shell['pairs_gap_two']/shell['all_pairs']
    triple = shell['triple_tie_fraction']
    low = pmf[0]*(g>=6) + pmf[1]*(g>=4) + pmf[2]*(pair if g==2 else float(g>=4))
    if g==0:
        at_three = triple
    elif g==2:
        at_three = np.maximum(triple, sample_bounds(bounds[w==3],g))
    else:
        at_three = 1.
    return low + pmf[3]*at_three + binom.sf(3,n,p)*sample_bounds(bounds[w>=4],g)


FIELDS = ['mass_lower','mass_upper','confidence_lower','confidence_upper']


def summarize(out):
    raw = out/'raw'
    shells = json.loads((out/'shells.json').read_text())
    atoms, risks, slices, quantiles = [], [], [], []
    for manifest in sorted(raw.glob('*.json')):
        m = json.loads(manifest.read_text())
        code, n, k, mode = (m[key] for key in ('code','n','k','mode'))
        maxgap = 4 if code.startswith('toric') else 6
        if mode=='exact':
            counts = np.load(raw/f'{code}-spectra.npz')['counts']
            _, gaps = leading(counts)
            assert gaps.max()==maxgap
            rates = sorted(set(m['rates']) | {i/1000 for i in range(5,141)})
        else:
            rates = m['rates']
        for p in rates:
            q = p/(1-p)
            shots = 0
            certified = ''
            if mode=='exact':
                masses = counts @ (p**np.arange(n+1) * (1-p)**np.arange(n,-1,-1))
                assert abs(masses.sum()-1) < 1e-12
                grouped = masses.reshape(-1,1<<k)
                risk = (grouped.sum(1)-grouped.max(1)).sum()
                risk_se = 0.
            else:
                with np.load(raw/f'{code}-{p:.3f}.npz') as data:
                    errors = np.unpackbits(data['errors'],axis=1)[:,:n]
                    bounds = data['gap_bounds']
                    shots = len(errors)
                    certified = int(np.count_nonzero(bounds[:,0]==bounds[:,1]))
                    assert np.all((bounds%2==0) & (bounds>=0) & (bounds<=maxgap))
                    assert np.all(bounds[:,0]<=bounds[:,1])
                    if mode=='surface':
                        identity_mass = float(data['identity_class_mass'])
                        risk_per_shot = 1-data['class_given_syndrome'].max(axis=1)
                        risk = np.mean(risk_per_shot)
                        risk_se = np.std(risk_per_shot, ddof=1)/math.sqrt(shots)
            ids = dict(code=code,n=n,k=k,p=p,method=mode,iid_shots=shots,point_gap_shots=certified)
            if mode!='bounded':
                risks.append(dict(**ids, ideal_logical_error=risk,standard_error=risk_se))
            rows = []
            for g in range(0,maxgap+1,2):
                if g==maxgap:
                    vals = np.ones(4)
                elif mode=='exact':
                    vals = np.repeat(masses[gaps<=g].sum(),4)
                elif mode=='surface':
                    vals = (np.repeat(1-identity_mass,4) if g==2 else
                            np.minimum(1-identity_mass, sample_bounds(bounds,g)))
                else:
                    vals = hybrid(shells[code], errors, bounds, p, g)
                row = dict(**ids,weight_gap_at_most=g, similarity_cutoff=q**g,
                           **dict(zip(FIELDS,np.clip(vals,0,1),strict=True)))
                rows.append(row)
                atoms.append(row)
            for field in FIELDS:
                assert np.all(np.diff([r[field] for r in rows])>=-1e-12)
            for tau in [1.,.5,.1,.05,.01,.005,.001,.0001,0.]:
                row = [r for r in rows if r['similarity_cutoff']>=tau][-1]
                slices.append(dict(cutoff=tau,**row))
            for u in [.01,.05,.1,.25,.5,.75,.9,.95,.99]:
                def inverse(field):
                    return next(r for r in rows if r[field]>=u)['similarity_cutoff']
                quantiles.append(dict(**ids, target_mass=u,cutoff_lower=inverse('mass_lower'),
                                      cutoff_upper=inverse('mass_upper'),
                                      confidence_lower=inverse('confidence_lower'),
                                      confidence_upper=inverse('confidence_upper')))
    write(out/'coverage.csv',atoms)
    write(out/'fixed-cutoff.csv',slices)
    write(out/'fixed-coverage.csv',quantiles)
    write(out/'ideal-logical-error.csv',risks)
    return slices, quantiles, risks


def plot(out, slices, quantiles, risks):
    groups = [('Periodic surface', 'toric', 'surface'),('Bivariate bicycle','bb','bb'),
              ('Cyclic simplex HGP','hgp','hgp')]
    for title,prefix,slug in groups:
        fig, axes = plt.subplots(2,2,figsize=(10,7),layout='constrained')
        colors = plt.get_cmap('viridis')
        codes = sorted({r['code'] for r in slices if r['code'].startswith(prefix)},
                       key=lambda c:int(c[len(prefix):]))
        for j,code in enumerate(codes):
            shade = colors(.05+.84*j/max(1,len(codes)-1))
            for ax,source,field,value in zip(axes.flat,[slices,slices,quantiles,quantiles],
                                              ['cutoff','cutoff','target_mass','target_mass'],
                                              [1.,.005,.5,.9],strict=True):
                rows=[r for r in source if r['code']==code and r[field]==value]
                x=np.array([r['p']*100 for r in rows])
                direct = field=='cutoff'
                a,b = ('mass_lower','mass_upper') if direct else ('cutoff_lower','cutoff_upper')
                factor=100 if direct else 1
                lower=np.array([r[a]*factor for r in rows])
                upper=np.array([r[b]*factor for r in rows])
                # Mark measured grid points. Discrete threshold crossings can jump.
                ax.plot(x,lower,'.',color=shade,ms=3.8,label=f"n={rows[0]['n']}")
                if np.any(upper-lower>1e-12):
                    ax.vlines(x,lower,upper,lw=1,alpha=.65,color=shade)
                ax.set_title(f"Similarity ≥ {value:g}" if direct else f"Cover at least {value:.0%} of draws")
                ax.set_ylabel('Channel probability (%)' if direct else 'Largest similarity cutoff')
                if not direct: ax.set_yscale('log')
                ax.set_xlabel('Physical X-error rate (%)')
                ax.grid(alpha=.2)
        axes[0,0].legend(ncols=2,fontsize=8)
        fig.suptitle(title + ' under independent X errors', fontsize=15)
        fig.savefig(out/f'{slug}-slices.png',dpi=160)
        plt.close(fig)
    # At a fixed rate all size curves can sit on top of one another.
    # Put code size on a separate axis to expose which probability level jumps.
    from matplotlib.colors import BoundaryNorm, ListedColormap
    from matplotlib.patches import Patch
    rates=[.005,.01,.02,.03,.04,.05,.06,.07,.08,.09,.10,.11,.12,.14]
    order=sorted({r['code'] for r in quantiles},
                 key=lambda c:(next(i for i,(_,prefix,_) in enumerate(groups) if c.startswith(prefix)),
                               next(r['n'] for r in quantiles if r['code']==c)))
    palette=['#184f63','#389a99','#e3bd69','#bc7554','#ededed']
    cmap=ListedColormap(palette)
    norm=BoundaryNorm(np.arange(-.5,5),cmap.N)
    fig,axes=plt.subplots(1,2,figsize=(13,6.7),layout='constrained')
    for ax,target in zip(axes,[.5,.9],strict=True):
        cells=np.full((len(order),len(rates)),np.nan)
        uncertain=[]
        for row in quantiles:
            if row['target_mass']!=target or row['p'] not in rates:
                continue
            i,j=order.index(row['code']),rates.index(row['p'])
            q=row['p']/(1-row['p'])
            a,b=row['confidence_lower'],row['confidence_upper']
            if a!=b:
                cells[i,j]=4
                uncertain.append((i,j,round(math.log(b)/math.log(q)),round(math.log(a)/math.log(q))))
            else:
                cells[i,j]=round(math.log(a)/math.log(q))/2
        ax.imshow(cells,cmap=cmap,norm=norm,aspect='auto',interpolation='nearest')
        for i,j,u,v in uncertain:
            ax.text(j,i,f'{u}–{v}',ha='center',va='center',fontsize=6,color='#373739')
        ax.set_title(f'Cover at least {target:.0%} of draws')
        ax.set_xticks(range(len(rates)),[f'{p*100:g}' for p in rates],rotation=45)
        labels=[c.replace('toric','Toric d=').replace('bb','BB n=').replace('hgp15','HGP n=450').replace('hgp7','HGP n=98').replace('hgp3','HGP n=18') for c in order]
        ax.set_yticks(range(len(order)),labels)
        ax.set_xlabel('Physical X-error rate (%)')
        for h in [7.5,12.5]: ax.axhline(h,color='white',lw=2)
    axes[1].legend(handles=[Patch(color=col,label=lab) for col,lab in zip(palette,
                    ['1 (tie)','q²','q⁴','q⁶','Gap range'],strict=True)],
                    loc='upper center',bbox_to_anchor=(.5,-.11),ncols=5,fontsize=8)
    fig.suptitle('Largest posterior similarity cutoff at fixed coverage · q = p/(1−p)')
    fig.savefig(out/'inverse-by-size.png',dpi=160)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(9,4),layout='constrained')
    for p in [.02,.04,.06,.09,.12]:
        rows=sorted([r for r in slices if r['code'].startswith('toric') and r['p']==p and r['cutoff']==1.],key=lambda r:r['n'])
        d=np.array([int(r['code'][5:]) for r in rows])
        y=np.array([r['mass_lower'] for r in rows])
        lo=np.array([r['confidence_lower'] for r in rows])
        hi=np.array([r['confidence_upper'] for r in rows])
        axes[0].errorbar(d,y*100,yerr=np.maximum(0,np.array([y-lo,hi-y])*100),marker='o',ms=3,lw=1,label=f'p={p:.0%}')
        rr=sorted([r for r in risks if r['code'].startswith('toric') and r['p']==p],key=lambda r:r['n'])
        axes[1].errorbar(d,[r['ideal_logical_error']*100 for r in rr],
                         yerr=[196*r['standard_error'] for r in rr],marker='o',ms=3,lw=1)
    for ax,name in zip(axes,['Exact-tie channel mass (%)','Ideal logical block error (%)'],strict=True):
        ax.set_xlabel('Periodic surface distance'); ax.set_ylabel(name); ax.grid(alpha=.2)
    axes[0].legend(fontsize=8)
    fig.savefig(out/'surface-size-and-risk.png',dpi=160)
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('results/degeneracy-size'))
    args=parser.parse_args()
    plot(args.output,*summarize(args.output))
