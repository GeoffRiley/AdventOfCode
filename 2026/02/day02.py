"""
Advent of code 2026
Day 02: Fulminating Farmland
"""

# from collections import Counter
# import math
# from textwrap import dedent

from aoc.loader import LoaderLib

# from aoc.utility import lines_to_list


def part1(prog: str) -> int:
    """ """

    waypoints = "roygbv"
    pos = 0
    total_distance = 0
    for instruction in prog:
        next_pos = waypoints.index(instruction)
        if next_pos > pos:
            distance = next_pos - pos
        else:
            distance = len(waypoints) - pos + next_pos
        total_distance += distance
        pos = next_pos
    return total_distance


def part2(prog: str) -> int:
    """ """

    waypoints = "roygbv"
    pos = 0
    total_distance = 0
    instructions = list(prog)
    while instructions:
        # find the instruction that will move the robot the furthest
        best_instruction = None
        best_distance = -1
        for instruction in instructions:
            next_pos = waypoints.index(instruction)
            if next_pos > pos:
                distance = next_pos - pos
            else:
                distance = len(waypoints) - pos + next_pos
            if distance > best_distance:
                best_distance = distance
                best_instruction = instruction
        total_distance += best_distance
        pos = waypoints.index(best_instruction)
        instructions.remove(best_instruction)
    return total_distance


def main():
    loader = LoaderLib(2026)
    testing = False

    if not testing:
        input_text = loader.get_aoc_input(2)
    else:
        input_text = "obbvb"
        # input_text = dedent("""\
        #     """).strip("\n")
    # lines = [(extract_ints(param)) for param in
    #           list(lines_to_list(input_text))]
    # lines = [lines_to_list(line) for line in input_text.split("\n\n")]
    # lines = lines_to_list(input_text)

    loader.print_solution("setup", f"{len(input_text)=} ...")
    loader.print_solution(
        1,
        part1(
            input_text,
        ),
    )

    if testing:
        input_text = "rybryb"
        # input_text = dedent(
        #     """\
        #     """
        # ).strip("\n")
        # lines = lines_to_list(input_text)

    loader.print_solution(
        2,
        part2(
            input_text,
        ),
    )


if __name__ == "__main__":
    main()
    # --
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000241        |        0.000241 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(input_text)=1076 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000158        |        0.000399 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 3914
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.055484        |        0.055883 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 6451
    # --------------------------------------------------------------------------------
