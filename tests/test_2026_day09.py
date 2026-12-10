import importlib
import unittest

day09 = importlib.import_module("2026.09.day09")

SMALL = """\
...#..
......
F...F.
L..7..
......
...#..""".splitlines()

LARGE = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".splitlines()


class TestPeacefulParlor(unittest.TestCase):
    def test_part1_examples(self):
        self.assertEqual(day09.part1(SMALL), 290521)
        self.assertEqual(day09.part1(LARGE), 1853455)

    def test_horizontal_corner_connections(self):
        for tile in ("F", "L"):
            grid = day09.parse_grid([tile + "."])
            self.assertTrue(day09.get_connected_directions(grid, 1, 0) & day09.CONNECTED_LEFT)
        for tile in ("7", "J"):
            grid = day09.parse_grid(["." + tile])
            self.assertTrue(day09.get_connected_directions(grid, 0, 0) & day09.CONNECTED_RIGHT)

    def test_part2_examples(self):
        self.assertEqual(day09.part2(SMALL), 662985)
        self.assertEqual(day09.part2(LARGE), 2663193)

    def test_part2_avoids_separate_loops(self):
        grid = day09.parse_grid(["....", "...."])
        day09.repair_traces(grid)
        self.assertEqual(
            ["".join(grid[x, y] for x in range(4)) for y in range(2)],
            ["F--7", "L--J"],
        )

    def test_part2_rejects_disconnected_or_impossible_boards(self):
        for lines in (["F7#F7", "LJ#LJ"], ["."]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                day09.part2(lines)


if __name__ == "__main__":
    unittest.main()
