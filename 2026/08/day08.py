"""
Advent of code 2026
Day 08: Word Pass
"""

from math import isqrt
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list


def part1(seed: str, password_start: int, password_length: int) -> str:
    """
    Args:
        seed: str - the seed string
        password_start: int - the starting index of the password
        password_length: int - the length of the password

    Returns:
        str - the password
    """
    # Build the string until it is long enough to contain the password
    s = seed
    step = 1
    while len(s) < password_start + password_length:
        # Get the next N letters starting from the Nth letter
        next_letters = s[step - 1 : step - 1 + step]
        # Append the reversed letters to the end of the string
        s += next_letters[::-1]
        step += 1
    # Return the password
    return s[password_start - 1 : password_start + password_length - 1]


def part2(seed: str, password_start: int, password_length: int) -> str:
    """
    Add 100000000000000 to your password start. What is the new password?

    Args:
        seed: str - the seed string
        password_start: int - the starting index of the password
        password_length: int - the length of the password

    Returns:
        str - the password
    """
    # Add 100_000_000_000_000 to the password start!
    password_start += 100_000_000_000_000

    # Clearly, we cannot build the string up to this length, so we need to
    # find a way to calculate the password without building the entire string.
    # The string is built in a very specific way, so we can use that to our
    # advantage.
    #
    # The string is built by taking the first N letters and appending them in
    # reverse order to the end of the string. This means that the string is
    # built as a chain. The password can be found by traversing this chain in
    # a specific way, based on the password start and length.
    #
    # The string size grows at a predictable rate, albeit a quadratic rate,
    # so to find the section of string enclosing the password_start
    # and the password_length characters from there, we need to work out the
    # pass number that takes us over that threshold.
    #
    # Examining the early itterations we find:
    #   pass #  length
    #   0       5       abcde
    #   1       6       abcdea
    #   2       8       abcdeacb
    #   3       11      abcdeacbedc
    #
    # The Nth pass will, therefore, have a length of
    #   `\(\text{password_lenth} + \frac{n(n+1)}{2}`
    #
    # From this we know what part of the string holds the source from the
    # previous itteration, and so on until we reach the original few source
    # characters.

    return "".join(letter_at(seed, password_start + i) for i in range(password_length))


def letter_at(seed: str, pos: int) -> str:
    """Return the letter at 1-based position `pos` of the extended string."""
    while pos > len(seed):
        # Smallest step whose resulting string reaches pos
        offset = pos - len(seed)
        step = (isqrt(8 * offset - 7) + 1) // 2
        total = len(seed) + step * (step + 1) // 2
        # Hop back to the letter this one was copied from
        pos = step + (total - pos)
    return seed[pos - 1]


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(8)
    else:
        input_text = dedent("""\
            Seed: abcde
            Password start: 60
            Password length: 8
            """).strip("\n")
    # lines = [(extract_ints(param)) for param in
    #           list(lines_to_list(input_text))]
    # lines = [lines_to_list(line) for line in input_text.split("\n\n")]
    lines = lines_to_list(input_text)
    seed = lines[0].split(": ")[1]
    password_start = int(lines[1].split(": ")[1])
    password_length = int(lines[2].split(": ")[1])

    loader.print_solution(
        "setup",
        f"{len(lines)=} seed={seed}, password_start={password_start}, "
        f"password_length={password_length}",
    )
    loader.print_solution(
        1,
        part1(seed, password_start, password_length),
    )

    # if testing:
    #     input_text = dedent(
    #         """\
    #         """
    #     ).strip("\n")
    #     lines = lines_to_list(input_text)

    loader.print_solution(
        2,
        part2(seed, password_start, password_length),
    )


if __name__ == "__main__":
    main()
    # --
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000967        |        0.000967 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=3...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000142        |        0.001110 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : mhsvkpmhfdvksdpm
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.000099        |        0.001209 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : vkpmshfdvkppdshf
    # --------------------------------------------------------------------------------
