"""Reader accuracy on fixed tasks, from sequence-stratified counts.

Uses standard-library integer arithmetic. Each task dimension is analyzed
separately. Never join the score frequencies across dimensions as if they
belonged to identifiable readers.
"""
import csv
import json
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path


def convolve(left, right):
    result = Counter()
    for x, n in left.items():
        for y, m in right.items():
            result[x + y] += n * m
    return result


def bootstrap_distribution(differences):
    """Exact distribution of a sum of ten within-sequence resampled scores."""
    totals = Counter({0: 1})
    for _ in range(sum(differences.values())):
        totals = convolve(totals, differences)
    return totals


def period_contrast_distribution(period_scores):
    """Select ten of the twenty readers in a block to receive graph first."""
    assert sum(period_scores.values()) == 20
    ways = {(0, 0): 1}
    for score, count in period_scores.items():
        expanded = Counter()
        for (used, total), weight in ways.items():
            for added in range(min(count, 10 - used) + 1):
                expanded[used + added, total + added * score] += weight * comb(count, added)
        ways = expanded
    observed_sum = sum(score * n for score, n in period_scores.items())
    result = Counter({2 * total - observed_sum: n for (used, total), n in ways.items() if used == 10})
    assert sum(result.values()) == comb(20, 10)
    return result


def quantile(distribution, p):
    running = 0
    for score in sorted(distribution):
        running += distribution[score]
        if running >= p * sum(distribution.values()):
            return score


def summarize(rows, denominator, primary):
    g = sum(a * n for _, a, _, n in rows)
    t = sum(b * n for _, _, b, n in rows)
    grouped = {}
    for seq, a, b, n in rows:
        grouped.setdefault(seq, Counter())[a - b] += n
    assert set(grouped) == {'S1', 'S2', 'S3', 'S4'}
    assert all(sum(v.values()) == 10 for v in grouped.values())
    total = 40 * denominator
    boot = Counter({0: 1})
    for counts in grouped.values():
        boot = convolve(boot, bootstrap_distribution(counts))
    ci = [100 * quantile(boot, fraction) / total for fraction in (Fraction(1,40), Fraction(39,40))]
    res = {'graph_correct': g, 'table_correct': t, 'trials_per_interface': total,
           'difference_pp': (g - t) * 100 / total, 'exact_bootstrap_percentiles_pp': ci}
    if primary:
        blocks = []
        for table_first, graph_first in [('S1', 'S2'), ('S3', 'S4')]:
            block = Counter(grouped[graph_first])
            for score, n in grouped[table_first].items():
                block[-score] += n
            blocks.append(period_contrast_distribution(block))
        dist = convolve(*blocks)
        extreme = sum(n for score, n in dist.items() if abs(score) >= abs(g-t))
        res['enumerated_randomization_p'] = extreme / sum(dist.values())
    return res


def analyze(file):
    with Path(file).open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    results = {}
    for task, den in [('support',4), ('change',4), ('source',2)]:
        selected = [(r['sequence'], int(r['graph_correct']), int(r['table_correct']), int(r['frequency']))
                    for r in rows if r['task'] == task]
        assert all(0 <= a <= den and 0 <= b <= den and n > 0 for _, a, b, n in selected)
        results[task] = summarize(selected, den, task != 'source')
    first, second = sorted(['support','change'], key=lambda k: results[k]['enumerated_randomization_p'])
    adjusted = min(1.0, 2 * results[first]['enumerated_randomization_p'])
    results[first]['enumerated_holm_p'] = adjusted
    results[second]['enumerated_holm_p'] = max(adjusted, results[second]['enumerated_randomization_p'])
    return results


if __name__ == '__main__':
    print(json.dumps(analyze(Path(__file__).with_name('paired_score_frequencies.csv')), indent=2))
