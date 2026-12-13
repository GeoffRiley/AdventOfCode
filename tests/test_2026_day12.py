import importlib
import unittest
from textwrap import dedent

day12 = importlib.import_module("2026.12.day12")

EXAMPLE = dedent("""\
    Room "T":

    92tt9
    2929t
    TTt2T
    ttt29
    99t9t

    ##.##
    ##..#
    ..#..
    #...#
    ##.##

    Room "t":

    t9tt9
    9t2tt
    t9t9t
    tt22t
    9tt29

    ##.##
    ##..#
    ..#..
    #..##
    ##.##

    Room "9":

    92229
    ttt9t
    t2ttt
    t9t29
    9tt9t

    ##.##
    ###.#
    ..#..
    #.###
    ##.##

    Room "2":

    92299
    222t2
    222t2
    9t222
    29229

    ##.##
    #..##
    ..#..
    ##..#
    ##.##
""").splitlines()


class TestUnfathomableWorkshop(unittest.TestCase):
    def test_example_at_small_depths(self):
        for expansions, expected in ((0, 40), (1, 222), (2, 1168), (3, 6006)):
            with self.subTest(expansions=expansions):
                self.assertEqual(day12.part1(EXAMPLE, expansions=expansions), expected)

    def test_example_at_full_depth(self):
        self.assertEqual(day12.part1(EXAMPLE), 19472200)

    def test_changed_recursive_layout(self):
        lines = EXAMPLE.copy()
        lines[2:7] = ["T22TT", "TT2tt", "9TTTT", "2tTTT", "tTTt2"]
        for expansions, expected in ((0, 37), (1, 214), (2, 1386)):
            with self.subTest(expansions=expansions):
                self.assertEqual(day12.part1(lines, expansions=expansions), expected)

    def test_disconnected_doors(self):
        lines = dedent("""\
            Room "T":

            TTT
            TTT
            TTT

            #.#
            .#.
            #.#
        """).splitlines()
        with self.assertRaises(day12.NoRouteFound):
            day12.part1(lines, expansions=1)

    def test_rejects_negative_expansions(self):
        with self.assertRaisesRegex(ValueError, "negative"):
            day12.part1(EXAMPLE, expansions=-1)


if __name__ == "__main__":
    unittest.main()
