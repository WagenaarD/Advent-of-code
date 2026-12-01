"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in

Could use some cleanup, but works and is quick. I feel like the class is a bit overly complex.
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
from aoc_tools import Pos
import re

AOC_ANSWER = (5690, 17741)

class Range2D:
    def __init__(self, start: Pos, end: Pos, direction: Pos):
        self.start = start
        self.end = end
        self.dir = direction

    @property
    def is_straight(self) -> bool:
        """True if horizontal or vertical, false otherwise"""
        return self.dir[1] == 0 or self.dir[0] == 0

    @classmethod
    def from_line(cls, line: str):
        """Parses an input string"""
        m = re.match(r'(\d+),(\d+) -> (\d+),(\d+)', line)
        if not m:
            raise ValueError(f'Invalid line: {line}')
        start = (int(m.group(1)), int(m.group(2)))
        end = (int(m.group(3)), int(m.group(4)))
        direction = tuple(0 if start[ax] == end[ax] else (1 if end[ax] > start[ax] else -1) 
                          for ax in range(2))
        return cls(Pos(start), Pos(end), Pos(direction))

    def overlap(self, other) -> list[tuple[int, int]]:
        """
        Returns a list of overlapping positions of two lines. Several cases are coded seperately:
        - parallel straight lines
        - perpendicular straight lines
        - a straight and a diagonal line
        - parallel diagonal lines
        - perpendicular diagonal lines 
        """
        # two straight lines
        if self.is_straight and other.is_straight:
            # straight, parallel
            if (self.dir == other.dir or self.dir == -other.dir):
                # axis is the constant dimension for self and other
                axis = 0 if self.dir[1] == 0 else 1
                # Make sure the constant dimension is the same
                if self.start[1-axis] != other.start[1-axis]:
                    return []
                overlap_points = []
                for val in range(self.start[axis], self.end[axis] + self.dir[axis], self.dir[axis]):
                    if val in range(other.start[axis], other.end[axis] + other.dir[axis], other.dir[axis]):
                        coord = [0, 0]
                        coord[axis] = val
                        coord[1-axis] = self.start[1-axis]
                        overlap_points.append(tuple(coord))
                return overlap_points
            # straight, perpendicular
            else:
                # axis is the constant dimension for self, moving for other
                axis = 0 if self.dir[1] == 0 else 1
                # Exclude if other crosses self outside of self's range
                if self.start[1-axis] in range(other.start[1-axis], other.end[1-axis] + other.dir[1-axis], other.dir[1-axis]):
                    if other.start[axis] in range(self.start[axis], self.end[axis] + self.dir[axis], self.dir[axis]):
                        coord = [0, 0]
                        coord[axis] = other.start[axis]
                        coord[1-axis] = self.start[1-axis]
                        return [tuple(coord)]
                return []
        # straight and diagonal lines
        elif other.is_straight and not self.is_straight:
            return other.overlap(self)
        elif self.is_straight and not other.is_straight:
            # axis is the constant dimension for self
            axis = 0 if self.dir[1] == 0 else 1
            # Find intercept
            slope_other = other.dir[1] / other.dir[0]
            y_offset_other = other.start[1] - other.start[0] * slope_other
            if self.dir[1] == 0:
                # self horizontal
                y = self.start[1]
                x = (y - y_offset_other) / slope_other
                if x not in range(self.start[0], self.end[0] + self.dir[0], self.dir[0]):
                    return []
            else:
                # self vertical
                x = self.start[0]
                y = y_offset_other + x * slope_other
                if y not in range(self.start[1], self.end[1] + self.dir[1], self.dir[1]):
                    return []
            # Determine if intercept in range
            if int(x) == x and int(y) == y and \
                    x in range(other.start[0], other.end[0] + other.dir[0], other.dir[0]) and \
                    y in range(other.start[1], other.end[1] + other.dir[1], other.dir[1]):
                return [(int(x), int(y))]
            return []
        # two diagonal lines
        elif not self.is_straight and not other.is_straight:
            slope_self = self.dir[1] / self.dir[0]
            y_offset_self = self.start[1] - self.start[0] * slope_self
            slope_other = other.dir[1] / other.dir[0]
            y_offset_other = other.start[1] - other.start[0] * slope_other
            # diagonal, parallel
            if (slope_self == slope_other):
                if y_offset_self != y_offset_other:
                    return []
                min_x = max(min(self.start[0], self.end[0]), min(other.start[0], other.end[0]))
                max_x = min(max(self.start[0], self.end[0]), max(other.start[0], other.end[0]))
                overlap_points = []
                for x in range(min_x, max_x + 1):
                    y = y_offset_self + x * slope_self
                    overlap_points.append((x, y))
                return overlap_points
            # diagonal, perpendicular
            else:
                x = (y_offset_self - y_offset_other) / (slope_other - slope_self)
                y = y_offset_self + x * slope_self
                if int(x) == x and int(y) == y and \
                        x in range(self.start[0], self.end[0] + self.dir[0], self.dir[0]) and \
                        x in range(other.start[0], other.end[0] + other.dir[0], other.dir[0]):
                    return [(int(x), int(y))]
                return []
        else:
            assert False, f'Unhandled case: {self}, {other}'
            return []


def solve(input_txt: str, only_straight: bool) -> int:
    lines = input_txt.split('\n')
    ranges = [Range2D.from_line(line) for line in lines]
    overlap = set()
    for idx, r in enumerate(ranges):
        if not r.is_straight and only_straight:
            continue
        for rr in ranges[idx+1:]:
            if not rr.is_straight and only_straight:
                continue
            for coord in r.overlap(rr):
                overlap.add(coord)
    return len(overlap)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        solve(input_txt, only_straight = True), 
        solve(input_txt, only_straight = False),
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
