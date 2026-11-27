"""Count every matching and every syndrome weight spectrum on the open 5x5-vertex grid."""
import json
from pathlib import Path
import numpy as np
from numba import njit
from toric_forbidden_patch import feasible_prefixes
from size_channel import RATES


@njit
def match(available, syndrome, neighbors, labels, counts):
    if not available:
        counts[syndrome] += 1
        return
    i = 0
    while not available & (1 << i):
        i += 1
    rest = available ^ (1 << i)
    match(rest, syndrome, neighbors, labels, counts)
    for j in neighbors[i]:
        if j >= 0 and rest & (1 << j):
            match(rest ^ (1 << j), syndrome ^ labels[i,j], neighbors, labels, counts)


def main():
    neighbors = np.full((25, 2), -1, np.int32)
    labels = np.zeros((25, 25), np.int32)
    edges = []
    for i in range(25):
        y,x = divmod(i,5)
        for side,j in enumerate([i+1,i+5]):
            if (side==0 and x==4) or (side==1 and y==4):
                continue
            neighbors[i,side] = j
            faces = [(y,x),(y-1,x)] if not side else [(y,x),(y,x-1)]
            labels[i,j] = sum(1 << (4*r+c) for r,c in faces if 0<=r<4 and 0<=c<4)
            edges.append(labels[i,j])
    hits = np.zeros(1 << 16, np.int64)
    match((1 << 25)-1,0,neighbors,labels,hits)
    forbidden = np.flatnonzero(hits==0)
    counts = np.zeros((1 << 16,41), np.int64)
    counts[0,0] = 1
    cells = np.arange(len(counts))
    for i, label in enumerate(edges):
        counts[:,1:i+2] += counts[cells ^ label,:i+1]
    assert np.all(counts.sum(axis=1)==1<<24)
    bands = [2,7,14,4]
    prefix = feasible_prefixes(5,bands)
    assert prefix[-1]==0 and sum(b << (4*y) for y,b in enumerate(bands)) in forbidden
    selected = counts[forbidden].sum(axis=0)
    probabilities = {p: float(selected @ (p**np.arange(41)*(1-p)**np.arange(40,-1,-1))) for p in RATES}
    data = dict(width=5, height=5, edges=40, matchings=int(hits.sum()),
                impossible_masks=forbidden.tolist(), example_rows=bands, example_prefix_counts=prefix,
                weight_counts=selected.tolist(), local_event_probability=probabilities)
    Path('results/degeneracy-size/patch-certificate.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__ == '__main__':
    main()
