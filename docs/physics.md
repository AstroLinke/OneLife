# Computational laws (model version 1)

These rules are implemented in the first small simulation; they are not experimental observations. Keep them identical between experiments A and B. Change a rule only as a newly named model version.

## Space, memory, and time

- Grid: `width × height`, both positive and bounded by a configured maximum. Coordinates are `(x, y)` with `(0, 0)` at the upper left. Only north, east, south, and west are neighbors; edges do not wrap.
- Every site owns a tape of exactly `L` integer words, initially zero unless the experiment specifies otherwise. `L` is configurable within a finite bound; the first model uses `L = 16`. A word is in `0..255`. Upper four bits select an opcode, lower four bits an operand. For signed operands, values `0..7` mean `0..7` and `8..15` mean `-8..-1`. This makes every word bounded data, never host code.
- A site's local energy is an integer in `0..C`. An active site also has bounded processor state: program counter `pc` in `0..L-1`, memory pointer `p` in `0..L-1`, accumulator `a` in `0..255`, and selected tape (`self`, north, east, south, or west). This state is engine state, not inherited genome data.
- A site is active at tick zero if its initial word at tape index zero is nonzero. Later, an inactive site becomes active at the **next tick** if that word changes from `0` to nonzero. New processor state is `pc = p = a = 0`, selected tape = `self`. If word zero becomes zero, the processor is removed at the next tick. Energy starvation pauses execution; it does not remove the processor. This entry-word convention is supplied by the model. At most `width × height` sites can be active.
- At each tick: (1) inject a configured number of single energy units into randomly chosen sites, capped by `C`; (2) take the active-site list from the start of the execution phase; (3) shuffle that list with the run's explicit seeded `random.Random` instance; (4) visit each listed site once. A site with zero local energy waits. Otherwise, debit one local energy unit, fetch the current word, execute it, and update `pc`. A site activated by a write waits until the next tick. Writes are visible immediately to later sites in the shuffled order. Log the actual order or the seed and deterministic implementation version for replay.
- A maximum tick count and a researcher stop control end every run. One tick is called one simulated year for the command-line clock; it has no biological or geological duration. The default pacing target is 1,000 ticks per real second, subject to computer speed. Grid size, `L`, and energy cap bound the number of tape words and processor states. One instruction per active site per tick bounds work; invalid operations consume their one energy unit and act as no-ops.

## Minimum instruction set

The default `pc` update is `(pc + 1) mod L`. The jump offset is relative to that default next position. Unused opcodes are no-ops. `0x00` is the canonical empty word and no-op.

| Opcode | Name | Effect after the instruction cost |
| --- | --- | --- |
| `0` | `NOP` | No state change. Other words with opcode zero are also no-ops. |
| `1` | `MOVE n` | Set `p = (p + signed(n)) mod L`. |
| `2` | `READ` | Set `a` to the selected tape's word at `p`; an off-grid selection reads zero. |
| `3` | `WRITE` | Set the selected tape's word at `p` to `a`; an off-grid selection does nothing. A write can affect an active site, including self. |
| `4` | `SELECT d` | Select self (`0`), north (`1`), east (`2`), south (`3`), or west (`4`). Other operands select an invalid target until another `SELECT`. |
| `5` | `JZ n` | If `p == 0`, set `pc = (pc + 1 + signed(n)) mod L`; otherwise use the default update. |
| `6` | `JMP n` | Set `pc = (pc + 1 + signed(n)) mod L`. |
| `7` | `TRANSFER d` | Move up to two energy units from cardinal neighbor `d` into this site's reservoir, without exceeding `C`; off-grid or invalid directions do nothing. Its own one-unit instruction cost is paid first. |

`READ` and `WRITE` copy **whole instruction words** through `a`. The selected tape and pointer are local processor registers, so a genome cannot address arbitrary host memory. `WRITE` to an already active neighbor is permitted and may disrupt it; this is a general memory interaction, not a predator or cooperation rule. On every in-bounds `WRITE`, independently with configured probability `μ`, replace the outgoing word with one of the other 255 words chosen uniformly by the run's PRNG. Store that result in the target tape; the source tape and accumulator do not change. Off-grid writes have no mutation draw. This point mutation mechanism applies equally in A and B, including self-writes. The first model has no special attack, mating, resource reward, or reproduction opcode.

## How copying is possible

The human-designed seed starts with `p = L - 1`, repeatedly reads its own word at `p`, selects the eastern tape, writes the accumulator to that same index, selects itself again, decrements `p`, and jumps back. A conditional branch returns to the start after index zero is copied. Copying in descending index order writes the entry word last, so an initially empty neighbor first becomes active with a complete tape. The eight-word seed is defined in `genesis/processor.py`; zero words fill the rest of the tape. It only copies eastward, so edge position strongly limits its spread. A mutation on any `WRITE` may alter the deposited word according to the configured probability; the PRNG seed controls the draws.

No instruction tells the engine to create offspring. **The engine still supplies** the grid slots, entry-word activation rule, processor reset, energy injection, instruction semantics, and mutation mechanism. The designed copier demonstrates replication *under these laws*, not abiogenesis.

## Energy accounting

Track `input`, `stored`, `instruction_loss`, and `capacity_rejection` as integer totals. Injection adds one to stored energy unless the chosen site is full, in which case record one rejected unit. Execution removes one from stored energy and adds one to instruction loss. `TRANSFER` conserves stored energy after its execution cost. Thus, for every completed tick:

`stored_after = stored_before + input - instruction_loss - capacity_rejection`

Here `input` counts all attempted injection units. Check this equality in the later implementation. This is a bookkeeping model, not physical thermodynamics. The external source and per-site reservoirs are supplied rules.

## Built in versus potentially observed

| Supplied by the rules or researcher | Candidate observation requiring evidence |
| --- | --- |
| Grid, instruction language, entry-word activation, resource supply, bounded processor, mutation probability | A program copies its tape and remains active across generations |
| A designed replicator in A | A descendant copy strategy different from the ancestor |
| Random initial words in B | A copying program appears without a seeded ancestor |
| Neighbor writes and transfers | Interference, resource sharing, or stable coexistence |

Words such as *organism*, *birth*, and *death* are operational labels for active sites and state transitions. They are not claims about biology or intelligence.

## Limits of this first model

Fixed `L` excludes genome-length evolution. One tape per site, an entry-word activation rule, a small instruction set, local interaction, and explicit energy input strongly shape what can happen. Random activation in B is supplied by the model; self-replication is not. A rare random copier may be practically unobservable at modest run lengths. Finite grids and tick limits exclude claims of open-ended evolution. Distinct genomes, activity, and population size are not measures of intelligence or biological complexity. Review these restrictions before implementing a later phase.
