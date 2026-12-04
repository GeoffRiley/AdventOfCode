"""
Advent of code 2026
Day 04: Perilous Pier
"""

import re
from textwrap import dedent

from aoc.loader import LoaderLib
from aoc.utility import lines_to_list

BARCODE_COLOURS = "roygbv"
BARCODE_COLOUR_SET = set(BARCODE_COLOURS)
INSTRUCTION_COST = 1
ILLEGIBLE_COLOUR = "?"


def part1(lines: list[str]) -> int:
    """
    Parameters
    ----------
    lines : list[str]
        A list of strings representing the barcodes to be printed.

    Returns
    -------
    int
        The total number of instructions required to print all the barcodes.
    """
    total_instructions = 0

    for barcode in lines:
        # Create a regular expression pattern to match the barcode, replacing
        # illegible colors with a wildcard
        cleaned_barcode = barcode.replace(ILLEGIBLE_COLOUR, ".")
        # Check if the cleaned barcode contains only a single colour (i.e., all
        # characters are the same)
        if len(set(cleaned_barcode)) == 1:
            total_instructions += 1
            continue
        total_instructions += calculate_instruction_count(cleaned_barcode)

    return total_instructions


def calculate_instruction_count(cleaned_barcode):
    total_instructions = 0
    # Prepare a regex pattern to match the cleaned barcode against valid
    # colours
    matcher = re.compile(rf"^{cleaned_barcode}$")
    # Find the shortest repeating pattern
    n = len(cleaned_barcode)
    for i in range(1, n + 1):
        # Wrap valid colours from the cleaned barcode into a pattern of
        # length i. Only replace characters in the pattern that are
        # illegible with a colour from a further iteration of the cleaned
        # barcode.
        pattern = cleaned_barcode[:i]
        # If there are any illegible characters in the pattern, replace
        # them with valid colours from the cleaned barcode
        if "." in pattern:
            for j in range(i, n):
                k = j % i
                if pattern[k] == "." and cleaned_barcode[j] != ".":
                    pattern = pattern[:k] + cleaned_barcode[j] + pattern[k + 1 :]
                    # If the pattern is now fully defined (i.e., no more
                    # illegible characters), break out of the loop
                    if "." not in pattern:
                        break
            # Check if the pattern can be repeated to match the cleaned barcode
        if matcher.fullmatch(pattern * (n // i) + pattern[: n % i]):
            total_instructions += len(pattern)
            break
    else:
        # If no repeating pattern is found, the entire cleaned barcode is
        # the shortest pattern
        total_instructions += len(cleaned_barcode)
    return total_instructions


def part2(lines: list[str]) -> int:
    """
    Parameters
    ----------
    lines : list[str]
        A list of strings representing the barcodes to be printed.

    Returns
    -------
    int
        The total number of instructions required to print the single giant
        barcode.
    """
    # Join all lines into a single string and remove any whitespace
    long_barcode = "".join(lines).replace(" ", "").replace("\n", "")
    # Create a regular expression pattern to match the long barcode,
    # replacing illegible colors with a wildcard
    cleaned_barcode = long_barcode.replace(ILLEGIBLE_COLOUR, ".")
    # Check if the cleaned barcode contains only a single colour (i.e., all
    # characters are the same)
    if len(set(cleaned_barcode)) == 1:
        return 1
    return calculate_instruction_count(cleaned_barcode)


def main():
    loader = LoaderLib(2026)
    testing = False
    if not testing:
        input_text = loader.get_aoc_input(4)
    else:
        input_text = dedent("""\
            rgbrgbrgbr
            ?rv
            o??v???y
            ??bg?v??
            ??b?????
            ???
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

    if testing:
        input_text = dedent("""\
            rro??
            ?g
            ?g???
            ??r?????
            ??g?
            ??
            yy?v?o
            ???v
            b?g??
            ?y??v?or
            ????r?o
            ??
            ?????
            ?r??v?r
            """).strip("\n")
        lines = lines_to_list(input_text)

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
    #  LAP -> 0.001511        |        0.001511 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part setup : len(lines)=3953 ...
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.046098        |        0.047609 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 1   : 7754
    # --------------------------------------------------------------------------------
    #
    #
    # --------------------------------------------------------------------------------
    #  LAP -> 0.790809        |        0.838419 <- ELAPSED
    # --------------------------------------------------------------------------------
    #  Part 2   : 1526
    # --------------------------------------------------------------------------------
