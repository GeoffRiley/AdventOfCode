"""
Advent of code 2026
Day 07: Lava Flows
"""
import re
from collections import defaultdict
from fractions import Fraction
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


def part1(lines: list[str]) -> tuple[int, int]:
    """ Locate the shovel using the provided location instructions. Return its
        coordinates as an x and y pair.

    Args:
        lines: Location instructions describing fixed, relative, and
            intermediate locations.

    Returns:
        The shovel's coordinates as an x and y pair.
    """
    return extract_a_location(lines)


def extract_a_location(lines: list[str], location_name="SHOVEL") -> tuple[int, int]:
    """ Determine the coordinates of a named location from a set of location
        instructions. Return the location's coordinates as an x and y pair.

    The instructions may define locations directly, relative to another
    location, or halfway between two other locations.

    Args:
        lines: Location instructions describing fixed, relative, and
            intermediate locations.
        location_name: The name of the location to extract coordinates for.
            Defaults to "SHOVEL".

    Returns:
        The coordinates of the specified location as an x and y pair.

    Raises:
        ValueError: If the specified location is not found in the instructions.
    """
    # Regular expressions matching the different instructions
    at_pattern = re.compile(r"(\w+) is at (\d+),(\d+)")
    from_pattern = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
    between_pattern = re.compile(r"(\w+) is between (\w+) and (\w+)")

    locations = {}
    relative_locations = {}
    halfway_locations = {}

    for line in lines:
        if match := at_pattern.match(line):
            name, x, y = match.groups()
            locations[name] = (int(x), int(y))
        elif match := from_pattern.match(line):
            name, dx, dy, reference = match.groups()
            relative_locations[name] = (int(dx), int(dy), reference)
        elif match := between_pattern.match(line):
            name, first, second = match.groups()
            halfway_locations[name] = (first, second)

    def find_location(name: str) -> tuple[int, int]:
        if name in locations:
            return locations[name]
        if name in relative_locations:
            dx, dy, reference = relative_locations[name]
            x, y = find_location(reference)
            location = (x + dx, y + dy)
        elif name in halfway_locations:
            first, second = halfway_locations[name]
            x1, y1 = find_location(first)
            x2, y2 = find_location(second)
            location = ((x1 + x2) // 2, (y1 + y2) // 2)
        else:
            raise ValueError(f"Unknown location: {name}")
        locations[name] = location
        return location

    return find_location(location_name)


def part2(lines: list[str]) -> tuple[int, int]:
    """ Determine the coordinates of location X from a set of location
        constraints. Return its coordinates as an x and y pair.

    Args:
        lines: Location constraints describing fixed, relative, and
            intermediate locations.

    Returns:
        The coordinates of location X as an x and y pair.

    Raises:
        ValueError: If location X cannot be determined or does not have integer
            coordinates.
    """
    # The fun bit!
    constraints = []
    for line in lines:
        if match := re.fullmatch(r"(\w+) is at ([+-]?\d+),([+-]?\d+)", line):
            name, x, y = match.groups()
            constraints.append(({name: 1}, (int(x), int(y))))
        elif match := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line):
            name, dx, dy, reference = match.groups()
            coefficients = defaultdict(int)
            coefficients[name] += 1
            coefficients[reference] -= 1
            constraints.append((dict(coefficients), (int(dx), int(dy))))
        elif match := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
            name, first, second = match.groups()
            coefficients = defaultdict(int)
            coefficients[name] += 2
            coefficients[first] -= 1
            coefficients[second] -= 1
            constraints.append((dict(coefficients), (0, 0)))

    # Eliminate every other variable before X, retaining exact coordinates.
    pivots = {}
    for coefficients, result in constraints:
        row = {name: Fraction(value) for name, value in coefficients.items() if value}
        coordinates = [Fraction(value) for value in result]
        while row:
            name = min(row, key=lambda item: (item == "X", item))
            if name not in pivots:
                factor = row[name]
                pivots[name] = ({key: value / factor for key, value in row.items()},
                                [value / factor for value in coordinates])
                break
            previous, previous_result = pivots[name]
            factor = row[name]
            for key, value in previous.items():
                row[key] = row.get(key, 0) - factor * value
                if not row[key]:
                    del row[key]
            coordinates = [value - factor * previous_result[axis]
                           for axis, value in enumerate(coordinates)]

    if "X" not in pivots:
        raise ValueError("Cannot determine location: X")
    _, (x, y) = pivots["X"]
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError("Location X does not have integer coordinates")
    return int(x), int(y)


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(7)
    else:
        input_text = dedent(
            """\
            A is at 10606,13707
            B is +17,-161 from A
            C is -91,+60 from D
            E is at 10379,13888
            G is +0,-0 from H
            SHOVEL is between F and C
            F is at 9960,13817
            D is between E and B
            """
        ).strip("\n")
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
    #  LAP -> 0.006625        |        0.006625 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=820 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.001572        |        0.008197 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : (10364, 15127)
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.019181        |        0.027378 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : (17387, 11625)
    # --------------------------------------------------------------------------------
