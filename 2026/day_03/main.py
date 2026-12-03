"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run


AOC_ANSWER = (325, 1252)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    """
    Iterates through the grid looking for a tree (#), then tries to create a square in which that 
    tree is the topleft (straight) or top (diagonal) corner. Consider (x, y) corner 0, then corners 
    1, 2 and 3 are positioned clockwise, so corner 1 is to the right (or right and down). We look 
    for various dx and dy (the distance to corner 1) and then see if the square is completed. 

    Original code iterated dy through to len(grid)-y and then did out-of-bounds checking. Choosing a
    better dy range and removing the oob checks increased speed a factor 6-8.
    """
    grid = input_txt.split('\n')
    p1, p2 = 0, 0
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell == '#':
                for dx in range(1, min(len(row)-x, len(grid)-y)):
                    # dy range is chosen so that all square coords stay within bounds. First limit 
                    # ensures point 1 is within bounds, second that point 3 is within bounds.
                    for dy in range(min(len(grid)-y-dx, x+1)):
                        coords = [
                            # (y, x),
                            (y+dy, x+dx),
                            (y+dy+dx, x+dx-dy),
                            (y+dx, x-dy),
                        ]
                        # Out of bounds checking no longer necessary as dy is chosen to ensure this.
                        # if all(xx in range(len(row)) and yy in range(len(grid)) for yy, xx in coords):
                        if all(grid[yy][xx] == '#' for yy, xx in coords):
                            if dy == 0:
                                p1 += 1
                            p2 += 1
    return p1, p2


aoc_run( __name__, __file__, main, AOC_ANSWER)
