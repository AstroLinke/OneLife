# OneLife v5 — solar evolution

v5 is a separate, intentionally different experiment. Models v1–v4 remain intact; [v4 browser lab](https://astrolinke.github.io/onelife/v4/) preserves the previous rules. This model is not an unbiased physical simulation or a claim about biological consciousness.

## Energy and the sun

A permanent external sun supplies configurable flux (default 1,536 integer energy units per tick). The source does not run out over time, but energy per tick, uptake and storage are finite. Every (x,y) column receives an equal integer share; remainder units rotate by tick. Rays enter from +Z and are intercepted at the position of the highest cell at tick start. That position's photon budget exists only during the tick. Unoccupied columns charge a chemical reservoir at z=0 (up to food_cap); unused sunlight is rejected. Death other than a researcher intervention recycles remaining energy into the local reservoir up to capacity. Excess is death energy. No passive energy sharing or food injection at shaded cells. Cells have to execute HARVEST or receive TRANSFER themselves. Resource types are direct light and stored chemical energy, not distinct chemical elements or a molecular reaction network.

Both uptake channels share the inherited per-tick uptake budget. The ledger counts all incoming, rejected, stored, harvested, spent and death energy without double-counting recycled energy. The starvation event switches off the sun; stored energy can persist. Spatial shading gives transfer a potential function, not a fitness reward.

## Genome

The first 16 bases preserve v4's eight physical genes. Two further pairs (20-base prefix) encode maximum membrane integrity (4+2g, range 4–34) and memory slots (1+g, range 1–16). The default founder has 6 integrity and 1 memory slot; larger membranes incur extra per-tick maintenance max(0,floor((max_integrity-6)/4)). Four bases encode each VM word. Each cell executes eight words per tick. The founder's eight words are 18 10 5c 20 40 30 00 68 (hex). It harvests light and stored energy, prefers lit positions, moves and reproduces. It does not initially execute attack, transfer, repair, bonding or signal instructions. More founders vary the original physical prefix as before. Base substitutions, insertion/deletion/duplication and recombination are inherited. Genome length is configurable: default ceiling 256 words, allowed ceiling 8–4096; minimum four words. This is a raised, adjustable safety bound, not unlimited RAM.

## Changes from v4 instruction semantics

- NOP operand 0 remains a no-op; 1–15 selects memory slot modulo the number of slots, saving/loading the active 8-bit register. Registers are per-cell and reset at birth.
- HARVEST 0–7 absorbs stored material; 8–15 absorbs light.
- MOVE for unbonded cells moves to a free face neighbor. Bonded cells request a translation of the whole connected component, with eligible destinations respecting boundaries and occupancy. At tick end, translation occurs only if every living member requested the same direction during that tick and each can pay one energy. A group may move at most once via this phase.
- DIVIDE/MATE 0–7 produce an independent newborn; 8–15 additionally retain a parent/newborn bond if the initiating parent can pay one energy. The newborn can later detach. Normal reproduction energy/maturity thresholds and one parent role per tick remain.
- SELECT operand 12 prefers positions with no cell above, using current occupancy (geometric exposure, not remaining photon budget). Other v4 target modes remain.
- SENSE operands 14/15 now read remaining local photon budget and own membrane deficit. Other modes are unchanged.
- DAMAGE costs one energy and removes **one** integrity unit; at rupture the attacker absorbs available victim energy up to capacity and leftover energy is recycled locally if possible.
- REPAIR costs one energy and restores **one** integrity unit; 0–7 repairs self, 8–15 repairs a selected neighboring cell.
- BOND between existing cells requires mutually targeted offers made in the current or immediately preceding tick. Both participants pay one energy on formation. No forced attachment between adults.
- UNBOND may remove a selected bond unilaterally. When a deliberate detachment partitions a connected component into two components of at least two cells each, count a group fission.
- TRANSFER, SIGNAL, JMP, JZ, ALU and remaining operand meanings retain v4 behavior. Energy is transferred only by donor execution; no automatic sharing.

Attached births plus fission enable group growth and division through individual instructions. They are not an automatically cloned organism, evidence of stable group-level inheritance, or a predefined organ. Group movements require matching requests; no artificial collective fitness bonus. Bonded groups may fail to emerge or persist.

Equal cost/strength for attack and repair is a local symmetry, **not** a mathematical 50/50 chance of predation versus cooperation. Predation still removes competitors and can absorb energy; attachment still carries costs; solar exposure, spatial arrangement and mutation history matter. No quota, schedule or forced behavioral ratio is used. Richer resource chemistry and open-ended evolution remain future research.

## Reproduce

```sh
python3 main_solar.py --years 1000000 --seed 1 --event none --no-pace --sample-every 1000
python3 main_solar.py --years 1000000 --seed 5 --max-words 1024 --no-pace
python3 main_solar.py --years 10000 --event extinction --event-year 10000
python3 main_solar.py --years 1000 --mutation 0 --no-pace
python3 -m unittest discover -s tests
```

Default energy_input 1536, initial_food 0, width 8, height 6, depth 6, founder 1, seed 1, mutation .005, food_cap 40, mating enabled, max_words 256. The run automatically stops on extinction (use --continue-empty to continue); exact extinction_tick is recorded, -1 in CSV while not extinct and null in JSON before extinction. Tick is not an Earth year. Native CLI uses the prior 1M run safety limit. The website includes historical state reconstruction, sun rays, exposure colors, membrane capacity, memory and interaction metrics; it stops at extinction. Both use xorshift32-v1. Run the Python test suite to confirm the browser reference trajectory.

## Initial verification

JavaScript engine, default seed 1, 1,000 ticks: 68 living cells, 6,216 births, 6,149 deaths, 419 attack deaths, 219,581 solar energy absorbed, 251 energy transferred, 5,778 attached births, 54 bonded cells, 39 bonds, 15 connected groups, largest current group 6, largest end-of-tick group observed 80, 140 collective translations, 26 repairs of neighbors, zero group fissions in this trajectory, zero energy imbalance. The 250-tick mutation-free control reproduced but exhibited no advanced interactions. Separate engineered scenarios verified shading/transfer, mutual bonds, equal attack/repair, neighbor repair, attached births, group motion and group fission; these are mechanism tests, not emergent outcomes. Historical replay matched selected exact states. Native tests include the reference fixture; execution of Python tests must be verified separately. No guarantee of long-term survival or stable multicellular life.
