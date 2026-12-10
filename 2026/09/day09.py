"""
Advent of code 2026
Day 09: Peaceful Parlor
"""

import itertools
from collections import deque
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list
from aoc.grid import Grid

# Tile types for the mainboard grid.
OBSTRUCTION = "#"
DAMAGED = "."
HORIZONTAL = "-"
VERTICAL = "|"
DOWN_RIGHT = "F"
DOWN_LEFT = "7"
UP_RIGHT = "L"
UP_LEFT = "J"

# Flags to indicate the blocked directions for a damaged tile.
BLOCKED_UP = 1 << 0
BLOCKED_DOWN = 1 << 1
BLOCKED_LEFT = 1 << 2
BLOCKED_RIGHT = 1 << 3

# Flags to indicate the connected directions for a damaged tile.
CONNECTED_UP = 1 << 0
CONNECTED_DOWN = 1 << 1
CONNECTED_LEFT = 1 << 2
CONNECTED_RIGHT = 1 << 3

# Mapping of corner tiles to their blocked directions.
CORNER_BLOCKED = {
    DOWN_RIGHT: BLOCKED_UP | BLOCKED_LEFT,
    DOWN_LEFT: BLOCKED_UP | BLOCKED_RIGHT,
    UP_RIGHT: BLOCKED_DOWN | BLOCKED_LEFT,
    UP_LEFT: BLOCKED_DOWN | BLOCKED_RIGHT,
}

# Mapping of straight tiles to their blocked directions.
STRAIGHT_BLOCKED = {
    HORIZONTAL: BLOCKED_UP | BLOCKED_DOWN,
    VERTICAL: BLOCKED_LEFT | BLOCKED_RIGHT,
}

# Mapping of all tiles to their blocked directions.
TILE_BLOCKED = CORNER_BLOCKED | STRAIGHT_BLOCKED

# Mapping of blocked directions to the corresponding tile types.
BLOCKED_TO_TILE = {
    BLOCKED_UP | BLOCKED_LEFT: DOWN_RIGHT,
    BLOCKED_UP | BLOCKED_RIGHT: DOWN_LEFT,
    BLOCKED_DOWN | BLOCKED_LEFT: UP_RIGHT,
    BLOCKED_DOWN | BLOCKED_RIGHT: UP_LEFT,
    BLOCKED_UP | BLOCKED_DOWN: HORIZONTAL,
    BLOCKED_LEFT | BLOCKED_RIGHT: VERTICAL,
}

# Mapping connected directions to the corresponding tile types.
CONNECTED_TO_TILE = {
    CONNECTED_UP | CONNECTED_LEFT: UP_LEFT,
    CONNECTED_UP | CONNECTED_RIGHT: UP_RIGHT,
    CONNECTED_DOWN | CONNECTED_LEFT: DOWN_LEFT,
    CONNECTED_DOWN | CONNECTED_RIGHT: DOWN_RIGHT,
    CONNECTED_UP | CONNECTED_DOWN: VERTICAL,
    CONNECTED_LEFT | CONNECTED_RIGHT: HORIZONTAL,
}

TILE_TO_CONNECTED = {tile: mask for mask, tile in CONNECTED_TO_TILE.items()}

"""
Let's look at how the damaged traces can be determined based on the
surrounding tiles.

A damaged trace can be identified by examining the tiles around it. If a
damaged tile has obstructions or other tiles blocking certain directions,
it can only be a specific type of trace that connects in the remaining open
directions.

For example, if a damaged tile has an obstruction above it and to its left,
it must be a DOWN_RIGHT corner, since that is the only type of trace that
connects to the tiles below and to the right. Similarly, if a damaged tile
has obstructions above and below, it must be a HORIZONTAL trace.

    ###
    #..
    #..

Here, the damaged tile at the center has obstructions above and to the left,
so it must be a DOWN_RIGHT corner.

The obstruction need not be a physical obstruction; it can also be another
trace that blocks the connection in that direction. For example, if there is a
vertical trace to the left of the damaged tile, it blocks the connection in
that direction, just as if there were a physical obstruction there.
Similarly, a horizontal trace to the right would block the connection in that
direction.

The following table summarizes the blocked directions for each type of tile:

    DOWN_RIGHT: blocked UP and LEFT
    DOWN_LEFT: blocked UP and RIGHT
    UP_RIGHT: blocked DOWN and LEFT
    UP_LEFT: blocked DOWN and RIGHT
    HORIZONTAL: blocked UP and DOWN
    VERTICAL: blocked LEFT and RIGHT

We can use this information to deduce the type of a damaged trace based on the 
directions that are blocked around it.
"""


