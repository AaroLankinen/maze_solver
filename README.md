--- /dev/null
+++ b/home/aarol/workspace/maze_solver/README.md
@@ -0,0 +1,38 @@
+# Maze Solver
+
+A Python-based maze generator and solver using `tkinter` for visualization.
+
+## Features
+- **Customizable Size**: Generate mazes of various dimensions (up to 20x20).
+- **Animated Generation**: Watch the maze being built using a recursive backtracking algorithm.
+- **Animated Solving**: See the Depth-First Search (DFS) algorithm find a path through the maze.
+- **Adjustable Speed**: Control the animation speed using a slider in the GUI.
+
+## Usage
+
+### Prerequisites
+- Python 3.x
+- Tkinter (standard library)
+
+### Running the Application
+To start the application, run the `main.py` file:
+```bash
+python main.py
+```
+
+### Controls
+1. **Rows / Cols**: Enter the desired dimensions (1-20).
+2. **Speed Slider**: Move to adjust how fast the generation and solving animations run.
+3. **Generate Maze**: Click to create a new random maze.
+4. **Solve Maze**: Click to start the solving process after a maze is generated.
+
+## Technical Details
+- **Maze Generation**: Uses a randomized version of the recursive backtracking algorithm (DFS).
+- **Maze Solving**: Implements a standard recursive Depth-First Search to find a path from the entrance (top-left) to the exit (bottom-right).
+- **Graphics**: Directly manages `tkinter.Canvas` objects for efficient and flicker-free animation.
+
+## Testing
+Unit tests for the core components are available in `tests.py`. Run them using:
+```bash
+python -m unittest tests.py
+```
