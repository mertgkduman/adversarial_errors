"""Look up arbitrary inclusive similarity cutoffs or required coverage at one physical rate."""
import argparse
import csv
import json
from pathlib import Path


def query(table, code, p, cutoff=None, coverage=None):
    with table.open() as stream:
        rows = [r for r in csv.DictReader(stream) if r['code']==code and float(r['p'])==p]
    if not rows:
        raise ValueError('No measured code/rate cell in coverage.csv')
    if cutoff is not None:
        if not 0<=cutoff<=1:
            raise ValueError('cutoff must be in [0,1]')
        row = [r for r in rows if float(r['similarity_cutoff'])>=cutoff][-1]
        return dict(requested_cutoff=cutoff, **row)
    if not 0<coverage<=1:
        raise ValueError('coverage must be in (0,1]')
    def inverse(field):
        return float(next(r['similarity_cutoff'] for r in rows if float(r[field])>=coverage))
    return dict(code=code,p=p,requested_coverage=coverage,cutoff_lower=inverse('mass_lower'),
                cutoff_upper=inverse('mass_upper'),confidence_lower=inverse('confidence_lower'),
                confidence_upper=inverse('confidence_upper'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code')
    parser.add_argument('p',type=float)
    parser.add_argument('--table',type=Path,default=Path('results/degeneracy-size/coverage.csv'))
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--cutoff',type=float)
    group.add_argument('--coverage',type=float)
    args=parser.parse_args()
    print(json.dumps(query(args.table,args.code,args.p,args.cutoff,args.coverage), indent=2))
