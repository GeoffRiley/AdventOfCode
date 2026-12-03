"""
Advent of code 2026
Day 03: Foggy Forest
"""

# from collections import Counter
from itertools import product

# import math
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list

FOREST = "."
TREE = "#"


def part1(lines: list[str]) -> int:
    """
    Given a list of strings representing the forest, count the number
    of times that a square of trees is encountered. A square of trees
    is defined as an area of the forest where all four corners are
    trees (#). The forest is represented as a grid of characters, where
    '.' represents an open square and '#' represents a tree. The minimum
    size of a square is 2x2, and the function should check for all possible
    squares up to the size of the forest.

    The function should return the total count of such squares found in the
    forest.

    Args:
        lines (list[str]): A list of strings representing the forest grid.
    """
    # Convert the list of strings into a 2D grid (list of lists)
    forest = [list(line) for line in lines]
    rows = len(forest)
    cols = len(forest[0]) if rows > 0 else 0

    count = 0
    # Iterate over all possible top-left corners of squares
    for i, j in product(range(rows - 1), range(cols - 1)):
        # Check for squares of increasing size starting from the
        # top-left corner (i, j)
        for size in range(2, min(rows - i, cols - j) + 1):
            if (
                forest[i][j] == TREE
                and forest[i][j + size - 1] == TREE
                and forest[i + size - 1][j] == TREE
                and forest[i + size - 1][j + size - 1] == TREE
            ):
                count += 1

    return count


def part2(lines: list[str]) -> int:
    """
    As with part1, we are given a list of strings representing the forest,
    and we need to count the number of squares of trees. However, in this part,
    the definition of a square of trees is slightly different. A square of
    trees is defined as an area of the forest where all four corners are
    trees (#), but the square can be rotated. This means that we need to
    check for squares of trees aligned off the grid axes as well.

    Each of these examples contain one square each:
        Example 1:
            #...#
            .....
            .....
            .....
            #...#
        Example 2:
            .#...
            ....#
            .....
            #....
            ...#.
        Example 3:
            ..#..
            .....
            #...#
            .....
            ..#..
        Example 4:
            ....#..
            .......
            #......
            .......
            ......#
            .......
            ..#....

    The function should return the total count of such squares found in the
    forest, considering both axis-aligned and rotated squares.
    """
    # Convert the list of strings into a 2D grid (list of lists)
    forest = [list(line) for line in lines]
    rows = len(forest)
    cols = len(forest[0]) if rows > 0 else 0

    count = 0
    # Iterate over all possible top-left corners of squares
    for i, j in product(range(rows - 1), range(cols - 1)):
        # Check for squares of increasing size starting from the
        # top-left corner (i, j)
        for size in range(2, min(rows - i, cols - j) + 1):
            if (
                forest[i][j] == TREE
                and forest[i][j + size - 1] == TREE
                and forest[i + size - 1][j] == TREE
                and forest[i + size - 1][j + size - 1] == TREE
            ):
                count += 1

            # Check for rotated squares with corners at each point between
            # the top-left and the top-right minus one. This checks for
            # squares that are rotated at all angles.
            #
            #     .#...  [i][j+offset]
            #     ....#  [i+offset][j+size-1]
            #     .....
            #     .....
            #     #....  [i+size-1-offset][j]
            #     ...#.  [i+size-1][j+size-1-offset]
            #
            for offset in range(1, size - 1):
                if (
                    forest[i][j + offset] == TREE
                    and forest[i + offset][j + size - 1] == TREE
                    and forest[i + size - 1 - offset][j] == TREE
                    and forest[i + size - 1][j + size - 1 - offset] == TREE
                ):
                    count += 1
    return count


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(3)
    else:
        input_text = dedent("""\
            #######
            #######
            #######
            #######
            #######
            #######
            #######
            """).strip("\n")
        # input_text = dedent("""\
        #     ..#....
        #     ....#..
        #     .#....#
        #     ...#...
        #     #....#.
        #     ..#....
        #     ....#..
        #     """).strip("\n")
        # input_text = dedent("""\
        #     #####
        #     #####
        #     #####
        #     #####
        #     #####
        #     """).strip("\n")
        # input_text = dedent("""\
        #     #...#..
        #     .......
        #     ..#...#
        #     .......
        #     #...#..
        #     .......
        #     ..#...#
        #     """).strip("\n")
        # input_text = dedent("""\
        #     #.###
        #     .##.#
        #     ##.##
        #     .#.#.
        #     .##.#
        #     """).strip("\n")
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
    #  LAP -> 0.001111        |        0.001111 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=141 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.026681        |        0.027793 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 318
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.742146        |        0.769939 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 1284
    # --------------------------------------------------------------------------------
