# OneLife

**Define the laws. Let complexity emerge. Observe the universe.**

Licensed under the MIT License; see [LICENSE](LICENSE).

OneLife (originally named Genesis) is an artificial-life research project. Its question is: **What are the minimum computational laws necessary for life-like systems to emerge and evolve independently?** It does not attempt to reproduce Earth's history or promise spontaneous life, intelligence, or open-ended evolution.

## မြန်မာဘာသာဖြင့် လေ့လာရန် / Illustrated Burmese guides

[စိတ်ကူးစတင်ပုံ — Origin](docs/how-it-started-my.md) · [Architecture](docs/architecture-my.md) · [Experiments](docs/experiments-my.md) · [AstroLinke blog](https://astrolinke.github.io/blog/)

## Current status: small runnable model

The first bounded simulation now runs. It is a research toy, with one deliberately designed seed and a separate random-start environment. No claim of spontaneous life or open-ended evolution follows from a run.

Read [the physics specification](docs/physics.md) for the implemented rules and [the research plan](docs/research.md) for controls, measurements, and prior work.

## Model v6: artificial chemistry and climate (latest experiment)

A 32³ world with conservative CHNOPS resource fields, two supplied chemical reactions, changing sunlight, temperature, depth pressure and gravity/buoyancy. Births require material as well as energy. Cells retain evolvable programs and collective mechanics. A zero-founder chemistry control is available; spontaneous replication from chemistry is not implemented.

```sh
python3 main_chemistry.py --years 1000000 --no-pace
python3 main_chemistry.py --width 8 --height 8 --depth 8 --energy-input 4096 --diffusion 128 --years 10000 --no-pace
python3 main_chemistry.py --chemistry-only --years 1000 --no-pace
```

[Model v6 specification and observed runs](docs/chemistry.md) · [Latest browser lab](https://astrolinke.github.io/onelife/) · [Preserved v5 lab](https://astrolinke.github.io/onelife/v5/).

## Model v5: solar evolution

A continuous directional sun supplies renewable energy. Cells must harvest it or receive energy from other cells through their own evolved programs. Attack and repair cost one energy and change membrane integrity by one. Membrane strength and memory size are inherited. Mutual bonds, attached births, coordinated group motion and fission are possible without a cooperative fitness bonus. Genome ceiling is configurable from 8 to 4096 words (default 256). No prescribed 50/50 outcome.

```sh
python3 main_solar.py --years 1000000 --seed 1 --no-pace --sample-every 1000
python3 main_solar.py --years 1000000 --seed 5 --max-words 1024 --no-pace
python3 -m unittest discover -s tests
```

[Model v5 specification](docs/solar.md) · [Solar web lab](https://astrolinke.github.io/onelife/v5/) · [Preserved v4 web lab](https://astrolinke.github.io/onelife/v4/). The native v5 run stops at natural extinction by default. Prior engines and data are unchanged.

## Model v4: emergent complexity

Behavioral DNA executes a bounded virtual program with mutable instructions and variable length. Local primitives permit energy transfer, membrane damage/absorption, repair, bonding and signaling. The basic founder does not contain these new behaviors. No stages or species are scripted; whether useful strategies or stable groups emerge is an experimental question.

```sh
python3 main_complexity.py --years 10000 --rate 1000 --event extinction --event-year 10000
python3 main_complexity.py --years 1000000 --no-pace
python3 -m unittest discover -s tests
```

[Model v4 specification](docs/complexity.md) · [v4 web laboratory](https://astrolinke.github.io/onelife/v4/). The original v1, v2 and v3 engines remain available. The optional Python viewer is a basic live scatter plot; the web lab includes DNA instructions, bond visualization and historical replay.

## Model v3: digital cell ecosystem

Start with one DNA-bearing cell in a 3D world. Cells move, collect finite food energy, age, reproduce asexually or mate with neighbors, inherit and mutate genes, and die. The observer controls energy, simulated time, and environmental interventions.

```sh
python3 main_ecosystem.py --years 10000 --rate 1000 --event extinction --event-year 10000
python3 main_ecosystem.py --years 10000 --no-pace
python3 -m unittest discover -s tests
```

For a native live 3D plot, install matplotlib in your Python environment and add `--view`. The latest [OneLife web laboratory](https://astrolinke.github.io/onelife/) implements v6; use the native v3 CLI for the original ecosystem. See the [v3 specification](docs/ecosystem.md) for exact rules, controls and limitations. This is an agent-based digital ecosystem with supplied cell and reproduction rules, not molecular biology or a demonstration of abiogenesis. Models v1 and v2 remain available below.

## Model v2: 3D DNA-inspired artificial life

A separate Python engine now runs on a true X/Y/Z lattice with six neighbors. Its executable genomes store A/C/G/T bases; four bases encode an instruction byte and the complementary strand is derived. Copy mutations change individual bases. The original 2D model is unchanged.

```sh
python3 main3d.py --mode seeded --years 1000 --mutation 0 --no-pace
python3 main3d.py --mode random --years 10000 --seed 2 --no-pace
```

Optional native 3D viewer (final lattice and double helix; no browser required):

```sh
python3 -m pip install matplotlib
python3 main3d.py --years 1000 --no-pace --view
```

Read the [model v2 specification](docs/dna3d.md) for the rules, controls, and limitations. This is digital DNA encoding, not biological chemistry. The default seed copies along +z, and random-start runs contain no designed copier.

## Run it

```text
python3 main.py
```

The program asks how many **simulated years** to run. One simulated year means exactly one tick; it is not an Earth year. The default pace targets **1,000 ticks per real second** by waiting when the computer is ahead. If computation or terminal output is slower, it cannot guarantee that speed. Press **Ctrl+C** to stop and save a partial result.

```text
python3 main.py --mode seeded --years 1000 --seed 1
python3 main.py --mode random --years 1000 --seed 2
python3 main.py --mode seeded --years 1000 --mutation 0 --no-pace
python3 -m unittest discover -s tests
```

Options include `--width`, `--height`, `--energy-input`, `--energy-cap`, `--tape-length`, `--mutation`, `--random-fill`, `--rate`, and `--max-years`. Every run saves a sampled CSV and a JSON summary under `results/`. The JSON records the configuration, seed, completed ticks, and actual wall time. The hard safety ceiling is one million ticks, at most 1,024 sites, and at most 64 words per tape.

## Two different experiments

- **A — Seeded evolution:** starts with a **human-designed** program that copies its instruction tape through general memory operations. Its first replication is engineered, not spontaneous.
- **B — Random-start environment:** starts from random instruction words and energy only, with no inserted replicator. Failure to observe replication is a valid result. A copied pattern needs verification against controls and implementation errors.

## Small proposed model

A bounded two-dimensional grid holds one fixed-length instruction tape and an energy reservoir per site. A site whose first word is nonzero has a tiny virtual processor. Each tick, external energy enters, then each active site may execute at most one instruction in a seeded random order. Instructions can read a word, write a word at the same index in a nearby tape, move a memory pointer, select a neighbor, branch, or transfer energy. Every executed instruction costs energy. Copying an entire tape into a neighboring site, with word zero written last, can activate that site through a general rule. The engine has no `REPRODUCE` instruction. Activation itself **is** a supplied rule and must not be called an emergent discovery.

The implementation uses only the Python standard library. No genome word is Python source code. All instruction effects stay inside the grid and bounded processor state. An activation is not automatically a copy; `full_write_activations` counts cases where one source wrote every word before activation, and `identical_full_copies` adds a tape comparison at that moment. Neither count alone proves an enduring lineage.

## Learning path

The code is intentionally small: `Site` stores one tape and processor state, `Universe` applies the tick rules, and `main.py` handles input and CSV/JSON output. A flat Python list holds the grid; index `y * width + x` locates a site. Every site's tape is another list of bounded integers. The scheduler visits each active site at most once per tick, so its work is proportional to active sites plus the configured energy injections. Review and change one rule at a time; changing rules changes the experiment.

## First independent Python exercise

Write a standalone function `neighbors(x, y, width, height)` that returns the in-bounds cardinal neighbors in this order: north, east, south, west. Coordinates start at `(0, 0)` in the upper-left corner. For a `3 × 2` grid, `neighbors(0, 0, 3, 2)` should be `[(1, 0), (0, 1)]`. Check a corner, an edge, and a one-cell grid. **Hint:** write the four candidate coordinate changes first, then keep only those satisfying `0 <= x < width` and `0 <= y < height`. Avoid wraparound.

This exercise practices list/tuple storage, a short loop, and boundary conditions. In memory, each coordinate is a pair of Python integers; the returned list contains only valid pairs. Its work is constant for four candidates, regardless of grid size. Share your version for review; hints can come before a complete solution.
