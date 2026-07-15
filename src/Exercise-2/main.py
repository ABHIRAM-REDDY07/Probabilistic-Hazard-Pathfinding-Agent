# main.py

from grid_gen import generate_grid, sense
import agent_logic as ag
from visualizer import draw_world
import imageio.v2 as imageio
import os, glob
from agent import OracleAgent
import config
import sys
import subprocess

if __name__ == "__main__":

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RUN_DIR = os.path.join(BASE_DIR, "simulation")
    FRAME_DIR = os.path.join(RUN_DIR, "frames")

    os.makedirs(FRAME_DIR, exist_ok=True)

    for f in glob.glob(os.path.join(FRAME_DIR, "frame_*.png")):
        os.remove(f)

    gif_path = os.path.join(RUN_DIR, "simulation.gif")
    if os.path.exists(gif_path):
        os.remove(gif_path)

    print(f"\nSaving simulation to: {RUN_DIR} (overwrite mode)\n")

    bayes_agent = OracleAgent()

    rows = config.GRID_SIZE_M
    cols = config.GRID_SIZE_N
    grid = generate_grid(rows, cols)

    belief_grid = {}
    for i in range(rows):
        for j in range(cols):
            belief_grid[(i, j)] = bayes_agent.get_initial_belief().copy()

    def get_belief(cell):
        b = belief_grid[cell]
        return b["LAVA"], b["WATER"], b["SAFE"], b["WALL"]

    def get_hazard(cell):
        return bayes_agent.calculate_hazard_risk(belief_grid[cell])

    ag.get_belief = get_belief
    ag.get_hazard = get_hazard

    ag.initialize_agent(rows, cols)
    goal = (rows - 1, cols - 1)

    step = 0
    frames = []

    while True:

        if ag.lives <= 0:
            print("\nAgent died.")
            break

        if tuple(ag.agent_pos) == goal:
            print("\nGoal reached!")
            break

        step += 1

        print(f"\n--- STEP {step} ---")
        print(f"Position: {tuple(ag.agent_pos)} | Lives: {ag.lives}")

        next_cell, move_type = ag.astar_next_move(rows, cols)

        if next_cell is None:
            print("No valid moves.")
            break

        lava, water, land, wall = get_belief(next_cell)
        risk = lava + water

        print(f"Target: {next_cell} via {move_type}")
        print(f"Risk: {risk:.2f}")

        uncertain = max(lava, water, land, wall) < 0.6
        medium_risk = 0.35 < risk < 0.7

        if (
            ag.scan_count[next_cell] < config.MAX_SCANS_PER_CELL
            and uncertain
            and medium_risk
        ):

            print("Action: SCAN")

            x, y = next_cell
            true_type = grid[x][y]
            T, S = sense(true_type)

            belief_grid[next_cell] = bayes_agent.bayesian_update(
                belief_grid[next_cell], T, S
            )

            ag.scan_history[next_cell] = (T, S)
            ag.last_scanned_cell = next_cell
            ag.scan_count[next_cell] += 1

            if ag.scan_count[next_cell] >= config.MAX_SCANS_PER_CELL:
                ag.blocked_cells.add(next_cell)
                print("Scan limit reached — cell blocked:", next_cell)

            bayes_agent.turns += 1
            print(f"Sensor → T:{T} S:{S}")

        else:

            print(f"Action: MOVE {move_type}")

            ag.move_to(next_cell, grid, move_type)

            is_jump = (move_type == "JUMP")
            bayes_agent.move(next_cell, is_jump)
            bayes_agent.lives = ag.lives

            x, y = ag.agent_pos
            if grid[x][y] in ["LAVA", "WATER"]:
                belief_grid[(x, y)] = {
                    "LAVA": 1.0 if grid[x][y] == "LAVA" else 0.0,
                    "WATER": 1.0 if grid[x][y] == "WATER" else 0.0,
                    "SAFE": 0.0,
                    "WALL": 0.0
                }
        
        frame_path = os.path.join(FRAME_DIR, f"frame_{step:03d}.png")

        draw_world(
            grid,
            ag.agent_pos,
            belief_grid,
            ag.damage_cells,
            ag.scan_history,
            ag.blocked_cells,
            ag.move_history,
            ag.last_scanned_cell,
            score=bayes_agent.get_score(),
            game_over=(ag.lives <= 0 or tuple(ag.agent_pos) == goal),
            save_path=frame_path
        )

        frames.append(imageio.imread(frame_path))

        print(f"Current Score: {bayes_agent.get_score():.2f}")
    
    final_frame_path = os.path.join(FRAME_DIR, "frame_final.png")

    draw_world(
        grid,
        ag.agent_pos,
        belief_grid,
        ag.damage_cells,
        ag.scan_history,
        ag.blocked_cells,
        ag.move_history,
        ag.last_scanned_cell,
        score=bayes_agent.get_score(),
        game_over=True,
        save_path=final_frame_path
    )

    frames.append(imageio.imread(final_frame_path))

    print("\n===== SIMULATION COMPLETE =====")
    print("Final Position:", ag.agent_pos)
    print("Lives Left:", ag.lives)
    print("Final Score:", bayes_agent.get_score())
    
    if frames:
        imageio.mimsave(gif_path, frames, duration=0.35)

    else:
        print("No frames generated. GIF not created.")