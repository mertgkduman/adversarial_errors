"""Certify plaquette syndromes on an open square patch incompatible with any vertex matching."""
import argparse
import random


def feasible_prefixes(width, bands):
    full = (1 << width) - 1
    edges = full >> 1
    # State (horizontal bonds in row, downward vertical bonds).
    states = {(h, v) for h in range(edges+1) if not h & (h << 1)
              for v in range(full+1) if not v & (h | h << 1)}
    counts = [len(states)]
    for syndrome in bands:
        assert 0 <= syndrome <= edges
        following = set()
        for old, above in states:
            horiz = syndrome ^ old ^ ((above ^ (above >> 1)) & edges)
            occupied = horiz | (horiz << 1)
            if horiz & (horiz << 1) or occupied & above:
                continue
            free = full ^ (occupied | above)
            down = free
            while True:
                following.add((horiz, down))
                if not down:
                    break
                down = (down-1) & free
        states = following
        counts.append(len(states))
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width', type=int, default=5)
    parser.add_argument('--height', type=int, default=6)
    parser.add_argument('--trials', type=int, default=20000)
    parser.add_argument('--bands', nargs='+', type=int)
    args = parser.parse_args()
    if args.bands:
        print(feasible_prefixes(args.width, args.bands))
    else:
        rng = random.Random(261127)
        for _ in range(args.trials):
            bands = [rng.randrange(1 << (args.width-1)) for _ in range(args.height-1)]
            counts = feasible_prefixes(args.width, bands)
            if counts[-1] == 0:
                print(args.width, bands, counts)
                break
