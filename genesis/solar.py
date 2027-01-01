"""OneLife v5: continuous sunlight, local resource flows and collective mechanics.
No host-code execution, fitness score or forced evolutionary outcome.
"""
from dataclasses import dataclass
from .ecosystem import Ecosystem, Config as BaseConfig, BASES, DIRS, traits, TRAIT_NAMES

OP_NAMES = ("NOP","HARVEST","MOVE","DIVIDE","MATE","SELECT","JMP","JZ",
            "SENSE","TRANSFER","DAMAGE","BOND","UNBOND","SIGNAL","REPAIR","ALU")
MIN_WORDS, VM_STEPS = 4, 8
PREFIX = 20


@dataclass(frozen=True)
class Config(BaseConfig):
    energy_input: int = 1536
    initial_food: int = 0
    max_words: int = 256

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.max_words,int) or not 8<=self.max_words<=4096:
            raise ValueError("max_words must be 8..4096")


def encode(word):
    return "".join(BASES[(word >> s)&3] for s in (6,4,2,0))


def program(dna):
    return [sum(BASES.index(b) << (6-2*j) for j,b in enumerate(dna[i:i+4]))
            for i in range(PREFIX,len(dna),4)]


FOUNDER_CODE = "ACAA"+"".join(map(encode,(0x18,0x10,0x5c,0x20,0x40,0x30,0,0x68)))


