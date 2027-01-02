# OneLife v6 — artificial chemistry and climate

A separate model extending v5. It uses coarse-grained integer concentrations, not actual atoms, electrons, nuclear fusion or quantum chemistry. Default 32 × 32 × 32 (32,768 sites), configurable up to 262,144 total sites, at most 128 along an axis, at most 4,096 founders. No species classes, scheduled evolutionary transitions or host-code execution. v5 remains unchanged.

## Matter, energy and climate

Seven fields: H2O, CO2, O2, CH2O (formal organic matter), N, P and S (abstract nutrient tokens, not literal isolated reactive atoms). The atom-count matrix conserves H/C/N/O/P/S. Two explicitly supplied reaction rules: CO2 + H2O + one light-energy unit -> CH2O + O2; the reverse releases one usable energy unit when a cell executes it, or one dissipated unit during a low-frequency background reaction. CH2O contains one accounted energy unit, including cell body and reserves. No general molecular bonding, novel reaction discovery or chemical self-replication. Each cell has one unit each of H2O, CH2O, N, P, S as body matter, plus reserves capped at 16 of each. A founder's body and initial energy are included in initial accounting. The initiating parent supplies one unit of each body material for every birth; mating also requires the other parent to meet readiness. Dead cells return body and reserves to local fields. Predation and energy recycling retain v5 rules. Integer diffusion moves one unit down a concentration difference greater than one across a face neighbor; random attempts use the shared PRNG. No matter enters or leaves after initialization.

Lower half is a prescribed water habitat; bottom is enriched in nutrient tokens. Air/water are coarse habitat zones, not fluid simulation. Default founders relocate to water surface, with free-site fallback for collisions. A triangular day/season climate changes temperature and incoming light; sun directions are +Z, +X, -X and night. Light intercepted by cells is local to start-of-tick positions; rays not intercepted can drive boundary chemistry and charge stored energy there. No automatic sharing. Temperature outside 5–40 °C and pressure above membrane capacity impose maintenance costs in discrete steps. Depth pressure is a dimensionless proxy. A temperature field is prescribed, not derived from energy flux or thermodynamics. Gravity translates unblocked cells/components downward in air; in water, membrane capacity <=10 makes members buoyant. A connected group moves according to summed member forces; upward passive movement stops at water surface. Gravity is a kinematic rule, not a force integrator with potential energy. Heat and spent usable energy are ledger sinks, not thermal simulation.

## Genome

v5's 20-base prefix and 4 bases per instruction remain; founder has 13 words (18 10 12 13 14 15 16 50 20 40 30 00 00 hex). The pointer wraps naturally. 16 VM instructions per tick, total energy absorption budget twice inherited uptake. HARVEST operands 0–1 use stored energy; 2–6 acquire H2O, CH2O, N, P, S respectively into reserve (no energy cost, finite resources and instruction time); 7 executes reverse organic reaction; 8–11 harvest light; 12–15 convert local light to organic material through the supplied reaction. TRANSFER 0–3 transfers energy, 4–15 transfers a material selected by (operand-4)%5. SENSE 13 reads local nutrient selected by memory slot modulo 5; 15 reads temperature modulo 256. Other v5 instruction meanings remain, including balanced damage/repair and connected growth/movement/fission. No automatic organs or specialization. Default genome ceiling 256 words, allowed 13–4096. Resource reserve limit and body composition remain fixed.

## Run

```sh
python3 main_chemistry.py --years 1000000 --seed 1 --no-pace --sample-every 1000
python3 main_chemistry.py --width 8 --height 8 --depth 8 --energy-input 4096 --diffusion 128 --day-length 16 --years 10000 --no-pace
python3 main_chemistry.py --chemistry-only --years 1000 --no-pace
python3 main_chemistry.py --years 1000 --view
python3 -m unittest discover -s tests
```

Default flux 65536, day length 16, season length 1200, temperature 24, amplitude 8, diffusion attempts 512, gravity on, mutation .005. Maximum one million ticks per run; no claim of real-year equivalence. Default stop on extinction, --continue-empty allows continued chemistry, --chemistry-only (or zero founders) runs without cells. CSV includes element totals, matter and energy error, reactions, transfers and climate metrics; JSON includes final chemical fields and population. No mechanism exists for creating a cell from nonliving fields; zero-founder experiment is an abiotic control, **not an abiogenesis engine**. Use the browser at https://astrolinke.github.io/onelife/ for cross sections and replay, or /onelife/v5/ for the old model. Replay reconstructs chemical fields as well as cells; bounded in-memory history is not a persistent checkpoint.

## Measured browser-engine runs

Seed 1, default 32³ world, target 1,000,000 ticks: natural extinction at 170, 9 births, 10 deaths (9 starvation, 1 age), peak 8, no predation, no bonds, 17,668 light reactions, 2,874 reverse reactions, zero energy/matter error. The last cell at tick 169 had 42 energy, full reserves and a mutated DIVIDE opcode (30 -> f0); MATE remained but no mate existed. 3,009 of 32,768 environmental stored-energy sites were full at extinction, totaling 120,360 units. This is local accessibility and reproductive failure, not global matter exhaustion.

Seed 1, 8³, flux 4096, diffusion 128, other settings unchanged: at 10,000 ticks 89 living cells, 13,337 births, 13,249 deaths, 477 predation deaths, 86 bonded cells, 5 groups, largest current 53, peak colony 98, 22 group fissions, 13,541 material units transferred and 2,691 energy units transferred, 31,190 light reactions, 30,331 reverse reactions, mean 14.81 program words, zero energy/matter error. Peak population 125. This demonstrates persistence through the tested interval and colony dynamics, not a stable multicellular lineage or one-million-tick survival. It is not the same environment as default; dimensions, light flux and diffusion differ.

A zero-founder 8³ control completed 100 ticks with 1,374 light reactions and 481 reverse reactions, no births, no accounting error. JavaScript engine and replay checks passed. Python regression tests are included but were not executed in the development session; exact cross-language parity remains to be verified locally. Live deployment and native GUI not independently verified.

## Limitations

The cell architecture and replication are engineered; fixed reaction network, fixed material body recipe, fixed grid geometry, prescribed climate, simplified gravity and no structural material mechanics, fluid dynamics or chemical assembly. Larger worlds are computationally expensive. This is an experimental research model, not proof of spontaneous life, tree evolution, intelligence, or real chemistry. Preserve runs and compare multiple seeds and controlled parameter changes before drawing causal conclusions.
