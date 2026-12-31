"""OneLife model 2: bounded 3D lattice and a DNA-inspired executable genome.

No biological chemistry is simulated. A,C,G,T encode two bits each; four
bases encode one virtual instruction. The complementary strand is derived.
"""
from dataclasses import dataclass, field
import math
import random
from . import processor as op

BASES = "ACGT"
COMPLEMENT = str.maketrans("ACGT", "TGCA")
DIRECTIONS = {0: (0, 0, 0), 1: (0, -1, 0), 2: (1, 0, 0),
              3: (0, 1, 0), 4: (-1, 0, 0), 5: (0, 0, 1), 6: (0, 0, -1)}


def encode(value: int) -> str:
    if not 0 <= value <= 255:
        raise ValueError("expected a byte")
    return "".join(BASES[(value >> shift) & 3] for shift in (6, 4, 2, 0))


def decode(bases: str) -> int:
    if len(bases) != 4:
        raise ValueError("expected four bases")
    value = 0
    for base in bases:
        value = (value << 2) | BASES.index(base)
    return value


@dataclass
class Genome:
    # A single stored strand of base indices; the other is its complement.
    bases: bytearray

    @classmethod
    def empty(cls, words: int):
        return cls(bytearray(words * 4))

    def read(self, index: int) -> int:
        a, b, c, d = self.bases[index*4:index*4+4]
        return (a << 6) | (b << 4) | (c << 2) | d

    def write(self, index: int, value: int, rng=None, mutation=0.0) -> int:
        changes = 0
        for j, shift in enumerate((6, 4, 2, 0)):
            base = (value >> shift) & 3
            if rng is not None and rng.random() < mutation:
                other = rng.randrange(3)
                base = other if other < base else other + 1
                changes += 1
            self.bases[index*4+j] = base
        return changes

    @property
    def strand(self) -> str:
        return "".join(BASES[b] for b in self.bases)

    @property
    def complement(self) -> str:
        # Aligned antiparallel partner, displayed 3' to 5'.
        return self.strand.translate(COMPLEMENT)


@dataclass(frozen=True)
class Config3D:
    mode: str = "seeded"
    width: int = 8
    height: int = 6
    depth: int = 6
    tape_length: int = 16
    energy_cap: int = 32
    energy_input: int = 288
    mutation: float = 0.001
    seed: int = 1
    random_fill: float = 0.08
    direction: int = 5

    def __post_init__(self):
        if self.mode not in ("seeded", "random"):
            raise ValueError("mode must be seeded or random")
        if not all(1 <= n <= 64 for n in (self.width, self.height, self.depth)):
            raise ValueError("dimensions must be 1..64")
        if self.width * self.height * self.depth > 4096:
            raise ValueError("maximum 4096 sites")
        if not 8 <= self.tape_length <= 64:
            raise ValueError("tape length must be 8..64")
        if not 1 <= self.energy_cap <= 1000 or not 0 <= self.energy_input <= 100000:
            raise ValueError("energy settings out of bounds")
        if not all(math.isfinite(p) and 0 <= p <= 1
                   for p in (self.mutation, self.random_fill)):
            raise ValueError("probabilities must be finite and in 0..1")
        if self.direction not in range(1, 7):
            raise ValueError("direction must be 1..6")


@dataclass
class Site3D:
    genome: Genome
    energy: int
    active: bool = False
    pc: int = 0
    pointer: int = 0
    accumulator: int = 0
    selected: int = 0
    writers: list[int] = field(default_factory=list)


