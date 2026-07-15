# Probabilistic Hazard-Pathfinding Agent

![Python](https://img.shields.io/badge/python-3.10-blue?logo=python&logoColor=white)
![A*](https://img.shields.io/badge/search-A*-orange)
![Bayesian Inference](https://img.shields.io/badge/inference-Bayesian-9cf)

Two autonomous grid-navigation agents that reach a goal cell through a hazard-filled environment while managing a limited life budget — one with full visibility of the map, one that has to infer hazard locations from noisy sensors.

<p align="center">
  <img src="results/Exercise-1/simulation-1/agent_optimal_path.gif" width="45%" alt="A* agent navigating a hazard grid" />
  <img src="results/Exercise-2/simulation-1/simulation.gif" width="45%" alt="Bayesian agent navigating with belief updates" />
</p>

## Contents

- [Overview](#overview)
- [Highlights](#highlights)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Usage](#usage)
- [Results](#results)
- [Tech Stack](#tech-stack)

## Overview

The environment is an 8×8–10×10 grid seeded with two hazard types (volcano, water — each costing one life on contact) and impassable brick walls. An agent starts at `(0,0)` and must reach `(M-1, N-1)`, choosing between single-step walks and two-cell jumps, while minimizing a combined turn/time cost and maximizing lives preserved.

Two agents solve this under different information constraints:

- **Deterministic Agent (`Exercise-1`)** — Full observability. Uses A* search with a Manhattan-distance heuristic to plan an optimal route, weighing walking vs. jumping and routing around or leaping over hazards to minimize cost while avoiding damage.
- **Probabilistic Agent (`Exercise-2`)** — Partial observability. The agent cannot see the grid directly; it maintains a Bayesian belief distribution per cell and queries noisy thermal/seismic sensors to update posteriors via a conditional probability table before deciding whether to scan, walk, jump, or accept risk.

## Highlights

- Custom grid generator that produces a unique, non-deterministic ground-truth hazard layout on every run (not a fixed or symmetric pattern)
- A* search with a scoring function `(turns + time) / lives_remaining` balancing speed against survivability
- Bayesian sensor fusion: posterior belief per cell updated from independent thermal/seismic likelihoods against a defined CPT
- Risk-gated decision policy — the probabilistic agent only spends a scan when uncertainty and estimated risk both cross a threshold, capped at a max scans/cell before a cell is marked blocked
- Dual-panel visualization (belief map vs. ground truth) with per-step arrows distinguishing walk/jump/damage, animated to GIF

## Project Structure

```
src/
├── Exercise-1/            # Deterministic A* agent
│   ├── agent.py           # A* search + scoring logic
│   ├── grid_gen.py        # Ground-truth grid & hazard generation
│   ├── visualizer.py      # Static + animated path rendering
│   ├── config.py          # Costs, penalties, grid size, colors
│   └── main.py            # Orchestration entry point
└── Exercise-2/            # Probabilistic Bayesian agent
    ├── agent.py            # Oracle agent driving the simulation loop
    ├── agent_logic.py       # Movement/scan decision policy
    ├── grid_gen.py          # Grid generation + noisy sensor readings
    ├── visualizer.py        # Dual-panel belief vs. ground-truth renderer
    ├── config.py            # Costs, priors, CPT, risk tolerance
    └── main.py               # Simulation loop + GIF export

results/                  # Sample outputs from executed runs
├── Exercise-1/simulation-1/, simulation-2/
└── Exercise-2/simulation-1/, simulation-2/

docs/
└── problem-statement.pdf  # Original assignment brief
```

## Setup

```bash
conda env create -f config.yml
conda activate probabilistic-hazard-pathfinding-agent
```

## Usage

**Deterministic agent:**
```bash
python src/Exercise-1/main.py
```
Prints the generated grid to the terminal and saves the ground-truth trajectory, initial grid, per-iteration frames, a final annotated path image, and an animated GIF.

**Probabilistic agent:**
```bash
python src/Exercise-2/main.py
```
Runs the belief-update simulation loop step by step, printing sensor readings and score to the terminal, and saves a dual-panel (belief map vs. ground truth) `simulation.gif`.

## Results

Walk costs 2 time units, jump costs 3 time units, every action costs 1 turn unit, and both agents are scored by `(turns + time) / lives_remaining` — lower is more efficient, and a run that costs a life is 0 by convention. Numbers below are pulled directly from recorded runs in [`results/`](results):

| Agent | Run | Outcome | Turns | Time | Lives Left | Score |
|---|---|---|---|---|---|---|
| Deterministic (A*) | [simulation-1](results/Exercise-1/simulation-1) | Goal reached | 10 | 28 | 1 / 4 | 38.00 |
| Deterministic (A*) | [simulation-2](results/Exercise-1/simulation-2) | Goal reached | 10 | 28 | 1 / 4 | 38.00 |
| Probabilistic (Bayesian) | [simulation-1](results/Exercise-2/simulation-1) | Goal reached | — | — | 4 / 4 | 17.25 |
| Probabilistic (Bayesian) | [simulation-2](results/Exercise-2/simulation-2) | **Agent died** | — | — | 0 / 4 | 0.00 |

**Deterministic agent:** with full visibility, A* consistently finds routes that jump over isolated hazards and route around dense hazard clusters, converging on the same cost profile across independently generated grids.

**Probabilistic agent:** under partial observability, the agent's outcome is genuinely at risk — simulation-1 above reached the goal at full health by scanning before every uncertain, medium-risk move; simulation-2 shows the failure mode, where the agent moved onto a cell it had assessed as high-risk (71%) without a low-risk alternative and lost its last life. Both runs are included to show the policy under both outcomes, not just the favorable one.

## Tech Stack

Python 3.10 · NumPy · Matplotlib · Pillow · imageio
