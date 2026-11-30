"""Paired intervention study with one ambiguous and one clean module."""
import itertools
import numpy as np
from adversarial_errors.codes import surface_code, bb_code
from phase_interventions import run


def items():
    for name,code in [('toric5',surface_code(5)),('bb72',bb_code(72)),('bb144',bb_code(144))]:
        hits=(code.hz.astype(int)@code.hx.T)>0
        pair=next((i,j) for i in range(len(hits)) for j in range(i+1,len(hits))
                  if not np.any(hits[i]&hits[j]))
        groups=[np.flatnonzero(code.hz[i]) for i in pair]
        supp=np.concatenate(groups)
        matrix=code.hx[:,supp];matrix=matrix[matrix.any(axis=1)]
        w=len(groups[0])
        for half in itertools.combinations(range(w),w//2):
            e=np.zeros(2*w,np.uint8);e[list(half)]=1
            yield name,code,0,supp,matrix,e


def main():
    run(items(),'mixed-config.json','mixed-cases.jsonl.gz',mixed=True)


if __name__=='__main__':main()
