# OneLife v4 — evolvable behavior and local interactions

This is a separate model built on v3's bounded lattice and energy accounting. Earlier models remain unchanged. v4 supplies composable elementary actions, not evolutionary stages, a fitness score, species labels or a schedule for developing complexity. It is not molecular chemistry, actual biological life or evidence of consciousness.

## Genome and execution

The first 16 A/C/G/T bases encode the eight physical traits described in [v3](ecosystem.md). The rest consists of 4-base words (two bits per base, A=0 C=1 G=2 T=3). The high nibble selects an operation, the low nibble is an operand. Each cell has a program counter, one 8-bit register, target selector, six-unit membrane, decaying local signal, and links to adjacent cells. It executes up to eight virtual words per tick; no host code executes. Fixed maintenance is paid after the program. Harvest is limited by the inherited per-tick uptake; movement is probabilistic and costs one energy. Age and energy death remain. Movement and sensing probabilities affect attempted movement and food targeting; mating probability affects attempted mating. Reproduction requires the maturity and energy thresholds, free neighboring space, and a DIVIDE or MATE instruction. Each cell can parent at most one birth per tick. MATE requires a neighbor that executed MATE this or the previous tick. Newborns execute next tick.

The founder contains eight words: 10 57 20 40 30 00 00 68 (hex). It harvests, selects food-biased targets, moves, attempts mating, divides and loops. It has **no initial transfer, damage, bonding, signaling or repair words**. Extra founders have v3's one-base physical-trait variation. Program growth/shrinkage is constrained to 4–64 words, so total genome length is 32–272 bases. Every offspring base independently mutates at the configured rate. With probability min(1,4*mutation), one random structural operation is attempted: insert a random word, delete a word or duplicate a word, subject to limits. Sexual recombination crosses the physical prefix at a base boundary and the program at a shared word index. These operations can create or erase behavior.

| High nibble | Operation | Effect |
|---|---|---|
| 0 | NOP | Nothing |
| 1 | HARVEST | Absorb local food subject to capacity and remaining uptake |
| 2 | MOVE | Attempt a free face-neighbor move, unavailable while bonded |
| 3 | DIVIDE | Attempt asexual reproduction |
| 4 | MATE | Advertise willingness and attempt recombination |
| 5 | SELECT | Set target selector |
| 6 | JMP | Signed relative jump (-8..7), circular program |
| 7 | JZ | Jump if register is zero |
| 8 | SENSE | Read local quantity into register |
| 9 | TRANSFER | Give 1–4 energy to selected neighbor, bounded by capacity and donor reserve |
| A | DAMAGE | Spend one energy to remove two membrane units from neighbor; at rupture absorb available victim energy up to capacity |
| B | BOND | Spend one energy to create symmetric physical link to adjacent cell |
| C | UNBOND | Remove selected existing link |
| D | SIGNAL | Spend one energy to set local signal to operand+1, decays one per tick |
| E | REPAIR | Spend one energy to restore one membrane unit, up to six |
| F | ALU | Zero register if operand zero, otherwise signed addition modulo 256 |

SELECT: 1..6 fixed face directions in v3 order; 7 richest food with inherited sensing accuracy (otherwise random); 8 lowest neighboring energy; 9 highest energy; 10 highest signal; 11 lowest membrane; other operands random eligible neighbor. Ties are randomized. SENSE operands 0 own energy, 1 neighbor energy, 2 neighbor signal, 3 neighbor presence, 4 own membrane, 5 local food, 6 bond count, 7 neighbor membrane, 8 age, 9 energy difference, 10 reproduction threshold met, 11 same genome, 12 own signal, 13 remaining uptake, 14–15 zero. Missing neighbor readings are zero. Direction and target selector are retained until changed. Signal is a readable local scalar, not a complex language.

All paid actions leave at least one energy before maintenance; energy transfer cannot create energy. At membrane rupture, remaining unabsorbed energy is recorded as death energy. All deaths break the cell's bonds. Bond formation is unilateral; either endpoint can unlink. Bonded cells cannot move until detached; they can still harvest, share, reproduce into vacant sites and perform VM actions. Group size is the connected-component size of the bond graph. There is no special group reproduction, collective movement, organ formation or automatic specialization. Bonding is a necessary opportunity, not proof of multicellularity. Likewise, energy transfer is not proof of cooperation; predation and signaling counters do not prove intentional strategies.

## Run
```sh
python3 main_complexity.py --years 10000 --rate 1000 --event extinction --event-year 10000
python3 main_complexity.py --years 1000000 --no-pace
python3 main_complexity.py --years 1000 --mutation 0 --no-pace
python3 -m unittest discover -s tests
```
The native viewer is optional (`--view`, matplotlib). Website: https://astrolinke.github.io/onelife/v4/ . The lab shows program words, membrane, bonds, signals, statistics and historical replay. A tick is not an Earth year. Speed targets are not guaranteed. The model has bounded resources, program length and computation; no open-ended evolution is guaranteed.

## Verification
The JavaScript default-seed run was executed for 1000 ticks: 248 surviving cells, 2022 births, 11 predation deaths, 142 damage actions, 147 units transferred, 11 bonds formed and broken, 134 signals, 103 repairs and 47 structural mutations, zero energy accounting error. No bonds remained at tick 1000. The zero-mutation control at 250 ticks had none of the new actions. Separate engineered two-cell unit scenarios exercise primitives, not evidence of evolved behaviors. The browser replay reproduced exact states at sampled years. Python implements the same rules and PRNG and includes a regression fixture from that browser run; run its tests independently to confirm parity. A single run is not proof of adaptive predation or cooperation.

### Extended browser observation (seed 1, default settings)

A separate 10,000-tick run of the committed JavaScript engine with no scheduled intervention had first structural mutation at tick 18, first energy transfer at 51, damage at 59, predation death and signal at 66, and bond at 76. Largest observed connected component: 27 cells. At tick 10,000: 46 living cells, 34 distinct genomes, 49,696 births, 42,658 predation deaths, 7,514 energy units transferred, 1,762 bonds formed and subsequently broken, 6,036 signals, 1,045 structural mutations, and zero energy accounting error. No bonded group remained at the endpoint. This is a single trajectory; it demonstrates new interactions appearing from mutation, not stable cooperation or group-level reproduction.
