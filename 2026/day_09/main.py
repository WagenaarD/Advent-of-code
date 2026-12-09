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

GridType = dict[Pos, str]

AOC_ANSWER = (8027335701, 8736555205)
DIRS4: tuple[Pos, Pos, Pos, Pos] = (
    Pos((-1,  0)),
    Pos(( 1,  0)),
    Pos(( 0, -1)),
    Pos(( 0,  1)),
)
CONNECTORS: dict[str, tuple[Pos, Pos]] = {
    'J': (Pos((-1,  0)), Pos(( 0, -1))),
    'L': (Pos((-1,  0)), Pos(( 0,  1))),
    '7': (Pos(( 1,  0)), Pos(( 0, -1))),
    'F': (Pos(( 1,  0)), Pos(( 0,  1))),
    '|': (Pos((-1,  0)), Pos(( 1,  0))),
    '-': (Pos(( 0, -1)), Pos(( 0,  1))),
}
CONNECTORS_INVERSE = {**{v: k for k, v in CONNECTORS.items()}, **{(v[1], v[0]): k for k, v in CONNECTORS.items()}}
CONNECTOR_PRINT_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

class Circuit:
    """
    Possibly a bit overengineered to put this in a class, but it makes most sense with many classes 
    operating on a GridType.
    """
    grid: GridType
    
    def __init__(self, input_txt):
        """
        Reads the input and stores it as a GridType, a dictionary of positions leading to characters
        """
        list_grid = [list(row) for row in input_txt.split('\n')]
        self.verbose = len(list_grid) < 20
        self.grid = {}
        for r, row in enumerate(list_grid):
            for c, char in enumerate(row):
                if char != '#':
                    self.grid[Pos((r, c))] = char

    def __str__(self):
        """Converts grid to readable string, try print(self)"""
        out = ''
        for r in range(max(val[0] for val in self.grid)+1):
            out += '\n'
            for c in range(max(val[1] for val in self.grid)+1):
                pos = Pos((r, c))
                out += self.grid[pos] if pos in self.grid else '#'
        out = (out
            .replace('-', '─')
            .replace('|', '│')
            .replace('F', '┌')
            .replace('7', '┐')
            .replace('L', '└')
            .replace('J', '┘')
            .replace('.', '⋅')
            .replace('#', ' ')
        )
        return out

    def score(self) -> int:
        """Calculates the 'print time' of the grid."""
        out = 0
        for (r, c), cell in self.grid.items():
            if cell in CONNECTOR_PRINT_TIME:
                out += CONNECTOR_PRINT_TIME[cell]*(1+r+1000*c)
        return out

    def solve(self, p2: bool = False) -> None:
        """Solves using only p1 rules or more advanced algorithms. No brute force used"""
        done = False
        if self.verbose:
            print('\nimprove_grid()')
            print(self)
        while not done:
            done = True
            for pos, cell in self.grid.items():
                chars = self.find_chars_at_pos(pos)
                if len(chars) == 1:
                    self.grid[pos] = chars[0]
                    done = False
            if self.verbose:
                print(self)
                print(f'Found {len(self.grid)-list(self.grid.values()).count('.')}/{len(self.grid)} positions')
            if not p2:
                continue
            # Try more advanced analytical solutions for part2
            tracks = self.find_tracks()
            for track in tracks:
                if len(track) == 1:
                    continue
                # Calculate the positions the track ends are moving intp
                extended_track_ends = [
                    track[ 0] + self.get_other_dir(self.grid[track[ 0]], track[ 1]-track[ 0]),
                    track[-1] + self.get_other_dir(self.grid[track[-1]], track[-2]-track[-1])
                ]
                # If these are next to eachother, they cannot bend towards eachother or they'd loop
                if (extended_track_ends[0] - extended_track_ends[1]).manhattan == 1:
                    for pos in extended_track_ends:
                        # Get the chars "normally" allowed
                        chars = self.find_chars_at_pos(pos)
                        # Exclude the chars that would point toward the other trackend
                        nchars = []
                        for char in chars:
                            if not any(pos + dp in extended_track_ends for dp in CONNECTORS[char]):
                                nchars.append(char)
                        # If there is only one option left, we can add it
                        if len(nchars) == 1:
                            self.grid[pos] = nchars[0]
                            done = False

    def find_chars_at_pos(self, pos: Pos) -> list[str]:
        """
        Returns a list of suitable chars that can be placed on a position using part 1 rules. If there 
        are two adjacent connectors connecting to this position, the current char should connect to 
        both. However, if there are multiple places the char could connect to, a list of possible chars
        is returned.
        """
        if self.grid[pos] != '.':
            return []
        possible_dirs = []
        forced_dirs = []
        for dpos in DIRS4:
            npos = pos + dpos
            if npos not in self.grid:
                continue
            if self.grid[npos] == '.':
                possible_dirs.append(dpos)
            elif self.grid[npos] != '#':
                for con_dpos in CONNECTORS[self.grid[npos]]:
                    if con_dpos == -dpos:
                        forced_dirs.append(dpos)
                        possible_dirs.append(dpos)
        if len(forced_dirs) == 2:
            return [CONNECTORS_INVERSE[tuple(forced_dirs)]]
        else:
            return [CONNECTORS_INVERSE[tuple(dirs)] for dirs in it.combinations(possible_dirs, 2)]

    def find_tracks(self) -> list[list[Pos]]:
        """
        Finds all connected tracks in the current grid.
        """
        tracks = []
        seen = set()
        for pos, char in self.grid.items():
            if char != '.':
                continue
            # Find adjacent char leading into the current position
            for dpos in DIRS4:
                npos = pos + dpos
                if npos in seen:
                    continue
                if npos in self.grid and self.grid[npos] != '.':
                    ndirs = CONNECTORS[self.grid[npos]]
                    if -dpos in ndirs:
                        break
            else:
                continue
            # We found a track end. Find the rest of the track
            pos, char = npos, self.grid[npos]
            tracks.append([])
            while self.grid[pos] != '.':
                seen.add(pos)
                tracks[-1].append(pos)
                char = self.grid[pos]
                dpos = self.get_other_dir(char, -dpos)
                pos += dpos
        return tracks

    def get_other_dir(self, char: str, dir: Pos):
        """
        For a given char (any of '|-JF7L') and a direction, give the other direction the char connects 
        to. 
        Candidate for moving out of the class.
        """
        dirs = CONNECTORS[char]
        idx = dirs.index(dir)
        return dirs[1-idx]


@print_function
def main(input_txt: str) -> tuple[int, int]:
    circuit = Circuit(input_txt)
    circuit.solve(False)
    p1 = circuit.score()
    circuit.solve(True)
    p2 = circuit.score()
    return (p1, p2)


aoc_run( __name__, __file__, main, AOC_ANSWER)
