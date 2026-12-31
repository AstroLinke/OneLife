# Model v2 — Three-dimensional DNA-inspired artificial life

The original model v1 remains available through main.py. Model v2 is a separate computational experiment, not a molecular or biological simulator.

## Space and energy

Each site occupies integer coordinates (x,y,z) in a bounded rectangular lattice. The flat index is (z*height+y)*width+x. Six face-adjacent neighbors are available; there is no edge wraparound. Direction operands are 0 self, 1 north (-y), 2 east (+x), 3 south (+y), 4 west (-x), 5 forward (+z), 6 backward (-z). Other directions are invalid. Every site starts with energy_cap units. Each tick injects energy_input one-unit packets at uniformly random sites, rejects packets above capacity, shuffles the list of previously active sites, executes at most one instruction per energized site, and then reconciles activation. A new processor executes on the following tick. Starvation pauses rather than kills processors. Each instruction costs one energy unit; TRANSFER moves up to two units without creating energy.

## Genome and instruction encoding

The genome stores four symbols A,C,G,T as 0,1,2,3, respectively. Four bases encode one byte (two bits per base). The upper nibble is an opcode and the lower nibble an operand, just as in v1. For example AAAA = 0x00 (NOP), and ACTT = 0x1F (MOVE -1). The complementary strand is derived by A↔T and C↔G; its aligned sequence is shown 3' to 5'. It is not independently stored or executed. A tape of 16 words represents 64 base pairs. The helix visualization uses actual sequence data; geometry is illustrative and does not affect the engine.

READ and WRITE operate on four-base words. Each in-bounds WRITE independently changes each outgoing base with probability mutation, selecting one of the three other bases uniformly. The source strand and accumulator are unchanged. Complementarity is maintained by deriving the complementary strand. This is an artificial substitution mechanism, not DNA polymerase, chemistry, transcription, translation, or protein synthesis. A zero-filled tape is AAAA throughout, not a physical absence of molecules.

The eight opcodes NOP, MOVE, READ, WRITE, SELECT, JZ, JMP, TRANSFER retain v1 semantics, with the new six-direction space and per-base substitutions. Unused opcodes are no-ops. The activation rule is still first word != 0. The supplied processor state, environment, and activation mechanism are not emergent biology.

## Experiments

A — seeded: the v1 eight-word human-designed copier is encoded as bases and its SELECT operand points in the configured direction. Its origin is on the opposite face of the lattice, centered on other axes. Copying proceeds from the last word toward word zero, allowing activation after a complete copy. Default direction is +z. At zero mutation this seed spreads along a line, not across all space. There is no built-in REPRODUCE opcode.

B — random: each word independently starts nonzero with probability random_fill, with a uniform nonzero byte; otherwise it starts as AAAA. There is no inserted copier. Random initial activation is supplied by the engine, not evidence of abiogenesis. Use random_fill=0 as an empty control. Failure to observe replication is a legitimate result.

## Running

```sh
python3 main3d.py --mode seeded --years 1000 --mutation 0 --no-pace
python3 main3d.py --mode random --years 10000 --seed 2 --no-pace
python3 main3d.py --width 8 --height 8 --depth 8 --direction 5 --years 1000 --no-pace
python3 -m unittest discover -s tests
```

Optional native visualization: install matplotlib in your Python environment and add --view. The final 3D lattice and an active genome's double helix appear in an interactive plot that can be rotated. The engine and headless CLI require only the standard library. CSV and JSON results are saved in results/ with a 3d_ prefix; JSON includes active positions and sequences. One tick is not an Earth year.

## Evidence and limits

Full-write activation requires the same site to have last written all words while the receiver was inactive. Identical full copies additionally match the source genome at the end of that tick. Neither proves enduring ancestry or open-ended evolution. Energy balance error must remain zero after completed ticks. Compare seeded zero-mutation runs, random runs and empty controls with the same configuration and explicit RNG seeds. v1 and v2 mutation rates have different units; do not directly compare their numeric probabilities. There are at most 4096 sites, 64 words per genome, and one million ticks per run. Fixed length, immobile sites, no molecular bonding, no resource chemistry, no crossover, and engineered activation limit conclusions. Do not infer intelligence or biological life from population size or distinct genomes.
