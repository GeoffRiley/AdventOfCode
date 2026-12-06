"""
Advent of code 2026
Day 06: Obscured Airfield
"""

import math
from textwrap import dedent

from aoc.grid import Grid
from aoc.loader import LoaderLib
from aoc.utility import lines_to_list
from aoc.geometry import Point


def part1(lines: list[str]) -> int:
    """
    Visibility from the storms is so bad that you don't even notice the
    towering control tower until you're almost right next to it. Although
    there haven't been any planes in or out recently, an entire delivery
    of pixie dust is still here from one of the last planes that made it
    in. Since it's not a very safe substance to handle, the Elves shoo
    you away while they transfer it to the train.

    Because no planes are flying, the airfield staff are taking this
    opportunity to install a completely new airfield lighting system.
    The lighting system is a large, square grid of lights; each light
    is connected to the orthogonally (not diagonally) adjacent lights
    by wires.

    There's just one problem: the lighting system is currently all tangled
    up, and the Elves are having trouble untangling it. Fortunately, it
    comes with an instruction manual (your puzzle input) which describes
    which lights are connected to which other lights.

    For example, suppose you had the following instruction manual:

        7-8
        6-9,8
        1-4,6
        5-7,6,2
        9-2,4
        3-1
        8-3

    Each line of text contains the ID of a light, a dash, and then a
    comma-separated list of other light IDs that the first light is
    connected to. So, the line 7-8 means "light 7 is connected to
    light 8", while the line 5-7,6,2 means "light 5 is connected to
    light 7, light 6, and light 2" (but says nothing about whether
    lights 7, 6, or 2 are connected with each other). Connections
    aren't directional; 1-2 means the same thing as 2-1.

    Visually, the above example unfolds into the following shape:

        4--9--2
        |  |  |
        1--6--5
        |  |  |
        3--8--7

    To begin, the Elves would like to know the ID of the light which
    is exactly in the middle of the grid. In the above example, the
    ID of the light in the middle of the grid is 6.

    Analyze the wire connections described in the instruction manual.
    What is the ID of the light which is exactly in the middle of the
    grid?

    Parameters
    ----------
    lines : list[str]
        The input lines.

    Returns
    -------
    int
        The ID of the light which is exactly in the middle of the grid.
    """
    # We must create a graph from the input lines, then find the light
    # that is in the middle of the grid. The middle light is the one that
    # has the minimum distance to all other lights. We can use BFS to find
    # the distance from each light to all other lights, and then find the
    # light with the minimum distance sum.
    # The graph is a grid of orthogonally connected lights, so we can
    # represent the graph as an adjacency list. Each light is a node, and
    # each connection is an edge. We can use a dictionary to represent the
    # adjacency list, where the keys are the light IDs and the values are
    # lists of connected light IDs.
    # A link to a light ID is bidirectional, so we need to add both
    # directions to the adjacency list.
    graph = build_graph(lines)

    # Now we can use BFS to find the distance from each light to all other
    # lights.
    def bfs(start):
        visited = {start}
        queue = [(start, 0)]
        distance_sum = 0
        while queue:
            current, distance = queue.pop(0)
            distance_sum += distance
            for neighbor in graph[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, distance + 1))
        return distance_sum

    # Now we can find the light with the minimum distance sum.
    min_distance_sum = math.inf
    min_light_id = None
    for light_id in graph:
        distance_sum = bfs(light_id)
        if distance_sum < min_distance_sum:
            min_distance_sum = distance_sum
            min_light_id = light_id

    return min_light_id


def build_graph(lines):
    """
    Build a graph describing the bidirectional connections between lights.
    Each input line identifies one light and the other lights directly
    connected to it.

    Parameters
    ----------
    lines : iterable of str
        Input lines containing a light ID followed by its comma-separated
        connections.

    Returns
    -------
    dict[int, list[int]]
        A mapping from each light ID to the IDs of its directly connected
        lights.
    """

    graph = {}
    for line in lines:
        light_id, connections = line.split("-")
        light_id = int(light_id)
        connections = [int(x) for x in connections.split(",")]
        if light_id not in graph:
            graph[light_id] = []
        graph[light_id].extend(connections)
        for conn in connections:
            if conn not in graph:
                graph[conn] = []
            graph[conn].append(light_id)
    return graph


