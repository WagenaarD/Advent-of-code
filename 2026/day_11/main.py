"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
from functools import cache
from typing import Callable


AOC_ANSWER = (20000939, 181611556387898)


def execute_command(val: int, line: str) -> int:
    parts = line.split()
    # Process if statements
    if len(parts) > 5:
        if parts[7] == '<' and val >= int(parts[8]):
            return val
        elif parts[7] == '>' and val <= int(parts[8]):
            return val
    # Process addition
    if parts[2] == 'acc' and parts[3] == '+':
        return val + int(parts[4])
    elif parts[3] == '-' and parts[4] == 'acc':
        return int(parts[2]) - val
    assert False, f'Unprocessed input {line}'


@print_function
def part_one(input_txt: str) -> int:
    lines = input_txt.split('\n')
    val = 2026
    for line in lines:
        val = execute_command(val, line)
    return val

CommandType = tuple[
    Callable[[int], int],
    Callable[[int], int],
    str,
    int
]
@cache
def get_commands(input_txt: str) -> list[CommandType]:
    """
    Reads commands into an easier applicable format. Might be a bit overkill, but it seemed like 
    there might be a lot of function calls so it made sense to optimize it. In the end the number
    of function calls could be greatly reduced by working with ranges.
    """
    lines = input_txt.split('\n')
    commands = []
    for line in lines:
        parts = line.split()
        if parts[2] == 'acc' and parts[3] == '+':
            cmd = lambda val, const=int(parts[4]): val+const
            inv = lambda val, const=int(parts[4]): val-const
        elif parts[3] == '-' and parts[4] == 'acc':
            cmd = lambda val, const=int(parts[2]): const-val
            inv = cmd
        else:
            assert False
        if len(parts) < 6:
            comp = ''
            threshold = None
        else:
            comp = parts[7]
            threshold = int(parts[8])
        commands.append((cmd, inv, comp, threshold))
    return commands


def apply_reverse_command_to_range(val_range: range, command: CommandType) -> list[range]:
    """
    Finds the list of ranges (length 0, 1 or 2) that lead to the given range for a command. The 
    function result can include overlapping or empty ranges.
    """
    _, inv, comp, threshold = command
    out = []
    # old_range_full is the range of old values that would result in the new values if they would 
    # meet the condition.
    old_range_vals = [inv(val_range.start), inv(val_range.stop-1)]
    old_range_full = range(min(old_range_vals), max(old_range_vals)+1)
    if comp == '<':
        # Add the part of the old range which met the condition (as processing the command led to 
        # the new value)
        out.append(range(old_range_full.start, min(threshold, old_range_full.stop)))
        # Add the resulting value which does not meet the condition (as this would not be processed 
        # so could already exist in the old range)
        out.append(range(max(val_range.start, threshold), val_range.stop))
    elif comp == '>':
        # Similar as above but inverted
        out.append(range(max(old_range_full.start, threshold+1), old_range_full.stop))
        out.append(range(val_range.start, min(threshold+1, val_range.stop)))
    else:
        # If there is no condition, old_range can be used
        out.append(old_range_full)
    return out


def combine_ranges(range_list: list[range]) -> list[range]:
    """
    Combines a list of ranges into a sorted list of ranges where overlapping ranges are.
    """
    # Remove empty ranges
    range_list = [rng for rng in range_list if rng]
    # Sort the ranges
    range_list.sort(key=lambda rng: rng.start)
    # Combine ranges into out)
    out = []
    start = range_list[0].start
    stop = range_list[0].stop
    for rng in range_list[1:]:
        if rng.start <= stop:
            stop = rng.stop
        else:
            out.append(range(start, stop))
            start = rng.start
            stop = rng.stop
    out.append(range(start, stop))
    return out


@print_function
def part_two(input_txt: str) -> int:
    """
    Calculating without ranges took way too long as there will be too many paths to keep track of. 
    However, by working with ranges, the number of parts to calculate is greatly reduced. This is
    only possible because many of the operations lead to differences of 1.
    """
    commands = get_commands(input_txt)
    nvals = [range(2026, 2026+1)]
    for command in reversed(commands):
        vals, nvals = combine_ranges(nvals), []
        for rng in vals:
            result = apply_reverse_command_to_range(rng, command)
            nvals.extend(result)
    return sum(len(rng) for rng in nvals)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