def possible_tiles(required: int, blocked: int) -> set[str]:
    return {
        tile
        for mask, tile in CONNECTED_TO_TILE.items()
        if (mask & required) == required and (mask & blocked) == 0
    }


def determine_tile(directions: int, blocked_flag: bool = True) -> str | None:
    """
    Determine the type of tile based on the directions and whether they are
    blocked.

    Args:
        directions (int): Bitmask representing the directions.
        blocked_flag (bool): Whether the directions represent blocked
            directions.

    Returns:
        str|None: The corresponding tile type, or None if not found.
    """
    if blocked_flag:
        return BLOCKED_TO_TILE.get(directions & 0b1111)
    else:
        return CONNECTED_TO_TILE.get(directions & 0b1111)


def study_grid_tile(grid: Grid, x, y) -> str | None:
    """
    Study the tile at the given coordinates in the grid and determine its type.

    Args:
        grid (Grid): The grid representing the mainboard.
        x (int): The x-coordinate of the tile.
        y (int): The y-coordinate of the tile.

    Returns:
        str|None: The determined tile type, or None if not found.
    """
    blocked_directions = get_blocked_directions(grid, x, y)
    return determine_tile(blocked_directions, blocked_flag=True)


def get_blocked_directions(grid, x, y):
    blocked_directions = 0
    if grid[x, y - 1] in (OBSTRUCTION, HORIZONTAL, UP_RIGHT, UP_LEFT):
        blocked_directions |= BLOCKED_UP
    if grid[x, y + 1] in (OBSTRUCTION, HORIZONTAL, DOWN_RIGHT, DOWN_LEFT):
        blocked_directions |= BLOCKED_DOWN
    if grid[x - 1, y] in (OBSTRUCTION, VERTICAL, DOWN_LEFT, UP_LEFT):
        blocked_directions |= BLOCKED_LEFT
    if grid[x + 1, y] in (OBSTRUCTION, VERTICAL, DOWN_RIGHT, UP_RIGHT):
        blocked_directions |= BLOCKED_RIGHT
    return blocked_directions


def connect_directions(grid: Grid, x, y) -> str | None:
    """
    Check if two directions around a damaged tile can form a valid trace.

    Args:
        grid (Grid): The grid representing the mainboard.
        x (int): The x-coordinate of the tile.
        y (int): The y-coordinate of the tile.

    Returns:
        str|None: The character representing the valid trace if found,
            else None.
    """
    # Check surrounding tiles and determine the correct trace.
    connected_directions = get_connected_directions(grid, x, y)
    return determine_tile(connected_directions, blocked_flag=False)


def get_connected_directions(grid, x, y):
    connected_directions = 0
    if grid[x, y - 1] in (VERTICAL, DOWN_RIGHT, DOWN_LEFT):
        connected_directions |= CONNECTED_UP
    if grid[x, y + 1] in (VERTICAL, UP_RIGHT, UP_LEFT):
        connected_directions |= CONNECTED_DOWN
    if grid[x - 1, y] in (HORIZONTAL, DOWN_RIGHT, UP_RIGHT):
        connected_directions |= CONNECTED_LEFT
    if grid[x + 1, y] in (HORIZONTAL, DOWN_LEFT, UP_LEFT):
        connected_directions |= CONNECTED_RIGHT
    return connected_directions


