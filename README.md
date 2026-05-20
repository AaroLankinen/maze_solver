# Maze Solver

A Python-based maze generator and solver using `tkinter` for real-time visualization. This application demonstrates the use of randomized depth-first search for maze generation and a standard recursive depth-first search for solving.

## Features

- **Interactive Maze Generation**: Watch the maze being built using a randomized recursive backtracking algorithm.
- **Animated Solver**: Visualize the Depth-First Search (DFS) algorithm as it finds a path from the entrance to the exit.
- **Customizable Dimensions**: Use the GUI to specify any maze size between 1x1 and 20x20.
- **Dynamic Speed Control**: Adjust the animation speed on the fly using the integrated slider.
- **Grid-Based UI**: A clean interface with a control panel and a dedicated drawing canvas.

## Getting Started

### Prerequisites

- Python 3.x
- `tkinter` (usually bundled with Python)

### Running the Application

To start the GUI, run the `main.py` script:
```bash
python main.py
```

### Controls

1.  **Rows / Cols**: Enter integer values between 1 and 20 to set the grid size.
2.  **Speed Slider**: Adjust the slider to change the delay between animation steps.
3.  **Generate Maze**: Click this to build a new, random maze.
4.  **Solve Maze**: Once a maze is generated, click this to begin the solving process.

## Testing

The project includes a suite of unit tests for the core components (`Point`, `Line`, `Cell`, and `Maze`). You can run them using the following command:

```bash
python -m unittest tests.py
```