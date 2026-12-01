# SAIREDA counterexample and scope

The unmodified SAIREDA compiler emitted a 64-bit negation circuit with an input-dependent single-probe observation when the mask ports are held constant for one evaluation. The paper also contains a probe-counting error in the proof of Theorem 3. These findings concern different gadget configurations. The security of the 2,169-bit AES allocation remains unresolved.

## Exact GF(4) equations from ePrint 2026/161

A small algebraic instance is available directly from Eq. (1) of [ePrint 2026/161](https://eprint.iacr.org/2026/161). For the field multiplication
[
M((a,b),(c,d))=(x,y)
]
over \(\mathbb F_2^2\), with \(a,c,x\) the least significant coordinates, the unmasked equations are
[
x=ad+bc+bd,\qquad y=ac+bc+ad.
]
Thus the source circuit needs only the four distinct Boolean products \(ad,bc,bd,ac\). The paper gives the following first-order DOM expansion:
[
\begin{aligned}
x'_0&=a_0d_0+b_0c_0+b_0d_0,\\
x'_1&=a_0d_1+b_0c_1+b_0d_1+r_0,\\
x'_2&=a_1d_0+b_1c_0+b_1d_0+r_0,\\
x'_3&=a_1d_1+b_1c_1+b_1d_1,\\
x_0&=x'_0+x'_1,\qquad x_1=x'_2+x'_3,
\end{aligned}
]
and
[
\begin{aligned}
y'_0&=a_0c_0+b_0c_0+a_0d_0,\\
y'_1&=a_0c_1+b_0c_1+a_0d_1+r_1,\\
y'_2&=a_1c_0+b_1c_0+a_1d_0+r_1,\\
y'_3&=a_1c_1+b_1c_1+a_1d_1,\\
y_0&=y'_0+y'_1,\qquad y_1=y'_2+y'_3.
\end{aligned}
]

The paper states that if \(x\) and \(y\) are combined by a following nonlinear operation without first registering the compressed output shares, a probe on a cross-domain product can expose a set containing \(\{x'_0,y'_3\}\). For this pair the dependence can be written exactly, rather than only described qualitatively. Let
[
X=x'_0=a_0d_0+b_0c_0+b_0d_0,\qquad
Y=y'_3=a_1c_1+b_1c_1+a_1d_1,
]
where \(a_1=a+a_0\), \(b_1=b+b_0\), \(c_1=c+c_0\), and \(d_1=d+d_0\), and \(a_0,b_0,c_0,d_0\) are independent uniform bits. Then, in outcome order \((00,01,10,11)\),
[
\Pr[(X,Y)=\cdot]=
\begin{cases}
(7,3,3,3)/16,&ac+bd=0,\\
(5,5,5,1)/16,&ac+bd=1.
\end{cases}
]
In particular,
[
\Pr[X=1,Y=1]=
\begin{cases}
3/16,&ac+bd=0,\\
1/16,&ac+bd=1,
\end{cases}
]
so the two laws have total variation distance \(1/4\). Equivalently,
[
\mathbb E[(-1)^{X+Y}]=\frac{(-1)^{ac+bd}}{4}.
]
This identity follows by expanding
[
X+Y=(ac+bc+ad)
 +(a_0c_0+a_0(c+d)+c_0(a+b))
 +(b_0d_0+b_0c+d_0a)
]
and using
[
\mathbb E_{u,v}[(-1)^{uv+\alpha u+\beta v}]
=\frac{(-1)^{\alpha\beta}}2.
]
The exhaustive 16-mask check is in [`check_gf4_2026_161.py`](check_gf4_2026_161.py).

To test the same algebraic structure through SAIREDA rather than a hand-written masked circuit, we supplied
[
x=ad+bc+bd,\qquad y=ac+bc+ad,\qquad z=xy
]
as a five-AND FIRRTL circuit. The unmodified historical compiler generated second-order DoubleSNI RTL in [run 46362981881](https://github.com/Lucien98/SAIREDA/actions/runs/46362981881). It inserted five multiplication gadgets and five refresh gadgets. The standard allocation used 30 random inputs; strict SNI allocation used 21, with five clusters and a largest cluster of four gadgets. The emitted files have SHA-256
[
\texttt{GF4MulThenAnd\_std.v}:\ 
\texttt{759889f47b9639c0de0df133994c6071d77a2264540a17dd7d7953ceb853dd89},
]
[
\texttt{GF4MulThenAnd\_sni.v}:\ 
\texttt{910c59d1d883fbd40106ef31c3f823733d5d9493362566046b75105603182bb9}.
]
This is a direct SAIREDA reproduction of the exact GF(4) composition, but the first-order DOM law above is not automatically a counterexample to the generated second-order circuit: SAIREDA changes the sharing order and inserts refresh gadgets.

We therefore checked the generated strict-SNI RTL directly under the same settled, fixed-random-port schedule used for the generated-Verilog analysis below. The circuit has 60 registers. For each register input, take the maximal glitch-extended observation consisting of the stable primary inputs and preceding register outputs in its combinational fan-in. A probe on an internal wire of that cone reveals no more than this maximal observation. We compared the exact distributions of all 60 single maximal observations and all \(\binom{60}{2}=1770\) unions of two maximal observations, for all 16 values of \((a,b,c,d)\). A reduced ordered Boolean decision diagram calculation found every distribution identical across all 16 secret values. The same symbolic calculation proves that
[
z_0+z_1+z_2=(ad+bc+bd)(ac+bc+ad)
]
for every one of the \(2^{29}\) assignments to the eight independent sharing bits and 21 random inputs, for each secret.

**Conclusion for this instance:** the exact GF(4) construction is a useful small validation case, but it is **not** a SAIREDA counterexample under this schedule and observation model. The first-order failure from ePrint 2026/161 and the generated second-order SAIREDA circuit must not be conflated. A counterexample to SAIREDA must therefore exploit a different composition or a different permitted clock/randomness schedule.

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

### The full Canright input forces reuse across rounds under strict clustering

The [source checker](check_canright_round_bound.py) follows the 1,280 S-box input connections to their round states in the pinned full Canright FIRRTL. It applies the compiler's OR decomposition and right-operand refresh placement, then traces paths in the simplified computation graph of Definition 9. In **each of the 160 S-boxes**, it finds a source reaching 42 distinct DOM gadgets without passing through another SNI gadget. Definition 11(1) therefore places those 42 gadgets in separate strict clusters. Run the structural check from the repository root with `python3 research/check_canright_round_bound.py designs/AesFullCanright.lo.fir`. [Definition 11 and Definition 12](https://d-nb.info/1279843578/34#page=8)

Select those 42 gadgets in each of the 16 S-boxes of a round, giving 672 selected gadgets. For any one cluster, let *g* be its number of selected gadgets in that round and *r* the number of different mask labels they actually use. Then *g ≤ 16*, and Definition 12 gives *3g ≤ r(r − 1)/2*. If *r ≤ 10*, the second inequality gives *g ≤ 3r/2*. If *r ≥ 11*, the first gives the same bound. Summing over the disjoint cluster pools yields at least **448 distinct labels per round**.

Count a mask label once in each round that uses it. The ten rounds require at least 4,480 such occurrences. With 2,169 distinct labels in total, each label used in multiple rounds can contribute at most nine occurrences beyond its first, so **at least 257 distinct mask labels must occur in multiple rounds**. Furthermore, if only *k* labels occur in three or more rounds, the occurrence count is at most *2 × 2,169 + 8k*. Thus **at least 18 labels must occur in three or more rounds**. These lower bounds assume the Table 4 total applies to this gadget placement and that the allocator respects both strict clustering and the published pair rule. A secrecy verdict requires the actual joint probe distributions.
