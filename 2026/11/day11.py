"""
Advent of code 2026
Day 11: Sprawling Warehouse
"""

from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


def part1(lines: list[str]) -> int:
    """
    The Elves bring the train to a stop at a massive storage facility that
    seems to go on forever. Due to its proximity to the North Pole complex,
    a vast array of useful things have been staged here. Today, the Elves just
    need to grab the official North Pole hard copy of pi.

    You all make your way inside and find the on-duty warehouse manager. He
    explains that the bad weather recently caused a nearby tree to fall and
    take out the power lines for the facility. Although they managed to repair
    the power lines, the brief power outage had given one of the Elves an
    opportunity to take a walk, during which she found a particularly cool
    rock. When she brought the rock back, another Elf got a little too excited
    about it, startling yet another Elf across the warehouse, who spilled his
    coffee on the only computer old enough to run the warehouse logistics
    software that tracks where items are located.

    They do have a backup copy of the warehouse logistics software (your
    puzzle input), but no computer to run it on. Fortunately, he does
    remember that the official North Pole hard copy of pi is item number 2026.
    You should be able to feed that item number into the software to get the
    location of pi.

    The logistics software runs on a computer that has only a single register
    called the accumulator, or acc for short. The software is written in a
    simple but unusual assembly language which only has two instructions:

        acc = acc + X
            takes the current value of the accumulator, adds X to it, and
            stores the result back into the accumulator.
        acc = X - acc
            takes the value X, subtracts the value of the accumulator from it,
            and stores the result into the accumulator.

    So, if the accumulator contains 11, the instruction `acc = acc + -3` would
    change the accumulator to 8. After that, the instruction acc = 93 - acc
    would change the accumulator to 85.

    Optionally, any instruction can be modified by a single conditional
    expression which appears after the instruction. This condition can be in
    one of two forms:

        ... if acc < Y
            means the instruction is only run if the accumulator's value is
            less than Y.
        ... if acc > Y
            means the instruction is only run if the accumulator's value is
            greater than Y.

    So, if the accumulator starts with the value 90, running the instruction
    `acc = acc + 10 if acc < 100` would change the accumulator to 100. If
    the same instruction were run a second time, it would do nothing, leaving
    100 in the accumulator.

    For example, suppose you had the following logistics software:

        acc = acc + 48 if acc < 460
        acc = 1538 - acc
        acc = 2109 - acc if acc > 1055
        acc = acc + 513
        acc = acc + -8 if acc > 1554
        acc = 3937 - acc
        acc = 4773 - acc if acc > 2385
        acc = acc + 1 if acc > 2380
        acc = 4765 - acc if acc < 2382
        acc = acc + -1 if acc < 2384
        acc = 4769 - acc if acc < 2385
        acc = acc + -359

    To run the program, initialize the accumulator to the item number of the
    item you would like to locate, 2026. Then, execute each instruction from
    top to bottom. Afterward, the accumulator will contain the ID of the
    location where that item is stored.

    In the above example, running the logistics software on item number 2026
    produces a location ID of 3545.

    What location ID does the logistics software report for item number 2026?
    """
    acc = 2026
    for line in lines:
        instruction, *condition = line.split(" if ")

        if condition:
            _, operator, threshold_text = condition[0].split()
            threshold = int(threshold_text)

            if (operator == "<" and acc >= threshold) or (
                operator == ">" and acc <= threshold
            ):
                continue

        if "acc + " in instruction:
            value = int(instruction.split(" + ")[1])
            acc += value
        elif "- acc" in instruction:
            value = int(instruction.split(" - ")[0].split("=")[1])
            acc = value - acc

    return acc


def _merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _reverse_instruction(
    ranges: list[tuple[int, int]], line: str
) -> list[tuple[int, int]]:
    instruction, *condition = line.split(" if ")

    if "acc + " in instruction:
        operation = "+"
        number = int(instruction.split(" + ")[1])
    else:
        operation = "-"
        number = int(instruction.split(" = ")[1].split(" - ")[0])

    comparison = threshold = None
    if condition:
        _, comparison, threshold_text = condition[0].split()
        threshold = int(threshold_text)

    candidates = []
    for lo, hi in ranges:
        start, end = (
            (lo - number, hi - number)
            if operation == "+"
            else (number - hi, number - lo)
        )
        if comparison == "<":
            end = min(end, threshold - 1)
            skipped = (max(lo, threshold), hi)
        elif comparison == ">":
            start = max(start, threshold + 1)
            skipped = (lo, min(hi, threshold))
        else:
            skipped = None

        if skipped and skipped[0] <= skipped[1]:
            candidates.append(skipped)

        if start <= end:
            candidates.append((start, end))

    return _merge_ranges(candidates)


def part2(lines: list[str]) -> int:
    """
    You and the other Elves head over to the location you identified. However,
    instead of finding the official North Pole hard copy of pi, you only find a
    book titled "Warehouse Logistics Software Operation Manual".

    According to the manual, someone misremembered what the logistics software
    actually does. Rather than taking an item number and returning its location
    ID, the logistics software actually takes a location ID and returns the
    item number of the item stored there.

    Location IDs are integers, but are otherwise unconstrained; they can even
    be negative! The Elves need the complete hard copy of pi and can't afford
    to miss any pieces, so you need to figure out every location ID which
    produces the item number of the hard copy, 2026.

    In the above example, there are exactly 40 location IDs which produce item
    number 2026:

    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507

    How many location IDs produce item number 2026?
    """
    # So, this time we're starting with the accumulator set to 2026 and
    # working backwards through the instructions to find all possible
    # starting values. We must translate the instructions into a form
    # that allows us to reverse them. For each instruction, we will
    # determine the possible previous values of the accumulator that
    # could lead to the current value.
    ranges = [(2026, 2026)]

    for line in reversed(lines):
        ranges = _reverse_instruction(ranges, line)

    return sum(hi - lo + 1 for lo, hi in ranges)


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(11)
    else:
        input_text = dedent("""\
            acc = acc + 48 if acc < 460
            acc = 1538 - acc
            acc = 2109 - acc if acc > 1055
            acc = acc + 513
            acc = acc + -8 if acc > 1554
            acc = 3937 - acc
            acc = 4773 - acc if acc > 2385
            acc = acc + 1 if acc > 2380
            acc = 4765 - acc if acc < 2382
            acc = acc + -1 if acc < 2384
            acc = 4769 - acc if acc < 2385
            acc = acc + -359
            """).strip("\n")
    # lines = [(extract_ints(param)) for param in list(lines_to_list(input_text))]
    # lines = [lines_to_list(line) for line in input_text.split("\n\n")]
    lines = lines_to_list(input_text)
    # lines = input_text.split(',')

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
    #  LAP -> 0.000164        |        0.000164 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=167 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000187        |        0.000352 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 27248337
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.323366        |        0.323718 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 207873533846238
    # --------------------------------------------------------------------------------
