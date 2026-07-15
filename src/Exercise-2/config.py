# config.py

# Grid constraints
GRID_SIZE_M = 10  
GRID_SIZE_N = 10  

# Movement and Turn Costs
COST_WALK_TIME = 2  
COST_JUMP_TIME = 3  
COST_ACTION_TURN = 1  
COST_SCAN_TURN = 1    

# Agent Constraints
MAX_LIVES = 4         
MAX_SCANS_PER_CELL = 4 

# Probabilistic Priors 
PRIOR_LAVA = 0.24     
PRIOR_WATER = 0.24    
PRIOR_LAND = 0.16     
PRIOR_WALL = 0.36     

# Conditional Probability Table (CPT) 
# Format: P(Sensor=True | Terrain)
CPT = {
    "LAVA":  {"thermal": 0.85, "seismic": 0.60},
    "WATER": {"thermal": 0.01, "seismic": 0.85},
    "SAFE":  {"thermal": 0.10, "seismic": 0.05},
    "WALL":  {"thermal": 0.05, "seismic": 0.01}
}

RISK_TOLERANCE = 0.35