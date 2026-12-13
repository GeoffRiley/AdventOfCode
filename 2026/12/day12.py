"""
Advent of code 2026
Day 12: Unfathomable Workshop
"""

import contextlib
from heapq import heappop, heappush
from textwrap import dedent
from collections import deque

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


class NoRouteFound(Exception):
    """Exception raised when no route is found between two points."""

    pass


def compute_shortest_paths(mundane_layout: list[str]) -> dict[tuple[str, str], int]:
    """Find the shortest routes between every reachable pair of room openings.

    The routes describe movement through a mundane room from one outer opening
    to another.

    Args:
        mundane_layout: The room layout, where periods represent walkable
            spaces and other characters represent blocked spaces.

    Returns:
        A mapping of entrance and exit direction pairs to their shortest route
        lengths.
    """
    # Compute the shortest paths between all entrances and exits in the
    # mundane room. Entrances and exits are the openings along the four outer
    # walls.
    # The result is a dictionary mapping (entrance, exit) pairs to the
    # shortest path length. Note that if no path exists between an entrance
    # and an exit, it will not be included in the dictionary.
    entrances = []
    size = len(mundane_layout)
    for i in range(size):
        if mundane_layout[0][i] == ".":
            entrances.append(("north", (0, i)))
        if mundane_layout[size - 1][i] == ".":
            entrances.append(("south", (size - 1, i)))
        if mundane_layout[i][0] == ".":
            entrances.append(("west", (i, 0)))
        if mundane_layout[i][size - 1] == ".":
            entrances.append(("east", (i, size - 1)))
    # Compute the shortest path between each pair of entrances and exits.
    shortest_paths = {}
    for i, (dir1, pos1) in enumerate(entrances):
        for j, (dir2, pos2) in enumerate(entrances):
            if i < j:
                # Compute the shortest path from pos1 to pos2 using BFS.
                # For now, we will just raise NotImplementedError.
                with contextlib.suppress(NoRouteFound):
                    shortest_paths[(dir1, dir2)] = find_shortest_path(
                        mundane_layout, pos1, pos2
                    )
                    # We know that a route exists between pos1 and pos2, it
                    # follows that the same path exists in the reverse
                    # direction as well.
                    shortest_paths[(dir2, dir1)] = shortest_paths[(dir1, dir2)]

    return shortest_paths


def find_shortest_path(
    mundane_layout: list[str], start: tuple[int, int], end: tuple[int, int]
) -> int:
    """Find the shortest walkable route between two positions in a room layout.

    The route may move horizontally or vertically through empty spaces. Raises
    NoRouteFound when the destination cannot be reached from the starting
    position.

    Args:
        mundane_layout: The room layout, where periods represent walkable
            spaces.
        start: The row and column position from which to begin.
        end: The row and column position to reach.

    Returns:
        The number of steps in the shortest route.

    Raises:
        NoRouteFound: If no walkable route connects the two positions.
    """
    # Implement BFS to find the shortest path from start to end in the mundane
    # layout.

    size = len(mundane_layout)
    visited = [[False] * size for _ in range(size)]
    queue = deque([(start, 0)])
    visited[start[0]][start[1]] = True

    while queue:
        (x, y), dist = queue.popleft()
        if (x, y) == end:
            return dist
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (
                0 <= nx < size
                and 0 <= ny < size
                and not visited[nx][ny]
                and mundane_layout[nx][ny] == "."
            ):
                visited[nx][ny] = True
                queue.append(((nx, ny), dist + 1))
    raise NoRouteFound("No path found")


def combine_blocks(recursive_layout, children, child_span):
    """Build the doorway distance table for one level-up block.

    A "block" is a room type expanded some number of times and then deployed
    in mundane mode. We never store its map; we only keep its *useful* outer
    doorways (ones that connect to at least one other outer doorway) and the
    shortest internal distance between each pair.

    Doorways are named (side, index), where index is the position along that
    side counted in doorway slots (each child contributes child_span slots).

    Args:
        recursive_layout: The 5x5 grid of room names for this room type.
        children: Doorway tables for the previous level, keyed by room name.
        child_span: Number of doorway slots along one side of a child block.

    Returns:
        {doorway: {other_doorway: distance}} for this block's outer doorways.
    """
    n = len(recursive_layout)
    graph = {}

    def link(u, v, w):
        edges = graph.setdefault(u, {})
        if w < edges.get(v, float("inf")):
            edges[v] = w

    # Paths through each child, using its already-compressed table.
    for r, row in enumerate(recursive_layout):
        for c, room_type in enumerate(row):
            for (side_a, ia), targets in children[room_type].items():
                for (side_b, ib), w in targets.items():
                    link((r, c, side_a, ia), (r, c, side_b, ib), w)

    # One step through a doorway into the neighbouring child.
    for r, c, side, i in list(graph):
        if side == "east" and (r, c + 1, "west", i) in graph:
            link((r, c, "east", i), (r, c + 1, "west", i), 1)
            link((r, c + 1, "west", i), (r, c, "east", i), 1)
        if side == "south" and (r + 1, c, "north", i) in graph:
            link((r, c, "south", i), (r + 1, c, "north", i), 1)
            link((r + 1, c, "north", i), (r, c, "south", i), 1)

    # Which child doorways sit on this block's outer wall?
    outer = {}
    for node in graph:
        r, c, side, i = node
        if side == "north" and r == 0:
            outer[node] = ("north", c * child_span + i)
        elif side == "south" and r == n - 1:
            outer[node] = ("south", c * child_span + i)
        elif side == "west" and c == 0:
            outer[node] = ("west", r * child_span + i)
        elif side == "east" and c == n - 1:
            outer[node] = ("east", r * child_span + i)

    # Dijkstra from every outer doorway to every other outer doorway.
    table = {}
    for source, name in outer.items():
        best = {source: 0}
        queue = [(0, source)]
        while queue:
            distance, node = heappop(queue)
            if distance != best[node]:
                continue
            for nxt, w in graph[node].items():
                if distance + w < best.get(nxt, float("inf")):
                    best[nxt] = distance + w
                    heappush(queue, (distance + w, nxt))
        reached = {outer[t]: d for t, d in best.items() if t in outer and t != source}
        if reached:
            table[name] = reached
    return table


