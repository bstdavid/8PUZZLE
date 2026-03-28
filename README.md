Project 2 – 8-Puzzle Solver
Graph Search Algorithms for AI
Install dependencies
bashpip3 install pygame
CLI Run (all algorithms)
bash# From file (configuration from assignment)
python3 main.py --file input_hard.txt

# Random state
python3 main.py --random

# Reproducible random state
python3 main.py --random --seed 42

# Single algorithm
python3 main.py --file input_easy.txt --algo astar

# With step-by-step solution
python3 main.py --file input_hard.txt --verbose
GUI Run
bashpython3 main.py --gui
# OR directly:
python3 gui.py
```

### Implemented Algorithms
| Algorithm | Type          | Optimal | Heuristic | Points  |
|-----------|---------------|---------|-----------|---------|
| BFS       | Uninformed    | YES     | -         | req.    |
| DFS       | Uninformed    | NO      | -         | req.    |
| Greedy    | Informed      | NO      | Manhattan | +10p    |
| A*        | Informed      | YES     | Manhattan | req.    |
| IDA*      | Informed      | YES     | Manhattan | +10p    |

### Input File Structure
```
# Initial state (0 = empty tile)
8 0 6
5 4 7
2 3 1

# Goal state
0 1 2
3 4 5
6 7 8
Project Files

puzzle_state.py – state representation, transitions, heuristics
algorithms.py   – the 5 search algorithms
puzzle_io.py    – file reading / random generation
main.py         – CLI runner with performance analysis
gui.py          – Pygame graphical interface
input_hard.txt  – assignment configuration (hard)
input_easy.txt  – simple configuration for testing