def calculate_print_time(tile: str, x: int, y: int) -> int:
    """Return the print time for a tile at the given grid position."""
    base_times = {
        DAMAGED: 0,
        OBSTRUCTION: 0,
        VERTICAL: 2,
        HORIZONTAL: 3,
        DOWN_RIGHT: 5,
        DOWN_LEFT: 7,
        UP_RIGHT: 11,
        UP_LEFT: 13,
    }
    return base_times[tile] * (1 + y + 1000 * x)


def calculate_total_print_time(grid):
    return sum(
        calculate_print_time(grid[x, y], x, y)
        for y, x in itertools.product(range(grid.height()), range(grid.width()))
        if grid[x, y] != DAMAGED
    )


def parse_grid(lines):
    """Convert input lines into a grid representing the mainboard.

    Args:
        lines (list[str]): The lines that describe the mainboard layout.

    Returns:
        Grid: The parsed mainboard grid.
    """
    return Grid().from_text(lines, OBSTRUCTION)


def do_repair_scan(grid: Grid) -> bool:
    updated = False
    for y, x in itertools.product(range(grid.height()), range(grid.width())):
        # We only need to look at damaged tiles, since we cannot
        # change the shape of existing traces.
        if grid[x, y] != DAMAGED:
            continue  # Skip non-damaged tiles.
        if blocked := study_grid_tile(grid, x, y):
            grid[x, y] = blocked
            updated = True
        elif connection := connect_directions(grid, x, y):
            grid[x, y] = connection
            updated = True
    return updated


def select_possible_tiles(grid, x, y):
    blocked_directions = get_blocked_directions(grid, x, y)
    connected_directions = get_connected_directions(grid, x, y)
    return possible_tiles(connected_directions, blocked_directions)


def tile_fits_neighbors(possibilities, x, y, tile):
    """Return whether a tile shape is compatible with its neighboring possibilities."""
    connections = TILE_TO_CONNECTED[tile]
    neighbors = (
        (x, y - 1, CONNECTED_UP, CONNECTED_DOWN),
        (x, y + 1, CONNECTED_DOWN, CONNECTED_UP),
        (x - 1, y, CONNECTED_LEFT, CONNECTED_RIGHT),
        (x + 1, y, CONNECTED_RIGHT, CONNECTED_LEFT),
    )

    for nx, ny, direction, opposite in neighbors:
        neighbor_tiles = possibilities[nx, ny]
        connects = bool(connections & direction)
        if all(
            bool(TILE_TO_CONNECTED.get(neighbor, 0) & opposite) != connects
            for neighbor in neighbor_tiles
        ):
            return False
    return True


def constrain_damaged_tiles(grid, possibilities):
    """Remove damaged-tile possibilities that conflict with neighboring tiles."""
    changed = False
    for y, x in itertools.product(range(grid.height()), range(grid.width())):
        if grid[x, y] != DAMAGED:
            continue

        remaining = {
            tile
            for tile in possibilities[x, y]
            if tile_fits_neighbors(possibilities, x, y, tile)
        }
        if remaining != possibilities[x, y]:
            possibilities[x, y] = remaining
            changed = True
    return changed


