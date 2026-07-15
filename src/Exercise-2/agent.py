# agent.py

import config

class OracleAgent:
    def __init__(self, start_pos=(0, 0)):
        self.pos = start_pos
        self.lives = config.MAX_LIVES
        self.turns = 0
        self.time = 0
        self.scan_counts = {} 

    def get_initial_belief(self):
        return {
            "LAVA": config.PRIOR_LAVA,
            "WATER": config.PRIOR_WATER,
            "SAFE": config.PRIOR_LAND,
            "WALL": config.PRIOR_WALL
        }

    def bayesian_update(self, current_belief, thermal_reading, seismic_reading):
        new_belief = {}
        evidence_sum = 0
        
        for terrain in ["LAVA", "WATER", "SAFE", "WALL"]:
            # P(Thermal | Terrain)
            p_t = config.CPT[terrain]["thermal"] if thermal_reading else (1 - config.CPT[terrain]["thermal"])
            # P(Seismic | Terrain)
            p_s = config.CPT[terrain]["seismic"] if seismic_reading else (1 - config.CPT[terrain]["seismic"])
            
            # Likelihood P(E|H) = P(T|H) * P(S|H)
            likelihood = p_t * p_s
            # Posterior numerator: P(E|H) * P(H)
            new_belief[terrain] = likelihood * current_belief[terrain]
            evidence_sum += new_belief[terrain]
            
        # Normalize probabilities so they sum to 1.0
        for terrain in new_belief:
            new_belief[terrain] /= evidence_sum
            
        return new_belief

    def calculate_hazard_risk(self, belief):
        return belief["LAVA"] + belief["WATER"]

    def move(self, new_pos, is_jump=False):
        self.pos = new_pos
        self.turns += config.COST_ACTION_TURN
        self.time += config.COST_JUMP_TIME if is_jump else config.COST_WALK_TIME

    def get_score(self):
        if self.lives <= 0:
            return 0
        return (self.turns + self.time) / self.lives