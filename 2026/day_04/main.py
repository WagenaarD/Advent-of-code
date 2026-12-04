"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
import itertools as it
import re

AOC_ANSWER = (8122, None) 

COLORS = 'roygbv'

@print_function
def part_one_old(input_txt: str) -> int:
    lines = input_txt.replace('?', '.').split('\n')
    score = 0
    for line in lines:
        for length in range(1, len(line)):
            # This can be improved, if the first char fails, we should not continue
            for chars in it.product(COLORS, repeat=length):
                test_line = (''.join(chars)*(len(line)//len(chars)+1))[:len(line)]
                if re.fullmatch(line, test_line):
                    score += length
                    break
            else:
                continue
            break
        else:
            # When we reach this part, no solution was found for repeating barcodes shorter than the
            # whole line. There is always a solution with length equal to the whole line, so we just
            # add that to the score without finding it.
            score += len(line)
    return score


def solve(line: str) -> int:
    """
    To check the minimal length of a repeated pattern (which may include any wildcard ?), we only 
    need to split the string into equally sized chunks and check whether the set of characters at 
    each position consists of one character. For example, to test if
      rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r
    can be repeated as a pattern of 16, we split it into strings of length 15
      rro???g?g?????r
      ???????g???yy?v
      ?o???vb?g???y??
      v?or????r?o????
      ????r??v?r
      ---------------
      X
    Here the first char already fails as it contains both r and v.

    Try again for 16 and it works
      rro???g?g?????r?
      ??????g???yy?v?o
      ???vb?g???y??v?o
      r????r?o????????
      r??v?r
      ---------------- (unique chars, ignoring ?)
      rrovbrgog-yy-v-o
    """
    for pattern_length in range(1, len(line)+1):
        for pattern_idx in range(pattern_length):
            chars = {line[line_idx] for line_idx, char in enumerate(line) 
                     if line_idx%pattern_length==pattern_idx and char != '?'}
            if len(chars) > 1:
                break
        else:
            return pattern_length
    raise(Exception(f'No solution found for {line=}'))


@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        sum(solve(line) for line in input_txt.split('\n')),
        solve(input_txt.replace('\n', '')),
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
