
from collections import deque
from math import gcd
from time import perf_counter


def is_solvable(capacity_a, capacity_b, target):
    """Check whether the target can be measured in either jug."""

    if target == 0:
        return True

    if target < 0:
        return False

    if target > max(capacity_a, capacity_b):
        return False

    common_divisor = gcd(capacity_a, capacity_b)

    return target % common_divisor == 0


def get_next_states(state, capacity_a, capacity_b):
    """Generate all valid states using six jug operations."""

    a, b = state

    # Calculate the amount transferred when pouring.
    pour_a_to_b = min(a, capacity_b - b)
    pour_b_to_a = min(b, capacity_a - a)

    possible_states = [
        ((capacity_a, b), "Fill Jug A"),
        ((a, capacity_b), "Fill Jug B"),
        ((0, b), "Empty Jug A"),
        ((a, 0), "Empty Jug B"),
        (
            (a - pour_a_to_b, b + pour_a_to_b),
            "Pour A into B"
        ),
        (
            (a + pour_b_to_a, b - pour_b_to_a),
            "Pour B into A"
        )
    ]

    # Remove operations that do not change the state.
    return [
        (new_state, action)
        for new_state, action in possible_states
        if new_state != state
    ]


def reconstruct_path(parent, actions, goal):
    """Reconstruct the solution from goal to initial state."""

    path = []
    current = goal

    while current is not None:
        path.append({
            "state": current,
            "action": actions[current]
        })

        current = parent[current]

    return list(reversed(path))


def solve_water_jug(capacity_a, capacity_b, target, algorithm="BFS"):
    """Solve the Water Jug Problem using BFS or DFS."""

    if capacity_a <= 0 or capacity_b <= 0:
        raise ValueError("Jug capacities must be positive.")

    if target < 0:
        raise ValueError("Target cannot be negative.")

    if target > max(capacity_a, capacity_b):
        return {
            "solved": False,
            "reason": "Target exceeds both jug capacities."
        }

    if not is_solvable(capacity_a, capacity_b, target):
        return {
            "solved": False,
            "reason": "Target is mathematically unreachable."
        }

    start = (0, 0)

    frontier = deque([start]) if algorithm == "BFS" else [start]

    visited = {start}
    parent = {start: None}
    actions = {start: "Initial State"}
    depth = {start: 0}
    children = {start: []}
    discovered_at = {start: -1}

    explored_states = 0
    explored_order = []
    explored_step_map = {}
    max_frontier = 1

    start_time = perf_counter()

    while frontier:

        # BFS removes from the front.
        # DFS removes from the end.
        if algorithm == "BFS":
            current = frontier.popleft()
        else:
            current = frontier.pop()

        explored_states += 1
        explored_idx = len(explored_order)
        explored_order.append(current)
        explored_step_map[current] = explored_states

        a, b = current

        # Check whether the target has been reached.
        if a == target or b == target:

            elapsed_time = perf_counter() - start_time

            path = reconstruct_path(parent, actions, current)
            solution_states = {item["state"] for item in path}
            solution_edges = {
                (path[i]["state"], path[i + 1]["state"])
                for i in range(len(path) - 1)
            }

            tree_nodes = []
            for state, disc_step in discovered_at.items():
                if state == current:
                    status = "target"
                elif state in explored_step_map:
                    status = "explored"
                else:
                    status = "discovered"

                tree_nodes.append({
                    "state": state,
                    "parent": parent[state],
                    "action": actions[state],
                    "depth": depth[state],
                    "status": status,
                    "discovered_at": disc_step,
                    "explored_step": explored_step_map.get(state),
                    "on_solution_path": state in solution_states,
                })

            tree_edges = [
                {
                    "source": parent[state],
                    "target": state,
                    "action": actions[state],
                    "discovered_at": discovered_at[state],
                    "on_solution_path": (
                        parent[state],
                        state,
                    ) in solution_edges,
                }
                for state in discovered_at
                if parent[state] is not None
            ]

            return {
                "solved": True,
                "algorithm": algorithm,
                "path": path,
                "steps": len(path) - 1,
                "explored_states": explored_states,
                "visited_states": len(visited),
                "max_frontier": max_frontier,
                "execution_time": elapsed_time,
                "search_tree": {
                    "nodes": tree_nodes,
                    "edges": tree_edges,
                    "explored_order": explored_order,
                    "children": children,
                },
            }

        # Generate all possible next states.
        for next_state, action in get_next_states(
            current, capacity_a, capacity_b
        ):

            if next_state not in visited:

                visited.add(next_state)
                parent[next_state] = current
                actions[next_state] = action
                depth[next_state] = depth[current] + 1
                children[current].append(next_state)
                children[next_state] = []
                discovered_at[next_state] = explored_idx

                frontier.append(next_state)

        max_frontier = max(max_frontier, len(frontier))

    return {
        "solved": False,
        "reason": "No solution found."
    }
