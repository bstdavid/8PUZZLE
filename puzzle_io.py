"""
puzzle_io.py
------------
Citire stare initiala din fisier sau generare aleatorie.
Fara hardcoding – starea initiala vine mereu din exterior.
"""

import random
import os
from typing import Tuple, Optional
from puzzle_state import State, is_valid_state, is_solvable, GOAL_STATE


def load_from_file(filepath: str) -> Tuple[State, State]:
    """
    Citeste starea initiala si starea finala dintr-un fisier.

    Format fisier:
        # Stare initiala (0 = loc liber)
        8 0 6
        5 4 7
        2 3 1

        # Stare finala
        0 1 2
        3 4 5
        6 7 8

    Returneaza (initial_state, goal_state).
    """
    numbers = []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            numbers.extend(int(x) for x in line.split())

    if len(numbers) < 9:
        raise ValueError(f"Fisierul trebuie sa contina minim 9 numere (starea initiala).")

    initial = tuple(numbers[:9])
    goal    = tuple(numbers[9:18]) if len(numbers) >= 18 else GOAL_STATE

    if not is_valid_state(initial):
        raise ValueError(f"Starea initiala invalida: {initial}")
    if not is_valid_state(goal):
        raise ValueError(f"Starea finala invalida: {goal}")

    return initial, goal


def generate_random(seed: Optional[int] = None) -> Tuple[State, State]:
    """
    Genereaza o stare initiala aleatorie rezolvabila.
    Returneaza (initial_state, goal_state).
    """
    if seed is not None:
        random.seed(seed)

    tiles = list(range(9))
    while True:
        random.shuffle(tiles)
        state = tuple(tiles)
        if is_solvable(state):
            return state, GOAL_STATE


def save_to_file(filepath: str, initial: State, goal: State = GOAL_STATE) -> None:
    """Salveaza starea initiala si finala intr-un fisier."""
    def fmt(state):
        rows = []
        for r in range(3):
            rows.append(' '.join(str(state[r*3+c]) for c in range(3)))
        return '\n'.join(rows)

    with open(filepath, 'w') as f:
        f.write("# Stare initiala (0 = loc liber)\n")
        f.write(fmt(initial) + "\n\n")
        f.write("# Stare finala\n")
        f.write(fmt(goal) + "\n")


def create_example_files():
    """Creeaza fisiere de exemplu pentru testare."""
    examples = {
        "input_easy.txt": (
            (1, 2, 5, 3, 4, 0, 6, 7, 8),  # 4 mutari
            GOAL_STATE
        ),
        "input_medium.txt": (
            (1, 2, 5, 3, 4, 8, 6, 0, 7),  # ~10 mutari
            GOAL_STATE
        ),
        "input_hard.txt": (
            (8, 0, 6, 5, 4, 7, 2, 3, 1),  # configuratia din enunt
            (0, 1, 2, 3, 4, 5, 6, 7, 8)
        ),
    }
    for fname, (init, goal) in examples.items():
        save_to_file(fname, init, goal)
        print(f"[OK] Creat: {fname}")
