"""
algorithms.py
-------------
Implementarea a 5 algoritmi de cautare pentru 8-puzzle:
  1. BFS  - Breadth First Search (neinformat)
  2. DFS  - Depth First Search (neinformat)
  3. Greedy Best-First Search (informat, h=Manhattan)
  4. A*   - A* Search (informat, f=g+h, h=Manhattan)
  5. IDA* - Iterative Deepening A* (informat, bonus)
"""

import time
import heapq
from collections import deque
from typing import Dict, List, Optional, Tuple, Callable

from puzzle_state import (
    State, GOAL_STATE,
    is_goal, get_successors,
    heuristic_manhattan, heuristic_misplaced
)


# ── Rezultat comun ────────────────────────────────────────────────────────────

class SearchResult:
    def __init__(self, algorithm: str):
        self.algorithm    = algorithm
        self.solution     : Optional[List[Tuple[str, State]]] = None  # lista (actiune, stare)
        self.path_length  : int = 0
        self.nodes_expanded: int = 0
        self.time_cpu     : float = 0.0
        self.found        : bool = False

    def __str__(self):
        if not self.found:
            return (f"[{self.algorithm}] Nu s-a gasit solutie.\n"
                    f"  Noduri expandate: {self.nodes_expanded}\n"
                    f"  Timp CPU: {self.time_cpu:.4f}s")
        return (f"[{self.algorithm}] Solutie gasita!\n"
                f"  Lungime solutie: {self.path_length} mutari\n"
                f"  Noduri expandate: {self.nodes_expanded}\n"
                f"  Timp CPU: {self.time_cpu:.4f}s")


def _reconstruct_path(parent: Dict, state: State, init: State) -> List[Tuple[str, State]]:
    """Reconstruieste drumul de la starea initiala la starea curenta."""
    path = []
    while state != init:
        action, prev = parent[state]
        path.append((action, state))
        state = prev
    path.reverse()
    return path


# ── 1. BFS ────────────────────────────────────────────────────────────────────

def bfs(initial: State, goal: State = GOAL_STATE,
        max_nodes: int = 500_000) -> SearchResult:
    """
    Breadth-First Search – garanteaza solutia optima (numar minim de mutari).
    Complexitate: O(b^d) timp si spatiu.
    """
    result = SearchResult("BFS")
    t0 = time.process_time()

    if is_goal(initial, goal):
        result.found = True
        result.solution = []
        result.time_cpu = time.process_time() - t0
        return result

    frontier = deque([initial])
    visited  = {initial: (None, None)}   # state -> (action, parent_state)

    while frontier and result.nodes_expanded < max_nodes:
        state = frontier.popleft()
        result.nodes_expanded += 1

        for action, successor in get_successors(state):
            if successor not in visited:
                visited[successor] = (action, state)
                if is_goal(successor, goal):
                    result.found    = True
                    result.solution = _reconstruct_path(
                        {s: (a, p) for s, (a, p) in visited.items() if a is not None},
                        successor, initial
                    )
                    # adauga ultimul pas
                    result.solution.append((action, successor))
                    result.path_length = len(result.solution)
                    result.time_cpu    = time.process_time() - t0
                    return result
                frontier.append(successor)

    result.time_cpu = time.process_time() - t0
    return result


# ── 2. DFS ────────────────────────────────────────────────────────────────────

def dfs(initial: State, goal: State = GOAL_STATE,
        max_depth: int = 50, max_nodes: int = 500_000) -> SearchResult:
    """
    Depth-First Search – nu garanteaza solutia optima.
    Limitat la max_depth pentru a evita bucle infinite.
    """
    result = SearchResult("DFS")
    t0 = time.process_time()

    if is_goal(initial, goal):
        result.found = True
        result.solution = []
        result.time_cpu = time.process_time() - t0
        return result

    # (stare, adancime, parinte, actiune)
    stack   = [(initial, 0, None, None)]
    visited = {}

    while stack and result.nodes_expanded < max_nodes:
        state, depth, parent_state, action = stack.pop()

        if state in visited and visited[state] <= depth:
            continue
        visited[state] = depth
        result.nodes_expanded += 1

        if is_goal(state, goal):
            # reconstruire drum prin backtracking
            path = []
            cur  = state
            while cur != initial:
                act, par = visited_path[cur]
                path.append((act, cur))
                cur = par
            path.reverse()
            result.found       = True
            result.solution    = path
            result.path_length = len(path)
            result.time_cpu    = time.process_time() - t0
            return result

        if depth < max_depth:
            for act, successor in get_successors(state):
                if successor not in visited or visited[successor] > depth + 1:
                    stack.append((successor, depth + 1, state, act))

    result.time_cpu = time.process_time() - t0
    return result


def dfs_recursive(initial: State, goal: State = GOAL_STATE,
                  max_depth: int = 50) -> SearchResult:
    """
    DFS iterativ cu reconstructie corecta a drumului.
    """
    result = SearchResult("DFS")
    t0 = time.process_time()

    parent: Dict[State, Tuple[Optional[str], Optional[State]]] = {initial: (None, None)}

    stack = [(initial, 0)]
    visited = {initial: 0}

    while stack:
        state, depth = stack.pop()
        result.nodes_expanded += 1

        if is_goal(state, goal):
            result.found = True
            path = []
            cur  = state
            while parent[cur][1] is not None:
                act, par = parent[cur]
                path.append((act, cur))
                cur = par
            path.reverse()
            result.solution    = path
            result.path_length = len(path)
            result.time_cpu    = time.process_time() - t0
            return result

        if depth < max_depth:
            for act, successor in get_successors(state):
                if successor not in visited or visited[successor] > depth + 1:
                    visited[successor] = depth + 1
                    parent[successor]  = (act, state)
                    stack.append((successor, depth + 1))

    result.time_cpu = time.process_time() - t0
    return result


