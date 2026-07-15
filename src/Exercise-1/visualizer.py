# visualizer.py

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as patches
import config
import numpy as np
import os

def plot_agent_movement(grid, path_data, stats=None, filename="agent_optimal_path.png"):
    """Generates the static final image of the agent's path."""
    M = len(grid)
    N = len(grid[0])
    
    fig, ax = plt.subplots(figsize=(10, 8))
    fig.subplots_adjust(right=0.75) 
    
    for r in range(M):
        for c in range(N):
            cell_type = grid[r][c]
            color = config.COLORS.get(cell_type, 'white') if hasattr(config, 'COLORS') else 'white'
            ax.add_patch(patches.Rectangle((c, r), 1, 1, facecolor=color, edgecolor=color, alpha=0.3, linewidth=2))
            ax.text(c+0.5, r+0.5, cell_type, va='center', ha='center')
            
    ax.set_xlim(0, N)
    ax.set_ylim(M, 0)
    
    ax.set_xticks(np.arange(N)+0.5)
    ax.set_xticklabels(range(N))
    ax.set_yticks(np.arange(M)+0.5)
    ax.set_yticklabels(range(M))
    ax.grid(False)
    
    if stats:
        score, lives, time, turns = stats
        overlay_stats(ax, score, lives, time, turns)

    plt.title("AI Navigator: Agent Pathfinding (Static Final)")

    for frame in range(len(path_data) - 1):
        r1, c1, is_limping = path_data[frame]          
        r2, c2, is_damaged = path_data[frame+1]  
        
        x1, y1 = c1 + 0.5, r1 + 0.5
        x2, y2 = c2 + 0.5, r2 + 0.5
        
        dist = abs(r1 - r2) + abs(c1 - c2)
        is_jump = (dist == 2)
        
        arrow_color = 'purple' if is_jump else 'black'
        conn_style = "arc3,rad=0.3" if is_jump else "arc3,rad=0.0"
        line_style = 'dashed' if is_limping else 'solid'
        
        if is_damaged:
            arrow_color = 'red'
            
        arrow = patches.FancyArrowPatch(
            (x1, y1), (x2, y2),
            connectionstyle=conn_style,
            color=arrow_color,
            linestyle=line_style,
            linewidth=2,
            arrowstyle='-|>',
            mutation_scale=15,
            shrinkA=15, shrinkB=15
        )
        ax.add_patch(arrow)

    print(f"Saving static visualization to {filename}...")
    plt.savefig(filename, bbox_inches='tight', dpi=150)
    plt.close()


