import random
import unittest
from genesis.dna3d import Config3D, Genome, Universe3D, encode, decode, DIRECTIONS


class DNA3DTests(unittest.TestCase):
    def test_encoding_and_pairing(self):
        for value in range(256):
            self.assertEqual(decode(encode(value)), value)
        g = Genome.empty(1)
        g.write(0, decode("ACGT"))
        self.assertEqual(g.strand, "ACGT")
        self.assertEqual(g.complement, "TGCA")

    def test_mutation_is_per_base_and_changes_base(self):
        g = Genome.empty(1)
        self.assertEqual(g.write(0, 0, random.Random(4), 1.0), 4)
        self.assertNotIn("A", g.strand)

    def test_neighbors_and_index(self):
        u = Universe3D(Config3D(width=3, height=3, depth=3))
        for i in range(len(u.sites)):
            self.assertEqual(u.index(*u.coords(i)), i)
        center = u.index(1, 1, 1)
        self.assertEqual(len({u.neighbor(center, d) for d in range(1, 7)}), 6)
        for d in range(1, 7):
            self.assertEqual(u.coords(u.neighbor(center, d)),
                             tuple(1+x for x in DIRECTIONS[d]))
        self.assertIsNone(u.neighbor(u.index(0, 0, 0), 6))

    def test_copy_in_each_direction(self):
        for direction in range(1, 7):
            with self.subTest(direction=direction):
                u = Universe3D(Config3D(width=3, height=3, depth=3,
                    tape_length=8, energy_input=100, mutation=0, direction=direction))
                for _ in range(300):
                    u.step()
                    self.assertEqual(u.snapshot()["energy_balance_error"], 0)
                self.assertEqual(u.snapshot()["active_sites"], 3)
                self.assertEqual(u.identical_full_copies, 2)
                self.assertEqual(u.snapshot()["base_mutations"], 0)

    def test_empty_control(self):
        u = Universe3D(Config3D(mode="random", width=2, height=2, depth=2,
                                random_fill=0))
        for _ in range(20):
            u.step()
        self.assertEqual(u.snapshot()["active_sites"], 0)

    def test_reproducible_random_run(self):
        c = Config3D(mode="random", width=3, height=3, depth=3,
                     random_fill=.4, mutation=.03, seed=7)
        a, b = Universe3D(c), Universe3D(c)
        for _ in range(100):
            a.step()
            b.step()
        self.assertEqual(a.snapshot(), b.snapshot())
        self.assertEqual([s.genome.strand for s in a.sites],
                         [s.genome.strand for s in b.sites])
        self.assertEqual(a.snapshot()["energy_balance_error"], 0)

    def test_bounds(self):
        with self.assertRaises(ValueError):
            Config3D(width=64, height=64, depth=64)


if __name__ == "__main__":
    unittest.main()
