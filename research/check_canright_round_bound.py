"""Verify aggregate round bounds on the pinned, unmasked Canright AES FIRRTL."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path
import re
import sys


def measure(path):
    raw = path.read_bytes()
    expected = "d9ea5c42698a60ba74b1fdeeffc039e96e23e4aa7a61e6ba46529b7cc148eab2"
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Expected the full Canright AES input from upstream f29af69b")
    drivers = {}
    boxes = {}
    round_inputs = defaultdict(set)
    for line in raw.decode().splitlines():
        stmt = line.partition(" @")[0].strip()
        if stmt.startswith("node "):
            name, rhs = stmt[5:].split(" = ")
        elif " <= " in stmt:
            name, rhs = stmt.split(" <= ")
        else:
            continue
        if name in drivers:
            raise ValueError("Multiple drivers for " + name)
        gate = re.fullmatch(r"(and|or|not|xor)\((\w+)(?:, (\w+))?\)", rhs)
        if gate:
            op, a, b = gate.groups()
            drivers[name] = (op, (a, b) if b else (a,))
            if op in ("and", "or"):
                instance = re.match(r"Sbox_canright(?:_(\d+))?_", name)
                assert instance
                boxes[name] = int(instance[1] or 0)
        else:
            assert re.fullmatch(r"\w+", rhs)
            drivers[name] = ("alias", (rhs,))
        port = re.fullmatch(r"Sbox_canright(?:_(\d+))?_io_i(\d)", name)
        if port:
            box = int(port[1] or 0)
            state = re.fullmatch(r"state_(\d+)_(\d+)", rhs)
            assert state and int(state[1]) == box // 16
            round_inputs[box].add(int(port[2]))
    assert Counter(boxes.values()) == {i: 40 for i in range(160)}
    assert all(round_inputs[i] == set(range(8)) for i in range(160))

    @cache
    def sources(name):
        if name in boxes:
            return frozenset({("multiply", name)})
        if name not in drivers:
            return frozenset({("primary", name)})
        op, args = drivers[name]
        assert op in ("alias", "not", "xor")
        return frozenset().union(*(sources(arg) for arg in args))

    # A right-operand refresh and a DOM multiplication replace each AND.
    # The XAG rewrite of OR complements both operands and the result, which
    # preserves source reachability. Cut paths at each SNI gadget output.
    by_box = defaultdict(Counter)
    for name, box in boxes.items():
        left, right = drivers[name][1]
        by_box[box].update(sources(right))
        by_box[box].update(sources(left) | {("refresh", name)})
    largest = [max(by_box[box].values()) for box in range(160)]
    assert Counter(largest) == {42: 160}

    # In one cluster at most 16 members can come from the selected sets,
    # one per S-box. For r <= 10 use 3g <= r(r-1)/2. For r >= 11 use g <= 16.
    for labels in range(1, 12):
        capacity = min(16, labels * (labels - 1) // 6)
        assert 2 * capacity <= 3 * labels
    per_round = (2 * 16 * min(largest) + 2) // 3
    mask_ports = 2169
    cross_round = (10 * per_round - mask_ports + 8) // 9
    print("S-boxes checked:", len(largest))
    print("Common-source gadget count per S-box:", min(largest))
    print("Minimum distinct mask labels per round under strict assignment:", per_round)
    print("Minimum labels used in multiple rounds at 2169 total:", cross_round)


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