class Solar(Ecosystem):
    def __init__(self, config=Config()):
        super().__init__(config)
        self.predation_deaths = self.damage_actions = self.energy_shared = 0
        self.bonds_formed = self.bonds_broken = self.signals_sent = 0
        self.repairs = self.structural_mutations = self.instructions = 0
        self.solar_harvest = self.detritus_harvest = self.recycled_energy = 0
        self.group_moves = self.group_fissions = self.attached_births = self.neighbor_repairs = 0
        self.peak_group = 0
        self.extinction_year = 0 if not self.cells else None

    def _add(self,pos,dna,energy,generation,parents):
        if len(dna)==16:
            dna += FOUNDER_CODE
        c=super()._add(pos,dna[:16],energy,generation,parents)
        c.dna=dna
        c.code=program(dna)
        c.pc=c.reg=c.target=c.signal=0
        c.hp_max=4+2*(4*BASES.index(dna[16])+BASES.index(dna[17]))
        c.hp=c.hp_max
        c.memory=[0]*(1+4*BASES.index(dna[18])+BASES.index(dna[19]))
        c.slot=0
        c.offer=c.bond_year=-2
        c.bond_offer=0
        c.bonds=[]
        return c

    def _unlink(self,a,b):
        if b.id in a.bonds:
            a.bonds.remove(b.id)
            b.bonds.remove(a.id)
            self.bonds_broken+=1

    def _component(self,c):
        ids={c.id}
        todo=[c.id]
        while todo:
            for cid in self.cells[todo.pop()].bonds:
                if cid not in ids:
                    ids.add(cid)
                    todo.append(cid)
        return [self.cells[i] for i in sorted(ids)]

    def _link(self,a,b):
        a.bonds.append(b.id)
        b.bonds.append(a.id)
        self.bonds_formed+=1

    def _detach(self,a,b):
        self._unlink(a,b)
        left=self._component(a)
        if len(left)>=2 and b.id not in {v.id for v in left} and len(self._component(b))>=2:
            self.group_fissions+=1

    def _death(self,c,cause):
        if cause!="event":
            recovered=min(c.energy,self.config.food_cap-self.food[c.pos])
            self.food[c.pos]+=recovered
            c.energy-=recovered
            self.recycled_energy+=recovered
        for cid in c.bonds[:]:
            self._unlink(c,self.cells[cid])
        super()._death(c,cause)
        if cause=="damage":
            self.culled-=1
            self.predation_deaths+=1
        if not self.cells and self.extinction_year is None:
            self.extinction_year=self.year if cause=="event" else self.year+1

    def _sunlit(self,p):
        x,y,z=self.coords(p)
        return not any(self.occupied[self.index(x,y,k)] for k in range(z+1,self.config.depth))

    def _target(self,c,choices):
        if not choices:
            return None
        d=c.target
        if 1<=d<=6:
            x,y,z=self.coords(c.pos)
            dx,dy,dz=DIRS[d-1]
            x,y,z=x+dx,y+dy,z+dz
            cfg=self.config
            if not (0<=x<cfg.width and 0<=y<cfg.height and 0<=z<cfg.depth):
                return None
            p=self.index(x,y,z)
            return p if p in choices else None
        if d==7 and self.rng.chance(c.t[8]/100):
            high=max(self.food[p] for p in choices)
            choices=[p for p in choices if self.food[p]==high]
        elif d==12:
            high=max(self._sunlit(p) for p in choices)
            choices=[p for p in choices if self._sunlit(p)==high]
        elif d in (8,9,10,11):
            def key(p):
                v=self.cells.get(self.occupied[p])
                if v is None:
                    return 0
                return v.energy if d in (8,9) else v.signal if d==10 else v.hp
            best=(min if d in (8,11) else max)(key(p) for p in choices)
            choices=[p for p in choices if key(p)==best]
        return choices[self.rng.below(len(choices))]

    def _mutate(self,dna):
        out=[]
        for base in dna:
            if self.rng.chance(self.mutation):
                old=BASES.index(base)
                other=self.rng.below(3)
                base=BASES[other if other<old else other+1]
                self.mutations+=1
            out.append(base)
        dna="".join(out)
        if self.rng.chance(min(1,4*self.mutation)):
            words=[dna[i:i+4] for i in range(PREFIX,len(dna),4)]
            kind=self.rng.below(3)
            if kind==0 and len(words)<self.config.max_words:
                i=self.rng.below(len(words)+1)
                words.insert(i,encode(self.rng.below(256)))
            elif kind==1 and len(words)>MIN_WORDS:
                words.pop(self.rng.below(len(words)))
            elif kind==2 and len(words)<self.config.max_words:
                i=self.rng.below(len(words))
                words.insert(i,words[i])
            else:
                return dna
            self.structural_mutations+=1
            dna=dna[:PREFIX]+"".join(words)
        return dna

    def _child(self,a,b,pos,attach=False):
        dna=a.dna
        if b is not None:
            cut=1+self.rng.below(PREFIX-1)
            wordcut=self.rng.below(min(len(a.code),len(b.code))+1)
            j=PREFIX+4*wordcut
            dna=a.dna[:cut]+b.dna[cut:PREFIX]+a.dna[PREFIX:j]+b.dna[j:]
        dna=self._mutate(dna)
        if b is None:
            amount=a.energy//2
            a.energy-=amount
            generation,parents=a.generation+1,(a.id,)
            self.asexual+=1
        else:
            x,y=a.energy//4,b.energy//4
            a.energy-=x
            b.energy-=y
            amount=x+y
            generation,parents=max(a.generation,b.generation)+1,(a.id,b.id)
            self.sexual+=1
        energy=min(amount-2,traits(dna[:16])[1])
        self.spent+=amount-energy
        child=self._add(pos,dna,energy,generation,parents)
        self.births+=1
        if attach and self._pay(a):
            self._link(a,child)
            self.attached_births+=1

    def _pay(self,c):
        if c.energy<=1:
            return False
        c.energy-=1
        self.spent+=1
        return True

    def _sun(self):
        # One ray per (x,y) column, entering from +z. No stored sun reservoir.
        cfg=self.config
        columns=cfg.width*cfg.height
        base,extra=divmod(self.energy_input,columns)
        light=[0]*self.n
        self.input+=self.energy_input
        for col in range(columns):
            amount=base+int((col-self.year)%columns<extra)
            for z in range(cfg.depth-1,-1,-1):
                p=col+z*columns
                if self.occupied[p]:
                    light[p]=amount
                    break
            else:
                # Unintercepted sunlight can charge a ground chemical reservoir.
                stored=min(amount,self.config.food_cap-self.food[col])
                self.food[col]+=stored
                self.rejected+=amount-stored
        return light

    def _shift(self,group,direction):
        dx,dy,dz=DIRS[direction]
        cfg=self.config
        ids={v.id for v in group}
        dest=[]
        for v in group:
            x,y,z=self.coords(v.pos)
            x,y,z=x+dx,y+dy,z+dz
            if not (0<=x<cfg.width and 0<=y<cfg.height and 0<=z<cfg.depth):
                return None
            p=self.index(x,y,z)
            if self.occupied[p] and self.occupied[p] not in ids:
                return None
            dest.append(p)
        return dest

    def _move(self,c,proposals):
        if c.energy<=1 or not self.rng.chance(c.t[3]/100):
            return
        group=self._component(c) if c.bonds else [c]
        choices=[]
        directions={}
        for d in range(6):
            dest=self._shift(group,d)
            if dest is not None:
                p=dest[group.index(c)]
                choices.append(p)
                directions[p]=d
        p=self._target(c,choices)
        if p is None:
            return
        if c.bonds:
            proposals[c.id]=directions[p]
        elif self._pay(c):
            self.occupied[c.pos]=0
            c.pos=p
            self.occupied[p]=c.id
            self.moves+=1

    def _group_motion(self,proposals):
        seen=set()
        for cid in proposals:
            c=self.cells.get(cid)
            if not c or not c.bonds or cid in seen:
                continue
            group=self._component(c)
            seen.update(v.id for v in group)
            direction=proposals[cid]
            if not all(proposals.get(v.id)==direction and v.energy>1 for v in group):
                continue
            dest=self._shift(group,direction)
            if dest is None:
                continue
            for v in group:
                self.occupied[v.pos]=0
            for v,p in zip(group,dest):
                self._pay(v)
                v.pos=p
                self.occupied[p]=v.id
            self.moves+=len(group)
            self.group_moves+=1

    def step(self):
        if self.stopped:
            return False
        light=self._sun()
        proposals={}
        order=list(self.cells)
        self.rng.shuffle(order)
        used=set()
        for c in self.cells.values():
            c.signal=max(0,c.signal-1)
        for cid in order:
            c=self.cells.get(cid)
            if c is None:
                continue
            c.age+=1
            if c.age>=c.t[4]:
                self._death(c,"age")
                continue
            remaining=c.t[0]
            for _ in range(VM_STEPS):
                word=c.code[c.pc]
                op,n=word>>4,word&15
                c.pc=(c.pc+1)%len(c.code)
                self.instructions+=1
                if op==0:
                    if n:
                        c.memory[c.slot]=c.reg
                        c.slot=n%len(c.memory)
                        c.reg=c.memory[c.slot]
                    continue
                if op==1:
                    source=light if n>=8 else self.food
                    amount=min(remaining,c.t[1]-c.energy,source[c.pos])
                    remaining-=amount
                    source[c.pos]-=amount
                    c.energy+=amount
                    if n>=8:
                        self.solar_harvest+=amount
                    else:
                        self.detritus_harvest+=amount
                elif op==2:
                    self._move(c,proposals)
                elif op in (3,4):
                    if op==4 and self.mating:
                        c.offer=self.year
                    if cid in used or not self._ready(c):
                        continue
                    free=[p for p in self.adj[c.pos] if not self.occupied[p]]
                    if not free:
                        continue
                    b=None
                    if op==4:
                        if not self.mating or not self.rng.chance(c.t[6]/100):
                            continue
                        mates=[p for p in self.adj[c.pos] if self.occupied[p]
                               and self.occupied[p] not in used
                               and self._ready(self.cells[self.occupied[p]])
                               and self.cells[self.occupied[p]].offer>=self.year-1]
                        q=self._target(c,mates)
                        if q is None:
                            continue
                        b=self.cells[self.occupied[q]]
                    p=self._target(c,free)
                    if p is not None:
                        self._child(c,b,p,attach=n>=8)
                        used.add(cid)
                        if b is not None:
                            used.add(b.id)
                elif op==5:
                    c.target=n
                elif op in (6,7):
                    if op==6 or c.reg==0:
                        c.pc=(c.pc+(n if n<8 else n-16))%len(c.code)
                elif op==15:
                    c.reg=0 if n==0 else (c.reg+(n if n<8 else n-16))%256
                elif op==13:
                    if self._pay(c):
                        c.signal=n+1
                        self.signals_sent+=1
                elif op==14:
                    recipient=c
                    if n>=8:
                        p=self._target(c,[p for p in self.adj[c.pos] if self.occupied[p]])
                        recipient=self.cells[self.occupied[p]] if p is not None else None
                    if recipient is not None and recipient.hp<recipient.hp_max and self._pay(c):
                        recipient.hp+=1
                        self.repairs+=1
                        if recipient is not c:
                            self.neighbor_repairs+=1
                else:
                    adjacent=[p for p in self.adj[c.pos] if self.occupied[p]]
                    if op==12:
                        adjacent=[p for p in adjacent if self.occupied[p] in c.bonds]
                    p=self._target(c,adjacent)
                    b=self.cells[self.occupied[p]] if p is not None else None
                    if op==8:
                        c.reg=([c.energy,b.energy if b else 0,b.signal if b else 0,
                                int(b is not None),c.hp,self.food[c.pos],len(c.bonds),
                                b.hp if b else 0,c.age,c.energy-(b.energy if b else 0),
                                int(c.energy>=c.t[5]),int(bool(b and b.dna==c.dna)),
                                c.signal,remaining,light[c.pos],c.hp_max-c.hp][n])%256
                    elif b is not None:
                        if op==9:
                            amount=min(1+n%4,c.energy-1,b.t[1]-b.energy)
                            c.energy-=amount
                            b.energy+=amount
                            self.energy_shared+=amount
                        elif op==10 and self._pay(c):
                            b.hp-=1
                            self.damage_actions+=1
                            if b.hp<=0:
                                amount=min(b.energy,c.t[1]-c.energy)
                                c.energy+=amount
                                b.energy-=amount
                                self._death(b,"damage")
                        elif op==11 and b.id not in c.bonds:
                            c.bond_offer=b.id
                            c.bond_year=self.year
                            if b.bond_offer==c.id and b.bond_year>=self.year-1 and c.energy>1 and b.energy>1:
                                self._pay(c)
                                self._pay(b)
                                self._link(c,b)
                        elif op==12:
                            self._detach(c,b)
            c.memory[c.slot]=c.reg
            paid=min(c.t[2]+max(0,(c.hp_max-6)//4),c.energy)
            c.energy-=paid
            self.spent+=paid
            if c.energy==0:
                self._death(c,"starvation")
        self._group_motion(proposals)
        self.rejected+=sum(light)
        seen=set()
        for c in self.cells.values():
            if c.bonds and c.id not in seen:
                group=self._component(c)
                seen.update(v.id for v in group)
                self.peak_group=max(self.peak_group,len(group))
        self.year+=1
        self.peak=max(self.peak,len(self.cells))
        return True

    def snapshot(self):
        s=super().snapshot()
        cells=list(self.cells.values())
        seen=set()
        sizes=[]
        for c in cells:
            if c.id in seen or not c.bonds:
                continue
            stack=[c.id]
            seen.add(c.id)
            size=0
            while stack:
                v=stack.pop()
                size+=1
                for cid in self.cells[v].bonds:
                    if cid not in seen:
                        seen.add(cid)
                        stack.append(cid)
            sizes.append(size)
        s.update(predation_deaths=self.predation_deaths,damage_actions=self.damage_actions,
                 energy_shared=self.energy_shared,bonds_formed=self.bonds_formed,bonds_broken=self.bonds_broken,
                 signals_sent=self.signals_sent,repairs=self.repairs,structural_mutations=self.structural_mutations,
                 instructions=self.instructions,bonded_cells=len(seen),bond_count=sum(len(c.bonds) for c in cells)//2,
                 groups=len(sizes),largest_group=max(sizes,default=0),
                 mean_program_words=sum(len(c.code) for c in cells)/len(cells) if cells else 0,
                 max_program_words=max((len(c.code) for c in cells),default=0))
        s.update(solar_harvest=self.solar_harvest,detritus_harvest=self.detritus_harvest,
                 recycled_energy=self.recycled_energy,group_moves=self.group_moves,
                 group_fissions=self.group_fissions,attached_births=self.attached_births,
                 neighbor_repairs=self.neighbor_repairs,peak_group=self.peak_group,
                 mean_membrane_capacity=sum(c.hp_max for c in cells)/len(cells) if cells else 0,
                 mean_memory_slots=sum(len(c.memory) for c in cells)/len(cells) if cells else 0,
                 sunlit_cells=sum(self._sunlit(c.pos) for c in cells),
                 extinction_tick=self.extinction_year if self.extinction_year is not None else -1)
        return s

    def population(self):
        return [dict(id=c.id,pos=c.pos,dna=c.dna,energy=c.energy,age=c.age,generation=c.generation,
                     parents=c.parents,position=self.coords(c.pos),
                     complement=c.dna.translate(str.maketrans("ACGT","TGCA")),
                     traits=dict(zip(TRAIT_NAMES,c.t)),program=c.code,pc=c.pc,register=c.reg,
                     target=c.target,membrane=c.hp,membrane_capacity=c.hp_max,signal=c.signal,
                     memory=c.memory[:],slot=c.slot,bonds=c.bonds[:],offer=c.offer,
                     bond_offer=c.bond_offer,bond_year=c.bond_year,sunlit=self._sunlit(c.pos))
                for c in self.cells.values()]