def repair_traces(grid):
    """Repair all traces, requiring one closed circuit through every tile."""
    directions = (
        (0, -1, CONNECTED_UP, CONNECTED_DOWN),
        (0, 1, CONNECTED_DOWN, CONNECTED_UP),
        (-1, 0, CONNECTED_LEFT, CONNECTED_RIGHT),
        (1, 0, CONNECTED_RIGHT, CONNECTED_LEFT),
    )
    # Each domain is a bitset of tile shapes; supports maps a direction to
    # the shapes that connect in that direction.
    tiles = tuple(TILE_TO_CONNECTED)
    all_tiles = (1 << len(tiles)) - 1
    supports = {
        direction: sum(
            1 << i
            for i, tile in enumerate(tiles)
            if TILE_TO_CONNECTED[tile] & direction
        )
        for _, _, direction, _ in directions
    }
    positions = [
        (x, y)
        for y, x in itertools.product(range(grid.height()), range(grid.width()))
        if grid[x, y] != OBSTRUCTION
    ]
    if not positions:
        raise ValueError("The board contains no traces")
    indices = {position: i for i, position in enumerate(positions)}
    neighbors = [
        [indices.get((x + dx, y + dy)) for dx, dy, _, _ in directions]
        for x, y in positions
    ]
    domains = []
    for (x, y), adjacent in zip(positions, neighbors):
        tile = grid[x, y]
        if tile == DAMAGED:
            domain = all_tiles
        elif tile in TILE_TO_CONNECTED:
            domain = 1 << tiles.index(tile)
        else:
            raise ValueError(f"Unknown tile {tile!r} at {(x, y)}")
        for neighbor, (_, _, direction, _) in zip(adjacent, directions):
            if neighbor is None:
                domain &= ~supports[direction]
        domains.append(domain)

    # Track forced edges with a rollbackable union-find for backtracking.
    parent = list(range(len(positions)))
    sizes = [1] * len(positions)
    connected_edges = set()
    changes = []
    unresolved = {i for i, domain in enumerate(domains) if domain.bit_count() > 1}

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    def set_domain(i, domain, queue):
        if domain == domains[i]:
            return bool(domain)
        changes.append(("domain", i, domains[i]))
        domains[i] = domain
        if domain.bit_count() > 1:
            unresolved.add(i)
        else:
            unresolved.discard(i)
        queue.append(i)
        return bool(domain)

    def propagate(queue):
        while queue:
            i = queue.popleft()
            domain = domains[i]
            if not domain:
                return False
            for neighbor, (_, _, direction, opposite) in zip(neighbors[i], directions):
                if neighbor is None:
                    continue
                can_connect = bool(domain & supports[direction])
                can_disconnect = bool(domain & (all_tiles ^ supports[direction]))
                allowed = 0
                if can_connect:
                    allowed |= supports[opposite]
                if can_disconnect:
                    allowed |= all_tiles ^ supports[opposite]
                if not set_domain(neighbor, domains[neighbor] & allowed, queue):
                    return False
                if can_connect and not can_disconnect:
                    edge = (min(i, neighbor), max(i, neighbor))
                    if edge in connected_edges:
                        continue
                    a, b = root(i), root(neighbor)
                    if a == b and sizes[a] != len(positions):
                        return False
                    connected_edges.add(edge)
                    if a == b:
                        changes.append(("cycle", edge))
                    else:
                        if sizes[a] < sizes[b]:
                            a, b = b, a
                        changes.append(("edge", edge, a, b, sizes[a]))
                        parent[b] = a
                        sizes[a] += sizes[b]
        return True

    def undo(checkpoint):
        while len(changes) > checkpoint:
            change = changes.pop()
            if change[0] == "domain":
                _, i, old = change
                domains[i] = old
                if old.bit_count() > 1:
                    unresolved.add(i)
                else:
                    unresolved.discard(i)
            elif change[0] == "cycle":
                connected_edges.remove(change[1])
            else:
                _, edge, a, b, old_size = change
                connected_edges.remove(edge)
                parent[b] = b
                sizes[a] = old_size

    if not propagate(deque(range(len(positions)))):
        raise ValueError("The board cannot form a single circuit")

    choices = []
    while unresolved:
        i = min(unresolved, key=lambda j: (domains[j].bit_count(), j))
        choices.append((len(changes), i, domains[i]))
        while choices:
            checkpoint, i, remaining = choices.pop()
            undo(checkpoint)
            if not remaining:
                continue
            tile = remaining & -remaining
            choices.append((checkpoint, i, remaining ^ tile))
            queue = deque()
            if set_domain(i, tile, queue) and propagate(queue):
                break
        else:
            raise ValueError("The board cannot form a single circuit")

    if sizes[root(0)] != len(positions):
        raise ValueError("The board cannot form a single circuit")
    for (x, y), domain in zip(positions, domains):
        grid[x, y] = tiles[domain.bit_length() - 1]


