"""A bounded, reproducible grid for Genesis experiments.

The grid is a flat list: site (x, y) lives at index y * width + x.
"""

from dataclasses import dataclass, field
import math
import random

from . import processor as op


@dataclass(frozen=True)
class Config:
    mode: str = "seeded"
    width: int = 8
    height: int = 6
    tape_length: int = 16
    energy_cap: int = 32
    energy_input: int = 24
    mutation: float = 0.001
    seed: int = 1
    random_fill: float = 0.08

    def __post_init__(self) -> None:
        if self.mode not in ("seeded", "random"):
            raise ValueError("mode must be seeded or random")
        if not (1 <= self.width <= 64 and 1 <= self.height <= 64):
            raise ValueError("width and height must be between 1 and 64")
        if self.width * self.height > 1024:
            raise ValueError("at most 1024 sites are allowed")
        if not 8 <= self.tape_length <= 64:
            raise ValueError("tape length must be between 8 and 64")
        if not 1 <= self.energy_cap <= 1000:
            raise ValueError("energy cap must be between 1 and 1000")
        if not 0 <= self.energy_input <= 100000:
            raise ValueError("energy input must be between 0 and 100000")
        if (not math.isfinite(self.mutation) or not math.isfinite(self.random_fill)
                or not 0 <= self.mutation <= 1 or not 0 <= self.random_fill <= 1):
            raise ValueError("probabilities must be between 0 and 1")


@dataclass
class Site:
    tape: list[int]
    energy: int
    active: bool = False
    pc: int = 0
    pointer: int = 0
    accumulator: int = 0
    selected: int = 0
    # For an inactive target, record which site last wrote each word.
    writers: list[int] = field(default_factory=list)


class Universe:
    def __init__(self, config: Config):
        self.config = config
        self.rng = random.Random(config.seed)
        self.sites = [
            Site([0] * config.tape_length, config.energy_cap,
                 writers=[-1] * config.tape_length)
            for _ in range(config.width * config.height)
        ]
        self.tick = 0
        self.input = 0
        self.capacity_rejection = 0
        self.instruction_loss = 0
        self.transferred = 0
        self.writes = 0
        self.mutations = 0
        self.activations = 0
        self.deactivations = 0
        self.full_write_activations = 0
        self.identical_full_copies = 0
        self.initial_active = 0

        if config.mode == "seeded":
            origin = (config.height // 2) * config.width
            self.sites[origin].tape = op.designed_copier(config.tape_length)
            self.sites[origin].active = True
            self.initial_active = 1
        else:
            for site in self.sites:
                for i in range(config.tape_length):
                    if self.rng.random() < config.random_fill:
                        site.tape[i] = self.rng.randrange(1, 256)
                site.active = site.tape[0] != 0
                self.initial_active += site.active

    def neighbor(self, index: int, direction: int) -> int | None:
        """Return a local target index; zero means the site itself."""
        if direction == 0:
            return index
        x, y = index % self.config.width, index // self.config.width
        if direction == 1:
            y -= 1
        elif direction == 2:
            x += 1
        elif direction == 3:
            y += 1
        elif direction == 4:
            x -= 1
        else:
            return None
        if 0 <= x < self.config.width and 0 <= y < self.config.height:
            return y * self.config.width + x
        return None

    def step(self) -> None:
        """Inject energy, then run at most one instruction per active site."""
        c = self.config
        for _ in range(c.energy_input):
            target = self.sites[self.rng.randrange(len(self.sites))]
            self.input += 1
            if target.energy < c.energy_cap:
                target.energy += 1
            else:
                self.capacity_rejection += 1

        order = [i for i, site in enumerate(self.sites) if site.active]
        self.rng.shuffle(order)
        for index in order:
            site = self.sites[index]
            if site.energy == 0:
                continue
            site.energy -= 1
            self.instruction_loss += 1
            instruction = site.tape[site.pc]
            opcode, operand = instruction >> 4, instruction & 15
            next_pc = (site.pc + 1) % c.tape_length

            if opcode == op.MOVE:
                site.pointer = (site.pointer + op.signed(operand)) % c.tape_length
            elif opcode == op.SELECT:
                site.selected = operand
            elif opcode == op.READ:
                target = self.neighbor(index, site.selected)
                site.accumulator = (self.sites[target].tape[site.pointer]
                                    if target is not None else 0)
            elif opcode == op.WRITE:
                target = self.neighbor(index, site.selected)
                if target is not None:
                    value = site.accumulator
                    if self.rng.random() < c.mutation:
                        # Choose uniformly from the 255 values unlike value.
                        other = self.rng.randrange(255)
                        value = other if other < value else other + 1
                        self.mutations += 1
                    receiver = self.sites[target]
                    receiver.tape[site.pointer] = value
                    if not receiver.active:
                        receiver.writers[site.pointer] = index
                    self.writes += 1
            elif opcode == op.JZ and site.pointer == 0:
                next_pc = (next_pc + op.signed(operand)) % c.tape_length
            elif opcode == op.JMP:
                next_pc = (next_pc + op.signed(operand)) % c.tape_length
            elif opcode == op.TRANSFER:
                target = self.neighbor(index, operand)
                if operand in (1, 2, 3, 4) and target is not None:
                    source = self.sites[target]
                    amount = min(2, source.energy, c.energy_cap - site.energy)
                    source.energy -= amount
                    site.energy += amount
                    self.transferred += amount
            site.pc = next_pc

        # A new processor cannot run until the following tick.
        for site in self.sites:
            should_be_active = site.tape[0] != 0
            if should_be_active and not site.active:
                writers = set(site.writers)
                if len(writers) == 1 and -1 not in writers:
                    source_index = next(iter(writers))
                    self.full_write_activations += 1
                    if site.tape == self.sites[source_index].tape:
                        self.identical_full_copies += 1
                site.active = True
                site.pc = site.pointer = site.accumulator = site.selected = 0
                site.writers = [-1] * c.tape_length
                self.activations += 1
            elif not should_be_active and site.active:
                site.active = False
                site.writers = [-1] * c.tape_length
                self.deactivations += 1
        self.tick += 1

    def snapshot(self) -> dict[str, int]:
        active = [site for site in self.sites if site.active]
        return {
            "year": self.tick,
            "active_sites": len(active),
            "distinct_active_tapes": len({tuple(site.tape) for site in active}),
            "activations": self.activations,
            "deactivations": self.deactivations,
            "full_write_activations": self.full_write_activations,
            "identical_full_copies": self.identical_full_copies,
            "writes": self.writes,
            "mutations": self.mutations,
            "stored_energy": sum(site.energy for site in self.sites),
            "energy_input": self.input,
            "instruction_loss": self.instruction_loss,
            "capacity_rejection": self.capacity_rejection,
            "energy_transferred": self.transferred,
        }

    def display(self) -> str:
        """Show active sites as # and inactive sites as dots."""
        w = self.config.width
        return "\n".join(
            "".join("#" if site.active else "." for site in self.sites[y*w:(y+1)*w])
            for y in range(self.config.height)
        )
