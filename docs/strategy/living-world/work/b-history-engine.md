# Track B: history engine

What is left of the engine; its rules are in the [rules](../rules.md).
[Board](README.md#board)

## LW-B11: World fullness

- **Checked 2027-01-01:** right; `span` is still refused.
- **Direction:** fullness acts where people begin, as a setting of the start of population,
  not as a rule of its own
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first.
- **After:** nothing open.
- **Read:** `history/pipeline/people.py`, `capacity.py`; `Span` in
  `history/domain/scenario.py`; [scenario](../scenario.md).

The scenario's `span.population` (the world's people in the last year) and `span.age`
(the years settled before the first snapshot) are read and carried, and no rule uses
them: `application/build.py` refuses a scenario that sets either. The pass must settle:

- what a target population changes (the growth per century, the capacity, or both), how
  the value that reaches the target is found from the people rule alone, without
  whole builds, and what then stays fitted to Earth;
- how settlement runs for `age` years before the first snapshot, and what the first
  century then reads;
- what the
  [figures report](../../../../benchmarks/history_reference/README.md#the-figures-report)
  shows for a fuller and an emptier world against the default on the same seeds, and the
  gate.

It ends by completing this section and setting the status to `ready`.

## LW-B12: The potential solve

- **Checked 2027-01-01:** rewritten. The plan before kept the matrices and the iteration and
  left out a factorisation for its memory and its licence; the
  [development review](../../../research/reviews/2026-12-21-outcome-of-the-development-review.md#the-potential-solve)
  refuted both reasons.
- **After:** nothing open.
- **Read:** that section of the review; `pipeline/potential.py`; `pipeline/step.py`, where the
  potentials are solved.
- **Why:** two solves a century took 165 of 177 s over five centuries on 3.2M nodes.
  `potential()` builds its matrix on every call and starts from zero. Its bytes change with
  the processor kernel and the thread count, and the owner wants the same bytes on this machine
  across both (2026-12-20).
- **Build:** a factorisation made once per build and range, in compiled kernels of our own
  (`pipeline/sparse_ldl.py`), then one solve per century. The matrix is symmetric with every
  pivot at least 1, so no pivoting is needed; a nested-dissection ordering gives 44 million
  entries at 3.2M. Expected there: 0.5 s to order, 3 s to factor, 0.09 s a solve, 0.86 GiB
  for both factors.
- **Gate:** equal bytes across processor kernels, thread counts and compiler targets; a dense
  solve of small graphs as the oracle; the figures report (outputs change, so the
  `ALGORITHM` is bumped); the time and peak memory of a 3.2M history before and after, in the
  commit message. Expected, derived and not measured: from about 21 minutes to 2 to 5.5.
- **Leave out:** a log of every build's times, until a question needs it. Refuted: SuperLU's
  own object (4.3 GiB a range), multigrid, a fixed number of iterations, kept matrices alone
  (2 %), a warm start (3 to 26 % of the iterations).
- **Goal it serves:** one century of an edit previewed at full resolution in under a
  minute in nine cases of ten.
