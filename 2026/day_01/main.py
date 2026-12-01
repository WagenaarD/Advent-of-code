"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
from collections import Counter
import math

AOC_ANSWER = (118738980, 151461720)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    lines = map(int, input_txt.split('\n'))
    counter = Counter(lines)
    sorted_elements = counter.most_common()
    return (
        math.prod(elem[0] for elem in sorted_elements[:3]),
        math.prod(elem[0] for elem in sorted_elements[-3:]),
    )


aoc_run( __name__, __file__, main, AOC_ANSWER)
