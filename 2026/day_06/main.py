"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
from collections import defaultdict
import re

AOC_ANSWER = (1552, '28,53')


@print_function
def part_one(input_txt: str) -> int:
    """Find the corners, then reconstruct one diagonal and pick the middle number"""
    lines = input_txt.split('\n')
    nodes = defaultdict(list)
    for line in lines:
        source, *targets = map(int, re.findall('\\d+', line))
        nodes[source].extend(targets)
        for target in targets:
            nodes[target].append(source)
    # Find one corner
    corners = [key for key, val in nodes.items() if len(val) == 2]
    # Reconstruct a diagonal by finding a node that also connects to the same sides
    diagonal = [corners[0]]
    seen_sides = set()
    while True:
        end = diagonal[-1]
        new_sides = [node for node in nodes[end] if node not in seen_sides]
        seen_sides.update(new_sides)
        if not new_sides:
            break
        # Find next node not in diagonal that connects to both sides
        for node, val in nodes.items():
            if node != end and all(side in val for side in new_sides):
                diagonal.append(node)
                break
    return diagonal[len(diagonal)//2]

def construct_grid(input_txt: str) -> list[list[int]]:
    """
    Reconstructs the entire grid from the input. 
    - First finds a corner (a node with only two connected nodes), 
    - Secondly, picks one side and keeps adding connected sides (having only three connected nodes)
    - Thirdly, completes the edge by adding one more corner (a connected node that has two connected 
    nodes)
    - Lastly, for each element in the lastly added row, add the only connected item that is not yet 
    part of the grid
    - Repeat the last step untill the grid is complete
    """
    lines = input_txt.split('\n')
    nodes = defaultdict(list)
    for line in lines:
        source, *targets = map(int, re.findall('\\d+', line))
        nodes[source].extend(targets)
        for target in targets:
            nodes[target].append(source)
    # Find one corner
    corner_nodes = [key for key, val in nodes.items() if len(val) == 2]
    side_nodes = [key for key, val in nodes.items() if len(val) == 3]
    seen = set()
    # Find first row: Pick a corner
    grid = [[]]
    end = corner_nodes[1] # Chosen 1 so the example matches. Any value [0, 3] would work
    seen.add(end)
    grid[0].append(end)
    # Find first row: Pick next side (1/2)
    while True:
        sides = [node for node in nodes[end] if node not in seen and node in side_nodes]
        if not sides:
            break
        end = sides[-1] # Chosen -1 so the example matches, 0 would also work
        seen.add(end)
        grid[0].append(end)
    # Find first row: Find last end, a corner
    end = [node for node in nodes[end] if node not in seen and node in corner_nodes][0]
    seen.add(end)
    grid[0].append(end)
    # Find remaining rows by moving straight down
    while len(nodes) > len(seen):
        grid.append([])
        for old_node in grid[-2]:
            new_node = [node for node in nodes[old_node] if node not in seen][0]
            seen.add(new_node)
            grid[-1].append(new_node)
    return grid


@print_function
def main(input_txt: str) -> tuple[int, str]:
    """
    Made for part two, but ended up solving part 1 along the way (but faster).

    Reconstructs the entire grid, then converts the r, c (row, column in the reconstructed grid) to 
    the x, y using three hard-coded points (1, 2 and 3) and calculating the position of 2026 in 
    x, y. For the example input the hard-coded points and target position are different.

    Very geometry algebra heavy.
    """
    is_example = input_txt.count('\n') < 10
    grid = construct_grid(input_txt)
    coords = {node: (r, c) for r, line in enumerate(grid) for c, node in enumerate(line)}
    if is_example:
        print('\n'.join('-'.join(map(str, line)) for line in grid))
        target = 7
        x1, y1 = 11, 20
        x2, y2 = 10, 22
        x3, y3 = 12, 20
    else:
        target = 2026
        x1, y1 = 47, 30
        x2, y2 = 29, 59
        x3, y3 = 56, 35
    # convert r, c into x, y
    # Let
    #   xn = b0 + b1*rn + b2*cn
    #   yn = b3 + b4*rn + b5*cn
    # Express b2 in b1 using x1-x2
    #   x1 = b0 + b1*r1 + b2*c1
    #   x1-x2 = b1*(r1-r2) + b2*(c1-c2)
    #   b2 = (x1-x2 - b1*(r1-r2)) / (c1-c2)
    # Then find b1 by substituting b2 into x1-x3
    #   x1-x3 = b1*(r1-r3) + b2*(c1-c3)
    #   b1*(r1-r3) + (c1-c3)*(x1-x2 - b1*(r1-r2)) / (c1-c2) = x1-x3
    #   b1*(r1-r3)*(c1-c2) + (c1-c3)*(x1-x2 - b1*(r1-r2)) = (x1-x3)*(c1-c2)
    #   b1*(r1-r3)*(c1-c2) - (c1-c3)*(r1-r2)*b1 = (x1-x3)*(c1-c2) - (c1-c3)*(x1-x2)
    #   b1*((r1-r3)*(c1-c2) - (c1-c3)*(r1-r2)) = (x1-x3)*(c1-c2) - (c1-c3)*(x1-x2)
    #   b1 = ((x1-x3)*(c1-c2) - (c1-c3)*(x1-x2)) / ((r1-r3)*(c1-c2) - (c1-c3)*(r1-r2))
    # Then it becomes easy to also calculate b2 and b0
    #   b2 = (x1-x2 - b1*(r1-r2)) / (c1-c2)
    #   b0 = x1 - b1*r1 - b2*c1
    r1, c1 = coords[1]
    r2, c2 = coords[2]
    r3, c3 = coords[3]
    b1 = ((x1-x3)*(c1-c2) - (c1-c3)*(x1-x2)) / ((r1-r3)*(c1-c2) - (c1-c3)*(r1-r2))
    b2 = (x1-x2 - b1*(r1-r2)) / (c1-c2)
    b0 = x1 - b1*r1 - b2*c1
    # Find b3, b4, b5. Similar, but swap x with y. Dont swap r and c.
    b4 = ((y1-y3)*(c1-c2) - (c1-c3)*(y1-y2)) / ((r1-r3)*(c1-c2) - (c1-c3)*(r1-r2))
    b5 = (y1-y2 - b4*(r1-r2)) / (c1-c2)
    b3 = y1 - b4*r1 - b5*c1
    # Validate that the findings match.
    get_xy = lambda rc: (b0 + b1*rc[0] + b2*rc[1], b3 + b4*rc[0] + b5*rc[1])
    assert get_xy(coords[1]) == (x1,y1)
    assert get_xy(coords[2]) == (x2,y2)
    assert get_xy(coords[3]) == (x3,y3)
    coords = get_xy(coords[target])
    assert all(int(c) == c for c in coords), f'Non integer coords for {coords=}' 
    return (grid[len(grid)//2][len(grid[0])//2], f'{int(coords[0])},{int(coords[1])}')


aoc_run( __name__, __file__, main, AOC_ANSWER)
