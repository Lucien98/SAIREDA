#!/usr/bin/env python3
"""Exact 16-mask check for the GF(4) DOM equations in ePrint 2026/161, Eq. (1).

For each secret (a,b,c,d), enumerate all first-order Boolean sharings
a=a0+a1, b=b0+b1, c=c0+c1, d=d0+d1 and record
X = x'_0 = a0*d0 + b0*c0 + b0*d0
Y = y'_3 = a1*c1 + b1*c1 + a1*d1.
All operations are in F_2.
"""

from collections import Counter


OUTCOMES = ((0, 0), (0, 1), (1, 0), (1, 1))


def distribution(a, b, c, d):
    counts = Counter()
    for a0 in (0, 1):
        for b0 in (0, 1):
            for c0 in (0, 1):
                for d0 in (0, 1):
                    a1 = a ^ a0
                    b1 = b ^ b0
                    c1 = c ^ c0
                    d1 = d ^ d0

                    X = (a0 & d0) ^ (b0 & c0) ^ (b0 & d0)
                    Y = (a1 & c1) ^ (b1 & c1) ^ (a1 & d1)
                    counts[(X, Y)] += 1
    return tuple(counts[o] for o in OUTCOMES)


expected = {
    0: (7, 3, 3, 3),
    1: (5, 5, 5, 1),
}

for a in (0, 1):
    for b in (0, 1):
        for c in (0, 1):
            for d in (0, 1):
                h = (a & c) ^ (b & d)
                got = distribution(a, b, c, d)
                assert got == expected[h], ((a, b, c, d), h, got)

print("outcome order:", OUTCOMES)
print("ac + bd = 0:", expected[0], "/ 16")
print("ac + bd = 1:", expected[1], "/ 16")
print("P[X=1,Y=1] = 3/16 when ac+bd=0, and 1/16 when ac+bd=1.")
print("E[(-1)^(X+Y)] = (-1)^(ac+bd)/4.")
