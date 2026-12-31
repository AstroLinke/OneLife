"""Behavior checks for the small bounded model."""

import unittest

from genesis.processor import designed_copier
from genesis.universe import Config, Universe


class SimulationTests(unittest.TestCase):
    def test_designed_seed_copies_without_mutation(self):
        world = Universe(Config(width=3, height=1, mutation=0, seed=7))
        for _ in range(500):
            world.step()
        self.assertGreaterEqual(world.snapshot()["active_sites"], 2)
        self.assertGreaterEqual(world.full_write_activations, 1)
        self.assertGreaterEqual(world.identical_full_copies, 1)
        self.assertEqual(world.sites[1].tape, designed_copier(16))

    def test_empty_random_start_does_not_create_a_seed(self):
        world = Universe(Config(mode="random", random_fill=0, mutation=0))
        for _ in range(100):
            world.step()
        self.assertEqual(world.snapshot()["active_sites"], 0)
        self.assertEqual(world.activations, 0)

    def test_energy_accounting(self):
        config = Config(mode="random", random_fill=0.4, seed=23)
        world = Universe(config)
        initial = world.snapshot()["stored_energy"]
        for _ in range(200):
            world.step()
        final = world.snapshot()
        self.assertEqual(
            final["stored_energy"],
            initial + final["energy_input"] - final["instruction_loss"]
            - final["capacity_rejection"],
        )

    def test_same_seed_repeats_same_result(self):
        config = Config(mode="random", random_fill=0.5, mutation=0.2, seed=11)
        first, second = Universe(config), Universe(config)
        for _ in range(150):
            first.step()
            second.step()
        self.assertEqual(first.snapshot(), second.snapshot())
        self.assertEqual([s.tape for s in first.sites],
                         [s.tape for s in second.sites])

    def test_mutation_changes_a_written_word(self):
        world = Universe(Config(width=2, height=1, mutation=1, energy_input=0))
        for _ in range(4):
            world.step()
        self.assertEqual(world.mutations, 1)
        self.assertNotEqual(world.sites[1].tape[-1], 0)

    def test_bounds_are_rejected(self):
        with self.assertRaises(ValueError):
            Config(width=1000)
        with self.assertRaises(ValueError):
            Config(tape_length=7)


if __name__ == "__main__":
    unittest.main()
