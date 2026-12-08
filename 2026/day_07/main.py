"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run, Pos
from collections import deque
import re
from fractions import Fraction


AOC_ANSWER = ('17140,14715', '13744,12365')


@print_function
def solve(input_txt: str, target: str) -> str:
    lines = input_txt.split('\n')
    dependencies = {}
    commands = {}
    for line in lines:
        split_line = line.split()
        commands[split_line[0]] = line
        if ' is at ' in line:
            dependencies[split_line[0]] = []
        elif ' from ' in line:
            dependencies[split_line[0]] = [split_line[-1]]
        elif ' is between ' in line:
            dependencies[split_line[0]] = [split_line[-3], split_line[-1]]
    # Find the dependencies in shovel
    seen = set()
    queue = deque([target])
    while queue:
        loc = queue.popleft()
        seen.add(loc)
        for dep in dependencies[loc]:
            if dep not in seen:
                queue.append(dep)
    # Fetch all positions required to find shovel
    to_fetch = seen.copy()
    positions = {}
    while to_fetch:
        for loc in to_fetch.copy():
            if all(dep in positions for dep in dependencies[loc]):
                # Loc can be deduced
                line = commands[loc]
                split_line = line.split(' ')
                if ' is at ' in line:
                    positions[loc] = Pos(map(int, split_line[-1].split(',')))
                elif ' from ' in line:
                    ref = split_line[-1]
                    offset = Pos(map(int, split_line[2].split(',')))
                    positions[loc] = positions[ref] + offset
                elif ' is between ' in line:
                    refs = [split_line[-1], split_line[-3]]
                    positions[loc] = (positions[refs[0]] + positions[refs[1]]) / 2
                to_fetch.remove(loc)
    p1 = positions[target]
    assert int(p1[0]) == p1[0] and int(p1[1]) == p1[1], f'{target} position is non-integer: {p1}'
    return f'{int(p1[0])},{int(p1[1])}'


def solve_z3(input_txt: str) -> dict[str, tuple[int, int]]:
    """
    This works and is much faster than the linear algebra solution. However, I like it less
    """
    # Imported in function to not confuse pypy.
    import z3
    lines = input_txt.split('\n')
    models = []
    for axis in range(2):
        var = {}
        s = z3.Solver()
        for line in lines:
            split_line = line.split()
            loc = split_line[0]
            if loc not in var:
                var[loc] = z3.Real(loc)
            if ' is at ' in line:
                pos = tuple(map(int, split_line[-1].split(',')))[axis]
                s.add(var[loc] == pos)
            elif ' from ' in line:
                ref_name = split_line[-1]
                if ref_name not in var:
                    var[ref_name] = z3.Real(ref_name)
                ref_var = var[ref_name]
                offset = tuple(map(int, split_line[2].split(',')))[axis]
                s.add(var[loc] == ref_var + offset)
            elif ' is between ' in line:
                refs = [split_line[-1], split_line[-3]]
                for ref_name in refs:
                    if ref_name not in var:
                        var[ref_name] = z3.Real(ref_name)
                s.add(2*var[loc] == (var[refs[0]] + var[refs[1]]))
        s.check()
        models.append(s.model())
    pos = {str(name): (models[0].eval(name), models[1].eval(name)) for name in var.values()}
    return pos


@print_function
def part_one(input_txt: str) -> str:
    return solve(input_txt, 'SHOVEL')

def plot_pos(pos):
    import matplotlib.pyplot as plt
    pos2 = [(eval(str(p[0])), eval(str(p[1]))) for p in pos.values()]
    plt.scatter(*zip(*pos2))
    plt.show()

