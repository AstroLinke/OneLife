# Genesis

**Define the laws. Let complexity emerge. Observe the universe.**

Genesis is an artificial-life research project. Its question is: **What are the minimum computational laws necessary for life-like systems to emerge and evolve independently?** It does not attempt to reproduce Earth's history or promise spontaneous life, intelligence, or open-ended evolution.

## Current status: Phase 0

This repository contains a proposed model and research plan. It contains **no running simulation, self-replicator, or experimental results**. The Python files are deliberately empty entry points for later learning stages. The model is a hypothesis to implement and test, not an observed result.

Read [the physics specification](docs/physics.md) for exact proposed rules and [the research plan](docs/research.md) for controls, measurements, and prior work.

## Two different experiments

- **A — Seeded evolution:** a future phase will introduce a **human-designed** program that copies its instruction tape through general memory operations. Changes in descendants can then be studied under mutation and resource limits. Its first replication is engineered, not spontaneous.
- **B — Digital abiogenesis:** a later, separate phase will start from random instruction words and energy only. It will use the same laws, with no inserted replicator. Failure to observe replication is a valid result. A copied pattern will need verification against controls and implementation errors.

## Small proposed model

A bounded two-dimensional grid holds one fixed-length instruction tape and an energy reservoir per site. A site whose first word is nonzero has a tiny virtual processor. Each tick, external energy enters, then each active site may execute at most one instruction in a seeded random order. Instructions can read a word, write a word at the same index in a nearby tape, move a memory pointer, select a neighbor, branch, or transfer energy. Every executed instruction costs energy. Copying an entire tape into a neighboring site, with word zero written last, can activate that site through a general rule. The engine has no `REPRODUCE` instruction. Activation itself **is** a supplied rule and must not be called an emergent discovery.

The first implementation should remain Python standard library only. No genome word is Python source code. All instruction effects stay inside the grid and bounded processor state.

## Learning path

1. **Now — foundations:** settle the laws and their scientific limitations. Try the exercise below.
2. **Next — universe:** implement the bounded grid, energy accounting, explicit random seed, and tick scheduler.
3. **Then — processor:** implement one safe instruction at a time with `unittest` tests.
4. **Later — experiments:** design and label a seeded replicator, introduce mutation and controls, then run random-start experiments separately.

Do not advance through these stages automatically. Review each stage's behavior before adding the next.

## First independent Python exercise

Write a standalone function `neighbors(x, y, width, height)` that returns the in-bounds cardinal neighbors in this order: north, east, south, west. Coordinates start at `(0, 0)` in the upper-left corner. For a `3 × 2` grid, `neighbors(0, 0, 3, 2)` should be `[(1, 0), (0, 1)]`. Check a corner, an edge, and a one-cell grid. **Hint:** write the four candidate coordinate changes first, then keep only those satisfying `0 <= x < width` and `0 <= y < height`. Avoid wraparound.

This exercise practices list/tuple storage, a short loop, and boundary conditions. In memory, each coordinate is a pair of Python integers; the returned list contains only valid pairs. Its work is constant for four candidates, regardless of grid size. Share your version for review; hints can come before a complete solution.
