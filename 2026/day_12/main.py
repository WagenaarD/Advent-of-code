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

AOC_ANSWER = (1063592332412480, None)

DIRS = [Pos((-1, 0)), Pos((0, 1)), Pos((1, 0)), Pos((0, -1))]


class RoomDist:
    rooms: dict[str, tuple[list[str], list[str]]]
    raw_rooms: dict[str, dict[Pos, str]]
    recursion_rooms: dict[str, dict[Pos, str]]
    nrows: int
    ncols: int
    
    def __init__(self, input_txt: str):
        self.rooms = {}
        self.recursion_rooms = {}
        self.raw_rooms = {}
        for room in input_txt.split('\n\n\n'):
            header, recursion_txt, raw_txt = room.split('\n\n')
            key = header[-3]
            self.recursion_rooms[key] = {Pos((r, c)): cell for r, row in enumerate(recursion_txt.split('\n')) for c, cell in enumerate(row)}
            self.raw_rooms[key] = {Pos((r, c)): cell for r, row in enumerate(raw_txt.split('\n')) for c, cell in enumerate(row) if cell == '.'}
        self.nrows = recursion_txt.count('\n') + 1
        self.ncols = recursion_txt.find('\n')


    @cache
    def recursive_dist(self, key: str, depth: int, entry_dir: Pos, exit_dir: Pos) -> int | float:
        """
        Thoughts
        - Could be improved with A*, heuristic is possible
        - Naming is an issue (dist, recursive_dist, room, recursive_room)?
        - Baselessly assuming any recursive room only has valid openings halfway through each edge
        """
        if depth == -1:
            return self.get_raw_dist(key, -entry_dir, exit_dir)
        grid = self.recursion_rooms[key]
        # Do a DFS
        # State consists of two variables
        #  - pos, the position of the square in the grid 
        #  - the direction which it was traveling when it entered pos
        # Queue has
        # - cost
        # - state
        start = self.get_pos_from_dir(-entry_dir)
        queue: list[tuple[int | float, tuple[Pos, Pos]]] = [(0, (start, entry_dir))]
        goals = {(self.get_pos_from_dir(exit_dir) + exit_dir, exit_dir)}
        dist: dict[tuple[Pos, Pos], int | float] = defaultdict(lambda: float('inf'))
        score = float('inf')
        while queue:
            cost, state = queue.pop()
            if cost > dist[state] or cost > score:
                continue
            dist[state] = cost
            pos, dpos = state
            for ndpos in DIRS:
                # No going backward
                if ndpos == -dpos:
                    continue 
                # Calulate path to next postition                  
                dcost = self.recursive_dist(grid[pos], depth-1, dpos, ndpos) # no minus due to difference in programming
                if dcost == float('inf'):
                    continue
                # Calculate new state
                ncost = cost + dcost
                npos = pos + ndpos
                nstate = (npos, ndpos)
                # Check end goal (goal cannot be added to queue as its OOB)
                if nstate in goals:
                    score = min(score, ncost)
                # Do not move out of bounds (OOB)
                if npos not in grid:
                    continue
                # Store the result
                if ncost < dist[nstate]:
                    dist[nstate] = ncost
                    queue.append((ncost, nstate))
        return score
        

    @cache
    def get_pos_from_dir(self, dir) -> Pos:
        """
               (-1, 0)
                  v
                F---7
                |   |
        ( 0,-1)>|   |<( 0, 1)
                |   |
                L---J
                  ^
               ( 1, 0)

        """
        if dir == Pos((0, 1)):
            return Pos((self.nrows//2, self.ncols-1))
        elif dir == Pos((0, -1)):
            return Pos((self.nrows//2, 0))
        elif dir == Pos((1, 0)):
            return Pos((self.nrows-1,  self.ncols//2))
        elif dir == Pos((-1, 0)):
            return Pos((0,             self.ncols//2))
        else:
            assert False

    
    @cache
    def get_raw_dist(self, room_key: str, entry: Pos, exit: Pos) -> int | float:
        """
        Calculate the steps required to travel from one door in a room to another
        
        A* algorithm finds the shortest path from a starting state to a goal state.
        
        Requires a heuristic that does not overestimate the remaining cost
        to the goal (admissible heuristic).
        """
        paths = self.raw_rooms[room_key]
        start = self.get_pos_from_dir(entry)
        goal = self.get_pos_from_dir(exit)

        def heuristic(pos: Pos, goal: Pos) -> int:
            """How much will it cost AT LEAST to move from poss to goals"""
            return int((goal-pos).manhattan)

        queue: list[tuple[int, int, Pos, tuple]] = [(heuristic(start, goal), 0, start, ())]
        # queue is a list of tuples with len 4
        #  0: priority: estimated total path cost, used for queue ordering.
        #  1: cost: actual path cost from start to current position.
        #  2: pos: current position.
        #  3: path: path history.
        seen = set()
        dist: dict[Pos, int | float] = defaultdict(lambda: float('inf'))
        dist[start] = 0
        while queue:
            _, cost, pos, path = heapq.heappop(queue)
            if pos in seen:
                continue
            seen.add(pos)
            path = (pos, path)
            if pos == goal:
                return dist[goal] + 1
            for dpos in DIRS:
                npos = pos + dpos
                if npos not in paths: # Consider edges and obstacles
                    continue
                ncost = cost + 1 
                if npos in seen:
                    continue
                if ncost < dist[npos]:
                    dist[npos] = ncost
                    priority = ncost + heuristic(npos, goal)
                    heapq.heappush(queue, (priority, ncost, npos, path))
        return dist[goal] + 1


@print_function
def part_one(input_txt: str) -> int:
    """
    1. calculate for each room, the distance between each opening (6 paths, bfs: a*?/dijkstra?)
    2. construct the grid of 25x25 (361x361)
    3. Do DFS, queue every (25 or 361) leftmost grid. Try to find a way out to the right
    """
    rd = RoomDist(input_txt)
    return int(rd.recursive_dist('T', 8, Pos((0, 1)), Pos((0, 1))) - 1)


@print_function
def part_two(input_txt: str) -> int:
    lines = input_txt.split('\n')
@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )

# aoc_run( __name__, __file__, main, AOC_ANSWER, 'ex')
aoc_run( __name__, __file__, main, AOC_ANSWER)
