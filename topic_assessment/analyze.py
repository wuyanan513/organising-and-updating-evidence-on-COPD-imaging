"""Study topic rating statistics from unlinked, dimension-level rating counts."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from statistics import median


def score(text):
    return None if text == 'U' else int(text)


def summarize(counts, dimension):
    paired = {(a,b):n for (a,b),n in counts.items() if a is not None and b is not None}
    n = sum(paired.values())
    a_dist, b_dist = Counter(), Counter()
    all_a = Counter()
    all_b = Counter()
    for (a,b), freq in counts.items():
        if a is not None:
            all_a[a] += freq
        if b is not None:
            all_b[b] += freq
    for (a,b),freq in paired.items():
        a_dist[a] += freq
        b_dist[b] += freq
    out = {'rated_pairs': n, 'exact': sum(k for (a,b),k in paired.items() if a == b),
           'median_a': median(all_a.elements()), 'median_b': median(all_b.elements()),
           'mean_within_pair_rating': sum((a+b)*v/2 for (a,b),v in paired.items())/n}
    if dimension != 'confidence':
        def cost(a, b):
            return int(a != b) if dimension == 'plausible_gap' else (a-b)**2
        observed = sum(cost(a,b)*v for (a,b),v in paired.items())/n
        expected = sum(cost(a,b)*x*y for a,x in a_dist.items() for b,y in b_dist.items())/n**2
        out['kappa'] = 1 - observed/expected if expected else None
    if dimension == 'plausible_gap':
        out['both_yes'] = paired.get((1,1),0)
    return out


def analyze(file):
    result = defaultdict(dict)
    with Path(file).open(encoding='utf-8',newline='') as f:
        for row in csv.DictReader(f):
            key = (row['population'], row['dimension'])
            pair = (score(row['reviewer_a']), score(row['reviewer_b']))
            if pair in result[key]: raise ValueError('Duplicate count cell')
            result[key][pair] = int(row['count'])
    return {f'{pop}/{dim}': summarize(counts, dim) for (pop,dim),counts in result.items()}


if __name__ == '__main__':
    print(json.dumps(analyze(Path(__file__).with_name('rating_frequencies.csv')),indent=2))
