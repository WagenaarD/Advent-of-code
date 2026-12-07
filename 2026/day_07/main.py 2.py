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
import z3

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

def find(input_txt: str, target: str):
    """
    A new algo without z3
    """
    lines = input_txt.split('\n')
    # Comprise a set of linear dependencies (rules). Each rule consists of a factor and an argument
    known = {}
    rules = defaultdict(list)
    for line in lines:
        split_line = line.split()
        left = split_line[0]
        # commands[split_line[0]] = line
        if ' is at ' in line:
            pos = Pos(map(int, split_line[-1].split(',')))
            known[left] = pos
        elif ' from ' in line:
            offset = Pos(map(int, split_line[2].split(',')))
            right = split_line[-1]
            offset_name = f'offset_{right}_to_{left}'
            known[offset_name] = offset
            rules[left].append(((1, right), (1, offset_name)))
            rules[right].append(((1, left), (-1, offset_name)))
        elif ' is between ' in line:
            args = (split_line[-3], split_line[-1])
            rules[left].append(((0.5, args[0]), (0.5, args[1])))
            # if left != target:
            rules[args[0]].append(((2, left), (-1, args[1])))
            rules[args[1]].append(((2, left), (-1, args[0])))
    # Remove the rules for known values (efficiency)
    for name in known:
        rules.pop(name, None)
    # Remove target from rules (to prevent looping)
    for name, rule_list in rules.items():
        for lineq in rule_list:
            if any(arg == target for factor, arg in lineq):
                print(f'REMOVED {name}={lineq}')
                rule_list.remove(lineq)
    # Expand known somewhat (efficiency)
    print(f'{len(known)=} {len(rules)=}')
    done = False
    while not done:
        done = True
        for name, rule_list in rules.copy().items():
            for lineq in rule_list:
                if all(arg in known for factor, arg in lineq):
                    rules.pop(name)
                    known[name] = Pos((0,0))
                    for factor, arg in lineq:
                        known[name] += known[arg] * factor
                    # known[name] = sum(known[arg]*factor for factor, arg in lineq) # TODO: Figure out why this doesnt work
                    break
    print(f'{len(known)=} {len(rules)=}')
    # Start BFS:
    start = defaultdict(int)
    start[target] = 1
    queue = deque([start])
    seen = set()
    while queue:
        print(f'{len(seen)=}')
        olineq = queue.popleft()
        for oarg, ofactor in olineq.items():
            for lineq in rules[oarg]:
                nlineq = olineq.copy()
                nlineq.pop(oarg)
                for nfactor, narg in lineq:
                    nlineq[narg] += nfactor * ofactor
                # Remove dependencies with 0
                for narg in nlineq.copy():
                    if nlineq[narg] == 0:
                        nlineq.pop(narg)
                # Check if we found a solution
                if all(key in known for key in nlineq):
                    print('!!!!!', nlineq)
                    out = Pos((0, 0))
                    for a, f in nlineq.items():
                        out += known[a]*f
                    return out
                # Construct a tuple for loop-prevention in a seen set
                seen_key = tuple(sorted(nlineq))
                if seen_key not in seen:
                    seen.add(tuple(seen_key))
                    queue.append(nlineq)                    



            
    
        






@print_function
def part_two(input_txt: str) -> str:
    find(input_txt, 'SHOVEL')
    pos_z3 = solve_z3(input_txt)
    # plot_pos(pos_z3)
    to_str = lambda x: f'{x[0]},{x[1]}'
    return to_str(pos_z3['X'])

@print_function
def main(input_txt: str) -> tuple[str, str]:
    return (
        part_one(input_txt), 
        part_two(input_txt),
    )

# aoc_run( __name__, __file__, main, AOC_ANSWER, 'ex')
aoc_run( __name__, __file__, main, AOC_ANSWER)