def part1(lines: str | list[str]) -> int:
    """
    The Elves don't actually need a shipment of anything from this ice
    cream parlor. They just wanted to stop for ice cream.

    You all head inside and start to order when the staff there politely
    nform you that their soft serve machine is currently broken. Seeing the
    look of dismay on the Elves' faces, you sigh and ask for a screwdriver.

    The inside of the machine is a tangled mess of wires. You locate the
    mainboard and discover that something has damaged most of the traces!
    The side with all the components seems fine, so you make a quick sketch
    of the damaged side (your puzzle input).

    The mainboard uses an unusual design; everything is aligned to a grid.
    Each position on the grid contains one of the following tiles:

        *    # is an obstruction; no traces can pass through this tile.
        *    . is a damaged trace. A trace clearly was supposed to be here,
                but you can't tell what shape it needs to be.
        *    | is a vertical trace. It connects to the tiles above and
                below it.
        *    - is a horizontal trace. It connects to its left and right.

        The last four types of tiles are all corner-shaped traces:
        *    F connects to the tile below it and the tile to the right.
        *    7 connects to the tile below it and the tile to the left.
        *    L connects to the tile above it and the tile to the right.
        *    J connects to the tile above it and the tile to the left.

    Every tile on this side of the mainboard is supposed to be either an
    obstruction or a trace; you just need to figure out what the damaged
    traces are supposed to be. Fortunately, if you can figure out the traces,
    the ice cream parlor has a PCB printer you can use to make a replacement
    mainboard.

    You aren't sure why, but on this side of the mainboard, traces always seem
    to connect in exactly two directions. (There are no T-shaped junctions,
    for example.) With that knowledge, you should be able to work out what
    some of the damaged traces must be!

    For example:

        ...#..
        ......
        F...F.
        L..7..
        ......
        ...#..

    This mainboard has many damaged traces, but there are a few damaged traces
    that could only possibly be a single shape. For instance, the top left
    corner must be an F shape, since there is no trace above it or to its left:

        F..#..
        ......
        F...F.
        L..7..
        ......
        ...#..

    Similarly, the damaged trace just left of the topmost obstruction must be
    a 7 shape, since it can't connect to anything above it, nor can it connect
    to an obstruction:

        F.7#..
        ......
        F...F.
        L..7..
        ......
        ...#..

    Now, there is enough information to deduce the shape of the trace between
    those two: it must be a - shape, since there are already two adjacent
    traces connecting to it:

        F-7#..
        ......
        F...F.
        L..7..
        ......
        ...#..

    Continuing in this way, deduce the shape of as many of the damaged traces
    as you can. In this example, you would end up with this:

        F-7#F7
        L.....
        F..JF.
        L..7..
        F.....
        L-J#LJ

    The Elves are worried about how long the new mainboard will take to print.
    Each trace requires a different number of microseconds to print:

        *    | takes 2 microseconds to print.
        *    - takes 3 microseconds to print.
        *    F takes 5 microseconds to print.
        *    7 takes 7 microseconds to print.
        *    L takes 11 microseconds to print.
        *    J takes 13 microseconds to print.

    However, these are only the base print times; to find the actual print
    time of a tile, you need to multiply the base print time by the tile's
    position factor. The position factor starts at 1; it goes up by 1 for
    each tile between this tile and the top edge of the board, and it goes
    up by 1000 for each tile between this tile and the left edge of the board.

    So, the print time of a tile in the top-left corner would be multiplied by
    a position factor of 1 (1 + 0 + 0), whereas the print time of a tile in
    the bottom-right corner of a board which is 26 tiles tall and 3 tiles wide
    would be multiplied by a position factor of 2026 (1 + 25 + 2000). (If that
    bottom-right tile were a J shape, it would take a total of 26338
    microseconds (13 * 2026) to print that one trace.)

    You can estimate how long the new mainboard will take to print by adding
    up the print time of all of the traces you know about so far. (Don't add
    any time for obstructions or for damaged traces that you can't deduce the
    shape of.) In the above example, counting the undamaged traces and the
    traces that you can deduce must be a specific shape, the total print time
    would be 290521 microseconds.

    This tiny mainboard would take 50104 microseconds to print:

        F-7
        |#|
        L-J

    This larger mainboard has a lot of damaged traces:

        ..........
        .|.F..|...
        ..|....-..
        ...L.F-..J
        L...#...-.
        .....-...|
        ..7#L..|..
        |.........
        ..||..-.-.
        ..........

    After deducing the shapes of as many traces as possible, this resulting
    mainboard would take 1853455 microseconds to print:

        F7F-.....7
        |||F..|L..
        ..||FJL-..
        ...LJF-..J
        L..7#L..-7
        F..JF-.F7|
        |F7#L..|||
        |||F...JLJ
        ||||..---7
        LJLJL----J

    Deduce the shapes of as many damaged traces as you can on the soft serve
    machine's mainboard. How many microseconds would it take to print a
    partially-repaired mainboard with as many traces as you can deduce?
    """
    # First we'll turn the list of lines into a grid of characters that we
    # can interact with more easily.
    grid = parse_grid(lines)

    # Scan the grid looking for 'corners'.
    # A corner occurs in the following circumstances:
    #   two grid edges meet
    #   a grid edge adjoins an obstruction tile
    #   a grid edge adjoins a corner tile facing the opposite direction
    #   two opposing corner tiles meet on a diagonal
    #   a row of tiles adjoin a corer tile facing the opposite direction
    #   a set of tiles form a continuous corner around a damaged tile

    while do_repair_scan(grid):
        pass

    return calculate_total_print_time(grid)


