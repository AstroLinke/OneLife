"""OneLife v3: a bounded, three-dimensional digital cell ecosystem.

The rules are supplied, not emergent biology. No genome executes host code.
Integer energy and a shared xorshift32 PRNG support browser/Python replay.
"""
from dataclasses import dataclass, asdict
import math

BASES = "ACGT"
FOUNDER = "TACTGGGGCAGTAGTT"
DIRS = ((0,-1,0),(1,0,0),(0,1,0),(-1,0,0),(0,0,1),(0,0,-1))
EVENTS = ("none", "extinction", "starvation", "disaster", "stop")


class RNG:
    def __init__(self, seed):
        self.state = (seed & 0xffffffff) or 0x6d2b79f5

    def next(self):
        x = self.state
        x ^= (x << 13) & 0xffffffff
        x ^= x >> 17
        x ^= (x << 5) & 0xffffffff
        self.state = x & 0xffffffff
        return self.state

    def below(self, n):
        return self.next() * n // 4294967296

    def chance(self, p):
        return self.next() / 4294967296 < p

    def shuffle(self, seq):
        for i in range(len(seq)-1, 0, -1):
            j = self.below(i+1)
            seq[i], seq[j] = seq[j], seq[i]


def traits(dna):
    if len(dna) != 16 or any(b not in BASES for b in dna):
        raise ValueError("DNA must contain 16 A/C/G/T bases")
    g = [BASES.index(dna[i])*4 + BASES.index(dna[i+1]) for i in range(0,16,2)]
    return (1+g[0]//3, 24+4*g[1], 1+g[0]//6+g[1]//8,
            5+5*g[2], 40+12*g[3], 16+2*g[4], 5+6*g[5],
            3+g[6], 6*g[7])


TRAIT_NAMES = ("uptake", "capacity", "maintenance", "movement_pct", "lifespan",
               "birth_threshold", "mating_pct", "maturity", "sensing_pct")


@dataclass(frozen=True)
class Config:
    width: int = 8
    height: int = 6
    depth: int = 6
    founders: int = 1
    seed: int = 1
    energy_input: int = 288
    mutation: float = .005
    mating: bool = True
    food_cap: int = 40
    initial_food: int = 20

    def __post_init__(self):
        dims = (self.width, self.height, self.depth)
        if not all(isinstance(v, int) and 1 <= v <= 64 for v in dims):
            raise ValueError("dimensions must be integers 1..64")
        n = math.prod(dims)
        if n > 4096 or not 0 <= self.founders <= n:
            raise ValueError("maximum 4096 sites; founders must fit")
        if not 0 <= self.seed <= 0xffffffff:
            raise ValueError("seed must be 0..4294967295")
        if not 0 <= self.energy_input <= 10000 or not 0 <= self.initial_food <= self.food_cap <= 1000:
            raise ValueError("energy settings out of bounds")
        if not math.isfinite(self.mutation) or not 0 <= self.mutation <= 1:
            raise ValueError("mutation must be 0..1")


@dataclass
class Cell:
    id: int
    pos: int
    dna: str
    energy: int
    age: int
    generation: int
    parents: tuple

    def __post_init__(self):
        self.t = traits(self.dna)


