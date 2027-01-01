import unittest
from genesis.ecosystem import Config, FOUNDER
from genesis.complexity import Complexity, FOUNDER_CODE, encode, program


class ComplexityTests(unittest.TestCase):
    def pair(self, words):
        u=Complexity(Config(width=2,height=1,depth=1,founders=0,energy_input=0,mutation=0))
        a=u._add(0,FOUNDER+"".join(map(encode,words)),45,0,())
        b=u._add(1,FOUNDER+"A"*32,20,0,())
        u.initial_energy+=65
        return u,a,b

    def test_founder(self):
        self.assertEqual(program(FOUNDER+FOUNDER_CODE),[0x10,0x57,0x20,0x40,0x30,0,0,0x68])
        for i in range(256):
            self.assertEqual(program(FOUNDER+encode(i)),[i])

    def test_primitives(self):
        u,a,b=self.pair([0x90,0x90,0xd0,0xb0,0,0,0,0])
        u.step()
        self.assertEqual(u.energy_shared,2)
        self.assertEqual(u.signals_sent,1)
        self.assertEqual(a.bonds,[b.id])
        self.assertEqual(b.bonds,[a.id])
        self.assertEqual(u.snapshot()["largest_group"],2)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)
        u.event("extinction")
        self.assertEqual(u.snapshot()["bond_count"],0)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)
        u,a,b=self.pair([0xa0,0xa0,0xa0,0,0,0,0,0])
        u.step()
        self.assertEqual(u.predation_deaths,1)
        self.assertEqual(len(u.cells),1)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)
        u,a,b=self.pair([0xb0,0xc0,0,0,0,0,0,0])
        u.step()
        self.assertEqual(u.bonds_formed,1)
        self.assertEqual(u.bonds_broken,1)
        self.assertEqual(u.snapshot()["bond_count"],0)

    def test_zero_mutation_control(self):
        u=Complexity(Config(mutation=0))
        for _ in range(250):
            u.step()
        self.assertGreater(u.births,0)
        self.assertEqual(u.damage_actions+u.bonds_formed+u.energy_shared+u.signals_sent+u.structural_mutations,0)
        self.assertTrue(all(c.dna==FOUNDER+FOUNDER_CODE for c in u.cells.values()))

    def test_browser_reference(self):
        u=Complexity()
        for _ in range(1000):
            u.step()
            s=u.snapshot()
            self.assertEqual(s["energy_balance_error"],0)
            self.assertEqual(s["population"],1+s["births"]-s["deaths"])
            self.assertEqual(s["deaths"],s["starvation_deaths"]+s["age_deaths"]+s["event_deaths"]+s["predation_deaths"])
            self.assertEqual(len({c.pos for c in u.cells.values()}),len(u.cells))
            for c in u.cells.values():
                self.assertEqual(u.occupied[c.pos],c.id)
                self.assertTrue(0<c.energy<=c.t[1] and 0<c.hp<=6 and 4<=len(c.code)<=64)
                self.assertTrue(all(c.id in u.cells[i].bonds and u.cells[i].pos in u.adj[c.pos] for i in c.bonds))
        expected={"population":248,"distinct_genomes":69,"births":2022,"sexual_births":29,
                  "base_mutations":481,"deaths":1775,"moves":45749,"max_generation":29,
                  "predation_deaths":11,"damage_actions":142,"energy_shared":147,
                  "bonds_formed":11,"bonds_broken":11,"signals_sent":134,"repairs":103,
                  "structural_mutations":47,"instructions":964504,"bond_count":0,
                  "energy_balance_error":0}
        self.assertEqual({k:s[k] for k in expected},expected)


if __name__=="__main__":
    unittest.main()
