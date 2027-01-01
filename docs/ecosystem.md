# OneLife v3 — digital cell ecosystem

Model v3 is a new agent-based artificial-life model, separate from the v1/v2 instruction-tape experiments. It deliberately supplies reproduction, metabolism, movement, and death. It is not a simulator of molecular biology or spontaneous origins of life.

## State and clock

A bounded X/Y/Z lattice has one living cell at most per site, up to 4096 sites. Each site has a finite integer food-energy reservoir. Cells have a unique ID, position, 16-base DNA, energy, age, generation and parent IDs. The membrane is modeled as exclusive occupancy and energy storage, not a physical molecular boundary. The complementary strand is derived, not independently inherited. One tick is called one simulated year; it is not a biological or Earth year. At the target 1000 ticks/s, 10000 ticks take 10 real seconds if the computer can sustain the rate. The hard CLI/browser run ceiling is 1000000 ticks.

## Heritable traits

A/C/G/T map to 0/1/2/3. Each pair of bases gives an integer g from 0 to 15, high base first. Eight genes g0..g7 control:

| Trait | Rule |
| --- | --- |
| Uptake per tick | 1 + floor(g0/3) |
| Energy capacity | 24 + 4*g1 |
| Maintenance cost per tick | 1 + floor(g0/6) + floor(g1/8) |
| Movement probability (%) | 5 + 5*g2 |
| Lifespan in ticks | 40 + 12*g3 |
| Reproduction energy threshold | 16 + 2*g4 |
| Mating attempt probability (%) | 5 + 6*g5 |
| Maturity in ticks | 3 + g6 |
| Food sensing probability (%) | 6*g7 |

There is no fitness score or predetermined evolutionary direction. Traits influence survival and reproductive success through resource constraints. Some combinations may be unviable. Founder 1 has the designed sequence TACTGGGGCAGTAGTT and energy 24; additional founders begin with one randomly substituted base relative to that sequence. Founder locations are distinct random sites. Zero founders is an empty control, not a spontaneous-origin experiment.

## Tick order

1. Inject energy_input one-unit packets into uniformly chosen sites; reject packets above food capacity.
2. Shuffle the IDs of existing cells. For each: increase age, remove cells at their genetic lifespan, optionally move to one unoccupied face-adjacent site at a cost of one energy, optionally choose the richest neighboring free sites according to sensing probability, absorb food up to uptake and capacity, pay maintenance, remove cells at zero energy. Space does not wrap.
3. Visit surviving cells in that same shuffled order. Mature cells above their DNA-coded energy threshold may reproduce if an adjacent site is free. If mating is enabled and the mating-probability draw succeeds, a randomly chosen ready unused adjacent cell becomes the second parent, if any exists. Otherwise reproduction is asexual. A cell can parent at most one birth per tick. Newborns wait until the next tick.
4. Asexual reproduction transfers half of the parent's current energy (rounded down); sexual reproduction transfers one quarter from each parent. Sexual offspring inherit a single crossover of the two strands at a random cut between bases 1..15. Every offspring base independently mutates to one of the three other bases with probability mutation. The child receives the transferred energy minus a fixed two-unit birth cost, capped at its own capacity; overflow is recorded as energy spent. No child appears without a parent.
5. Increment the year. A scheduled intervention occurs after this completed tick; manual browser interventions occur between ticks.

Age and intervention deaths remove remaining cell energy from the model, counted as death_energy. The integer conservation invariant is stored food + stored cell energy = initial energy + attempted input - rejected input - energy spent - death energy. The model does not simulate recycling, temperature, predators, molecular chemistry or sexual selection beyond the mating probability and readiness rules.

## Interventions

- extinction: remove all living cells; no cells can reappear without resetting.
- disaster: uniformly sample and remove ceil(90% of the living cells).
- starvation: stop external food energy injection (stored food remains).
- stop: stop advancing ticks and preserve living cells.

Each intervention records the tick and pre/post metrics. Browser live settings allow energy input, mutation and mating to change mid-run; the JSON logs these changes. The schedule is applied on reset. The browser and Python engine share xorshift32-v1, bounded unsigned seeds, integer energy, identical traversal rules and trait mappings. A 400-tick default browser reference is included in the Python regression tests. The committed Python engine was independently executed locally (its Git blob hash matched the repository) and its 400-tick snapshot matched the browser reference exactly. A 10000-tick native CLI run also verified extinction, pre/post snapshots and CSV/JSON export. This checks the default trajectory, not every possible configuration. Graphics, wall-clock speed, and sample frequency do not affect the engine's RNG.

## Run and observe

```sh
python3 main_ecosystem.py --years 10000 --rate 1000 --event extinction --event-year 10000
python3 main_ecosystem.py --years 10000 --no-pace
python3 main_ecosystem.py --years 10000 --no-mating --mutation 0 --no-pace
python3 -m unittest discover -s tests
```

Optional local live plot: install matplotlib in your Python environment, then add --view. The web lab at https://astrolinke.github.io/onelife/ offers live camera, DNA and cell inspection, event controls and CSV/JSON exports. The headless Python engine uses only the standard library. Output JSON records configuration, pre/post interventions, living cell IDs/parents/genomes/traits, and final metrics. CSV records sampled population and energy statistics; historical dead cells are not a complete family tree. Export is not a restorable checkpoint.

## Interpretation

The model can exhibit variation, competition and selection under supplied laws. Population growth or distinct genomes alone do not prove adaptive evolution; compare replicated runs, zero mutation and no mating controls, and shifts in trait distributions under changed energy. This is not actual biological life or evidence of consciousness.
