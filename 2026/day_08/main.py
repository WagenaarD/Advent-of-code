"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
from aoc_tools import print_loop, tuple_add, tuple_sub, tuple_mult, Pos
import itertools as it
from dataclasses import dataclass, field
from collections import defaultdict, deque, Counter
import re
import numpy as np
from pprint import pprint
from functools import cache, reduce
import math
from pprint import pprint
import heapq

AOC_ANSWER = ('tpnvcjwbjtbvcjtp', 'vbtjwbpnjcjwbpnv')

P2_OFFSET = 100_000_000_000_000
              

def step(input, depth, verbose = False):
    if verbose:
        print(f'Step {depth+1}:' + f' [{len(input)}:{len(input)+depth+1}]')
        print(input)
        print(' '*depth + '^'*(depth+1))
        print(' '*len(input) + 'v'*(depth+1))
    input += input[depth:depth+depth+1][::-1]
    if verbose:
        print(input)
    return input


@print_function
def part_one(seed: str, pw_start: int, pw_len: int, verbose: bool = False) -> str:
    """
    Simple approach for part 1. Quick enough but insufficient for the insane start position of p2.
    """
    start_len = len(seed)
    for idx in it.count():
        print(idx, len(seed), 0.5*idx**2 + 0.5*idx + start_len)
        seed = step(seed, idx, verbose)
        if len(seed) >= pw_start + pw_len:
            return seed[pw_start-1:pw_start+pw_len-1]

def find_char(seed: str, pos: int) -> str:
    """
    Find the character for any position. Recursively calculates the position from which this 
    position was copied until a position in the seed is found. Is quicker even for the depth 
    required for part one.

    The total string size increases with 1, then 2, then 3. So the 
    |Steps taken | String size | size''
    -----------------------------------
    | 0          | L           | 
    | 1          | L+1         | 
    | 2          | L+3         | 1
    | 3          | L+6         | 1
    | 4          | L+10        | 1
    | 5          | L+15        | 1
    From size'' == 1, we know size = 0.5*steps**2 + b*steps + c. We find
    string size after x steps for seed length L: 0.5 steps**2 + 0.5 steps + L
    We use this to calculate in which step the packet containing pos was created and from where it 
    came.
    
    Is called 175 times in my code, still only takes 0.00006s
    """
    # First, calculate the step count for the step that created the packet containing pos. The 
    # formula is:
    #   step = (1 + sqrt(1 - 8*L + 8*pos)) / 2
    # We're interested in the integer value as the parts after it were also part of the same 
    # package, hence the //. If the sqrt is negative we cannot reduce further.
    sqrt_part = 1 - 8*len(seed) + 8*pos
    if sqrt_part < 0:
        return seed[pos]
    packet_step = int((1 + (sqrt_part)**0.5) // 2)
    # To calculate where the package came from is simple. The source position shifts with one per 
    # step, starting at 0 for step 1.
    source_start = packet_step - 1
    # Calculate where the package was moved to. See the formula in the docstring.
    target_start = int(0.5*packet_step**2 - 0.5*packet_step + len(seed))
    target_end = target_start + packet_step # non-inclusive
    assert target_start <= pos < target_end, 'Implementation error in find_earlier_position()'
    # Determine how many chars pos is before the last character of the packet when pasted
    shift = target_end - 1 - pos
    # The original position was that many characters after the first character of the packed before 
    # being copied
    new_pos = source_start + shift
    # We look for an even earlier position (recursively), until we find the position in seed.
    return find_char(seed, new_pos)


def solve_algebraic(seed: str, pw_start: int, pw_len: int) -> str:
    out = ''
    for pos in range(pw_start-1, pw_start-1+pw_len):
        out += find_char(seed, pos)
    return out


@print_function
def main(input_txt: str) -> tuple[str, str]:
    lines = input_txt.split('\n')
    seed = lines[0].split(' ')[1]
    pw_start = int(lines[1].split(' ')[-1])
    pw_len = int(lines[2].split(' ')[-1])
    return (
        solve_algebraic(seed, pw_start, pw_len),
        solve_algebraic(seed, pw_start+P2_OFFSET, pw_len),
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
