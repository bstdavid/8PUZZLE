"""
main.py
-------
Rulare algoritmi de cautare pentru 8-puzzle.
Citeste starea din fisier sau genereaza aleator.
Afiseaza: lungime solutie, noduri expandate, timp CPU.
"""

import sys
import os
import argparse
import time

from puzzle_state import (
    State, GOAL_STATE, print_state,
    is_solvable, heuristic_manhattan, heuristic_misplaced
)
from puzzle_io import load_from_file, generate_random, save_to_file, create_example_files
from algorithms import bfs, dfs_recursive as dfs, greedy, astar, idastar


def print_solution(result, initial: State, verbose: bool = True):
    """Afiseaza solutia pas cu pas."""
    print(f"\n{'='*50}")
    print(result)

    if result.found and verbose and result.solution:
        print(f"\n--- Solutia pas cu pas ---")
        state = initial
        print_state(state, "START")
        for i, (action, new_state) in enumerate(result.solution, 1):
            print(f"\nMutarea {i}: {action}")
            print_state(new_state)
            state = new_state


def run_all_algorithms(initial: State, goal: State, verbose: bool = False):
    """Ruleaza toti algoritmii si afiseaza rezultatele comparativ."""
    print(f"\n{'='*50}")
    print("CONFIGURATIE INITIALA:")
    print_state(initial)
    print(f"\nCONFIGURATIE FINALA (GOAL):")
    print_state(goal)
    print(f"\nEuristica Manhattan initiala: {heuristic_manhattan(initial, goal)}")
    print(f"Euristica Piese Gresite initiala: {heuristic_misplaced(initial, goal)}")

    algorithms = [
        ("BFS",    lambda: bfs(initial, goal)),
        ("DFS",    lambda: dfs(initial, goal, max_depth=50)),
        ("Greedy", lambda: greedy(initial, goal, heuristic_manhattan)),
        ("A*",     lambda: astar(initial, goal, heuristic_manhattan)),
        ("IDA*",   lambda: idastar(initial, goal, heuristic_manhattan)),
    ]

    results = []
    for name, algo_fn in algorithms:
        print(f"\n{'─'*50}")
        print(f"Rulare {name}...")
        result = algo_fn()
        print(result)
        results.append(result)

        if verbose:
            print_solution(result, initial, verbose=True)

    # Tabel comparativ
    print(f"\n{'='*50}")
    print("TABEL COMPARATIV:")
    print(f"{'Algoritm':<12} {'Solutie':>8} {'Mutari':>8} {'Noduri':>12} {'Timp (s)':>12}")
    print(f"{'─'*12} {'─'*8} {'─'*8} {'─'*12} {'─'*12}")
    for (name, _), r in zip(algorithms, results):
        sol = "DA" if r.found else "NU"
        mut = r.path_length if r.found else "-"
        print(f"{name:<12} {sol:>8} {str(mut):>8} {r.nodes_expanded:>12} {r.time_cpu:>12.4f}")

    return results


def main():
    parser = argparse.ArgumentParser(
        description="8-Puzzle Solver – BFS, DFS, Greedy, A*, IDA*"
    )
    parser.add_argument('--file', '-f', type=str,
                        help='Fisier cu starea initiala (si optionala finala)')
    parser.add_argument('--random', '-r', action='store_true',
                        help='Genereaza stare aleatorie')
    parser.add_argument('--seed', '-s', type=int, default=None,
                        help='Seed pentru generare aleatorie (reproducibil)')
    parser.add_argument('--algo', '-a', type=str, default='all',
                        choices=['bfs', 'dfs', 'greedy', 'astar', 'idastar', 'all'],
                        help='Algoritmul de rulat (default: all)')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='Afiseaza solutia pas cu pas')
    parser.add_argument('--examples', '-e', action='store_true',
                        help='Creeaza fisiere de exemplu si iese')
    parser.add_argument('--gui', '-g', action='store_true',
                        help='Deschide interfata grafica')
    args = parser.parse_args()

    if args.examples:
        create_example_files()
        return

    if args.gui:
        from gui import run_gui
        run_gui()
        return

    # Incarca sau genereaza starea
    if args.file:
        if not os.path.exists(args.file):
            print(f"Eroare: fisierul '{args.file}' nu exista.")
            print("Creaza fisiere de exemplu cu: python main.py --examples")
            sys.exit(1)
        initial, goal = load_from_file(args.file)
        print(f"[OK] Stare incarcata din: {args.file}")
    elif args.random:
        initial, goal = generate_random(seed=args.seed)
        print(f"[OK] Stare generata aleator (seed={args.seed})")
        # Salveaza pentru referinta
        save_to_file("last_random.txt", initial, goal)
        print(f"[OK] Stare salvata in: last_random.txt")
    else:
        print("Nicio intrare specificata. Foloseste --file sau --random.")
        print("Exemplu: python main.py --file input_hard.txt")
        print("Exemplu: python main.py --random --seed 42")
        print("Exemplu: python main.py --gui")
        print("Creeaza fisiere de exemplu: python main.py --examples")
        parser.print_help()
        sys.exit(0)

    if not is_solvable(initial):
        print("\nATENTIE: Starea initiala nu este rezolvabila!")
        sys.exit(1)

    # Ruleaza algoritmii
    if args.algo == 'all':
        run_all_algorithms(initial, goal, verbose=args.verbose)
    else:
        algo_map = {
            'bfs':    lambda: bfs(initial, goal),
            'dfs':    lambda: dfs(initial, goal),
            'greedy': lambda: greedy(initial, goal),
            'astar':  lambda: astar(initial, goal),
            'idastar': lambda: idastar(initial, goal),
        }
        result = algo_map[args.algo]()
        print_solution(result, initial, verbose=args.verbose)


if __name__ == '__main__':
    main()
