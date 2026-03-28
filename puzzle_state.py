"""
puzzle_state.py
---------------
Reprezinta starea problemei 8-puzzle si functiile asociate.
"""

import math
from typing import List, Optional, Tuple


# ── Tipuri ────────────────────────────────────────────────────────────────────
State = Tuple[int, ...]   # tuplu de 9 elemente, 0 = loc liber

GOAL_STATE: State = (0, 1, 2, 3, 4, 5, 6, 7, 8)

# Directii posibile de mutare a locului liber
MOVES = {
    'UP':    -3,
    'DOWN':  +3,
    'LEFT':  -1,
    'RIGHT': +1,
}

# ── Functii de stare ──────────────────────────────────────────────────────────

def is_goal(state: State, goal: State = GOAL_STATE) -> bool:
    """Verifica daca starea este stare finala."""
    return state == goal


def is_valid_state(state: State) -> bool:
    """Verifica validitatea starii (contine exact cifrele 0-8)."""
    return sorted(state) == list(range(9))


def get_blank_pos(state: State) -> int:
    """Returneaza indexul locului liber (0)."""
    return state.index(0)


def get_successors(state: State) -> List[Tuple[str, State]]:
    """
    Returneaza lista de (actiune, stare_succesor) posibile.
    O tranzitie muta locul liber (0) intr-o directie valida.
    """
    blank = get_blank_pos(state)
    row, col = divmod(blank, 3)
    successors = []

    if row > 0:  # poate muta in SUS
        new_blank = blank - 3
        new_state = list(state)
        new_state[blank], new_state[new_blank] = new_state[new_blank], new_state[blank]
        successors.append(('UP', tuple(new_state)))

    if row < 2:  # poate muta in JOS
        new_blank = blank + 3
        new_state = list(state)
        new_state[blank], new_state[new_blank] = new_state[new_blank], new_state[blank]
        successors.append(('DOWN', tuple(new_state)))

    if col > 0:  # poate muta la STANGA
        new_blank = blank - 1
        new_state = list(state)
        new_state[blank], new_state[new_blank] = new_state[new_blank], new_state[blank]
        successors.append(('LEFT', tuple(new_state)))

    if col < 2:  # poate muta la DREAPTA
        new_blank = blank + 1
        new_state = list(state)
        new_state[blank], new_state[new_blank] = new_state[new_blank], new_state[blank]
        successors.append(('RIGHT', tuple(new_state)))

    return successors


# ── Functii euristice ─────────────────────────────────────────────────────────

def heuristic_misplaced(state: State, goal: State = GOAL_STATE) -> int:
    """
    H1: Numarul de piese neplasate corect (nu numara spatiul liber).
    Euristioca admisibila.
    """
    return sum(1 for i in range(9) if state[i] != 0 and state[i] != goal[i])


def heuristic_manhattan(state: State, goal: State = GOAL_STATE) -> int:
    """
    H2: Distanta Manhattan totala (suma distantelor fiecarei piese pana la pozitia corecta).
    Euristica admisibila si consistenta – mai informata decat H1.
    """
    total = 0
    goal_pos = {goal[i]: i for i in range(9)}
    for i in range(9):
        tile = state[i]
        if tile != 0:
            curr_row, curr_col = divmod(i, 3)
            goal_row, goal_col = divmod(goal_pos[tile], 3)
            total += abs(curr_row - goal_row) + abs(curr_col - goal_col)
    return total


# ── Verificare rezolvabilitate ────────────────────────────────────────────────

def is_solvable(state: State) -> bool:
    """
    Verifica daca o stare 8-puzzle este rezolvabila.
    O configuratie este rezolvabila daca numarul de inversiuni este par.
    O inversiune = pereche (i,j) cu i<j si state[i]>state[j] (ignorand 0).
    """
    tiles = [x for x in state if x != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


# ── Afisare stare ─────────────────────────────────────────────────────────────

def print_state(state: State, label: str = "") -> None:
    """Afiseaza starea ca tabla 3x3."""
    if label:
        print(f"\n{label}")
    print("┌───┬───┬───┐")
    for row in range(3):
        cells = []
        for col in range(3):
            val = state[row * 3 + col]
            cells.append("   " if val == 0 else f" {val} ")
        print(f"│{'│'.join(cells)}│")
        if row < 2:
            print("├───┼───┼───┤")
    print("└───┴───┴───┘")
