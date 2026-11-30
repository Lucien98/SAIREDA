# SAIREDA counterexample and scope

The unmodified SAIREDA compiler emitted a 64-bit negation circuit with an input-dependent single-probe observation when the mask ports are held constant for one evaluation. The paper also contains a probe-counting error in the proof of Theorem 3. These findings concern different gadget configurations. The security of the 2,169-bit AES allocation remains unresolved.

## A counterexample in generated Verilog

The input to one compiler invocation was the public Bristol Fashion `neg64` circuit translated gate for gate to FIRRTL. SAIREDA inserted 62 DOM multipliers and 62 refresh gadgets with second-order DoubleSNI masking. The optimized run used strict clustering with `rule=sni` and `uniqueRand=non`. [Compiler run](https://github.com/Lucien98/SAIREDA/actions/runs/46261224566) · [Bristol Fashion benchmarks](https://nigelsmart.github.io/MPC-Circuits/)

For each fixed input word, sample its three-share Boolean encoding uniformly. Sample each named random port independently once and hold all input shares and random ports until the registers settle. A glitch-extended probe observes the primary inputs and preceding register outputs in its combinational fan-in. Two independent calculations on the generated RTL gave the following exact laws for one fixed probe. The columns use the same outcome ordering for both words.

| Input | A | B | C | D |
|---|---:|---:|---:|---:|
| 0 | 1/4 | 1/4 | 1/4 | 1/4 |
| 1 | 1/2 | 1/2 | 0 | 0 |

The total variation distance is 1/2. This violates second-order probing security under the stated schedule because one probe is within the budget. Across five tested input words, five of 933 maximal single-probe observations changed in the optimized file. The fresh-per-gadget control had zero such changes. The two builds used 53 and 372 random ports, respectively.

| Emitted file | SHA-256 |
|---|---|
| `neg64_sni.v` | `f463f5260c887891cd7bd071690a844c16ac0c37f66e6652ce8b482c64d14a76` |
| `neg64_std.v` | `0e3e13b2a72bc80e272659a2ba3b5dac5406ad827fafa01aaf7cfb0b71ac4cd1` |

With the data sharing held fixed and independent random values supplied every clock, all four outcomes occurred for both inputs. A separate exhaustive arithmetic check under that schedule found that bit 2 of the recombined result was wrong with probability 3/8 for either input in both builds. A relevant implementation difference is visible in Algorithm 1, line 16. The paper registers the diagonal product and the masked cross-products before summing them. The emitted multiplier feeds the current diagonal product into the sum alongside registered cross-products. [Algorithm 1, p. 197](https://d-nb.info/1279843578/34#page=10) · [DOM multiplier source](https://github.com/Lucien98/SAIREDA/blob/f29af69b30309db669c70014ed70e4938c51c71e/src/Transforms/GadgetInsertion/StrongNonInterference.cpp#L417-L465)

## The probe budget in Theorem 3

Definition 4 allows up to *t₂* probes on **each** shared output and *t₁* internal probes, with *t₁ + t₂ ≤ t*. Theorem 3 uses this multiple-output definition for relaxed clustering with gadget-unique randomness. In Case II the proof takes one output probe on each of two different gadgets, then bounds the remaining internal probes by *t − 2*. At *t = 2*, Definition 4 permits *t₁ = t₂ = 1*. The two output probes can coexist with one internal probe. The argument therefore leaves the claimed simulation step unjustified for a permitted probe set. Deciding the truth of the theorem requires an argument about the actual joint distribution for all permitted observations. The [earlier probability example](check_joint_independence.py) illustrates why pairwise independence alone is insufficient. [Definition 4, p. 192](https://d-nb.info/1279843578/34#page=5) · [Theorem 3, Case II, p. 201](https://d-nb.info/1279843578/34#page=14)

## What the 2,169-bit AES result establishes

Table 4 reports the following whole-circuit randomness counts for unrolled AES-128 with Canright S-boxes, excluding the key schedule. Both rows use second-order DoubleSNI.

| Clustering | Standard allocation | Optimized allocation |
|---|---:|---:|
| Strict | 38,400 | **2,169** |
| Relaxed | 38,400 | 25,612 |

Section 4.3 conditions the DoubleSNI PINI guarantee on relaxed clustering with gadget-unique randomness. The 2,169-bit entry appears in the strict row of a column headed “PINI – DoubleSNI.” Section 3.1 gives a conditional argument for preserving probing security under strict clustering, including the structural requirements of Definition 11. Table 4 reports a resource count. Establishing either a probing failure or a security guarantee for this particular AES allocation requires checking the allocation and its applicable hypotheses. The upstream repository provides the unmasked full Canright FIRRTL. We have not verified a corresponding masked netlist or a cluster membership list that reproduces the 2,169-bit entry. [Paper, §§3.1 and 4.3, Tables 3 and 4](https://d-nb.info/1279843578/34) · [Full Canright AES input](https://github.com/Lucien98/SAIREDA/blob/f29af69b30309db669c70014ed70e4938c51c71e/designs/AesFullCanright.lo.fir)

**At least one cluster spans three S-box instances if the reported allocation follows the published assignment rule.** Table 3 gives 80 DOM gadgets per Canright S-box. There are 160 instances, hence 12,800 gadgets in all, consistent with 38,400 fresh bits at three per gadget. For a cluster of *g* gadgets using *r* distinct mask labels, each gadget uses three different unordered pairs of labels. Definition 12 permits each pair in at most one gadget, so

```math
3g \leq \binom{r}{2}.
```

The allocator uses disjoint mask pools for different clusters. Across the whole circuit, some cluster must therefore have *g/r* at least 12,800/2,169, approximately 5.901. For *r ≤ 36*, the pair bound gives *g/r ≤ (r − 1)/6 ≤ 35/6*, below that average. This cluster must have at least 37 labels and at least ⌈37 × 12,800/2,169⌉ = **219 gadgets**. Two S-boxes contain only 160 gadgets. This proves reuse extends beyond an isolated S-box under these assumptions. A single AES round already contains 16 S-boxes, so this bound alone leaves the question of reuse across rounds open. [Definition 12, p. 196](https://d-nb.info/1279843578/34#page=9) · [Compiler allocation of disjoint mask pools](https://github.com/Lucien98/SAIREDA/blob/f29af69b30309db669c70014ed70e4938c51c71e/src/Transforms/OptimizeRandomness/Pass.cpp#L223-L250)
