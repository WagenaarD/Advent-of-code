# Advent of code
I started doing advent of code in 2022 and merged all progress into a single github. I write in Python and generally try to strike a balance between fast, readable and concise. I've later gone back to do some older problems. 

## Solutions by year
|Year|Stars⭐|Theme|
|--|--|--|
|2015|50|Christmas|
|2016|-|Easter bunny|
|2017|-|Naughty or nice|
|2018|-|Anomolies|
|2019|-|Space|
|2020|50|Vacation|
|2021|10|Deep sea|
|2022|50|Jungle|
|2023|50|Snow|
|2024|50|History|
|2025*|24|Decorations|
|2026*|2|Transport|

*: Since 2025, the elves learned project management. Their new efficiency reduced the number of required stars per year from 50 to 24.

## Links:
- [adventofcode.com](https://adventofcode.com/)
- [Leaderboard times (difficulty metric)](https://aoc.xhyrom.dev/)

## AOC tools
Several are included. 
|Function|Description|Path|Code|
|--|--|--|--|
|Create year folder|Once per year|root|`mkdir 2015; cd 2015`|
|Create day|Once per day|root/year/|`clear && mkdir day_01 && cd day_01 && cp -a ../../aoc_tools/day_00/* . && python3 ../../aoc_tools/get_aoc_in.py && code main.py in ex`|
|aoc_session_cookie|Update this manually every year|||
|get_in_all|Input files are not included in the GIT. Run this function once when cloning the repository to get all input files|root|`python3 aoc_tools/get_in_all.py`|
|run_all|Runs all functions to test whether they work and time them|root/year|`python3 ../aoc_tools/run_all.py <YEAR> <ITERATIONS>`|


