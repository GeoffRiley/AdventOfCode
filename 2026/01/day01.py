"""
Advent of code 2026
Day 01: Dusty Shed
"""

from collections import Counter
import math
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


def part1(lines: list[str]) -> int:
    """
    Find the top three repeated values passed in the list and return the
    product of the three
    """
    counts = Counter(lines)
    top3 = counts.most_common(3)

    # print(top3)

    return math.prod([int(x) for x, _ in top3])


def part2(lines: list[str]) -> int:
    """
    Find the bottom three repeated values passed in the list and return the
    product of the three
    """

    counts = Counter(lines)
    bottom3 = counts.most_common()[-3:]

    # print(bottom3)

    return math.prod([int(x) for x, _ in bottom3])


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(1)
    else:
        input_text = dedent("""\
                57
                57
                55
                57
                76
                78
                57
                45
                43
                78
                43
                76
                43
                78
                57
                45
                57
                76
                43
                43
                76
            """).strip("\n")
    # lines = [(extract_ints(param)) for param in
    #           list(lines_to_list(input_text))]
    # lines = [lines_to_list(line) for line in input_text.split("\n\n")]
    lines = lines_to_list(input_text)

    loader.print_solution("setup", f"{len(lines)=} ...")
    loader.print_solution(
        1,
        part1(
            lines,
        ),
    )

    # if testing:
    #     input_text = dedent(
    #         """\
    #         """
    #     ).strip("\n")
    #     lines = lines_to_list(input_text)

    loader.print_solution(
        2,
        part2(
            lines,
        ),
    )


if __name__ == "__main__":
    main()
    # --
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000293        |        0.000293 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=2008 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000229        |        0.000521 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 228101132
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000309        |        0.000830 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 82294380
    # --------------------------------------------------------------------------------
