"""Tests for v5 solar/collective mechanics and browser reference trajectory."""
import unittest
from genesis.ecosystem import FOUNDER
from genesis.solar import Config, Solar, encode


class SolarTests(unittest.TestCase):
    def world(self,w=2,h=1,d=1,energy=0):
        return Solar(Config(width=w,height=h,depth=d,founders=0,energy_input=energy,mutation=0))

    def add(self,u,p,words,energy=35,extra="ACAA"):
        c=u._add(p,FOUNDER+extra+"".join(map(encode,words)),energy,0,())
        u.initial_energy+=energy
        u.extinction_year=None
        return c

    def test_light_and_transfer(self):
        u=self.world(1,1,2,32)
        a=self.add(u,0,[0x18,0,0,0,0,0,0,0])
        b=self.add(u,1,[0x18,0x90,0,0,0,0,0,0])
        u.step()
        self.assertEqual(u.solar_harvest,5)
        self.assertEqual(u.energy_shared,1)
        self.assertEqual(u.snapshot()["sunlit_cells"],1)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_bond_consent_and_extinction(self):
        u=self.world()
        a=self.add(u,0,[0xb0,0,0,0,0,0,0,0])
        b=self.add(u,1,[0,0,0,0,0,0,0,0])
        u.step()
        self.assertFalse(a.bonds)
        b.code[0]=0xb0
        u.step()
        self.assertEqual(a.bonds,[b.id])
        self.assertEqual(b.bonds,[a.id])
        u.event("extinction")
        self.assertEqual(u.extinction_year,2)
        self.assertEqual(u.snapshot()["bond_count"],0)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_group_motion_and_fission(self):
        u=self.world(4,2,1)
        cells=[self.add(u,p,[0]*8) for p in range(4)]
        for a,b in zip(cells,cells[1:]):
            u._link(a,b)
        u._group_motion({c.id:2 for c in cells})
        self.assertEqual([c.pos for c in cells],[4,5,6,7])
        self.assertEqual(u.group_moves,1)
        u._detach(cells[1],cells[2])
        self.assertEqual(u.group_fissions,1)
        self.assertEqual(u.snapshot()["groups"],2)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_equal_damage_and_repair(self):
        u=self.world()
        a=self.add(u,0,[0xa0,0,0,0,0,0,0,0])
        b=self.add(u,1,[0xe0,0,0,0,0,0,0,0])
        b.hp=4
        u.step()
        self.assertEqual(b.hp,4)
        self.assertEqual(u.damage_actions,1)
        self.assertEqual(u.repairs,1)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_neighbor_repair_and_attached_birth(self):
        u=self.world()
        a=self.add(u,0,[0xe8,0,0,0,0,0,0,0])
        b=self.add(u,1,[0]*8)
        b.hp=2
        u.step()
        self.assertEqual(b.hp,3)
        self.assertEqual(u.neighbor_repairs,1)
        u=self.world()
        a=self.add(u,0,[0x38,0,0,0,0,0,0,0])
        a.age=5
        u.step()
        self.assertEqual(u.attached_births,1)
        self.assertEqual(u.snapshot()["largest_group"],2)

    def test_memory_capacity(self):
        u=self.world()
        c=self.add(u,0,[0xf1,0x01,0xf2,0x02,0xf3,0x01,0x00,0x00],extra="ATAG")
        u.step()
        self.assertEqual(c.hp_max,10)
        self.assertEqual(len(c.memory),3)
        self.assertEqual(c.memory,[1,2,3])

    def test_zero_mutation(self):
        u=Solar(Config(mutation=0))
        for _ in range(250):
            u.step()
        self.assertGreater(u.births,0)
        self.assertEqual(u.damage_actions+u.bonds_formed+u.energy_shared+u.signals_sent+u.structural_mutations,0)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_reference(self):
        u=Solar()
        for _ in range(1000):
            u.step()
            s=u.snapshot()
            self.assertEqual(s["energy_balance_error"],0)
            self.assertEqual(s["population"],1+s["births"]-s["deaths"])
            self.assertEqual(s["deaths"],s["predation_deaths"]+s["starvation_deaths"]+s["age_deaths"]+s["event_deaths"])
            self.assertEqual(len({c.pos for c in u.cells.values()}),len(u.cells))
            for c in u.cells.values():
                self.assertTrue(0<c.energy<=c.t[1] and 0<c.hp<=c.hp_max and 4<=len(c.code)<=u.config.max_words)
                self.assertEqual(u.occupied[c.pos],c.id)
                self.assertTrue(all(c.id in u.cells[i].bonds and u.cells[i].pos in u.adj[c.pos] for i in c.bonds))
        expected=dict(population=68,births=6216,deaths=6149,predation_deaths=419,
                      solar_harvest=219581,energy_shared=251,attached_births=5778,
                      bonded_cells=54,bond_count=39,groups=15,largest_group=6,peak_group=80,
                      group_moves=140,group_fissions=0,neighbor_repairs=26,
                      base_mutations=1613,structural_mutations=135,energy_balance_error=0)
        self.assertEqual({k:s[k] for k in expected},expected)


if __name__=="__main__":
    unittest.main()
