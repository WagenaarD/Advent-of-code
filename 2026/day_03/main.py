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

AOC_ANSWER = (325, 1252)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    """
    Converts the grid into a set of tree positions, then considers any combination of two trees and 
    checks whether the second one is to the right or bottom right (avoids duplicates) and whether 
    the other two coordinates when rotating clockwise are also trees.
    
    Quicker by a factor 5 than old_main(). This increase comes from not having to scan through all
    possible positions a tree could be placed. Got the idea from reddit. 
    """
    grid = input_txt.split('\n')
    trees = {(x, y) for y, row in enumerate(grid) for x, cell in enumerate(row) if cell == '#'}
    p1, p2 = 0, 0
    for (y1, x1), (y2, x2) in it.permutations(trees, 2):
        dx, dy = x2-x1, y2-y1
        if (
            dx > 0
            and dy >= 0
            and (y1+dy+dx, x1+dx-dy) in trees 
            and (y1+dx, x1-dy) in trees
        ):
            if dy == 0:
                p1 +=1 
            p2 += 1
    return p1, p2


@print_function
def old_main(input_txt: str) -> tuple[int, int]:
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