def get_row_echelon_form(matrix: list[list[Fraction]], verbose = True) -> tuple[list[int], list[list[Fraction]]]:
    """
    Adapted from the 2025/day_07 version. Only changed verbose functionality and made it so the last 
    TWO columns (normally 1) are considered the right hand side of the equation as we are dealing 
    with 2D coordinates.
    """
    free_variables = []
    selected_row_idx, processed_rows = 0, 0
    for col_idx in range(len(matrix[0]) - 2): # Set to -2 because of 2D (specific to this problem, otherwise -1)
        if verbose:
            print(f'{processed_rows=} {free_variables=}, {col_idx=} {len(matrix)=}')
        # Take any row that has a value for col_idx
        for row_idx in range(processed_rows, len(matrix)):
            if matrix[row_idx][col_idx]:
                selected_row_idx = row_idx
                if verbose:
                    print(f'{selected_row_idx=} for {col_idx=}. {len(matrix)=}')
                break
        else:
            free_variables.append(col_idx)
            continue
        # Normalize the row to have a 1
        matrix[selected_row_idx] = [val / matrix[selected_row_idx][col_idx] for val in matrix[selected_row_idx]]
        # Use this row to set the rest of the column to zero
        for row_idx, row in enumerate(matrix):
            if row_idx == selected_row_idx or row[col_idx] == 0:
                continue
            matrix[row_idx] = [row[c] - matrix[selected_row_idx][c] * row[col_idx] for c in range(len(row))]
        # Put that row on top
        matrix[processed_rows], matrix[selected_row_idx] = matrix[selected_row_idx], matrix[processed_rows]
        processed_rows += 1
    if verbose:
        print(f'{free_variables=}')
    return (free_variables, matrix)


def linalg_solve(input_txt: str, target: str, axis: int = 0):
    """
    Looking for a better way (I hate z3), I found inspiration in 2025/day_07. Here I used row 
    echelon form (REF), basic linear algebra. This worked, but is slower than z3. Surprisingly fast 
    in pypy though.
    python3 w/ z3:    0.8s
    python3 w/ linag: 2.4s
    pypy3   w/ linag: 0.5s
    """
    var_names = list(sorted(set(re.findall('[A-Z]+', input_txt))))
    matrix: list[list[Fraction]] = []
    lines = input_txt.split('\n')
    for line in lines:
        split_line = line.split()
        left = split_line[0]
        if ' is at ' in line:
            pos = [Fraction(int(val), 1) for val in split_line[-1].split(',')]
            matrix.append([Fraction(left == var_name, 1) for var_name in var_names] + pos)
        elif ' from ' in line:
            pos = [Fraction(int(val), 1) for val in split_line[2].split(',')]
            right = split_line[-1]
            matrix.append([Fraction(0, 1) for _ in var_names] + pos)
            matrix[-1][var_names.index(left)] = Fraction(1, 1)
            matrix[-1][var_names.index(right)] = Fraction(-1, 1)
        elif ' is between ' in line:
            arg1, arg2 = (split_line[-3], split_line[-1])
            matrix.append([Fraction(0, 1) for _ in var_names] + [Fraction(0, 1), Fraction(0, 1)])
            matrix[-1][var_names.index(left)] = Fraction(-2, 1)
            matrix[-1][var_names.index(arg1)] = Fraction(1, 1)
            matrix[-1][var_names.index(arg2)] = Fraction(1, 1)
    free, matrix = get_row_echelon_form(matrix, False)
    target_idx = var_names.index(target)
    for row in matrix:
        if row[target_idx] != 0:
            if all(val == 0 for idx, val in enumerate(row[:-2]) if idx != target_idx):
                outx = row[-2] / row[target_idx]
                outy = row[-1] / row[target_idx]
                assert int(outx) == outx
                assert int(outy) == outy
                return int(outx), int(outy)
    assert False, f'No solution found for {target}'


@print_function
def part_two(input_txt: str) -> str:
    out = linalg_solve(input_txt, 'X')
    return ','.join(str(num) for num in out)
    # pos_z3 = solve_z3(input_txt)
    # # plot_pos(pos_z3)
    # to_str = lambda x: f'{x[0]},{x[1]}'
    # return to_str(pos_z3['X'])

@print_function
def main(input_txt: str) -> tuple[str, str]:
    return (
        part_one(input_txt), 
        part_two(input_txt),
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)