def part2(lines: list[str], target_id: int, setting_coords: list[Point]) -> int:
    """
    Based on your analysis, the Elves start to untangle the giant grid of
    lights and wires. Directly connected lights are all the same distance
    apart, and the wires neatly form squares with lights at the corners.
    However, they quickly realize a new problem: they don't know the
    correct orientation for the grid!

    Fortunately, the lighting system also comes with a method that can be
    used to set up the grid in exactly the correct orientation by putting
    the lights with IDs 1, 2, and 3 at specific coordinates:

    The light with ID 1 goes at coordinates 47,30.
    The light with ID 2 goes at coordinates 29,59.
    The light with ID 3 goes at coordinates 56,35.

    After flipping and rotating the grid appropriately to line up those
    lights at the necessary positions, the lighting system is correctly
    oriented.

    In the above example, if you were to instead place the light with
    ID 1 at 11,20, place the light with ID 2 at 10,22, and place the
    light with ID 3 at 12,20, then the light with ID 7 would end up at
    coordinates 12,22. (This example uses much smaller coordinates for
    light IDs 1, 2, and 3 because it unfolds into a much smaller shape
    than your actual input. Your actual input should use the three
    coordinates in the list above.)

    Once the lighting system is correctly positioned, what are the
    coordinates of the light with ID 2026?
    """
    graph = build_graph(lines)

    # In order to find the coordinates of the lights, it is necessary
    # to impose a coordinate system on the grid.
    # If we impose the given coordinates of lights 1, 2, and 3 onto
    # the grid, we can determine the orientation of the grid and then
    # find the coordinates of light `2026`.
    # Use an aoc.grid to represent the lights and their connections.
    # The grid represents an infinite 2D space where each light is a
    # point in the grid.
    # We can use a dictionary to store the coordinates of each
    # light, where the keys are the light IDs and the values are the
    # coordinates of the lights as Point objects.
    grid = Grid()
    grid.set(1, tuple(setting_coords[0]))
    grid.set(2, tuple(setting_coords[1]))
    grid.set(3, tuple(setting_coords[2]))

    coords = {1: setting_coords[0], 2: setting_coords[1], 3: setting_coords[2]}

    # In `graph`, each light is connected to its neighbors. We know
    # that a light connected to only two other lights is a corner light,
    # and a light connected to three other lights is an edge light.
    # We can use this information to determine the perimeter of the grid
    # and then traverse the grid to find the coordinates of all other
    # lights.

    # Sort the lights by the number of connections they have.
    sorted_lights = sorted(graph.items(), key=lambda x: len(x[1]))

    # Check that there are four corner lights (lights with only two
    # connections).
    assert all(
        len(sorted_lights[x]) == 2 for x in range(4)
    ), "There should be a light with only 2 connections (a corner light)."

    # We know that the whole grid of lights is a square, so we can find the
    # size of the grid by taking the square root of the number of lights.
    grid_size = int(math.sqrt(len(graph)))

    pass  # TODO: Implement the logic to traverse the grid and find the coordinates of light `target_id`.


def main():
    loader = LoaderLib(2026)
    testing = True
    if not testing:
        input_text = loader.get_aoc_input(6)
        target_id = 2026
        setting_coords = [Point(47, 30), Point(29, 59), Point(56, 35)]
    else:
        input_text = dedent("""\
            7-8
            6-9,8
            1-4,6
            5-7,6,2
            9-2,4
            3-1
            8-3
            """).strip("\n")
        target_id = 7
        setting_coords = [Point(11, 20), Point(10, 22), Point(12, 20)]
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
        part2(lines, target_id, setting_coords),
    )


if __name__ == "__main__":
    main()
    # --
    #
