# Research plan (Phase 0)

## Question and falsifiable hypotheses

**Question:** Under a small, bounded instruction language and limited local energy, can heritable copying and changed strategies occur, and can a copier arise without a designed ancestor?

- **A, seeded evolution:** a later human-designed ancestor should copy into a free adjacent site when enough energy is available. With mutation on writes, some descendants may differ and persist under a resource constraint. Copying under zero mutation is a basic control. This hypothesis concerns descendants of an engineered copier.
- **B, random start:** random instruction tapes may or may not produce a persistent copier within a finite run. The null outcome is important; occasional activity, a filled site, or a single matching tape does not establish replication.

No formal multi-seed experimental results are reported yet. The working seeded copier verifies a mechanism; it does not show adaptation or complexity.

## Experimental protocol for later phases

The program records a JSON configuration for every run: model version, experiment label, grid dimensions, tape length, energy cap, injection rate, initial tape distribution or designed ancestor, mutation probability, random seed, and requested ticks. It uses one `random.Random(seed)` per run and logs sampled tick measurements to CSV. To repeat a run, use the same code revision, configuration, and seed. A future version should record the code revision automatically.

For each experiment report: research question, hypothesis, initial conditions, computational laws, controlled variables, observations, results, limitations, and alternative explanations. Compare multiple independent seeds; do not select a favorable seed after seeing outcomes. Keep raw run records separate from interpretation.

Suggested first controls: a seeded copier with mutation disabled; the same ancestor at several energy injection rates; empty tapes with no ancestor; random tapes with mutation disabled. Change one factor at a time initially. Keep A and B results in separately labeled files.

## Measurements and checks

Current measurements: active-site count, distinct complete tapes, writes, activation and deactivation events, mutation events, energy input, stored energy, instruction losses, energy transfers, and capacity rejection. A full-write activation requires one source to have written every word of an inactive target before its entry word activated; an identical full copy also matches the source tape at activation. These are candidate copy indicators, not lineage proof. Later measures may include lineage persistence, extinction events, resource consumption, genome diversity, and behavioral diversity. Fixed tape length makes genome-length comparisons meaningless in version 1.

Test a proposed copier by tracing every instruction, verifying the deposited tape, and checking whether descendants themselves copy. Compare against no-mutation and no-ancestor controls. Investigate alternative explanations such as accidental activation by a single write, stale processor state, scheduler order, or incorrect energy accounting. A striking screenshot is not evidence of a lineage.

Selection, if observed, should follow from persistence and competition for space or energy. Do not assign a fitness score that rewards complexity. Report the environment's built-in advantages, including how entry-word activation and scheduler order affect outcomes.

## Prior work and novelty restraint

- [Tierra, Thomas Ray](https://tomray.me/pubs/tierra/) used digital programs in a virtual computer with CPU time and memory as resources. Genesis must not claim the general idea of evolving digital programs is new.
- [Avida](https://avida.devosoft.org/) is an established platform for experiments with self-replicating, evolving programs and controlled conditions.
- [Lenia](https://arxiv.org/abs/1812.05433) studies autonomous patterns in continuous cellular automata; its representational choices differ substantially from an instruction-tape grid.
- [Conway's Game of Life](https://uwaterloo.ca/computer-museum/cellular-automaton) illustrates how simple local grid rules can produce nontrivial patterns, while pattern complexity alone does not demonstrate heredity or evolution.

Genesis's possible contribution would be a transparent, beginner-readable model with carefully separated seeded and random-start protocols and reproducible controls. Any stronger novelty claim requires a fuller literature review and empirical results.

## Learning notes

For the next stage, a list of rows of site records is enough for the grid. A list uses a fixed number of references in memory, and `(x, y)` maps to one bounded site. Each tape can be a list of `L` small integers. A separate `random.Random` object holds the seeded generator state. Avoid classes that mirror biological categories; the first useful data structures are sites, tapes, and processor registers.

At every stage, write down one invariant and a tiny example before coding. Review the owner's implementation and offer a targeted hint before supplying a complete solution.
