# agent_logic.py

import heapq
import config

# GLOBAL STATE
get_hazard = None
get_belief = None

agent_pos = [0, 0]
lives = config.MAX_LIVES
turns = 0

blocked_cells = set()
scan_history = {}
scan_count = {}
move_history = []
damage_cells = []
visited = set()
last_scanned_cell = None

# INITIALIZE
def initialize_agent(rows, cols):
    global scan_count, scan_history, visited
    global move_history, agent_pos, blocked_cells
    global damage_cells, lives, turns

    agent_pos[:] = [0, 0]
    lives = config.MAX_LIVES
    turns = 0

    visited.clear()
    move_history.clear()
    blocked_cells.clear()
    damage_cells.clear()

    visited.add((0, 0))
    move_history.append((0, 0, "START"))

    for i in range(rows):
        for j in range(cols):
            scan_count[(i, j)] = 0
            scan_history[(i, j)] = None

# NEIGHBORS
def get_neighbors(pos, rows, cols):
    x, y = pos
    moves = []

    # WALK
    if x + 1 < rows: moves.append((x + 1, y, "WALK"))
    if x - 1 >= 0:   moves.append((x - 1, y, "WALK"))
    if y + 1 < cols: moves.append((x, y + 1, "WALK"))
    if y - 1 >= 0:   moves.append((x, y - 1, "WALK"))

    # JUMP
    if x + 2 < rows: moves.append((x + 2, y, "JUMP"))
    if x - 2 >= 0:   moves.append((x - 2, y, "JUMP"))
    if y + 2 < cols: moves.append((x, y + 2, "JUMP"))
    if y - 2 >= 0:   moves.append((x, y - 2, "JUMP"))

    return moves

def astar_next_move(rows, cols):

    start = tuple(agent_pos)
    goal = (rows - 1, cols - 1)

    pq = []
    heapq.heappush(pq, (0, 0, start, []))
    visited_cost = {}

    while pq:
        f, g, current, path = heapq.heappop(pq)

        if current == goal:
            if len(path) == 0:
                return current, "WALK"
            return path[0]

        if current in visited_cost and visited_cost[current] <= g:
            continue
        visited_cost[current] = g

        for nx, ny, move_type in get_neighbors(current, rows, cols):

            cell = (nx, ny)

            if cell in visited and len(visited_cost) > 8:
                continue

            if cell in blocked_cells:
                continue

            lava, water, land, wall = get_belief(cell)

            if wall > 0.75:
                continue

            risk = get_hazard(cell)

            move_cost = 3 if move_type == "JUMP" else 2

            hazard_penalty = risk * 5

            if risk > 0.85:
                hazard_penalty += 15

            current_h = abs(goal[0] - current[0]) + abs(goal[1] - current[1])
            new_h = abs(goal[0] - nx) + abs(goal[1] - ny)

            goal_bonus = -0.3 if new_h < current_h else 0

            exploration_bonus = -0.5 if max(lava, water, land, wall) < 0.6 else 0

            new_g = g + move_cost + hazard_penalty + 1 + goal_bonus + exploration_bonus

            f_cost = new_g + (1.2 * new_h)

            heapq.heappush(
                pq,
                (f_cost, new_g, cell, path + [(cell, move_type)])
            )

    return None, None

# MOVE
def move_to(cell, true_grid, move_type="WALK"):
    global agent_pos, lives, turns

    x, y = cell
    prev_x, prev_y = agent_pos
    true_type = true_grid[x][y]

    turns += 1

    if move_type == "JUMP":
        mx = (prev_x + x)//2
        my = (prev_y + y)//2

        if true_grid[mx][my] == "WALL" or true_type == "WALL":
            blocked_cells.add((x,y))
            move_history.append((prev_x, prev_y, "BLOCKED"))
            print("Jump blocked by wall — marking cell unsafe")
            return

    if true_type == "WALL":
        blocked_cells.add((x, y))
        move_history.append((prev_x, prev_y, "BLOCKED"))
        return

    agent_pos[:] = [x, y]
    visited.add((x, y))
    move_history.append((x, y, move_type))

    if true_type in ["LAVA", "WATER"]:
        lives -= 1
        damage_cells.append((x, y))

        if true_type == "LAVA":
            belief = {"LAVA":1.0, "WATER":0.0, "SAFE":0.0, "WALL":0.0}
        else:
            belief = {"LAVA":0.0, "WATER":1.0, "SAFE":0.0, "WALL":0.0}

        get_belief_ref = globals().get("belief_grid_ref")
        if get_belief_ref:
            get_belief_ref[(x,y)] = belief