class Ecosystem:
    def __init__(self, config=Config()):
        self.config = config
        self.rng = RNG(config.seed)
        self.n = config.width*config.height*config.depth
        self.food = [config.initial_food]*self.n
        self.occupied = [0]*self.n
        self.cells = {}
        self.year = 0
        self.next_id = 1
        self.input = self.rejected = self.spent = self.death_energy = 0
        self.births = self.sexual = self.asexual = self.mutations = 0
        self.deaths = self.starved = self.aged = self.culled = self.moves = 0
        self.peak = self.max_generation = 0
        self.energy_input, self.mutation, self.mating = config.energy_input, config.mutation, config.mating
        self.events = []
        self.stopped = False
        available = list(range(self.n))
        for i in range(config.founders):
            pos = available.pop(self.rng.below(len(available)))
            dna = FOUNDER
            if i:
                j = self.rng.below(16)
                old = BASES.index(dna[j])
                b = self.rng.below(3)
                dna = dna[:j]+BASES[b if b < old else b+1]+dna[j+1:]
            self._add(pos, dna, 24, 0, ())
        self.peak = len(self.cells)
        self.initial_energy = sum(self.food)+sum(c.energy for c in self.cells.values())
        self.adj = [self._neighbors(i) for i in range(self.n)]

    def coords(self, pos):
        c = self.config
        return pos%c.width, pos//c.width%c.height, pos//(c.width*c.height)

    def index(self, x, y, z):
        c = self.config
        return (z*c.height+y)*c.width+x

    def _neighbors(self, pos):
        x,y,z = self.coords(pos)
        c = self.config
        return [self.index(x+dx,y+dy,z+dz) for dx,dy,dz in DIRS
                if 0 <= x+dx < c.width and 0 <= y+dy < c.height and 0 <= z+dz < c.depth]

    def _add(self, pos, dna, energy, generation, parents):
        assert not self.occupied[pos]
        cell = Cell(self.next_id,pos,dna,energy,0,generation,parents)
        self.cells[cell.id] = cell
        self.occupied[pos] = cell.id
        self.next_id += 1
        self.max_generation = max(self.max_generation,generation)
        return cell

    def _death(self, cell, cause):
        self.death_energy += cell.energy
        self.occupied[cell.pos] = 0
        del self.cells[cell.id]
        self.deaths += 1
        if cause == "starvation":
            self.starved += 1
        elif cause == "age":
            self.aged += 1
        else:
            self.culled += 1

    def _ready(self, cell):
        return cell.age >= cell.t[7] and cell.energy >= cell.t[5]

    def _child(self, a, b, pos):
        dna = a.dna
        if b is not None:
            cut = 1+self.rng.below(15)
            dna = a.dna[:cut]+b.dna[cut:]
        out = []
        for base in dna:
            if self.rng.chance(self.mutation):
                old = BASES.index(base)
                other = self.rng.below(3)
                base = BASES[other if other < old else other+1]
                self.mutations += 1
            out.append(base)
        dna = "".join(out)
        if b is None:
            amount = a.energy//2
            a.energy -= amount
            generation, parents = a.generation+1, (a.id,)
            self.asexual += 1
        else:
            x,y = a.energy//4,b.energy//4
            a.energy -= x
            b.energy -= y
            amount = x+y
            generation, parents = max(a.generation,b.generation)+1,(a.id,b.id)
            self.sexual += 1
        energy = min(amount-2,traits(dna)[1])
        self.spent += amount-energy
        self._add(pos,dna,energy,generation,parents)
        self.births += 1

    def step(self):
        if self.stopped:
            return False
        for _ in range(self.energy_input):
            p = self.rng.below(self.n)
            self.input += 1
            if self.food[p] < self.config.food_cap:
                self.food[p] += 1
            else:
                self.rejected += 1
        order = list(self.cells)
        self.rng.shuffle(order)
        for cid in order:
            cell = self.cells[cid]
            uptake,cap,cost,move,life,_,_,_,sense = cell.t
            cell.age += 1
            if cell.age >= life:
                self._death(cell,"age")
                continue
            if cell.energy > 1 and self.rng.chance(move/100):
                free = [p for p in self.adj[cell.pos] if not self.occupied[p]]
                if free:
                    if self.rng.chance(sense/100):
                        richest = max(self.food[p] for p in free)
                        free = [p for p in free if self.food[p] == richest]
                    target = free[self.rng.below(len(free))]
                    self.occupied[cell.pos] = 0
                    cell.pos = target
                    self.occupied[target] = cid
                    cell.energy -= 1
                    self.spent += 1
                    self.moves += 1
            amount = min(uptake,cap-cell.energy,self.food[cell.pos])
            self.food[cell.pos] -= amount
            cell.energy += amount
            paid = min(cost,cell.energy)
            cell.energy -= paid
            self.spent += paid
            if cell.energy == 0:
                self._death(cell,"starvation")
        used = set()
        for cid in order:
            a = self.cells.get(cid)
            if a is None or cid in used or not self._ready(a):
                continue
            free = [p for p in self.adj[a.pos] if not self.occupied[p]]
            if not free:
                continue
            b = None
            if self.mating and self.rng.chance(a.t[6]/100):
                mates = [self.cells[self.occupied[p]] for p in self.adj[a.pos]
                         if self.occupied[p] and self.occupied[p] not in used
                         and self._ready(self.cells[self.occupied[p]])]
                if mates:
                    b = mates[self.rng.below(len(mates))]
            self._child(a,b,free[self.rng.below(len(free))])
            used.add(cid)
            if b is not None:
                used.add(b.id)
        self.year += 1
        self.peak = max(self.peak,len(self.cells))
        return True

    def event(self, kind):
        if kind not in EVENTS:
            raise ValueError("unknown event")
        if kind == "none":
            return
        before = self.snapshot()
        if kind == "extinction":
            for cell in list(self.cells.values()):
                self._death(cell,"event")
        elif kind == "disaster":
            ids = list(self.cells)
            self.rng.shuffle(ids)
            for cid in ids[:(9*len(ids)+9)//10]:
                self._death(self.cells[cid],"event")
        elif kind == "starvation":
            self.energy_input = 0
        elif kind == "stop":
            self.stopped = True
        self.events.append({"year":self.year,"event":kind,"before":before,
                            "after":self.snapshot()})

    def snapshot(self):
        pop = len(self.cells)
        stored = sum(self.food)+sum(c.energy for c in self.cells.values())
        return {"year":self.year,"population":pop,"distinct_genomes":len({c.dna for c in self.cells.values()}),
                "births":self.births,"sexual_births":self.sexual,"asexual_births":self.asexual,
                "base_mutations":self.mutations,"deaths":self.deaths,"starvation_deaths":self.starved,
                "age_deaths":self.aged,"event_deaths":self.culled,"moves":self.moves,
                "peak_population":self.peak,"max_generation":self.max_generation,
                "food_energy":sum(self.food),"cell_energy":sum(c.energy for c in self.cells.values()),
                "mean_uptake":sum(c.t[0] for c in self.cells.values())/pop if pop else 0,
                "mean_lifespan":sum(c.t[4] for c in self.cells.values())/pop if pop else 0,
                "energy_input":self.input,"rejected_input":self.rejected,"energy_spent":self.spent,
                "death_energy":self.death_energy,
                "energy_balance_error":stored-(self.initial_energy+self.input-self.rejected-self.spent-self.death_energy)}

    def population(self):
        return [{**asdict(c),"position":self.coords(c.pos),
                 "complement":c.dna.translate(str.maketrans("ACGT","TGCA")),
                 "traits":dict(zip(TRAIT_NAMES,c.t))} for c in self.cells.values()]
