import importlib
import unittest

day07 = importlib.import_module("2026.07.day07")


class TestGiantX(unittest.TestCase):
    def test_reverse_midpoint_chain(self):
        lines = ["M is between X and A", "N is between M and B",
                 "N is at 10,20", "A is at 2,4", "B is at 4,8",
                 "UNRELATED is between MISSING and ELSEWHERE"]
        self.assertEqual(day07.part2(lines), (30, 60))

    def test_forward_relative_and_fractional_midpoint(self):
        lines = ["M is between X and A", "M is between B and C",
                 "A is -1,+2 from D", "D is at 4,4",
                 "B is at 0,0", "C is at 1,3"]
        self.assertEqual(day07.part2(lines), (-2, -3))

    def test_unresolvable(self):
        with self.assertRaises(ValueError):
            day07.part2(["M is between X and A", "A is at 1,2"])

    def test_shared_unknowns_cancel(self):
        lines = ["M is between X and A", "M is between B and A", "B is at -3,7"]
        self.assertEqual(day07.part2(lines), (-3, 7))

    def test_non_integer_result(self):
        with self.assertRaises(ValueError):
            day07.part2(["X is between A and B", "A is at 0,0", "B is at 1,0"])


if __name__ == "__main__":
    unittest.main()
