# config.py

# Grid Dimensions
ROWS = 10  
COLS = 10  # BOTH BETWEEN 8 and 10

# Agent Initial Lives
MAX_LIVES = 4

# Costs and Penalties
WALK_TIME = 2
JUMP_TIME = 3
TURN_UNIT_COST = 1
PENALTY_WALL_TURN = 1
PENALTY_HAZARD = 1

# Probabilities for Non-Path Cells
PROB_HAZARD = 0.5
PROB_LAND = 0.4
PROB_WALL = 0.1

# COLORS
COLORS = {
    'L': 'green',    # Land
    'V': 'red',      # Volcano
    'W': 'blue',     # Water
    'B': 'gray',     # Brick Wall
    'A': 'yellow'    # Anchor
}

# File names
PATH_PLOT_FILE = "ground_truth_trajectory.png"
INITIAL_GRID_FILE = "full_initial_grid.png"