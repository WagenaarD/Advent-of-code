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

def solve(line: str, log = False) -> int:
    distance = 0
    for ch in line:
        idx = distance % len(ORDER) + 1
        step = (ORDER*2)[idx:].find(ch) + 1
        distance += step
        if log:
            print(f'{ch=} {idx=} {(ORDER*2)[idx:]} {step=} {distance=}')
    return distance

@print_function
def part_one(line: str) -> int:
    return solve(line)

@print_function
def part_two(line: str) -> int:
    # sort so first r's, then v's, etc
    sort_order = ORDER[0] + ORDER[1:][::-1]
    new_line = ''
    for ch in sort_order:
        new_line += ch * line.count(ch)
    return solve(new_line)

    
@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
