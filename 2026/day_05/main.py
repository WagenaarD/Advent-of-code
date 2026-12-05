"""
Advent of code challenge
To run code, copy to terminal (MacOS):
python3 main.py < in
"""

import sys
from pathlib import Path
sys.path.append(str(AOC_BASE_PATH := Path(__file__).parents[2]))
from aoc_tools import print_function, aoc_run
import re
import itertools as it

AOC_ANSWER = (23055, 38595490)


def process(button: str, value: int, part2: bool = True) -> int:
    # button = button[1:-1]
    # [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, 
    #   pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing 
    #   [*11] would change the value to 1353.
    if button[1] == '*':
        ans = value * int(button[2:-1])
    # [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently 
    #   shows 118, pushing [/7] would change the value to 16; pushing [/7] again would change the 
    #   value to 2.
    elif button[1] == '/':
        ans = value // int(button[2:-1])
    # [A->B]: When pressed, replaces all instances of A in the displayed value with B. If the screen 
    #   currently shows 101, pushing [1->8] would change the value to 808. If the screen currently 
    #   shows 0, pushing [0->8] would change the value to 8.
    elif '->' in button:
        old, new = re.findall('\\d', button)
        ans = int(str(value).replace(old, new))
    # [oct]: When pressed, replaces the displayed value with the digits of its octal representation. 
    #   If the screen currently shows 123, pushing [oct] would change the value to 173; pushing 
    #   [oct] a second time would change the value to 255.
    elif button == '[oct]':
        ans = int(oct(value)[2:])
    # [bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed 
    #   value only had one digit, the value becomes 0 instead.) If the screen currently shows 26, 
    #   pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the 
    #   value to 0, and pushing [bksp] again would leave the value as 0.
    elif button == '[bksp]':
        if value < 10:
            ans = 0
        else:
            ans = int(str(value)[:-1])
    # [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is 
    #   replaced with A instead.) So, if the screen currently shows 0, pushing [3] once would change 
    #   the value to 3, and pushing it a second time would change the value to 33.
    else:
        ans = value * 10 + int(button[1:-1])
    # Part 2: Answer can be no more than 9999 (also works for part1, but ok)
    if ans > 9999 and part2:
        return value
    else:
        return ans


@print_function
def part_one(input_txt: str) -> int:
    buttons = input_txt.split(' ')
    values = set()
    for presses in it.product(buttons, repeat = 3):
        value = 0
        for press in presses:
            value = process(press, value, False)
        values.add(value)
    return sum(values)


@print_function
def part_two(input_txt: str) -> int:
    buttons = input_txt.split(' ')
    queu = [0]
    seen = set(queu)
    while queu:
        value = queu.pop()
        for button in buttons:
            new_value = process(button, value, True)
            if new_value not in seen:
                seen.add(new_value)
                queu.append(new_value)
    return sum(seen)


@print_function
def main(input_txt: str) -> tuple[int, int]:
    return (
        part_one(input_txt), 
        part_two(input_txt)
    )

aoc_run( __name__, __file__, main, AOC_ANSWER)
