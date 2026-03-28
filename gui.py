"""
gui.py
------
Interfata grafica Pygame pentru 8-puzzle.
Functionalitati:
  - Afisare tabla interactiva
  - Selectare algoritm din meniu
  - Animatie pas cu pas a solutiei
  - Statistici in timp real
  - Incarca din fisier / genereaza aleator
"""

import pygame
import sys
import os
import threading
import time
from typing import Optional, List, Tuple

from puzzle_state import State, GOAL_STATE, get_successors, print_state, is_solvable
from puzzle_io import generate_random, load_from_file
from algorithms import bfs, dfs_recursive as dfs, greedy, astar, idastar
from puzzle_state import heuristic_manhattan


# ── Constante vizuale ─────────────────────────────────────────────────────────
WIN_W, WIN_H = 700, 600
BOARD_X, BOARD_Y = 30, 100
TILE_SIZE = 120
BOARD_SIZE = TILE_SIZE * 3

# Culori
BG          = (18, 18, 32)
TILE_BG     = (52, 73, 94)
TILE_HOVER  = (41, 128, 185)
TILE_EMPTY  = (30, 30, 50)
TILE_SOLVED = (39, 174, 96)
TILE_TEXT   = (236, 240, 241)
ACCENT      = (52, 152, 219)
PANEL_BG    = (25, 25, 45)
TEXT_COLOR  = (200, 200, 220)
WHITE       = (255, 255, 255)
GREEN       = (46, 204, 113)
RED         = (231, 76, 60)
YELLOW      = (241, 196, 15)
GRAY        = (100, 110, 130)
DARK_GRAY   = (50, 60, 70)

ALGORITHMS  = ["BFS", "DFS", "Greedy", "A*", "IDA*"]
ALGO_COLORS = [
    (52, 152, 219),   # blue
    (231, 76,  60),   # red
    (155, 89, 182),   # purple
    (46, 204, 113),   # green
    (241, 196, 15),   # yellow
]