class Universe3D:
    def __init__(self, config: Config3D):
        self.config = config
        self.rng = random.Random(config.seed)
        self.sites = [Site3D(Genome.empty(config.tape_length), config.energy_cap,
                             writers=[-1] * config.tape_length)
                      for _ in range(config.width * config.height * config.depth)]
        self.tick = self.input = self.capacity_rejection = self.instruction_loss = 0
        self.transferred = self.writes = self.mutations = 0
        self.activations = self.deactivations = 0
        self.full_write_activations = self.identical_full_copies = 0
        self.initial_energy = len(self.sites) * config.energy_cap
        dims = (config.width, config.height, config.depth)
        direction = DIRECTIONS[config.direction]
        position = tuple(0 if d > 0 else n-1 if d < 0 else n//2
                         for n, d in zip(dims, direction))
        self.origin = self.index(*position)
        if config.mode == "seeded":
            tape = op.designed_copier(config.tape_length)
            tape[2] = op.word(op.SELECT, config.direction)
            site = self.sites[self.origin]
            for i, value in enumerate(tape):
                site.genome.write(i, value)
            site.active = True
        else:
            for site in self.sites:
                for i in range(config.tape_length):
                    if self.rng.random() < config.random_fill:
                        site.genome.write(i, self.rng.randrange(1, 256))
                site.active = site.genome.read(0) != 0
        self.initial_active = sum(s.active for s in self.sites)

    def index(self, x: int, y: int, z: int) -> int:
        c = self.config
        if not (0 <= x < c.width and 0 <= y < c.height and 0 <= z < c.depth):
            raise IndexError("outside universe")
        return (z * c.height + y) * c.width + x

    def coords(self, index: int) -> tuple[int, int, int]:
        c = self.config
        if not 0 <= index < len(self.sites):
            raise IndexError("outside universe")
        z, remainder = divmod(index, c.width * c.height)
        y, x = divmod(remainder, c.width)
        return x, y, z

    def neighbor(self, index: int, direction: int) -> int | None:
        if direction not in DIRECTIONS:
            return None
        x, y, z = (a + b for a, b in zip(self.coords(index), DIRECTIONS[direction]))
        c = self.config
        if 0 <= x < c.width and 0 <= y < c.height and 0 <= z < c.depth:
            return self.index(x, y, z)
        return None

    def step(self):
        c = self.config
        for _ in range(c.energy_input):
            site = self.sites[self.rng.randrange(len(self.sites))]
            self.input += 1
            if site.energy < c.energy_cap:
                site.energy += 1
            else:
                self.capacity_rejection += 1
        order = [i for i, s in enumerate(self.sites) if s.active]
        self.rng.shuffle(order)
        for i in order:
            s = self.sites[i]
            if s.energy == 0:
                continue
            s.energy -= 1
            self.instruction_loss += 1
            instruction = s.genome.read(s.pc)
            opcode, operand = instruction >> 4, instruction & 15
            next_pc = (s.pc + 1) % c.tape_length
            if opcode == op.MOVE:
                s.pointer = (s.pointer + op.signed(operand)) % c.tape_length
            elif opcode == op.SELECT:
                s.selected = operand
            elif opcode == op.READ:
                target = self.neighbor(i, s.selected)
                s.accumulator = self.sites[target].genome.read(s.pointer) if target is not None else 0
            elif opcode == op.WRITE:
                target = self.neighbor(i, s.selected)
                if target is not None:
                    receiver = self.sites[target]
                    self.mutations += receiver.genome.write(
                        s.pointer, s.accumulator, self.rng, c.mutation)
                    if not receiver.active:
                        receiver.writers[s.pointer] = i
                    self.writes += 1
            elif opcode == op.JZ and s.pointer == 0:
                next_pc = (next_pc + op.signed(operand)) % c.tape_length
            elif opcode == op.JMP:
                next_pc = (next_pc + op.signed(operand)) % c.tape_length
            elif opcode == op.TRANSFER and operand in range(1, 7):
                target = self.neighbor(i, operand)
                if target is not None:
                    source = self.sites[target]
                    amount = min(2, source.energy, c.energy_cap - s.energy)
                    source.energy -= amount
                    s.energy += amount
                    self.transferred += amount
            s.pc = next_pc
        # Activation happens after the execution phase; new sites run next tick.
        for s in self.sites:
            active = s.genome.read(0) != 0
            if active and not s.active:
                source = s.writers[0]
                if source >= 0 and all(w == source for w in s.writers):
                    self.full_write_activations += 1
                    if s.genome.bases == self.sites[source].genome.bases:
                        self.identical_full_copies += 1
                s.active = True
                s.pc = s.pointer = s.accumulator = s.selected = 0
                s.writers = [-1] * c.tape_length
                self.activations += 1
            elif not active and s.active:
                s.active = False
                s.writers = [-1] * c.tape_length
                self.deactivations += 1
        self.tick += 1

    def snapshot(self):
        active = [s for s in self.sites if s.active]
        stored = sum(s.energy for s in self.sites)
        return {"year": self.tick, "active_sites": len(active),
                "distinct_genomes": len({bytes(s.genome.bases) for s in active}),
                "activations": self.activations, "deactivations": self.deactivations,
                "full_write_activations": self.full_write_activations,
                "identical_full_copies": self.identical_full_copies,
                "writes": self.writes, "base_mutations": self.mutations,
                "stored_energy": stored, "energy_input": self.input,
                "instruction_loss": self.instruction_loss,
                "capacity_rejection": self.capacity_rejection,
                "energy_transferred": self.transferred,
                "energy_balance_error": stored - (self.initial_energy + self.input
                                                   - self.instruction_loss - self.capacity_rejection)}

    def display(self):
        c = self.config
        return "\n\n".join("z=" + str(z) + "\n" + "\n".join(
            "".join("#" if self.sites[self.index(x, y, z)].active else "."
                    for x in range(c.width)) for y in range(c.height))
            for z in range(c.depth))
