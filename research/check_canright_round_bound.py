"""Verify aggregate round bounds on the pinned, unmasked Canright AES FIRRTL."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path
import re
import sys


def measure(path):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    inputs = {
        "d9ea5c42698a60ba74b1fdeeffc039e96e23e4aa7a61e6ba46529b7cc148eab2": ("full", "original"),
        "16cf8b09f8389646a463b33bffd679acd46b11eeebce9001ef4eff569a3fcf5c": ("full", "ordered"),
        "d4192e912530d9e02e816cf53f60e1b5a03d74ae09e8498e85ee00350b3606ad": ("single", "original"),
        "a55fa0f2448bcf70dd1e853db3db1525d48b05119ba00f3513eab351c7d55437": ("single", "ordered"),
    }
    if digest not in inputs:
        raise ValueError("Expected a pinned Canright input or its verified topological ordering")
    design, ordering = inputs[digest]
    print("Canright input:", design, ordering)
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
                if design == "full":
                    assert instance
                boxes[name] = int(instance[1] or 0) if instance else 0
        else:
            assert re.fullmatch(r"\w+", rhs)
            drivers[name] = ("alias", (rhs,))
        port = re.fullmatch(r"Sbox_canright(?:_(\d+))?_io_i(\d)", name)
        if port:
            box = int(port[1] or 0)
            state = re.fullmatch(r"state_(\d+)_(\d+)", rhs)
            assert state and int(state[1]) == box // 16
            round_inputs[box].add(int(port[2]))
    box_count = 160 if design == "full" else 1
    assert Counter(boxes.values()) == {i: 40 for i in range(box_count)}
    if design == "full" and ordering == "original":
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
    if design == "single":
        counts = sorted(by_box[0][("primary", f"io_i{i}")] for i in range(8))
        assert counts == [17, 18, 19, 26, 31, 31, 36, 42]
        print("Gadgets reached by each primary input, sorted:", counts)
        print("Minimum strict clusters:", max(counts))
        print("Minimum mask labels in disjoint pools:", 3 * max(counts))
        return
    largest = [max(by_box[box].values()) for box in range(box_count)]
    assert Counter(largest) == {42: 160}

    # Record which distinct gadgets each upstream value reaches before the next
    # SNI cut. Definitions 9 and 11(1) make each such set pairwise incompatible.
    reached = defaultdict(set)
    forward = defaultdict(list)
    for name, (_, args) in drivers.items():
        for pos, arg in enumerate(args):
            forward[arg].append((name, pos))
    for name in boxes:
        a, b = drivers[name][1]
        for source in sources(a):
            reached[source].add(("multiply", name))
        for source in sources(b):
            reached[source].add(("refresh", name))

    def forward_gadgets(source):
        # Independent check, starting at the chosen source and walking forward.
        pending = [source]
        visited = {source}
        gadgets = set()
        while pending:
            current = pending.pop()
            for dest, pos in forward[current]:
                if dest in boxes:
                    gadgets.add(("multiply" if pos == 0 else "refresh", dest))
                elif dest not in visited:
                    visited.add(dest)
                    pending.append(dest)
        return gadgets

    selected = set()
    boundaries = Counter()
    for (kind, source), group in sorted(reached.items()):
        if kind != "multiply" or len(group) != 168 or selected & group:
            continue
        assert forward_gadgets(source) == group
        source_round = boxes[source] // 16
        dest_boxes = Counter(boxes[name] for _, name in group)
        assert len(dest_boxes) == 4 and set(dest_boxes.values()) == {42}
        assert all(box // 16 == source_round + 1 for box in dest_boxes)
        selected.update(group)
        boundaries[source_round] += 1
    assert boundaries == {rnd: 4 for rnd in range(9)}
    assert len(selected) == 36 * 168
    # For r <= 15 the pair bound gives g/r <= 14/6. For r >= 16,
    # g <= 36 gives g/r <= 36/16. Thus 3g <= 7r throughout.
    full_bound = (3 * len(selected) + 6) // 7
    print("Disjoint common-source groups of 168 gadgets:", sum(boundaries.values()))
    print("Selected gadgets in the full cipher:", len(selected))
    print("Whole-cipher minimum under strict rules:", full_bound)
    assert full_bound == 2592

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
    print("Round-only count at a hypothetical 2169 total (full bound takes precedence):", cross_round)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 check_canright_round_bound.py INPUT.fir [INPUT.fir ...]")
    for argument in sys.argv[1:]:
        measure(Path(argument))