# ── 3. GREEDY BEST-FIRST SEARCH ───────────────────────────────────────────────

def greedy(initial: State, goal: State = GOAL_STATE,
           heuristic: Callable = heuristic_manhattan,
           max_nodes: int = 500_000) -> SearchResult:
    """
    Greedy Best-First Search – expandeaza nodul cu cel mai mic h(n).
    Nu garanteaza solutia optima.
    """
    result = SearchResult("Greedy")
    t0 = time.process_time()

    if is_goal(initial, goal):
        result.found    = True
        result.solution = []
        result.time_cpu = time.process_time() - t0
        return result

    counter  = 0
    frontier = [(heuristic(initial, goal), counter, initial)]
    visited  : Dict[State, Tuple] = {}
    parent   : Dict[State, Tuple[Optional[str], Optional[State]]] = {initial: (None, None)}

    while frontier and result.nodes_expanded < max_nodes:
        h, _, state = heapq.heappop(frontier)

        if state in visited:
            continue
        visited[state] = True
        result.nodes_expanded += 1

        if is_goal(state, goal):
            result.found = True
            path = []
            cur  = state
            while parent[cur][1] is not None:
                act, par = parent[cur]
                path.append((act, cur))
                cur = par
            path.reverse()
            result.solution    = path
            result.path_length = len(path)
            result.time_cpu    = time.process_time() - t0
            return result

        for action, successor in get_successors(state):
            if successor not in visited:
                counter += 1
                heapq.heappush(frontier, (heuristic(successor, goal), counter, successor))
                if successor not in parent:
                    parent[successor] = (action, state)

    result.time_cpu = time.process_time() - t0
    return result


# ── 4. A* SEARCH ─────────────────────────────────────────────────────────────

def astar(initial: State, goal: State = GOAL_STATE,
          heuristic: Callable = heuristic_manhattan,
          max_nodes: int = 500_000) -> SearchResult:
    """
    A* Search – garanteaza solutia optima daca h este admisibila/consistenta.
    f(n) = g(n) + h(n), unde g = cost pana acum, h = euristica Manhattan.
    """
    result = SearchResult("A*")
    t0 = time.process_time()

    if is_goal(initial, goal):
        result.found    = True
        result.solution = []
        result.time_cpu = time.process_time() - t0
        return result

    counter  = 0
    g_cost   = {initial: 0}
    parent   : Dict[State, Tuple[Optional[str], Optional[State]]] = {initial: (None, None)}
    frontier = [(heuristic(initial, goal), counter, initial)]
    closed   : set = set()

    while frontier and result.nodes_expanded < max_nodes:
        f, _, state = heapq.heappop(frontier)

        if state in closed:
            continue
        closed.add(state)
        result.nodes_expanded += 1

        if is_goal(state, goal):
            result.found = True
            path = []
            cur  = state
            while parent[cur][1] is not None:
                act, par = parent[cur]
                path.append((act, cur))
                cur = par
            path.reverse()
            result.solution    = path
            result.path_length = len(path)
            result.time_cpu    = time.process_time() - t0
            return result

        g = g_cost[state]
        for action, successor in get_successors(state):
            new_g = g + 1
            if successor not in g_cost or new_g < g_cost[successor]:
                g_cost[successor]  = new_g
                parent[successor]  = (action, state)
                counter += 1
                f_new   = new_g + heuristic(successor, goal)
                heapq.heappush(frontier, (f_new, counter, successor))

    result.time_cpu = time.process_time() - t0
    return result


# ── 5. IDA* (BONUS) ───────────────────────────────────────────────────────────

def idastar(initial: State, goal: State = GOAL_STATE,
            heuristic: Callable = heuristic_manhattan) -> SearchResult:
    """
    IDA* - Iterative Deepening A*.
    Combina eficienta memoriei DFS cu optimalitatea A*.
    Threshold creste iterativ cu cel mai mic f depasit.
    """
    result = SearchResult("IDA*")
    t0     = time.process_time()

    def search(path: List[State], g: int, threshold: int) -> Tuple[bool, int]:
        state = path[-1]
        f     = g + heuristic(state, goal)
        if f > threshold:
            return False, f
        if is_goal(state, goal):
            return True, f
        minimum = float('inf')
        result.nodes_expanded += 1
        for action, successor in get_successors(state):
            if successor not in path_set:
                path.append(successor)
                path_set.add(successor)
                actions.append(action)
                found, t = search(path, g + 1, threshold)
                if found:
                    return True, t
                if t < minimum:
                    minimum = t
                path.pop()
                path_set.discard(successor)
                actions.pop()
        return False, minimum

    threshold  = heuristic(initial, goal)
    path       = [initial]
    path_set   = {initial}
    actions    : List[str] = []

    while True:
        found, t = search(path, 0, threshold)
        if found:
            result.found    = True
            result.solution = list(zip(actions, path[1:]))
            result.path_length = len(result.solution)
            result.time_cpu = time.process_time() - t0
            return result
        if t == float('inf'):
            result.time_cpu = time.process_time() - t0
            return result
        threshold = t