def animate_agent_movement(grid, path_data, stats=None, filename="simulation.gif"):
    """Generates the animated frame-by-frame GIF with real-time dynamic stats."""
    M = len(grid)
    N = len(grid[0])
    
    fig, ax = plt.subplots(figsize=(10, 8), dpi=150)
    fig.subplots_adjust(right=0.75)
    
    for r in range(M):
        for c in range(N):
            cell_type = grid[r][c]
            color = config.COLORS.get(cell_type, 'white') if hasattr(config, 'COLORS') else 'white'
            ax.add_patch(patches.Rectangle((c, r), 1, 1, facecolor=color, edgecolor=color, alpha=0.3, linewidth=2))
            ax.text(c+0.5, r+0.5, cell_type, va='center', ha='center')

    ax.set_xlim(0, N)
    ax.set_ylim(M, 0)
    
    ax.set_xticks(np.arange(N)+0.5)
    ax.set_xticklabels(range(N))
    ax.set_yticks(np.arange(M)+0.5)
    ax.set_yticklabels(range(M))
    ax.grid(False)
    
    plt.title("AI Navigator: Agent Pathfinding Simulation")

    stats_text_obj = ax.text(1.05, 0.95, "", transform=ax.transAxes, 
                             verticalalignment='top', fontsize=12,
                             bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8f9fa', edgecolor='black', alpha=0.8))

    def update(frame):
        if frame >= len(path_data) - 1:
            return []

        run_time, run_turns, run_lives = 0, 0, config.MAX_LIVES
        for i in range(frame + 1):
            tr1, tc1, _ = path_data[i]
            tr2, tc2, is_dmg = path_data[i+1]
            t_dist = abs(tr1 - tr2) + abs(tc1 - tc2)
            run_time += config.JUMP_TIME if t_dist == 2 else config.WALK_TIME
            run_turns += config.TURN_UNIT_COST
            if is_dmg: 
                run_lives -= config.PENALTY_HAZARD
        
        run_score = (run_time + run_turns) / run_lives if run_lives > 0 else 0
        
        stats_str = (f"--- STATS ---\n\n"
                     f"Score : {run_score:.2f}\n"
                     f"Lives : {run_lives}\n"
                     f"Time  : {run_time}\n"
                     f"Turns : {run_turns}")
        stats_text_obj.set_text(stats_str)

        r1, c1, is_limping = path_data[frame]          
        r2, c2, is_damaged = path_data[frame+1]  
        
        x1, y1 = c1 + 0.5, r1 + 0.5
        x2, y2 = c2 + 0.5, r2 + 0.5
        
        dist = abs(r1 - r2) + abs(c1 - c2)
        is_jump = (dist == 2)
        
        arrow_color = 'purple' if is_jump else 'black'
        conn_style = "arc3,rad=0.3" if is_jump else "arc3,rad=0.0"
        line_style = 'dashed' if is_limping else 'solid'
        
        if is_damaged:
            arrow_color = 'red'
            
        arrow = patches.FancyArrowPatch(
            (x1, y1), (x2, y2),
            connectionstyle=conn_style,
            color=arrow_color,
            linestyle=line_style,
            linewidth=2,
            arrowstyle='-|>',
            mutation_scale=15,
            shrinkA=15, shrinkB=15
        )
        patch = ax.add_patch(arrow)
        return [patch, stats_text_obj]

    print(f"Rendering animation to {filename} (this might take a few seconds)...")
    anim = animation.FuncAnimation(fig, update, frames=len(path_data)-1, interval=500, blit=False, repeat=False)
    anim.save(filename, writer='pillow', fps=2)
    print(f"Animation saved successfully to {filename}!")
    plt.close()


def overlay_stats(ax, score, lives, time, turns):
    """Adds the required dynamic text to the plot OUTSIDE the grid."""
    stats_text = (f"--- STATS ---\n\n"
                  f"Score : {score:.2f}\n"
                  f"Lives : {lives}\n"
                  f"Time  : {time}\n"
                  f"Turns : {turns}")
    ax.text(1.05, 0.95, stats_text, transform=ax.transAxes, 
            verticalalignment='top', fontsize=12, 
            bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8f9fa', edgecolor='black', alpha=0.8))


def save_all_iterations(grid, path_data, output_dir="iterations"):
    """Saves every single step of the agent's path as a separate .png file."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    M = len(grid)
    N = len(grid[0])
    
    for frame in range(len(path_data)):
        fig, ax = plt.subplots(figsize=(10, 8))
        fig.subplots_adjust(right=0.75) 
        
        for r in range(M):
            for c in range(N):
                cell_type = grid[r][c]
                color = config.COLORS.get(cell_type, 'white') if hasattr(config, 'COLORS') else 'white'
                ax.add_patch(patches.Rectangle((c, r), 1, 1, facecolor=color, edgecolor=color, alpha=0.3, linewidth=2))
                ax.text(c+0.5, r+0.5, cell_type, va='center', ha='center')

        ax.set_xlim(0, N)
        ax.set_ylim(M, 0)
        
        ax.set_xticks(np.arange(N)+0.5)
        ax.set_xticklabels(range(N))
        ax.set_yticks(np.arange(M)+0.5)
        ax.set_yticklabels(range(M))
        ax.grid(False)
        plt.title(f"AI Navigator: Pathfinding Iteration {frame}")
        
        run_time, run_turns, run_lives = 0, 0, config.MAX_LIVES
        
        for i in range(frame):
            r1, c1, is_limping = path_data[i]
            r2, c2, is_damaged = path_data[i+1]
            
            dist = abs(r1 - r2) + abs(c1 - c2)
            is_jump = (dist == 2)
            
            run_time += config.JUMP_TIME if is_jump else config.WALK_TIME
            run_turns += config.TURN_UNIT_COST
            if is_damaged: run_lives -= config.PENALTY_HAZARD
            
            arrow_color = 'purple' if is_jump else 'black'
            conn_style = "arc3,rad=0.3" if is_jump else "arc3,rad=0.0"
            line_style = 'dashed' if is_limping else 'solid'
            if is_damaged: arrow_color = 'red'
                
            arrow = patches.FancyArrowPatch(
                (c1+0.5, r1+0.5), (c2+0.5, r2+0.5), connectionstyle=conn_style,
                color=arrow_color, linestyle=line_style, linewidth=2, 
                arrowstyle='-|>', mutation_scale=15, shrinkA=15, shrinkB=15
            )
            ax.add_patch(arrow)

        run_score = (run_time + run_turns) / run_lives if run_lives > 0 else 0
        overlay_stats(ax, run_score, run_lives, run_time, run_turns)
        
        filename = os.path.join(output_dir, f"iteration_{frame:02d}.png")
        plt.savefig(filename, bbox_inches='tight', dpi=150)
        plt.close(fig) 
        
    print(f"Saved {len(path_data)} iteration images to the '{output_dir}/' folder.")