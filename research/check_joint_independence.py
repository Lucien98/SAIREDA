"""A finite probability counterexample to a pairwise-to-joint inference.

Reference context: IACR ePrint 2022/882. This is an abstract example,
not a verified counterexample to a named theorem or a SAIREDA netlist.

Three distinct two-element sets can intersect pairwise in at most one
symbol, yet the XORs of their elements need not be jointly independent.
"""

from collections import Counter
from itertools import combinations, product


def xor_distributions(sets):
    n = max(max(s) for s in sets) + 1
    return Counter(
        tuple(bits[a] ^ bits[b] for a, b in sets)
        for bits in product((0, 1), repeat=n)
    )


def check():
    cycle = ((0, 1), (1, 2), (2, 0))
    independent = ((0, 1), (2, 3), (4, 5))
    assert all(len(set(a) & set(b)) <= 1 for a, b in combinations(cycle, 2))
    hist = xor_distributions(cycle)
    control = xor_distributions(independent)
    assert hist == {(0, 0, 0): 2, (0, 1, 1): 2, (1, 0, 1): 2, (1, 1, 0): 2}
    for i, j in combinations(range(3), 2):
        marginal = Counter()
        for outcome, count in hist.items():
            marginal[(outcome[i], outcome[j])] += count
        assert marginal == dict.fromkeys(product((0, 1), repeat=2), 2)
    assert control == dict.fromkeys(product((0, 1), repeat=3), 8)
    print('Pairwise marginals: uniform')
    print('Cycle joint support:', len(hist), 'of 8')
    print('Independent control joint support:', len(control), 'of 8')


if __name__ == '__main__':
    check()
