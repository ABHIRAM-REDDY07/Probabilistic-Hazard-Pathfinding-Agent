# grid_gen.py

import random

def neighbors(cell, rows, cols):
    x,y = cell
    out = []
    if x+1 < rows: out.append((x+1,y))
    if x-1 >= 0:   out.append((x-1,y))
    if y+1 < cols: out.append((x,y+1))
    if y-1 >= 0:   out.append((x,y-1))
    return out

# Generate two valid anchors
def generate_anchors(rows, cols):

    while True:
        a1 = (random.randint(1,rows-2), random.randint(1,cols-2))
        a2 = (random.randint(1,rows-2), random.randint(1,cols-2))

        if a1 == a2:
            continue

        if a1[0] == a2[0] or a1[1] == a2[1]:
            continue

        if abs(a1[0]-a2[0]) + abs(a1[1]-a2[1]) <= 1:
            continue

        return a1, a2

# creates unique non straight path
def build_path(start, anchors, goal):

    points = [start, anchors[0], anchors[1], goal]
    path = []

    for i in range(len(points)-1):
        x1,y1 = points[i]
        x2,y2 = points[i+1]

        cur = (x1,y1)

        while cur != (x2,y2):
            path.append(cur)

            cx,cy = cur
            moves = []

            if cx < x2: moves.append((cx+1,cy))
            if cx > x2: moves.append((cx-1,cy))
            if cy < y2: moves.append((cx,cy+1))
            if cy > y2: moves.append((cx,cy-1))

            cur = random.choice(moves)

    path.append(goal)
    return list(dict.fromkeys(path))

# assign EXACT 2 volcano + 2 water on path
def assign_path_hazards(grid, path):

    rows = len(grid)
    cols = len(grid[0])

    for x,y in path:
        grid[x][y] = "LAND"

    valid_cells = [c for c in path if c not in [(0,0),(rows-1,cols-1)]]

    if len(valid_cells) < 4:
        return assign_path_hazards(grid, path)

    placed = False

    while not placed:

        chosen = random.sample(valid_cells, 4)

        volcano = chosen[:2]
        water   = chosen[2:]

        def not_adjacent_same(cells):
            for c in cells:
                for n in neighbors(c, rows, cols):
                    if n in cells:
                        return False
            return True

        if not_adjacent_same(volcano) and not_adjacent_same(water):
            placed = True

    for x,y in volcano:
        grid[x][y] = "LAVA"

    for x,y in water:
        grid[x][y] = "WATER"

# fill rest of grid
def fill_remaining(grid, path):

    rows = len(grid)
    cols = len(grid[0])
    non_path_cells = [
        (i,j)
        for i in range(rows)
        for j in range(cols)
        if (i,j) not in path
    ]

    total = len(non_path_cells)

    num_hazard = int(0.5 * total)
    num_land   = int(0.4 * total)
    num_brick  = total - num_hazard - num_land

    random.shuffle(non_path_cells)

    for (i,j) in non_path_cells[:num_hazard]:
        grid[i][j] = random.choice(["LAVA","WATER"])

    for (i,j) in non_path_cells[num_hazard:num_hazard+num_land]:
        grid[i][j] = "LAND"

    for (i,j) in non_path_cells[num_hazard+num_land:]:
        grid[i][j] = "WALL"

# MAIN GENERATOR
def generate_grid(rows, cols):

    grid = [["LAND" for _ in range(cols)] for _ in range(rows)]

    start = (0,0)
    goal  = (rows-1, cols-1)

    a1, a2 = generate_anchors(rows, cols)
    path = build_path(start, [a1,a2], goal)

    path = list(dict.fromkeys(path))

    if start not in path:
        path.insert(0,start)
    if goal not in path:
        path.append(goal)

    for x,y in path:
        grid[x][y] = "LAND"

    valid = [c for c in path if c not in [start,goal]]

    if len(valid) < 4:
        return generate_grid(rows, cols)

    while True:
        chosen = random.sample(valid,4)

        lava = chosen[:2]
        water = chosen[2:]

        def adjacent(a,b):
            return abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1

        if not adjacent(lava[0],lava[1]) and not adjacent(water[0],water[1]):
            break

    for x,y in lava:
        grid[x][y] = "LAVA"

    for x,y in water:
        grid[x][y] = "WATER"

    fill_remaining(grid,path)

    grid[0][0] = "LAND"
    grid[rows-1][cols-1] = "LAND"
    
    return grid
    
def sense(cell_type):

    if cell_type == "LAVA":
        T = random.random() < 0.85
        S = random.random() < 0.60

    elif cell_type == "WATER":
        T = random.random() < 0.01
        S = random.random() < 0.85

    elif cell_type == "LAND":
        T = random.random() < 0.10
        S = random.random() < 0.05

    else:  # WALL
        T = random.random() < 0.05
        S = random.random() < 0.01

    return T, S