"""
Advent of code 2026
Day 10: Icy Expanse
"""

from textwrap import dedent
from array import array
from collections import deque
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count
from math import inf

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list
from aoc.grid import Grid


def find_min_instructions(
    grid: Grid, robots: list[tuple[int, int]], shelters: list[tuple[int, int]]
) -> int:
    """Find shortest paths, then choose the cheapest one-to-one assignment."""

    starts = [tuple(position) for position in robots]
    targets = [tuple(position) for position in shelters]
    distances = []
    for start in starts:
        seen = {start: 0}
        queue = deque([(start[0], start[1], 0)])
        while queue:
            column, row, dist = queue.popleft()
            for neighbor in (
                (column - 1, row),
                (column + 1, row),
                (column, row - 1),
                (column, row + 1),
            ):
                c, r = neighbor
                if (
                    grid.is_valid(c, r)
                    and grid[c, r] in (".", "@", "S")
                    and neighbor not in seen
                ):
                    seen[neighbor] = dist + 1
                    queue.append((*neighbor, dist + 1))

        distances.append([seen.get(target, inf) for target in targets])

    @lru_cache(None)
    def assign(robot, used):
        if robot == len(starts):
            return 0
        return min(
            (
                distances[robot][shelter] + assign(robot + 1, used | (1 << shelter))
                for shelter in range(len(targets))
                if not used & (1 << shelter)
            ),
            default=inf,
        )

    result = assign(0, 0) if len(starts) == len(targets) else inf
    return int(result) if result < inf else 0


def find_min_instructions2(
    grid: Grid, robots: list[tuple[int, int]], shelters: list[tuple[int, int]]
) -> int | float:
    """Find the shortest broadcast sequence with A* search."""
    starts = tuple(tuple(robot) for robot in robots)
    if not starts:
        return 0
    if len(starts) != len(shelters):
        return inf

    targets = tuple(tuple(shelter) for shelter in shelters)
    target_set = set(targets)
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    walkable = {
        position for position, tile in grid.grid.items() if tile in (".", "@", "S")
    }
    if any(start not in walkable for start in starts):
        return inf

    moves = {}
    for position in walkable:
        x, y = position
        moves[position] = tuple(
            (x + dx, y + dy) if (x + dx, y + dy) in walkable else position
            for dx, dy in directions
        )

    component_by_position: dict[tuple[int, int], int] = {}
    components: list[list[tuple[int, int]]] = []
    for position in walkable:
        if position in component_by_position:
            continue
        component_id = len(components)
        cells = []
        component_by_position[position] = component_id
        queue = deque([position])
        while queue:
            cell = queue.popleft()
            cells.append(cell)
            x, y = cell
            for dx, dy in directions:
                neighbor = (x + dx, y + dy)
                if neighbor in walkable and neighbor not in component_by_position:
                    component_by_position[neighbor] = component_id
                    queue.append(neighbor)
        components.append(cells)

    robots_by_component = [[] for _ in components]
    shelters_by_component = [[] for _ in components]
    for index, start in enumerate(starts):
        component_id = component_by_position[start]
        robots_by_component[component_id].append(index)
    for shelter in targets:
        component_id = component_by_position.get(shelter)
        if component_id is None:
            return inf
        shelters_by_component[component_id].append(shelter)

    isolated = all(
        len(robots_by_component[component_id]) == 1
        and len(shelters_by_component[component_id]) == 1
        for component_id in range(len(components))
        if robots_by_component[component_id] or shelters_by_component[component_id]
    )

    pair_distances = {}
    goal_state = None
    if isolated:
        goal_positions = {}
        component_data = []
        for cells in components:
            cell_index = {cell: index for index, cell in enumerate(cells)}
            reverse_moves = [[[] for _ in cells] for _ in directions]
            for source_index, (x, y) in enumerate(cells):
                for direction_index, (dx, dy) in enumerate(directions):
                    target = (x + dx, y + dy)
                    target_index = cell_index.get(target, source_index)
                    reverse_moves[direction_index][target_index].append(source_index)
            component_data.append((cells, cell_index, reverse_moves))

        for component_id, robot_indices in enumerate(robots_by_component):
            if robot_indices:
                goal_positions[robot_indices[0]] = shelters_by_component[component_id][
                    0
                ]
        goal_state = tuple(goal_positions[index] for index in range(len(starts)))

        unreachable = 0xFFFFFFFF
        for first in range(len(starts)):
            for second in range(first + 1, len(starts)):
                first_component = component_by_position[starts[first]]
                second_component = component_by_position[starts[second]]
                first_cells, first_index, first_reverse = component_data[
                    first_component
                ]
                second_cells, second_index, second_reverse = component_data[
                    second_component
                ]
                second_size = len(second_cells)
                distances = array("I", [unreachable]) * (len(first_cells) * second_size)
                # Flatten pair positions to keep the reverse-distance table compact.
                goal_code = (
                    first_index[goal_state[first]] * second_size
                    + second_index[goal_state[second]]
                )
                distances[goal_code] = 0
                reverse_queue = deque([goal_code])

                while reverse_queue:
                    code = reverse_queue.popleft()
                    first_position, second_position = divmod(code, second_size)
                    next_distance = distances[code] + 1
                    for direction_index in range(len(directions)):
                        for previous_first in first_reverse[direction_index][
                            first_position
                        ]:
                            previous_base = previous_first * second_size
                            for previous_second in second_reverse[direction_index][
                                second_position
                            ]:
                                previous_code = previous_base + previous_second
                                if distances[previous_code] == unreachable:
                                    distances[previous_code] = next_distance
                                    reverse_queue.append(previous_code)

                pair_distances[(first, second)] = (distances, second_size)

    def heuristic(state):
        if not pair_distances:
            return 0
        lower_bound = 0
        for (first, second), (distances, second_size) in pair_distances.items():
            first_component = component_by_position[starts[first]]
            second_component = component_by_position[starts[second]]
            first_index = component_data[first_component][1]
            second_index = component_data[second_component][1]
            distance = distances[
                first_index[state[first]] * second_size + second_index[state[second]]
            ]
            if distance == unreachable:
                return inf
            lower_bound = max(lower_bound, distance)
        return lower_bound

    def is_goal(state):
        if goal_state is not None:
            return state == goal_state
        return all(position in target_set for position in state)

    initial_estimate = heuristic(starts)
    if initial_estimate == inf:
        return inf

    sequence = count()
    queue = [(initial_estimate, 0, next(sequence), starts)]
    best_steps = {starts: 0}
    while queue:
        _, steps, _, state = heappop(queue)
        if steps != best_steps.get(state):
            continue
        if is_goal(state):
            return steps
        for direction_index in range(len(directions)):
            next_state = tuple(moves[position][direction_index] for position in state)
            if next_state == state:
                continue
            next_steps = steps + 1
            if next_steps < best_steps.get(next_state, inf):
                estimate = heuristic(next_state)
                if estimate == inf:
                    continue
                best_steps[next_state] = next_steps
                heappush(
                    queue,
                    (next_steps + estimate, next_steps, next(sequence), next_state),
                )
    return inf