def part1(lines: list[str], expansions: int = 8) -> int:
    """
    At long last, the very long train rolls into the station outside Santa's
    workshop. The only thing left to do is to bring all the supplies you've
    collected inside. One of the workshop Elves asks if you could please just
    bring everything to the receiving department in the back of the workshop
    so that it can be sorted.

    Solved hierarchically: see combine_blocks. The full map is never built.
    """
    # Extract the room layouts for the recursive and mundane rooms from the
    # input lines and store them in a dictionary for easy access.
    # Format of each room in the input:
    #   Room "<room_type>":
    #   [blank line(s) separating the room header from the room layout]
    #   <room_layout>
    #   [blank line(s) separating the room layout from the mundane layout]
    #   <mundane_layout>
    #   [blank line(s) separating the mundane layout from the next room header]
    rooms = {}
    is_mundane = False
    for line in lines:
        if line.startswith("Room "):
            room_type = line.split('"')[1]
            rooms[room_type] = {"recursive": [], "mundane": []}
            is_mundane = False
        elif line.strip() == "":
            if not is_mundane and len(rooms[room_type]["recursive"]) > 0:
                is_mundane = True
        elif is_mundane:
            rooms[room_type]["mundane"].append(line)
        else:
            rooms[room_type]["recursive"].append(line)

    if expansions < 0:
        raise ValueError("The number of expansions cannot be negative")

    # Level 0: each room type in mundane mode. One doorway per side, so its
    # index along that side is 0.
    tables = {}
    for room_type, layouts in rooms.items():
        paths = compute_shortest_paths(layouts["mundane"])
        table = {}
        for (a, b), steps in paths.items():
            table.setdefault((a, 0), {})[(b, 0)] = steps
        tables[room_type] = table

    # Each recursive expansion wraps every block in its room's 5x5 template.
    # The workshop is room T with (expansions + 1) levels of wrapping.
    size = len(rooms["T"]["recursive"])
    span = 1
    for _ in range(expansions + 1):
        tables = {
            room_type: combine_blocks(layouts["recursive"], tables, span)
            for room_type, layouts in rooms.items()
        }
        span *= size

    if crossings := [
        steps
        for (side_a, _), targets in tables["T"].items()
        if side_a == "west"
        for (side_b, _), steps in targets.items()
        if side_b == "east"
    ]:
        return min(crossings)
    else:
        raise NoRouteFound("No route found")


def part2(lines: list[str]) -> int:
    """
    As you walk through the rooms of the seemingly-endless workshop, you pass
    Elves working at all sorts of different stations making all sorts of
    different presents. It's a good thing you got here when you did; many of
    them really do seem like they're running low on supplies.

    The Elves making the drum sets and weather books are almost out of thunder.

    The Elves making the candles and soaps are short on petrichor.

    The Elves making the science kits, computers, and magic wands are clearly
    in need of more neutrinos, magic smoke, and pixie dust.

    The Elves making the dice for board games and tabletop role-playing games
    seem certain that they have no more quantum uncertainty.

    The Elves making the very cool math and art projects are clearly lacking
    enough parabolas and pi.

    There is even a group of Elves making fancy sensors, clocks, and memory
    units out of their limited stash of time crystals!

    You and the Elves from the train finally reach the receiving department
    after walking for what feels like forever. As you look around the
    department, it seems like the one thing they have plenty of is Christmas
    magic. You just need to deliver everything else.
    """

    ...


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(12)
    else:
        input_text = dedent("""\
            Room "T":

            92tt9
            2929t
            TTt2T
            ttt29
            99t9t

            ##.##
            ##..#
            ..#..
            #...#
            ##.##


            Room "t":

            t9tt9
            9t2tt
            t9t9t
            tt22t
            9tt29

            ##.##
            ##..#
            ..#..
            #..##
            ##.##


            Room "9":

            92229
            ttt9t
            t2ttt
            t9t29
            9tt9t

            ##.##
            ###.#
            ..#..
            #.###
            ##.##


            Room "2":

            92299
            222t2
            222t2
            9t222
            29229

            ##.##
            #..##
            ..#..
            ##..#
            ##.##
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
    #  LAP -> 0.000958        |        0.000958 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=1546 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.589266        |        0.590224 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 1014643972861384
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000102        |        0.590326 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : None
    # --------------------------------------------------------------------------------