def part2(lines: list[str]) -> int:
    """
    It still isn't clear where the remaining damaged traces need to go, so you
    analyze the components on the other side of the mainboard. After some
    careful scrutiny (and accidentally poking yourself at least once with a
    particularly sharp bit of wire), you determine that the machine will only
    function if every trace on the board forms a single connected circuit.

    You'll need to deduce the shape of every damaged trace on the board so
    that all of the traces form a single giant closed loop. Consider again
    where the first example from above left off:

        F-7#F7
        L.....
        F..JF.
        L..7..
        F.....
        L-J#LJ

    You can repair the rest of the damaged traces to make a single closed loop
    like this:

        F-7#F7
        L7|FJ|
        FJLJFJ
        L7F7L7
        FJ|L7|
        L-J#LJ

    Printing the above mainboard would take 662985 microseconds.

    The larger example mainboard from above can be repaired like this:

        F7F-7F7F-7
        |||FJ||L7|
        ||||FJL-J|
        |LJLJF---J
        L--7#L---7
        F--JF-7F7|
        |F7#L7||||
        |||F7|LJLJ
        |||||L---7
        LJLJL----J

    This larger mainboard would take 2663193 microseconds to print.

    Figure out how to fully repair every damaged trace in the soft serve
    machine's mainboard. How many microseconds would it take to print?
    """
    grid = parse_grid(lines)

    repair_traces(grid)

    return calculate_total_print_time(grid)


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(9)
    else:
        input_text = dedent("""\
            ...#..
            ......
            F...F.
            L..7..
            ......
            ...#..
            """).strip("\n")
        # input_text = dedent("""\
        #     ..........
        #     .|.F..|...
        #     ..|....-..
        #     ...L.F-..J
        #     L...#...-.
        #     .....-...|
        #     ..7#L..|..
        #     |.........
        #     ..||..-.-.
        #     ..........
        #     """).strip("\n")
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
            lines,
        ),
    )


if __name__ == "__main__":
    main()
    # --
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000233        |        0.000233 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=140 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.190342        |        0.190574 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 8019015902
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.201702        |        0.392276 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 8736912679
    # --------------------------------------------------------------------------------
