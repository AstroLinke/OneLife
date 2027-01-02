"""v6 conservation and deterministic browser-reference tests."""
import unittest
from genesis.chemistry import Config, Chemistry, BODY

class ChemistryTests(unittest.TestCase):
    def config(self, **kw):
        c=dict(width=8,height=8,depth=8,energy_input=4096,diffusion=128)
        c.update(kw)
        return Config(**c)

    def check(self,u):
        s=u.snapshot()
        self.assertEqual(s["matter_balance_error"],0)
        self.assertEqual(s["energy_balance_error"],0)
        self.assertEqual(s["population"],u.config.founders+s["births"]-s["deaths"])
        self.assertTrue(all(v>=0 for a in u.chem for v in a))
        for c in u.cells.values():
            self.assertEqual(u.occupied[c.pos],c.id)
            self.assertTrue(all(0<=v<=16 for v in c.reserve))
            self.assertTrue(all(c.id in u.cells[i].bonds and u.cells[i].pos in u.adj[c.pos] for i in c.bonds))
        return s

    def test_reference(self):
        u=Chemistry(self.config())
        for _ in range(1000):
            u.step()
            s=self.check(u)
        expected=dict(population=83,births=2455,deaths=2373,peak_group=50,
                      bonded_cells=45,group_moves=59,material_shared=105,
                      photo_reactions=3921,respiration_reactions=3401)
        self.assertEqual({k:s[k] for k in expected},expected)
        u.event("extinction")
        self.check(u)

    def test_cell_free(self):
        u=Chemistry(self.config(founders=0))
        for _ in range(100):
            u.step()
            s=self.check(u)
        self.assertIsNone(u.extinction_year)
        self.assertEqual(s["photo_reactions"],1374)
        self.assertEqual(s["respiration_reactions"],481)

    def test_large_extinction(self):
        u=Chemistry()
        while u.cells and u.year<200:
            u.step()
            s=self.check(u)
        self.assertEqual(u.extinction_year,170)
        self.assertEqual(s["births"],9)
        self.assertEqual(s["deaths"],10)

    def test_material_requirement_and_transfer(self):
        u=Chemistry(self.config(founders=2))
        a,b=list(u.cells.values())
        a.age=a.t[7]
        a.energy=a.t[5]
        self.assertFalse(u._ready(a))
        for k in BODY:
            a.reserve[k]=1
            u.chem[k][a.pos]-=1
        self.assertTrue(u._ready(a))
        u._transfer(a,b,4)
        self.assertFalse(u._ready(a))
        self.assertEqual(b.reserve[BODY[0]],1)
        # Initial energy modified directly in this engineered fixture; atom count still conserved.
        self.assertEqual(u._atom_totals(),u.initial_atoms)

if __name__=="__main__":
    unittest.main()
