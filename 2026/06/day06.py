"""
Advent of code 2026
Day 06: Obscured Airfield
"""

import math
from textwrap import dedent

from aoc.geometry import Point
from aoc.grid import Grid
from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


def build_graph(lines):
    """
    Build a graph describing the bidirectional connections between lights.
    Each input line identifies one light and the other lights directly
    connected to it.

    Each light is a node, and each connection is an edge. We can use a
    dictionary to represent the adjacency list, where the keys are the
    light IDs and the values are lists of connected light IDs.

    A link to a light ID is bidirectional, so we need to add both
    directions to the adjacency list.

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


def part1(lines: list[str]) -> int:
    """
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


def arrange_grid(graph):
    """Place the lights in a square grid, choosing an arbitrary orientation.
    
    Parameters
    ----------
    graph : dict[int, list[int]]
        The graph of lights and their connections.

    Returns
    -------
    Grid
        The grid of lights.
    """
    neighbours = {light: set(connected) for light, connected in graph.items()}
    size = math.isqrt(len(neighbours))
    if size < 2 or size * size != len(neighbours):
        raise ValueError("The lights must form a square grid of size at least 2")

    corners = [light for light in neighbours if len(neighbours[light]) == 2]
    if len(corners) != 4:
        raise ValueError("The grid must have four corners")

    grid = Grid(default=None)
    corner = corners[0]
    grid.set(corner, (0, 0))
    placed = {corner}

    def place_edge(edge_light, dx, dy):
        """
        Place one boundary of the grid starting from the selected corner.
        Validate that each light follows the expected edge structure and position it along the boundary.

        Parameters
        ----------
        edge_light : int
            The first light to place after the corner.
        dx : int
            The horizontal direction of the edge.
        dy : int
            The vertical direction of the edge.

        Returns
        -------
        None
            The grid and set of placed lights are updated in place.
        """
        previous, current = corner, edge_light
        for distance in range(1, size):
            if current in placed or len(neighbours[current]) != (2 if distance == size - 1 else 3):
                raise ValueError("Invalid grid edge")
            grid.set(current, (dx * distance, dy * distance))
            placed.add(current)
            if distance < size - 1:
                candidates = [
                    light
                    for light in neighbours[current] - {previous}
                    if len(neighbours[light]) in {2, 3}
                ]
                if len(candidates) != 1:
                    raise ValueError("Invalid grid edge")
                previous, current = current, candidates[0]

    first, second = neighbours[corner]
    place_edge(first, 1, 0)
    place_edge(second, 0, 1)

    for y in range(1, size):
        for x in range(1, size):
            candidates = (neighbours[grid[x - 1, y]] & neighbours[grid[x, y - 1]]) - placed
            if len(candidates) != 1:
                raise ValueError("Invalid grid interior")
            light = candidates.pop()
            grid.set(light, (x, y))
            placed.add(light)

    for (x, y), light in grid.grid.items():
        adjacent = {grid[nx, ny] for nx, ny in
                    ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))}
        adjacent.discard(None)
        if neighbours[light] != adjacent:
            raise ValueError("Connections do not form a square grid")
    return grid


def part2(lines: list[str], target_id: int, setting_coords: list[Point]) -> Point:
    """
    Parameters
    ----------
    lines : list[str]
        The input lines.
    target_id : int
        The ID of the target light.
    setting_coords : list[Point]
        The coordinates of the lights with IDs 1, 2, and 3.

    Returns
    -------
    Point
        The coordinates of the light with ID target_id.
    """
    if len(setting_coords) != 3:
        raise ValueError("Exactly three setting coordinates are required")

    grid = arrange_grid(build_graph(lines))
    coords = {light: point for point, light in grid.grid.items()}
    if any(light not in coords for light in (1, 2, 3, target_id)):
        raise ValueError("Setting and target lights must be present in the grid")

    results = set()
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def transform(point):
                    x, y = point
                    if swap:
                        x, y = y, x
                    return sx * x, sy * y

                anchor_x, anchor_y = transform(coords[1])
                dx = setting_coords[0][0] - anchor_x
                dy = setting_coords[0][1] - anchor_y

                def position(light):
                    x, y = transform(coords[light])
                    return x + dx, y + dy

                if all(position(light) == tuple(setting_coords[light - 1])
                       for light in (1, 2, 3)):
                    results.add(position(target_id))

    if len(results) != 1:
        raise ValueError("Setting coordinates do not determine a unique target position")
    return Point(*results.pop())


def main():
    loader = LoaderLib(2026)
    testing = False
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
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000327        |        0.000327 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=1572 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 1.094345        |        1.094672 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 1330
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.007234        |        1.101906 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : (35, 54)
    # --------------------------------------------------------------------------------
