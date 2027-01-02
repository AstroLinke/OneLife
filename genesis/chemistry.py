"""OneLife v6: coarse-grained chemistry, climate and spatial resource ecology."""
from dataclasses import dataclass
import math
from .solar import Solar, Config as SolarConfig, encode
from .ecosystem import BASES

SPECIES=("H2O","CO2","O2","CH2O","N","P","S")
ELEMENTS=("H","C","N","O","P","S")
# Rows are species, columns are elemental counts. N/P/S are abstract nutrient tokens.
ATOMS=((2,0,0,1,0,0),(0,1,0,2,0,0),(0,0,0,2,0,0),
       (2,1,0,1,0,0),(0,0,1,0,0,0),(0,0,0,0,1,0),(0,0,0,0,0,1))
BODY=(0,3,4,5,6)
FOUNDER_WORDS=(0x18,0x10,0x12,0x13,0x14,0x15,0x16,0x50,0x20,0x40,0x30,0,0)
# Circular instruction pointer wraps naturally.

@dataclass(frozen=True)
class Config(SolarConfig):
    width:int=32
    height:int=32
    depth:int=32
    energy_input:int=65536
    diffusion:int=512
    day_length:int=16
    season_length:int=1200
    temperature:int=24
    climate_amplitude:int=8
    gravity:bool=True

    def __post_init__(self):
        if not all(isinstance(v,int) and 1<=v<=128 for v in (self.width,self.height,self.depth)):
            raise ValueError("dimensions must be 1..128")
        n=self.width*self.height*self.depth
        if n>262144 or not 0<=self.founders<=min(n,4096):
            raise ValueError("maximum 262144 sites and 4096 founders")
        if not 0<=self.seed<=0xffffffff or not 0<=self.energy_input<=1000000:
            raise ValueError("invalid seed or solar flux")
        if not 0<=self.initial_food<=self.food_cap<=1000 or not math.isfinite(self.mutation) or not 0<=self.mutation<=1:
            raise ValueError("invalid energy/mutation settings")
        if not 13<=self.max_words<=4096 or not 0<=self.diffusion<=100000:
            raise ValueError("invalid genome/diffusion bounds")
        if not 8<=self.day_length<=1000000 or not 8<=self.season_length<=10000000:
            raise ValueError("invalid climate periods")
        if not -50<=self.temperature<=100 or not 0<=self.climate_amplitude<=50:
            raise ValueError("invalid temperature settings")


