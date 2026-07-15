# grid_gen.py

import numpy as np
import random
import matplotlib.pyplot as plt
import config

def is_valid_hazard_placement(path, h_map):
    for i in range(len(path) - 1):
        c1, c2 = path[i], path[i+1]
        if c1 in h_map and c2 in h_map:
            if h_map[c1] == h_map[c2]:
                return False
    return True

def generate_grid():
    M, N = config.ROWS, config.COLS
    grid = np.full((M, N), None)
    
    while True:
        a1 = (random.randint(0, M-1), random.randint(0, N-1))
        a2 = (random.randint(0, M-1), random.randint(0, N-1))
        
        is_not_start = (a1 != (0, 0) and a2 != (0, 0))
        is_not_goal = (a1 != (M-1, N-1) and a2 != (M-1, N-1))
        
        if is_not_start and is_not_goal:
            if a1[0] < a2[0] and a1[1] != a2[1]:
                if abs(a1[0] - a2[0]) > 1 or abs(a1[1] - a2[1]) > 1:
                    break
            
    anchors = [a1, a2]
    start, goal = (0, 0), (M-1, N-1)
    

    def get_path_segment(p1, p2):
        path = []
        curr = list(p1)
        
        while curr != list(p2):
            cx, cy = curr[0], curr[1]
            tx, ty = p2[0], p2[1]
            
            possible_moves = []
            if cx < tx: possible_moves.append([cx + 1, cy])
            if cx > tx: possible_moves.append([cx - 1, cy])
            if cy < ty: possible_moves.append([cx, cy + 1])
            if cy > ty: possible_moves.append([cx, cy - 1])
            
            safe_moves = []
            for m in possible_moves:
                m_tuple = tuple(m)
                if m_tuple == start and tuple(p2) != start:
                    continue
                if m_tuple == goal and tuple(p2) != goal:
                    continue
                safe_moves.append(m)
                
            if safe_moves:
                curr = random.choice(safe_moves)
            else:
                curr = random.choice(possible_moves) 
                
            path.append(tuple(curr))
        return path

    full_path = [start] + get_path_segment(start, a1) + get_path_segment(a1, a2) + get_path_segment(a2, goal)
    unique_path = []
    for cell in full_path:
        if cell not in unique_path: unique_path.append(cell)
    
    available_indices = [i for i, c in enumerate(unique_path) 
                        if c not in [start, goal, a1, a2]]
    
    if len(available_indices) < 4:
        return generate_grid()

    chosen_indices = random.sample(available_indices, 4)
    hazards = ['V', 'V', 'W', 'W']

    while True:
        random.shuffle(hazards)
        temp_hazard_map = {unique_path[idx]: h for idx, h in zip(sorted(chosen_indices), hazards)}
        if is_valid_hazard_placement(unique_path, temp_hazard_map):
            hazard_map = temp_hazard_map
            break

    num_empty_cells = (M * N) - len(unique_path)
    num_hazard = int(num_empty_cells * config.PROB_HAZARD)
    num_wall   = int(num_empty_cells * config.PROB_WALL)
    num_land   = num_empty_cells - num_hazard - num_wall
    num_v = num_hazard // 2
    num_w = num_hazard - num_v
    pool = (['V'] * num_v) + (['W'] * num_w) + (['B'] * num_wall) + (['L'] * num_land)
    random.shuffle(pool) 

    for r in range(M):
        for c in range(N):
            coord = (r, c)
            if coord in unique_path:
                if coord in anchors:
                    grid[r, c] = 'A'
                elif coord in hazard_map:
                    grid[r, c] = hazard_map[coord]
                else:
                    grid[r, c] = 'L'
            else:
                grid[r, c] = pool.pop() 
    return grid, full_path

def visualize_grid(grid, path, filename=config.INITIAL_GRID_FILE):
    M, N = grid.shape
    fig, ax = plt.subplots(figsize=(8, 8))
    for r in range(M):
        for c in range(N):
            cell_type = grid[r][c]
            color = config.COLORS.get(cell_type, 'white')
            ax.add_patch(plt.Rectangle((c, r), 1, 1, 
                                        facecolor=color,
                                        edgecolor=color, 
                                        alpha=0.3, linewidth=2))
            ax.text(c+0.5, r+0.5, cell_type, va='center', ha='center')
            
    if path:
        path_x = [c+0.5 for r, c in path]
        path_y = [r+0.5 for r, c in path]
        ax.plot(path_x, path_y, color='black', linewidth=2, linestyle='--')
    
    ax.set_xlim(0, N)
    ax.set_ylim(M, 0)
    
    ax.set_xticks(np.arange(N)+0.5); ax.set_xticklabels(range(N))
    
    ax.set_yticks(np.arange(M)+0.5); ax.set_yticklabels(range(M))
    
    ax.grid(False)
    plt.title("Grid Environment (Initial State)")
    plt.savefig(filename, bbox_inches='tight', dpi=150)
    plt.close(fig) 

if __name__ == "__main__":
    generated_grid, path_coords = generate_grid()
    visualize_grid(generated_grid, path_coords)