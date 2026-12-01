"""Verify a cross-round mask bound for the largest cluster in the oldserver AES run."""
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def mask_triples(source_path):
    source = source_path.read_text()
    first = source.index("    bool findAssignmentSni(")
    last = source.index("    /// A wrapper function for sniDistributionHeuristic", first)
    allocator = source[first:last]
    digest = sha256(allocator.encode()).hexdigest()
    if digest != "bebd6a5944dcef94c26f5c241430c64f865e3366a0c3341dcd5d076b761b95e0":
        raise ValueError("Expected the pinned historical mask assignment functions")

    # Only LLVM's progress stream needs an adapter. The allocation code is verbatim.
    headers = """#include <algorithm>
#include <iostream>
#include <set>
#include <vector>
namespace llvm { std::ostream &errs() { return std::cerr; } }
"""
    wrapper = r"""
int main() {
    std::vector<std::vector<unsigned>> assignment;
    sniDistributionHeuristic(1332, 3, &assignment);
    for (const auto &row : assignment)
        std::cout << row.at(0) << ' ' << row.at(1) << ' ' << row.at(2) << '\n';
}
"""
    with TemporaryDirectory() as directory:
        root = Path(directory)
        cpp, binary = root / "allocator.cpp", root / "allocator"
        cpp.write_text(headers + allocator + wrapper)
        subprocess.run(["c++", "-std=c++17", "-O2", cpp, "-o", binary], check=True)
        result = subprocess.run([binary], check=True, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True)
    return [tuple(map(int, line.split())) for line in result.stdout.splitlines()]


def main(source_path):
    triples = mask_triples(source_path)
    assert len(triples) == 1332
    assert all(len(set(t)) == 3 for t in triples)
    pairs = {tuple(sorted(pair)) for t in triples for pair in combinations(t, 2)}
    assert len(pairs) == 3 * len(triples)
    labels = set().union(*triples)
    assert len(labels) == 101

    def minimum_labels(gadgets):
        return next(r for r in range(len(labels) + 1) if comb(r, 2) >= 3 * gadgets)

    # The most represented round contributes at least ceil(1332/10) gadgets
    # and at most the whole-round capacity of 1280 gadgets.
    size = len(triples)
    lower = min(minimum_labels(g) + minimum_labels(size - g) - len(labels)
                for g in range((size + 9) // 10, 1280 + 1))
    assert lower == 6
    print("Gadgets in the largest observed cluster:", size)
    print("Distinct mask indices used by that cluster:", len(labels))
    print("Distinct unordered mask pairs:", len(pairs))
    print("Minimum mask indices shared across AES rounds in this cluster:", lower)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        Path(__file__).resolve().parents[1] /
        "src/Transforms/OptimizeRandomness/DistributeRandomness.cpp")
    main(path)
