# viaualizer.py

import matplotlib.pyplot as plt
import matplotlib.patches as patches

def draw_world(grid,
               agent_pos,
               belief_grid,
               damage_cells,
               scan_history,
               blocked_cells,
               move_history,
               last_scanned_cell=None,
               score=None,
               game_over=False,
               save_path=None):

    rows = len(grid)
    cols = len(grid[0])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # LEFT PANEL — BELIEF MAP
    ax1.set_title("Belief Map (Agent Perspective)")

    for i in range(rows):
        for j in range(cols):

            belief = belief_grid[(i, j)]
            p_volcano = belief["LAVA"]
            p_water = belief["WATER"]
            p_land = belief["SAFE"]
            p_wall = belief["WALL"]

            if p_volcano > 0.4:
                color = "red"
            elif p_water > 0.4:
                color = "blue"
            elif p_land > 0.5:
                color = "green"
            else:
                color = "gray"

            rect = patches.Rectangle(
                (j, rows - i - 1),
                1, 1,
                facecolor=color,
                edgecolor="black"
            )
            ax1.add_patch(rect)

            hazard = p_volcano + p_water
            ax1.text(
                j + 0.5,
                rows - i - 1 + 0.75,
                f"{hazard*100:.0f}%",
                ha='center',
                va='center',
                fontsize=7,
                color="white" if color in ["red", "blue"] else "black"
            )

            if last_scanned_cell == (i, j):

                border = patches.Rectangle(
                    (j, rows - i - 1),
                    1, 1,
                    fill=False,
                    edgecolor="yellow",
                    linewidth=3
                )
                ax1.add_patch(border)

                if scan_history.get((i, j)) is not None:
                    T, S = scan_history[(i, j)]
                    ax1.text(
                        j + 0.5,
                        rows - i - 1 + 0.35,
                        f"T:{T}  S:{S}",
                        ha='center',
                        va='center',
                        fontsize=8,
                        fontweight="bold",
                        color="black"
                    )

            if (i, j) in damage_cells:
                ax1.text(
                    j + 0.5,
                    rows - i - 1 + 0.5,
                    "✗",
                    ha='center',
                    va='center',
                    fontsize=18,
                    fontweight="bold",
                    color="darkred"
                )

    # RIGHT PANEL — GROUND TRUTH
    ax2.set_title("Ground Truth")

    for i in range(rows):
        for j in range(cols):

            cell = grid[i][j]

            if cell == "LAVA":
                color = "red"
                label = "V"
            elif cell == "WATER":
                color = "blue"
                label = "W"
            elif cell == "LAND":
                color = "green"
                label = "L"
            else:
                color = "gray"
                label = "B"

            rect = patches.Rectangle(
                (j, rows - i - 1),
                1, 1,
                facecolor=color,
                edgecolor="black"
            )
            ax2.add_patch(rect)

            ax2.text(
                j + 0.5,
                rows - i - 1 + 0.5,
                label,
                ha='center',
                va='center',
                fontsize=10,
                color="white" if color in ["red", "blue"] else "black"
            )

            if (i, j) in damage_cells:
                ax2.text(
                    j + 0.5,
                    rows - i - 1 + 0.5,
                    "✗",
                    ha='center',
                    va='center',
                    fontsize=18,
                    fontweight="bold",
                    color="darkred"
                )

    # PATH ARROWS
    def draw_arrows(ax):

        dotted_next = False

        for k in range(1, len(move_history)):

            x1, y1, _ = move_history[k - 1]
            x2, y2, move_type = move_history[k]

            start_x = y1 + 0.5
            start_y = rows - x1 - 1 + 0.5
            end_x = y2 + 0.5
            end_y = rows - x2 - 1 + 0.5

            dx = end_x - start_x
            dy = end_y - start_y

            is_damage = (x2, y2) in damage_cells

            if is_damage:
                color = "darkred"
            elif move_type == "WALK":
                color = "black"
            else:
                color = "purple"

            linestyle = ":" if dotted_next else "-"

            if move_type == "WALK":
                ax.arrow(
                    start_x,
                    start_y,
                    dx * 0.8,
                    dy * 0.8,
                    head_width=0.15,
                    length_includes_head=True,
                    color=color,
                    linestyle=linestyle
                )

            else:
                ax.annotate(
                    "",
                    xy=(end_x, end_y),
                    xytext=(start_x, start_y),
                    arrowprops=dict(
                        arrowstyle="->",
                        color=color,
                        lw=2,
                        linestyle=linestyle,
                        connectionstyle="arc3,rad=0.35"
                    )
                )

            dotted_next = is_damage

    draw_arrows(ax1)
    draw_arrows(ax2)

    ax1.plot(
        agent_pos[1] + 0.5,
        rows - agent_pos[0] - 1 + 0.5,
        marker='o',
        markersize=8,
        color='black'
    )

    ax2.plot(
        agent_pos[1] + 0.5,
        rows - agent_pos[0] - 1 + 0.5,
        marker='o',
        markersize=8,
        color='black'
    )

    # FINAL SCORE
    if game_over and score is not None:
        fig.suptitle(
            f"FINAL SCORE: {score:.2f}",
            fontsize=16,
            fontweight='bold'
        )

    # CLEAN AXES
    for ax in (ax1, ax2):
        ax.set_xlim(0, cols)
        ax.set_ylim(0, rows)
        ax.set_xticks([])
        ax.set_yticks([])

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)

    plt.close(fig)