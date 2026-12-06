import importlib
import unittest

day06 = importlib.import_module("2026.06.day06")
Point = day06.Point


class TestGridOrientation(unittest.TestCase):
    lines = ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]

    def test_example(self):
        self.assertEqual(day06.part2(self.lines, 7, [Point(11, 20), Point(10, 22),
                                                     Point(12, 20)]), Point(12, 22))

    def test_all_orientations(self):
        coords = {1: (0, 1), 2: (2, 0), 3: (0, 2), 7: (2, 2)}
        for swap in (False, True):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    def transform(light):
                        x, y = coords[light]
                        if swap:
                            x, y = y, x
                        return Point(10 + sx * x, 20 + sy * y)

                    with self.subTest(swap=swap, sx=sx, sy=sy):
                        settings = [transform(light) for light in (1, 2, 3)]
                        self.assertEqual(day06.part2(self.lines, 7, settings), transform(7))

    def test_inconsistent_settings(self):
        with self.assertRaises(ValueError):
            day06.part2(self.lines, 7, [Point(11, 20), Point(10, 22), Point(100, 100)])

    def test_ambiguous_settings(self):
        lines = ["1-4,5", "4-6,2", "6-7", "5-2,8", "2-7,9", "7-3", "8-9", "9-3"]
        settings = [Point(0, 0), Point(1, 1), Point(2, 2)]
        with self.assertRaises(ValueError):
            day06.part2(lines, 4, settings)
        self.assertEqual(day06.part2(lines, 2, settings), Point(1, 1))

    def test_missing_lights_and_settings(self):
        with self.assertRaises(ValueError):
            day06.part2(self.lines, 99, [Point(11, 20), Point(10, 22), Point(12, 20)])
        with self.assertRaises(ValueError):
            day06.part2(self.lines, 7, [Point(11, 20)])


class TestGridArrangement(unittest.TestCase):
    def test_example(self):
        graph = day06.build_graph(["7-8", "6-9,8", "1-4,6", "5-7,6,2",
                                   "9-2,4", "3-1", "8-3"])
        grid = day06.arrange_grid(graph)
        self.assertEqual(grid[1, 1], 6)
        self.assertEqual(set(grid.grid.values()), set(range(1, 10)))

    def test_square_grids(self):
        for size in (2, 3, 5):
            with self.subTest(size=size):
                graph = {}
                for y in range(size):
                    for x in range(size):
                        light = y * size + x
                        graph[light] = [ny * size + nx for nx, ny in
                                        ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                                        if 0 <= nx < size and 0 <= ny < size]
                grid = day06.arrange_grid(graph)
                self.assertEqual(set(grid.grid.values()), set(graph))
                for (x, y), light in grid.grid.items():
                    adjacent = {grid[nx, ny] for nx, ny in
                                ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))}
                    adjacent.discard(None)
                    self.assertEqual(adjacent, set(graph[light]))

    def test_invalid_graph(self):
        with self.assertRaises(ValueError):
            day06.arrange_grid({1: [2], 2: [1]})
