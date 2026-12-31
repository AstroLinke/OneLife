import unittest
from genesis.ecosystem import Config, Ecosystem, RNG, FOUNDER, traits


class EcosystemTests(unittest.TestCase):
    def test_rng(self):
        r = RNG(1)
        self.assertEqual([r.next() for _ in range(3)], [270369,67634689,2647435461])

    def test_founder_and_neighbors(self):
        u = Ecosystem(Config(width=3,height=3,depth=3))
        self.assertEqual(len(u.adj[u.index(1,1,1)]),6)
        self.assertEqual(len(u.adj[u.index(0,0,0)]),3)
        self.assertEqual(next(iter(u.cells.values())).dna,FOUNDER)
        self.assertEqual(traits(FOUNDER)[0],5)

    def test_ecosystem_invariants(self):
        u = Ecosystem()
        for _ in range(400):
            u.step()
            s = u.snapshot()
            self.assertEqual(s["energy_balance_error"],0)
            self.assertEqual(s["population"],u.config.founders+s["births"]-s["deaths"])
            self.assertEqual(s["births"],s["sexual_births"]+s["asexual_births"])
            self.assertEqual(len({c.pos for c in u.cells.values()}),len(u.cells))
            for c in u.cells.values():
                self.assertEqual(u.occupied[c.pos],c.id)
                self.assertGreater(c.energy,0)
                self.assertLessEqual(c.energy,c.t[1])
        self.assertGreater(u.births,0)
        self.assertGreater(u.moves,0)
        self.assertGreater(u.sexual,0)
        self.assertGreater(u.mutations,0)
        self.assertGreater(u.deaths,0)

    def test_controls_and_repeatability(self):
        cfg = Config(mating=False,mutation=0)
        a,b = Ecosystem(cfg),Ecosystem(cfg)
        for _ in range(150):
            a.step()
            b.step()
        self.assertEqual(a.snapshot(),b.snapshot())
        self.assertEqual(a.population(),b.population())
        self.assertEqual(a.sexual,0)
        self.assertEqual(a.mutations,0)
        self.assertGreater(a.asexual,0)
        self.assertTrue(all(c.dna==FOUNDER for c in a.cells.values()))

    def test_extinction_and_empty(self):
        u = Ecosystem()
        for _ in range(30):
            u.step()
        u.event("extinction")
        self.assertEqual(u.events[-1]["year"],30)
        self.assertGreater(u.events[-1]["before"]["population"],0)
        self.assertEqual(u.events[-1]["after"]["population"],0)
        for _ in range(10):
            u.step()
        self.assertEqual(u.snapshot()["population"],0)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)
        self.assertEqual(Ecosystem(Config(founders=0)).snapshot()["population"],0)

    def test_disaster_starvation_stop(self):
        u = Ecosystem(Config(founders=20))
        u.event("disaster")
        self.assertEqual(len(u.cells),2)
        u.event("starvation")
        prior = u.input
        u.step()
        self.assertEqual(u.input,prior)
        u.event("stop")
        self.assertFalse(u.step())
        self.assertEqual(u.year,1)
        self.assertEqual(u.snapshot()["energy_balance_error"],0)

    def test_bounds(self):
        with self.assertRaises(ValueError):
            Config(width=64,height=64,depth=64)


if __name__ == "__main__":
    unittest.main()