def part1(input_text: str) -> int:
    """
    The train comes to rest alongside a large frozen lake. The thick layer of
    ice makes the lakebed an ideal location for harvesting time crystals,
    which are absolutely critical for... actually, nobody seems to know what
    they're for. But you apparently need a lot of them.

    The time crystals are harvested by groups of robots; to prevent
    interference, each group of robots is isolated from the others. Before
    time crystals can be safely collected from a particular group of robots,
    all of the robots need to be simultaneously safe in specially-shielded
    shelters.

    Each robot's area is mildly labyrinthian; after hearing stories of your
    adventures on Neptune, the Elves have asked if you can help navigate the
    robots to safety. They would like to minimize the amount of time that the
    delicate harvesting operations are disrupted.

    Fortunately, the Elves already have a complete map of the region managed
    by each group of robots (your puzzle input). Regions are separated by
    blank lines; each region consists of paths (.), crystals (#), robots (@),
    and shelters (S). (Robots are shown in their starting position; each robot
    starts on a path tile.) For example:

        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

        #########################
        #@..#.#@....#@..#.#@....#
        #.###.#.#####.#.#.#####.#
        #.....#.#...#.#.#.#.#...#
        #####.#.#.###.###.#.#.###
        #....S#....S#....S#....S#
        #########################

        #########################
        #@..#...#@....#.#@......#
        #.#.#.#.#.#####.#.#.#####
        #.#...#.#.#.....#.#.....#
        #.#######.#.###.#.#####.#
        #...#...#.#...#.#.#...#.#
        #.#.#.###.###.#.#.###.#.#
        #.#....S#.....#S#...#..S#
        #########################

    As many times as you need to, you can send any single robot an instruction
    to move up, down, left, or right. For each region, you need to determine
    the fewest instructions required to move all robots onto a shelter. Robots
    may only occupy paths or shelters; they will never move onto crystals, as
    doing so would disrupt them. Two robots may not simultaneously occupy the
    same path or shelter.

    Consider the first region in the above example:

        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    This region contains three robots and three shelters. The fewest
    instructions required to place all three robots in separate shelters is 28;
    one way to do this is:

        The leftmost robot can move to a shelter in 8 instructions: DDDDRRRR
        The middle robot can move to a shelter in 8 instructions: RRRRDDDD
        The last robot can move to a shelter in 12 instructions: DDDDRRUURRDD
        The second region contains four robots. The fewest instructions
            required to place all four robots in shelters is 36.

        The third region contains three robots. The fewest instructions
            required to place all three robots in shelters is 48.

    Due to issues with signal interference, the Elves need to know what you
    get if you multiply together the minimum instructions required for each
    region. In this example, this product is 28 * 36 * 48 = 48384.

    For each region, determine the minimum number of instructions required to
    move every robot in that region into its own shelter. What do you get if
    you multiply these values together?
    """
    # First, spilt the input into separate regions based on empty lines.
    regions = input_text.split("\n\n")
    grids = [Grid().from_text(lines_to_list(region)) for region in regions]

    # At this point, `grids` contains the parsed grids from the input lines.
    # We can now implement the logic to determine the minimum number of
    # instructions required to move all robots to shelters for each region.
    #
    # Within each grid, we have the following elements:
    # - Robots, represented by '@'
    # - Shelters, represented by 'S'
    # - Paths, represented by '.'
    # - Crystals, represented by '#'
    # We need to calculate the minimum number of instructions to move all
    # robots to shelters.
    results = []
    for grid in grids:
        robots = grid.find_all("@")
        shelters = grid.find_all("S")
        # Each robot will need to be moved to a shelter.
        # We need to calculate the minimum number of instructions for this.
        # However, we cannot simply match robots to shelters greedily, as this
        # may not yield the minimum number of instructions.

        # We can approach this problem using a search algorithm, such as BFS
        # or A*, to find the minimum number of instructions required to move
        # each robot to a shelter. This will involve considering all possible
        # moves and ensuring that each robot ends up in a unique shelter.
        # We will need to implement a function that performs this search and
        # returns the minimum number of instructions for the current grid.
        min_instructions = find_min_instructions(grid, robots, shelters)
        # Store or process the result as needed for the final calculation.
        results.append(min_instructions)

    # Multiply the minimum instructions for each region together.
    product = 1
    for result in results:
        product *= result
    return product