def run_gui():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("8-Puzzle Solver – AI Search Algorithms")
    clock  = pygame.time.Clock()

    # Fonturi
    font_big   = pygame.font.SysFont("Segoe UI", 36, bold=True)
    font_med   = pygame.font.SysFont("Segoe UI", 22, bold=True)
    font_small = pygame.font.SysFont("Segoe UI", 16)
    font_tile  = pygame.font.SysFont("Segoe UI", 48, bold=True)

    # Stare
    initial_state, goal_state = generate_random(seed=42)
    current_state = initial_state
    selected_algo = 0
    solution: Optional[List[Tuple[str, State]]] = None
    solution_idx  = 0
    solving        = False
    solved         = False
    stats          = {"mutari": 0, "noduri": 0, "timp": 0.0, "found": False}
    anim_timer     = 0
    ANIM_DELAY     = 400   # ms intre mutari
    status_msg     = "Apasa SOLVE pentru a rula algoritmul"
    status_color   = TEXT_COLOR
    animating      = False
    result_obj     = None

    def solve_async():
        nonlocal solution, stats, solving, solved, status_msg, status_color
        nonlocal result_obj, solution_idx, current_state, animating
        solving = True
        current_state = initial_state
        solution_idx  = 0
        animating     = False

        algo_fn = [
            lambda: bfs(initial_state, goal_state),
            lambda: dfs(initial_state, goal_state, max_depth=50),
            lambda: greedy(initial_state, goal_state, heuristic_manhattan),
            lambda: astar(initial_state, goal_state, heuristic_manhattan),
            lambda: idastar(initial_state, goal_state, heuristic_manhattan),
        ][selected_algo]

        result = algo_fn()
        result_obj = result
        stats = {
            "mutari":  result.path_length,
            "noduri":  result.nodes_expanded,
            "timp":    result.time_cpu,
            "found":   result.found,
        }

        if result.found and result.solution:
            solution = result.solution
            animating = True
            status_msg   = f"Solutie gasita! {result.path_length} mutari"
            status_color = GREEN
        elif result.found:
            solution = []
            status_msg   = "Deja in starea finala!"
            status_color = GREEN
        else:
            solution = None
            status_msg   = "Nu s-a gasit solutie in limitele date."
            status_color = RED
        solving = False

    def draw_board(state, highlight_solved=False):
        for idx in range(9):
            r, c = divmod(idx, 3)
            x = BOARD_X + c * TILE_SIZE
            y = BOARD_Y + r * TILE_SIZE
            val = state[idx]

            if val == 0:
                color = TILE_EMPTY
            elif highlight_solved and state == goal_state:
                color = TILE_SOLVED
            else:
                color = TILE_BG

            rect = pygame.Rect(x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8)
            pygame.draw.rect(screen, color, rect, border_radius=14)
            pygame.draw.rect(screen, ACCENT, rect, 2, border_radius=14)

            if val != 0:
                txt = font_tile.render(str(val), True, TILE_TEXT)
                screen.blit(txt, txt.get_rect(center=rect.center))

    def draw_algo_buttons():
        for i, (name, color) in enumerate(zip(ALGORITHMS, ALGO_COLORS)):
            x = BOARD_X + BOARD_SIZE + 20
            y = BOARD_Y + i * 52
            rect = pygame.Rect(x, y, 145, 42)
            c = color if i == selected_algo else DARK_GRAY
            pygame.draw.rect(screen, c, rect, border_radius=10)
            pygame.draw.rect(screen, ACCENT if i == selected_algo else GRAY, rect, 2, border_radius=10)
            lbl = font_med.render(name, True, WHITE)
            screen.blit(lbl, lbl.get_rect(center=rect.center))
        return [pygame.Rect(BOARD_X + BOARD_SIZE + 20, BOARD_Y + i * 52, 145, 42)
                for i in range(len(ALGORITHMS))]

    def draw_buttons():
        btns = {}
        bx = BOARD_X + BOARD_SIZE + 20

        # SOLVE
        r = pygame.Rect(bx, BOARD_Y + 280, 145, 42)
        pygame.draw.rect(screen, GREEN if not solving else GRAY, r, border_radius=10)
        lbl = font_med.render("▶ SOLVE", True, WHITE)
        screen.blit(lbl, lbl.get_rect(center=r.center))
        btns['solve'] = r

        # RANDOM
        r2 = pygame.Rect(bx, BOARD_Y + 334, 145, 42)
        pygame.draw.rect(screen, (41, 128, 185), r2, border_radius=10)
        lbl2 = font_med.render("⟳ RANDOM", True, WHITE)
        screen.blit(lbl2, lbl2.get_rect(center=r2.center))
        btns['random'] = r2

        # RESET
        r3 = pygame.Rect(bx, BOARD_Y + 388, 145, 42)
        pygame.draw.rect(screen, (155, 89, 182), r3, border_radius=10)
        lbl3 = font_med.render("↺ RESET", True, WHITE)
        screen.blit(lbl3, lbl3.get_rect(center=r3.center))
        btns['reset'] = r3

        return btns

    def draw_stats():
        sx = BOARD_X + BOARD_SIZE + 20
        sy = BOARD_Y + 445
        lines = [
            f"Mutari: {stats['mutari']}",
            f"Noduri: {stats['noduri']}",
            f"Timp:   {stats['timp']:.4f}s",
        ]
        for i, line in enumerate(lines):
            col = GREEN if stats.get('found') else TEXT_COLOR
            txt = font_small.render(line, True, col)
            screen.blit(txt, (sx, sy + i * 22))

    # ── Main loop ──────────────────────────────────────────────────────────────
    running = True
    last_anim_time = 0

    while running:
        now = pygame.time.get_ticks()
        screen.fill(BG)

        # Titlu
        title = font_big.render("8-Puzzle Solver", True, ACCENT)
        screen.blit(title, (BOARD_X, 20))
        sub = font_small.render("Algoritmi de cautare in IA", True, GRAY)
        screen.blit(sub, (BOARD_X, 62))

        # Tabla
        draw_board(current_state, highlight_solved=(current_state == goal_state))

        # Goal mica
        for idx in range(9):
            r, c = divmod(idx, 3)
            x = BOARD_X + 10 + c * 28
            y = BOARD_Y + BOARD_SIZE + 10 + r * 28
            val = goal_state[idx]
            rect = pygame.Rect(x, y, 24, 24)
            pygame.draw.rect(screen, TILE_BG if val != 0 else TILE_EMPTY, rect, border_radius=5)
            if val != 0:
                t = font_small.render(str(val), True, TILE_TEXT)
                screen.blit(t, t.get_rect(center=rect.center))
        g_lbl = font_small.render("Goal:", True, GRAY)
        screen.blit(g_lbl, (BOARD_X, BOARD_Y + BOARD_SIZE + 14))

        # Butoane algoritmi
        algo_rects = draw_algo_buttons()

        # Butoane actiune
        btn_rects = draw_buttons()

        # Stats
        draw_stats()

        # Status
        s_txt = font_small.render(status_msg, True, status_color)
        screen.blit(s_txt, (BOARD_X, WIN_H - 30))

        # Animatie solutie
        if animating and solution and solution_idx < len(solution):
            if now - last_anim_time > ANIM_DELAY:
                _, current_state = solution[solution_idx]
                solution_idx  += 1
                last_anim_time = now
                if solution_idx >= len(solution):
                    animating = False
                    status_msg   = f"✓ Rezolvat! {stats['mutari']} mutari cu {ALGORITHMS[selected_algo]}"
                    status_color = GREEN

        # Spinner daca se calculeaza
        if solving:
            dots = "." * ((now // 400) % 4)
            sp = font_med.render(f"Se calculeaza{dots}", True, YELLOW)
            screen.blit(sp, sp.get_rect(center=(BOARD_X + BOARD_SIZE // 2, BOARD_Y + BOARD_SIZE // 2)))

        pygame.display.flip()
        clock.tick(60)

        # Evenimente
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # Selectare algoritm
                for i, rect in enumerate(algo_rects):
                    if rect.collidepoint(mx, my):
                        selected_algo = i
                        status_msg   = f"Algoritm selectat: {ALGORITHMS[i]}"
                        status_color = TEXT_COLOR

                # Solve
                if btn_rects['solve'].collidepoint(mx, my) and not solving:
                    t = threading.Thread(target=solve_async, daemon=True)
                    t.start()

                # Random
                if btn_rects['random'].collidepoint(mx, my) and not solving:
                    initial_state, goal_state = generate_random()
                    current_state = initial_state
                    solution      = None
                    solution_idx  = 0
                    animating     = False
                    stats         = {"mutari": 0, "noduri": 0, "timp": 0.0, "found": False}
                    status_msg    = "Stare noua generata aleator!"
                    status_color  = TEXT_COLOR

                # Reset
                if btn_rects['reset'].collidepoint(mx, my):
                    current_state = initial_state
                    solution      = None
                    solution_idx  = 0
                    animating     = False
                    status_msg    = "Resetat la starea initiala."
                    status_color  = TEXT_COLOR

    pygame.quit()


if __name__ == "__main__":
    run_gui()
