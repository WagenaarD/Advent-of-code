"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run

AOC_ANSWER = (3672, 5959)

ORDER = 'roygbv'

def solve(input: str, log = False) -> int:
    distance = 0
    order2 = ORDER * 2
    for color in input:
        idx = distance % len(ORDER) + 1
        step = order2[idx:].find(color) + 1
        distance += step
        if log:
            print(f'{color=} {idx=} {order2[idx:]} {step=} {distance=}')
    return distance

@print_function
def part_one(input: str) -> int:
    return solve(input)

@print_function
def part_two_old(input: str) -> int:
    """Straightforward approach, took about 1e-4s"""
    # sort so first r's, then v's, etc
    sort_order = ORDER[0] + ORDER[1:][::-1]
    new_line = ''
    for color in sort_order:
        new_line += color * input.count(color)
    return solve(new_line)

@print_function
def part_two(input: str) -> int:
    """
    More theoretical approach (10-50x faster)
    The theoretical limit is max distance times the number of moves
    We lose one every time we switch colors
    We switch colors len(ORDER)-1 times, so we could subtract that
    Even if a colors is missing from line, this is maintained
    Only if the LAST color is missing from line, we should NOT subtract
    If multiple last colors are missing, we should not subtract any
    Therefore, add one for every color missing from line starting with the last
    """
    distance = len(ORDER) * len(input) - len(ORDER) + 1
    reversed_sort_order = ORDER[1:] + ORDER[0]
    for color in reversed_sort_order:
        if color in input:
            break
        distance += 1
    return distance

    
@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