def part2(input_text: str) -> int:
    """
    Unfortunately, transmitting the instruction sequences you've proposed
    would generate too much interference and risk destabilizing the time
    crystals.

    There is an alternative that could reduce the amount of transmitted data,
    but it's experimental and harder to use: broadcast mode.

    In broadcast mode, you can no longer send instructions to a single robot.
    Instead, you can only send an instruction to all robots in a group. So,
    if you send a group an instruction to move right, every robot in the group
    will move right if it is able to do so (and will otherwise do nothing).

    For each group, you need to find the minimum number of instructions
    required so that every robot is in a shelter at the same time. Robots
    don't all need to enter the shelter at the same time; robots can wait in
    shelters while other robots in the group finish their journey. However,
    robots still follow instructions while in a shelter; if a robot is in a
    shelter but receives an instruction it can follow, it will leave the
    shelter, and will need to be instructed to return to it.

    Using broadcast mode, the group of robots in the first region of the above
    example can be moved into shelters after only 21 instructions. One way to
    achieve this is via RRRRDLLLLDDDDRRUURRDD:

    Initial state:
        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 1 (right):
        ###################
        #@#...#.@...#.@...#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 2 (right):
        ###################
        #@#...#..@..#..@..#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 3 (right):
        ###################
        #@#...#...@.#...@.#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 4 (right):
        ###################
        #@#...#....@#....@#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 5 (down):
        ###################
        #.#...#.....#....@#
        #@#.#.#.###@#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 6 (left):
        ###################
        #.#...#.....#...@.#
        #@#.#.#.###@#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 7 (left):
        ###################
        #.#...#.....#..@..#
        #@#.#.#.###@#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 8 (left):
        ###################
        #.#...#.....#.@...#
        #@#.#.#.###@#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 9 (left):
        ###################
        #.#...#.....#@....#
        #@#.#.#.###@#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 10 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#@#####
        #@..#.#.#.#@#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 11 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#@#...#
        #@#####.#.#@#.#.#.#
        #....S#...#S#...#S#
        ###################

    After instruction 12 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#@#.#.#
        #@...S#...#@#...#S#
        ###################

    After instruction 13 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #@...S#...#@#@..#S#
        ###################

    After instruction 14 (right):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #.@..S#...#@#.@.#S#
        ###################

    After instruction 15 (right):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #..@.S#...#@#..@#S#
        ###################

    After instruction 16 (up):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#@#.#@#.#
        #..@.S#...#S#...#S#
        ###################

    After instruction 17 (up):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#@#.#@..#
        #.#####.#.#.#.#.#.#
        #..@.S#...#S#...#S#
        ###################

    After instruction 18 (right):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#@#.#.@.#
        #.#####.#.#.#.#.#.#
        #...@S#...#S#...#S#
        ###################

    After instruction 19 (right):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#@#.#..@#
        #.#####.#.#.#.#.#.#
        #....@#...#S#...#S#
        ###################

    After instruction 20 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#@#.#.#@#
        #....@#...#S#...#S#
        ###################

    After instruction 21 (down):
        ###################
        #.#...#.....#.....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....@#...#@#...#@#
        ###################

    In the second region of the example, the fewest instructions required to
    place all four robots in shelters is 16; one way to do this is by
    broadcasting the instruction sequence DDRRRRDDLLDRDRRR.

    In the third region of the example, the fewest instructions required to
    place all three robots in shelters is 34; one way to do this is by
    broadcasting the instruction sequence RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD.

    Using broadcast mode, for each region, determine the minimum number of
    instructions required to move every robot in that region into its own
    shelter. What do you get if you multiply these values together?
    """
    # Oh fun, this is going to require some serious pathfinding logic for
    # multiple robots simultaneously.

    # First, spilt the input into separate regions based on empty lines.
    regions = input_text.split("\n\n")
    grids = [Grid().from_text(lines_to_list(region)) for region in regions]

    # Now we have a list of grids, one for each region. We can proceed with
    # the pathfinding logic for each grid to determine the minimum number of
    # instructions required to move all robots into shelters.
    results = []
    for grid in grids:
        # Find all robots and shelters in the current grid.
        robots = grid.find_all("@")
        shelters = grid.find_all("S")
        # All robots will need to be moved to a shelter. They move
        # simultaneously with each instruction, unless blocked by a wall.
        # We need to calculate the minimum number of instructions for this.
        # However, we cannot simply match robots to shelters greedily, as this
        # may not yield the minimum number of instructions.

        # A* searches the combined robot positions and uses pairwise distances
        # to prioritize states that are closer to placing every robot safely.
        min_instructions = find_min_instructions2(grid, robots, shelters)

        results.append(
            min_instructions
        )  # Replace 0 with the actual minimum instructions.

    result = 1
    for instructions in results:
        result *= instructions

    return result


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(10)
    else:
        input_text = dedent("""\
            ###################
            #@#...#@....#@....#
            #.#.#.#.###.#.#####
            #...#.#.#.#.#.#...#
            #.#####.#.#.#.#.#.#
            #....S#...#S#...#S#
            ###################

            #########################
            #@..#.#@....#@..#.#@....#
            #.###.#.#####.#.#.#####.#
            #.....#.#...#.#.#.#.#...#
            #####.#.#.###.###.#.#.###
            #....S#....S#....S#....S#
            #########################

            #########################
            #@..#...#@....#.#@......#
            #.#.#.#.#.#####.#.#.#####
            #.#...#.#.#.....#.#.....#
            #.#######.#.###.#.#####.#
            #...#...#.#...#.#.#...#.#
            #.#.#.###.###.#.#.###.#.#
            #.#....S#.....#S#...#..S#
            #########################
            """).strip("\n")
    # lines = [(extract_ints(param)) for param in
    #           list(lines_to_list(input_text))]
    # lines = [lines_to_list(line) for line in input_text.split("\n\n")]
    lines = lines_to_list(input_text)

    loader.print_solution("setup", f"{len(lines)=} ...")
    loader.print_solution(
        1,
        part1(
            input_text,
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
            input_text,
        ),
    )


if __name__ == "__main__":
    main()
    # --
    # --------------------------------------------------------------------------------
    #  LAP -> 0.001259        |        0.001259 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=95 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.014263        |        0.015522 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 46953553920
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 1.207362        |        1.222883 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 1083440000
    # --------------------------------------------------------------------------------
