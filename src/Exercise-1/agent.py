# agent.py

import heapq
import config

class AStarAgent:
    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.move_offsets = [(-1, 0), (0, 1), (1, 0), (0, -1)]

    def get_cell_penalty(self, r, c):
        cell = self.grid[r][c]
        if cell in ['V', 'W']: 
            return config.PENALTY_HAZARD
        return 0

    def is_valid(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] != 'B'

    def get_heuristic(self, r, c, target_r, target_c):
        dist = abs(r - target_r) + abs(c - target_c)
        return dist // 2 

    def solve(self, start=(0, 0, False), end=None):
        if end is None:
            end = (self.rows - 1, self.cols - 1)

        start_lives = config.MAX_LIVES 
        
        initial_h = self.get_heuristic(start[0], start[1], end[0], end[1])

        # Priority Queue: (f_score, turn_cost, time_cost, r, c, lives, path_history)
        pq = [(initial_h, 0, 0, start[0], start[1], start_lives, [start])]

        # visited stores (r, c, lives) : min_turn_cost
        visited = {}
        best_paths = []
        min_turns_to_goal = float('inf')

        while pq:
            f_score, turn_cost, time_cost, r, c, lives, path = heapq.heappop(pq)

            if turn_cost > min_turns_to_goal:
                break 

            if (r, c) == end:
                min_turns_to_goal = turn_cost 
                best_paths.append((turn_cost, time_cost, lives, path))
                continue

            state = (r, c, lives)
            if state in visited and visited[state] <= turn_cost:
                continue
            visited[state] = turn_cost

            for (dr, dc) in self.move_offsets:
                new_turn_cost = turn_cost + config.TURN_UNIT_COST

                # POSSIBILITY 1: WALK
                nr, nc = r + dr, c + dc
                if self.is_valid(nr, nc):
                    penalty = self.get_cell_penalty(nr, nc)
                    if lives - penalty > 0:
                        new_time_cost = time_cost + config.WALK_TIME
                        new_lives = lives - penalty
                        h = self.get_heuristic(nr, nc, end[0], end[1])
                        new_f_score = new_turn_cost + h
                        heapq.heappush(pq, (new_f_score, new_turn_cost, new_time_cost, nr, nc, new_lives, path + [(nr, nc, penalty > 0)]))

                # POSSIBILITY 2: JUMP
                jr, jc = r + 2*dr, c + 2*dc
                mid_r, mid_c = r + dr, c + dc
                if self.is_valid(jr, jc) and self.grid[mid_r][mid_c] != 'B':
                    penalty = self.get_cell_penalty(jr, jc)
                    if lives - penalty > 0:
                        new_time_cost = time_cost + config.JUMP_TIME
                        new_lives = lives - penalty
                        h = self.get_heuristic(jr, jc, end[0], end[1])
                        new_f_score = new_turn_cost + h
                        heapq.heappush(pq, (new_f_score, new_turn_cost, new_time_cost, jr, jc, new_lives, path + [(jr, jc, penalty > 0)]))

        if not best_paths:
            return None, float('inf'), 0, 0 

        highest_score = -1
        lowest_time_tiebreaker = float('inf')  
        final_optimal_path = None

        for turns, time, lives, p in best_paths:
            score = (turns + time) / lives

            if score > highest_score or (score == highest_score and time < lowest_time_tiebreaker):
                highest_score = score
                lowest_time_tiebreaker = time 
                final_optimal_path = (p, time, turns, lives)

        return final_optimal_path[0], final_optimal_path[1], final_optimal_path[2], final_optimal_path[3]