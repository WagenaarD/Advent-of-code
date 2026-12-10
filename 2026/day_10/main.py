"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run, Pos
from collections import defaultdict
import math
import heapq

AOC_ANSWER = (41_844_940_800, 837_496_800)
DIRS4: tuple[Pos, Pos, Pos, Pos] = (
    Pos((-1,  0)),
    Pos(( 1,  0)),
    Pos(( 0, -1)),
    Pos(( 0,  1)),
)


def score_circuit_p1(circuit: set[Pos], start: Pos, end: Pos):
    result = dijkstra_p1(circuit, start)
    return result[end]


def dijkstra_p1(circuit: set[Pos], start: Pos) -> dict[Pos, int | float]:
    """
    Path storing Dijkstra algorithm. Dijkstra algorithm finds the shortest path from a starting 
    state to any other state for positive pathlengths.
    
    Algorithm will quite often need to be tailored before it can be applied. Common changes are:
    - Allow for more complex states, such as the current direction or steps taken
    - Allow for more complex costs between vertices
    """
    qeue = [(0, start, ())]
    seen = set()
    dist: dict[Pos, int | float] = defaultdict(lambda: float('inf'))
    dist[start] = 0
    while qeue:
        cost, pos, path = heapq.heappop(qeue)
        if pos in seen:
            continue
        seen.add(pos)
        path = (pos, path)
        for dpos in DIRS4:
            npos = pos + dpos
            ncost = cost + 1 
            if npos in seen:
                continue
            if npos not in circuit:
                continue
            if ncost < dist[npos]:
                dist[npos] = ncost
                heapq.heappush(qeue, (ncost, npos, path))
    return dist


def get_subcircuits(input_txt: str) -> tuple[tuple[Pos, Pos, set[Pos]], ...]:
    """
    Reads the input_txt of a single circuit and returns a list of start positions, end positions 
    and grids (a set of points where the robot can travel)
    """
    list_grid = input_txt.split('\n')
    start_positions = []
    end_positions = []
    grids = []
    for c in range(len(list_grid[0])):
        if all(list_grid[r][c] == '#' for r in range(len(list_grid))):
            grids.append(set())
        for r in range(len(list_grid)):
            if list_grid[r][c] in '.@S':
                grids[-1].add(Pos((r, c)))
                if list_grid[r][c] == '@':
                    start_positions.append(Pos((r, c)))
                if list_grid[r][c] == 'S':
                    end_positions.append(Pos((r, c)))
    return tuple(zip(start_positions, end_positions, grids))


@print_function
def dijkstra_p2(circuit: tuple[tuple[Pos, Pos, set[Pos]], ...]) -> int:
    """
    Worked, but was very slow for the second input of part 2. The other parts still worked fine. Was 
    able to let it run long enough to give a lower bound for that part and used it to determine that 
    guessing was a viable strategy and got the answer that way. However this took a long time and
    looked up A-star afterwards as a better strategey.
    """
    starts = tuple([start for start, end, grid in circuit])
    ends = tuple([end for start, end, grid in circuit])
    grids = tuple([grid for start, end, grid in circuit])
    queue = [(0, starts)]
    seen = set()
    dist: dict[tuple[Pos, ...], int | float] = defaultdict(lambda: float('inf'))
    dist[starts] = 0
    idx = 0
    while queue:
        idx += 1
        cost, poss = heapq.heappop(queue)
        if idx % 500_000 == 0: 
            min_costs = []
            for xcost, xposs in queue:
                min_costs.append(max([(pos - end).manhattan for pos, end in zip(xposs, ends)]) + xcost)
            min_cost = min(min_costs)
            print(f'{idx=:,} {len(queue)=:,} {cost=} {min_cost=}')
        if poss in seen:
            continue
        seen.add(poss)
        for dpos in DIRS4:
            nposs = tuple([(pos + dpos if (pos + dpos in grid) else pos) for pos, grid in zip(poss, grids)])
            ncost = cost + 1
            if nposs in seen:
                continue
            if ncost < dist[nposs]:
                if nposs == ends:
                    return ncost
                dist[nposs] = ncost
                heapq.heappush(queue, (ncost, nposs))
    return -1


def heuristic(poss: tuple[Pos, ...], goals: tuple[Pos, ...]) -> int:
    """How much will it cost AT LEAST to move from poss to goals"""
    diffs = [goal - pos for goal, pos in zip(goals, poss)]
    x_vals = [d[0] for d in diffs] + [0]
    y_vals = [d[1] for d in diffs] + [0]
    return max(x_vals) - min(x_vals) + max(y_vals) - min(y_vals)


def astar(circuit: tuple[tuple[Pos, Pos, set[Pos]], ...]) -> int | float:
    """
    A* algorithm finds the shortest path from a starting state to a goal state. Requires a heuristic 
    that does not overestimate the remaining cost to the goal (admissible heuristic).

    Developed A* from principle. I started using DFS but wanted to give priority to cases with a 
    lower minimally required cost to reach the goal. This led to code very similar to A*, but I 
    could not get it to work. Solved it another way and then looked up the algorithm for my own 
    learning. Surprised to learn that A* can find true minima, thought it only estimated them. I 
    turned this into a code snippet for use with future problems.

    The code is still relatively slow though. Takes about 30s to run in python and 17s in pypy.
    """
    starts = tuple([start for start, end, grid in circuit])
    goals = tuple([end for start, end, grid in circuit])
    grids = tuple([grid for start, end, grid in circuit])
    queue: list[tuple[int, int, tuple[Pos, ...]]] = [(heuristic(starts, goals), 0, starts)]
    seen = set()
    dist: dict[tuple[Pos, ...], int | float] = defaultdict(lambda: float('inf'))
    dist[starts] = 0
    while queue:
        _, cost, poss = heapq.heappop(queue)
        if poss in seen:
            continue
        seen.add(poss)
        if poss == goals:
            return dist[goals]
        for dpos in DIRS4:
            nposs = tuple([(pos + dpos if (pos + dpos in grid) else pos) for pos, grid in zip(poss, grids)])
            ncost = cost + 1
            if nposs in seen:
                continue
            if ncost < dist[nposs]:
                dist[nposs] = ncost
                priority = ncost + heuristic(nposs, goals)
                heapq.heappush(queue, (priority, ncost, nposs))
    return dist[goals]


@print_function
def part_one(input_txt: str) -> int:
    circuit_texts = input_txt.split('\n\n')
    scores = []
    for txt in circuit_texts:
        scores.append(0)
        for start, end, grid in get_subcircuits(txt):
            scores[-1] += score_circuit_p1(grid, start, end)
    return math.prod(scores)


@print_function
def part_two(input_txt: str) -> int:
    circuit_texts = input_txt.split('\n\n')
    scores = []
    for txt in circuit_texts:
        subcircuits = get_subcircuits(txt)
        scores.append(astar(subcircuits))
    return math.prod(scores)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )


aoc_run( __name__, __file__, main, AOC_ANSWER)
