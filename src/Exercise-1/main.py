# main.py

import os
import config
import grid_gen
import visualizer
from agent import AStarAgent

def main():
    print("\nExercise 1 Start")
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    OUT_DIR = os.path.join(BASE_DIR, "output_images")
    os.makedirs(OUT_DIR, exist_ok=True) 
    
    # 9.1: Generate Grid
    grid, ground_truth_trajectory = grid_gen.generate_grid()
    
    # 9.2: Print the cell IDs, plot the ground-truth trajectory, and save it
    print("\nPrinting Grid Cell IDs (Row, Col):")
    for r in range(config.ROWS):
        print(" ".join([f"({r},{c})".ljust(7) for c in range(config.COLS)]))
        
    gt_filename = os.path.join(OUT_DIR, config.PATH_PLOT_FILE)
    grid_gen.visualize_grid(grid, ground_truth_trajectory, filename=gt_filename)

    grid[grid == 'A'] = 'L'
    
    # 9.3: Print full initial grid on terminal and save it
    print("\nPrinting Initial Grid Layout:")
    for row in grid:
        print(" ".join(row))
        
    init_filename = os.path.join(OUT_DIR, config.INITIAL_GRID_FILE)
    print(f"\nSaving full initial grid to {init_filename}...")
    grid_gen.visualize_grid(grid, [], filename=init_filename)


    # 9.4: Run the agenting search for the optimal path
    agent = AStarAgent(grid)
    optimal_path, total_time, total_turn, remaining_lives = agent.solve(
        start=(0, 0, False), 
        end=(config.ROWS-1, config.COLS-1)
    )

    if optimal_path:
        print("\n[Success] Optimal Path Found!")
        
        score = (total_turn + total_time) / remaining_lives
        agent_stats = (score, remaining_lives, total_time, total_turn)
        
        print("-" * 30)
        print(f"Total Turn Units : {total_turn}")
        print(f"Total Time Units : {total_time}")
        print(f"Lives Remaining  : {remaining_lives}/{config.MAX_LIVES}")
        print(f"Calculated Score : {score:.2f}")
        print("-" * 30)
        
        # 9.5: Render visualization, update values on screen, save all iterations        
        iter_dir = os.path.join(OUT_DIR, "iterations")
        visualizer.save_all_iterations(grid, optimal_path, output_dir=iter_dir)
        
        final_filename = os.path.join(OUT_DIR, "agent_optimal_path.png")
        visualizer.plot_agent_movement(grid, optimal_path, stats=agent_stats, filename=final_filename)

        final_filename = os.path.join(OUT_DIR, "agent_optimal_path.gif")
        visualizer.animate_agent_movement(grid, optimal_path, stats=agent_stats, filename=final_filename)
        
    else:
        print("\n[Failure] Agent could not find a safe path to the goal.")

    print("\nRun Complete")

if __name__ == "__main__":
    main()