class Chemistry(Solar):
    def __init__(self,config=Config()):
        super().__init__(config)
        self.waterline=max(1,config.depth//2)
        if not config.founders:
            self.extinction_year=None
        for c in self.cells.values():
            self.occupied[c.pos]=0
        surface=(self.waterline-1)*config.width*config.height
        for c in self.cells.values():
            p=surface+c.pos%(config.width*config.height)
            if self.occupied[p]:
                p=next(i for i,v in enumerate(self.occupied) if not v)
            c.pos=p
            self.occupied[p]=c.id
        self.chem=[[0]*self.n for _ in SPECIES]
        for p in range(self.n):
            z=self.coords(p)[2]
            wet=z<self.waterline
            values=(16 if wet else 1,8 if wet else 12,8 if wet else 16,
                    6 if z==0 else 2 if wet else 0,
                    12 if z==0 else 3 if wet else 0,
                    12 if z==0 else 3 if wet else 0,
                    12 if z==0 else 3 if wet else 0)
            for k,v in enumerate(values):
                self.chem[k][p]=v
        self.material_shared=self.material_harvest=0
        self.photo_reactions=self.respiration_reactions=self.abiotic_respiration=0
        self.diffusion_moves=self.gravity_moves=self.thermal_cost=0
        self.initial_atoms=self._atom_totals()
        self.initial_energy+=self._species_totals()[3]

    def _add(self,pos,dna,energy,generation,parents):
        if len(dna)==16:
            dna+="ACAA"+"".join(map(encode,FOUNDER_WORDS))
        c=super()._add(pos,dna,energy,generation,parents)
        c.reserve=[0]*len(SPECIES)
        return c

    def _species_totals(self):
        totals=[sum(a) for a in self.chem]
        for c in self.cells.values():
            for k in BODY:
                totals[k]+=1+c.reserve[k]
        return totals

    def _atom_totals(self):
        totals=self._species_totals()
        return [sum(totals[k]*ATOMS[k][i] for k in range(len(SPECIES))) for i in range(6)]

    def _ready(self,c):
        return super()._ready(c) and all(c.reserve[k]>=1 for k in BODY)

    def _child(self,a,b,pos,attach=False):
        for k in BODY:
            a.reserve[k]-=1
        super()._child(a,b,pos,attach)

    def _death(self,c,cause):
        for k in BODY:
            self.chem[k][c.pos]+=1+c.reserve[k]
        super()._death(c,cause)

    def _triangle(self,period):
        phase=self.year%period
        return (2*min(phase,period-phase)*100)//period

    def temperature(self,p):
        z=self.coords(p)[2]
        a=self.config.climate_amplitude
        return self.config.temperature+(2*self._triangle(self.config.season_length)-100)*a//100+(self._triangle(self.config.day_length)-50)*a//100-max(0,self.waterline-1-z)//4

    def pressure(self,p):
        return max(0,self.waterline-1-self.coords(p)[2])

    def _stress(self,c):
        t=self.temperature(c.pos)
        cost=max(0,5-t,t-40)//5+max(0,self.pressure(c.pos)-c.hp_max)//8
        self.thermal_cost+=min(cost,max(0,c.energy-c.t[2]-max(0,(c.hp_max-6)//4)))
        return cost

    def _phase(self):
        return ((self.year%self.config.day_length)*8//self.config.day_length+3)%8

    def _direction(self):
        phase=self._phase()
        return 0 if phase in (0,7) else -1 if phase in (1,2) else 1 if phase in (5,6) else 2

    def _sunlit(self,p):
        d=self._direction()
        if not d or not self.energy_input:
            return False
        x,y,z=self.coords(p)
        cfg=self.config
        if d==2:
            return not any(self.occupied[self.index(x,y,k)] for k in range(z+1,cfg.depth))
        return not any(self.occupied[self.index(k,y,z)] for k in (range(x+1,cfg.width) if d==1 else range(x-1,-1,-1)))

    def _photo(self,p):
        a=self.chem
        if a[0][p] and a[1][p] and 0<=self.temperature(p)<=50:
            a[0][p]-=1
            a[1][p]-=1
            a[2][p]+=1
            a[3][p]+=1
            self.photo_reactions+=1
            return True
        return False

    def _respire(self,p):
        a=self.chem
        if a[2][p] and a[3][p] and 0<=self.temperature(p)<=60:
            a[2][p]-=1
            a[3][p]-=1
            a[0][p]+=1
            a[1][p]+=1
            self.respiration_reactions+=1
            return True
        return False

    def _diffuse(self):
        for _ in range(self.config.diffusion):
            p=self.rng.below(self.n)
            adj=self.adj[p]
            if not adj:
                continue
            q=adj[self.rng.below(len(adj))]
            k=self.rng.below(len(SPECIES))
            a=self.chem[k]
            if a[p]>a[q]+1:
                a[p]-=1
                a[q]+=1
                self.diffusion_moves+=1
            elif a[q]>a[p]+1:
                a[q]-=1
                a[p]+=1
                self.diffusion_moves+=1
            # Low-frequency background reverse reaction releases heat, not cell energy.
            if self.rng.below(16)==0 and self._respire(p):
                self.abiotic_respiration+=1
                self.spent+=1

    def _sun(self):
        cfg=self.config
        d=self._direction()
        light=[0]*self.n
        if not d:
            return light
        flux=self.energy_input*(50+self._triangle(cfg.season_length))//100
        if d!=2:
            flux//=2
        self.input+=flux
        count=cfg.width*cfg.height if d==2 else cfg.height*cfg.depth
        base,extra=divmod(flux,count)
        tops={}
        for c in self.cells.values():
            x,y,z=self.coords(c.pos)
            ray=y*cfg.width+x if d==2 else z*cfg.height+y
            level=z if d==2 else x*d
            if ray not in tops or level>tops[ray][0]:
                tops[ray]=(level,c.pos)
        for ray in range(count):
            amount=base+int((ray-self.year)%count<extra)
            if not amount:
                continue
            if ray in tops:
                p=tops[ray][1]
                light[p]=amount
            else:
                p=ray if d==2 else self.index(cfg.width-1 if d==-1 else 0,ray%cfg.height,ray//cfg.height)
                if self._photo(p):
                    amount-=1
                stored=min(amount,cfg.food_cap-self.food[p])
                self.food[p]+=stored
                self.rejected+=amount-stored
        return light

    def _harvest(self,c,n,remaining,light):
        p=c.pos
        if 2<=n<=6:
            k=BODY[n-2]
            if c.reserve[k]<16 and self.chem[k][p]:
                c.reserve[k]+=1
                self.chem[k][p]-=1
                self.material_harvest+=1
            return 0
        if n==7:
            if c.energy<c.t[1] and remaining and self._respire(p):
                c.energy+=1
                return 1
            return 0
        if n>=12:
            if light[p] and self._photo(p):
                light[p]-=1
            return 0
        source=light if n>=8 else self.food
        amount=min(remaining,c.t[1]-c.energy,source[p])
        source[p]-=amount
        c.energy+=amount
        if n>=8:
            self.solar_harvest+=amount
        else:
            self.detritus_harvest+=amount
        return amount

    def _transfer(self,a,b,n):
        if n<4:
            amount=min(1+n,a.energy-1,b.t[1]-b.energy)
            a.energy-=amount
            b.energy+=amount
            self.energy_shared+=amount
        else:
            k=BODY[(n-4)%5]
            if a.reserve[k] and b.reserve[k]<16:
                a.reserve[k]-=1
                b.reserve[k]+=1
                self.material_shared+=1

    def _gravity(self):
        if not self.config.gravity:
            return
        seen=set()
        for c in list(self.cells.values()):
            if c.id in seen:
                continue
            group=self._component(c) if c.bonds else [c]
            seen.update(v.id for v in group)
            force=sum(1 if self.coords(v.pos)[2]<self.waterline and v.hp_max<=10 else -1 for v in group)
            if not force:
                continue
            direction=4 if force>0 else 5
            # Buoyant members cannot lift a group entirely into air.
            if force>0 and not any(self.coords(v.pos)[2]+1<self.waterline for v in group):
                continue
            dest=self._shift(group,direction)
            if dest is None:
                continue
            for v in group:
                self.occupied[v.pos]=0
            for v,p in zip(group,dest):
                v.pos=p
                self.occupied[p]=v.id
            self.gravity_moves+=len(group)

    def step(self):
        if self.stopped:
            return False
        self._diffuse()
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
            remaining=2*c.t[0]
            for _ in range(16):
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
                    remaining-=self._harvest(c,n,remaining,light)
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
                                c.signal,self.chem[BODY[c.slot%5]][c.pos],light[c.pos],self.temperature(c.pos)][n])%256
                    elif b is not None:
                        if op==9:
                            self._transfer(c,b,n)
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
            paid=min(c.t[2]+max(0,(c.hp_max-6)//4)+self._stress(c),c.energy)
            c.energy-=paid
            self.spent+=paid
            if c.energy==0:
                self._death(c,"starvation")
        self._group_motion(proposals)
        self._gravity()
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
        totals=self._species_totals()
        atoms=[sum(totals[k]*ATOMS[k][i] for k in range(len(SPECIES))) for i in range(6)]
        s["energy_balance_error"]+=totals[3]
        s.update(matter_balance_error=sum(abs(a-b) for a,b in zip(atoms,self.initial_atoms)),
                 organic_energy=totals[3],photo_reactions=self.photo_reactions,
                 respiration_reactions=self.respiration_reactions,abiotic_respiration=self.abiotic_respiration,
                 diffusion_moves=self.diffusion_moves,gravity_moves=self.gravity_moves,
                 material_harvest=self.material_harvest,material_shared=self.material_shared,
                 thermal_cost=self.thermal_cost,pressure_max=max((self.pressure(c.pos) for c in self.cells.values()),default=0),temperature_surface=self.temperature((self.waterline-1)*self.config.width*self.config.height),
                 sun_direction=self._direction(),waterline=self.waterline)
        s.update({key:totals[k] for k,key in enumerate(SPECIES)})
        s.update({"atoms_"+key:atoms[k] for k,key in enumerate(ELEMENTS)})
        return s

    def population(self):
        return [dict(v,reserve=self.cells[v["id"]].reserve[:],
                     temperature=self.temperature(v["pos"]),pressure=self.pressure(v["pos"])) for v in super().population()]

    def environment(self):
        return dict(species=SPECIES,concentrations=self.chem,stored_energy=self.food,
                    waterline=self.waterline,rng_state=self.rng.state)
