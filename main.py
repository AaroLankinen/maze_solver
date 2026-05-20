import tkinter as tk
from tkinter import Tk, BOTH, Canvas, DISABLED, NORMAL
import random
import time

class Window(Tk):
    """
    Main application window class.
    Manages the GUI elements including the control panel, animation speed,
    and the drawing canvas.
    """
    def __init__(self, width, height):
        super().__init__()
        self.title("Maze Solver")
        self.geometry(f"{width}x{height}")
        self.resizable(True, True) # Allow resizing for better layout management

        # Frame for controls
        self.control_frame = tk.Frame(self)
        self.control_frame.pack(side=tk.TOP, fill=tk.X, pady=5)

        # Maze size input
        tk.Label(self.control_frame, text="Rows:").pack(side=tk.LEFT, padx=5)
        self.row_entry = tk.Entry(self.control_frame, width=5)
        self.row_entry.insert(0, "10") # Default value
        self.row_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(self.control_frame, text="Cols:").pack(side=tk.LEFT, padx=5)
        self.col_entry = tk.Entry(self.control_frame, width=5)
        self.col_entry.insert(0, "10") # Default value
        self.col_entry.pack(side=tk.LEFT, padx=5)

        # Animation speed slider
        tk.Label(self.control_frame, text="Speed:").pack(side=tk.LEFT, padx=5)
        self.speed_slider = tk.Scale(self.control_frame, from_=0, to=100, orient=tk.HORIZONTAL)
        self.speed_slider.set(50) # Default speed
        self.speed_slider.pack(side=tk.LEFT, padx=5)

        # Buttons
        self.generate_button = tk.Button(self.control_frame, text="Generate Maze", command=self._generate_maze_button_click)
        self.generate_button.pack(side=tk.LEFT, padx=10)

        self.solve_button = tk.Button(self.control_frame, text="Solve Maze", command=self._solve_maze_button_click, state=DISABLED)
        self.solve_button.pack(side=tk.LEFT, padx=10)

        # Message label
        self.message_label = tk.Label(self.control_frame, text="")
        self.message_label.pack(side=tk.LEFT, padx=10)

        # Canvas for drawing the maze
        # Initial canvas height is a guess, it will adjust dynamically
        self.canvas = Canvas(self, width=width, height=height - 50, bg="white")
        self.canvas.pack(fill=BOTH, expand=True)
        self.running = False
        self.protocol("WM_DELETE_WINDOW", self.close)

        self.maze = None
        self.cell_size = 50 # Fixed cell size for now

    def _update_canvas_size(self):
        """Dynamically adjusts the canvas height based on the control_frame's actual height."""
        # Dynamically adjust canvas height based on control_frame's actual height
        self.update_idletasks() # Ensure widgets are rendered to get correct height
        control_frame_height = self.control_frame.winfo_height()
        self.canvas.config(height=self.winfo_height() - control_frame_height - 10)

    def get_delay(self):
        """Returns a delay in seconds based on the speed slider setting."""
        speed = self.speed_slider.get()
        # Scale 0-100 to 0.1s - 0.0s delay
        return (100 - speed) / 1000.0


    def redraw(self):
        pass

    def wait_for_close(self):
        """Main loop that keeps the window open until closed by the user."""
        self.running = True
        while self.running:
            try:
                self.update_idletasks()
                self.update()
            except tk.TclError: # Handle window closing during update
                break

    def close(self):
        """Handles closing the window and stopping the main loop."""
        self.running = False
        self.destroy()    

    def create_line_on_canvas(self, start, end, fill="black", width=2):
        """Creates a new line on the canvas and returns its ID."""
        return self.canvas.create_line(start.x, start.y, end.x, end.y, fill=fill, width=width)

    def update_line_on_canvas(self, item_id, start, end, fill="black", width=2):
        """Updates an existing line on the canvas."""
        self.canvas.coords(item_id, start.x, start.y, end.x, end.y)
        self.canvas.itemconfigure(item_id, fill=fill, width=width)

    def delete_item_on_canvas(self, item_id):
        """Deletes a specific item from the canvas."""
        if item_id is not None:
            self.canvas.delete(item_id)

    def _generate_maze_button_click(self):
        """Handler for the 'Generate Maze' button click."""
        try:
            rows = int(self.row_entry.get())
            cols = int(self.col_entry.get())
            if not (1 <= rows <= 20 and 1 <= cols <= 20): # Limit maze size for performance/display
                self.message_label.config(text="Rows and Cols must be between 1 and 20", fg="red")
                return
        except ValueError:
            self.message_label.config(text="Invalid input for rows or columns", fg="red")
            return

        self.message_label.config(text="Generating maze...", fg="blue")
        self.canvas.delete("all") # Clear previous maze
        self.solve_button.config(state=DISABLED)
        self.generate_button.config(state=DISABLED)
        self._update_canvas_size() # Adjust canvas size before drawing
        self.update_idletasks()
        self.update()

        self.maze = Maze(self, self.cell_size)
        self.maze.generate_maze(rows, cols)
        self.message_label.config(text="Maze generated!", fg="green")
        self.solve_button.config(state=NORMAL)
        self.generate_button.config(state=NORMAL)
        self.update_idletasks()
        self.update()

    def _solve_maze_button_click(self):
        """Handler for the 'Solve Maze' button click."""
        if self.maze is None:
            self.message_label.config(text="Generate a maze first!", fg="red")
            return

        self.message_label.config(text="Solving maze...", fg="blue")
        self.solve_button.config(state=DISABLED)
        self.generate_button.config(state=DISABLED)
        self.update_idletasks()
        self.update()

        if self.maze.solve_dfs():
            self.message_label.config(text="Maze solved!", fg="green")
        else:
            self.message_label.config(text="No solution found!", fg="red")
        
        self.solve_button.config(state=NORMAL)
        self.generate_button.config(state=NORMAL)
        self.update_idletasks()
        self.update()

class Point:
    """Represents a point in 2D space."""
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    """Represents a line between two points."""
    def __init__(self, start, end):
        self.start = start
        self.end = end

    # The Line class is less critical with this approach as Cells directly manage canvas items. Its draw method is no longer directly called by Cell.
    def draw(self, window_canvas):
        window_canvas.create_line(self.start.x, self.start.y, self.end.x, self.end.y)

class Cell:
    """
    Represents a single cell in the maze grid.
    Handles its own wall properties and knows how to draw itself and its
    connections on the parent window's canvas.
    """
    def __init__(self, window, x, y, size, col, row): # Added col, row
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.__size = size
        self.__window = window # Reference to the Window instance
        self._move_line_id = None
        
        # Store canvas item IDs for each wall
        self._wall_item_ids = {
            "left": None,
            "right": None,
            "top": None,
            "bottom": None
        }
        self.__x = x
        self.__y = y
        self.__col = col # Store grid column
        self.__row = row # Store grid row
        self.visited = False

    def draw(self):
        """Draws the active walls of the cell on the canvas."""
        x1 = self.__x
        y1 = self.__y
        x2 = self.__x + self.__size
        y2 = self.__y + self.__size

        wall_color = "black"

        # Left wall
        if self.has_left_wall:
            if self._wall_item_ids["left"] is None:
                self._wall_item_ids["left"] = self.__window.create_line_on_canvas(Point(x1, y1), Point(x1, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["left"], Point(x1, y1), Point(x1, y2), fill=wall_color)
        else:
            if self._wall_item_ids["left"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["left"])

        # Right wall
        if self.has_right_wall:
            if self._wall_item_ids["right"] is None:
                self._wall_item_ids["right"] = self.__window.create_line_on_canvas(Point(x2, y1), Point(x2, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["right"], Point(x2, y1), Point(x2, y2), fill=wall_color)
        else:
            if self._wall_item_ids["right"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["right"])

        # Top wall
        if self.has_top_wall:
            if self._wall_item_ids["top"] is None:
                self._wall_item_ids["top"] = self.__window.create_line_on_canvas(Point(x1, y1), Point(x2, y1), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["top"], Point(x1, y1), Point(x2, y1), fill=wall_color)
        else:
            if self._wall_item_ids["top"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["top"])

        # Bottom wall
        if self.has_bottom_wall:
            if self._wall_item_ids["bottom"] is None:
                self._wall_item_ids["bottom"] = self.__window.create_line_on_canvas(Point(x1, y2), Point(x2, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["bottom"], Point(x1, y2), Point(x2, y2), fill=wall_color)
        else:
            if self._wall_item_ids["bottom"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["bottom"])
    

    def draw_move(self, to_cell, undo=False):
        """Draws a path line from this cell to another cell."""
        x1 = self.__x + self.__size // 2
        y1 = self.__y + self.__size // 2
        x2 = to_cell.__x + to_cell.__size // 2
        y2 = to_cell.__y + to_cell.__size // 2

        move_color = "red" if not undo else "lightgray"

        if self._move_line_id is None:
            self._move_line_id = self.__window.create_line_on_canvas(
                Point(x1, y1), Point(x2, y2), fill=move_color
            )
        else:
            self.__window.update_line_on_canvas(
                self._move_line_id, Point(x1, y1), Point(x2, y2), fill=move_color
            )

    def clear_move(self):
        """Deletes the move line associated with this cell."""
        if self._move_line_id is not None:
            self.__window.delete_item_on_canvas(self._move_line_id)
            self._move_line_id = None


class Maze:
    """
    Represents the maze grid.
    Responsible for generating the maze layout and finding a solution path.
    """
    def __init__(self, window, cell_size, seed=None):
        self.__window = window
        self.__cell_size = cell_size
        self.__seed = seed
        self.__cells = []
        self.__rows = 0
        self.__cols = 0

    def generate_maze(self, rows, cols):
        """Generates a new random maze of the specified dimensions."""
        self.__rows = rows
        self.__cols = cols
        if self.__seed is not None:
            random.seed(self.__seed)
        self.__cells = [[Cell(self.__window, col * self.__cell_size, row * self.__cell_size, self.__cell_size, col, row) for col in range(cols)] for row in range(rows)]
        
        # Draw initial grid (all walls)
        for row_idx in range(self.__rows):
            for col_idx in range(self.__cols):
                self.__cells[row_idx][col_idx].draw()
        self.__window.update_idletasks()
        self.__window.update()
        time.sleep(0.1) # Small delay to show initial grid

        self._break_entrance_and_exit()
        self._break_walls_r(0, 0)
        self._reset_cells_visited()

    def _break_entrance_and_exit(self):
        """Removes the boundary walls for the start and end points of the maze."""
        self.__cells[0][0].has_top_wall = False
        self.__cells[0][0].draw()
        self.__window.update_idletasks()
        self.__window.update()
        time.sleep(0.05)

        self.__cells[self.__rows - 1][self.__cols - 1].has_bottom_wall = False
        self.__cells[self.__rows - 1][self.__cols - 1].draw()
        self.__window.update_idletasks()
        self.__window.update()
        time.sleep(0.05)

    def _break_walls_r(self, i, j):
        """Recursive backtracking algorithm for maze generation."""
        self.__cells[i][j].visited = True
        while True:
            to_visit = []
            if j > 0 and not self.__cells[i][j - 1].visited:
                to_visit.append((i, j - 1, "left"))
            if j < self.__cols - 1 and not self.__cells[i][j + 1].visited:
                to_visit.append((i, j + 1, "right"))
            if i > 0 and not self.__cells[i - 1][j].visited:
                to_visit.append((i - 1, j, "up"))
            if i < self.__rows - 1 and not self.__cells[i + 1][j].visited:
                to_visit.append((i + 1, j, "down"))

            # Animate current cell being visited
            center_x = self.__cells[i][j]._Cell__x + self.__cell_size // 2
            center_y = self.__cells[i][j]._Cell__y + self.__cell_size // 2
            visited_marker = self.__window.canvas.create_oval(
                center_x - 5, center_y - 5, center_x + 5, center_y + 5, fill="blue", outline="blue"
            )
            self.__window.update_idletasks()
            self.__window.update()
            time.sleep(self.__window.get_delay()) # Short delay for cell visit animation

            if not to_visit:
                self.__cells[i][j].draw()
                return

            next_i, next_j, direction = to_visit[random.randrange(len(to_visit))]
            if direction == "left":
                self.__cells[i][j].has_left_wall = False
                self.__cells[next_i][next_j].has_right_wall = False
            elif direction == "right":
                self.__cells[i][j].has_right_wall = False
                self.__cells[next_i][next_j].has_left_wall = False
            elif direction == "up":
                self.__cells[i][j].has_top_wall = False
                self.__cells[next_i][next_j].has_bottom_wall = False
            elif direction == "down":
                self.__cells[i][j].has_bottom_wall = False
                self.__cells[next_i][next_j].has_top_wall = False

            self._break_walls_r(next_i, next_j)
            
            # Remove visited marker after all paths from this cell are explored
            self.__window.canvas.delete(visited_marker)
            self.__window.update_idletasks()
            self.__window.update()

    def _reset_cells_visited(self):
        """Resets the visited status for all cells, preparing for the solving phase."""
        for row in self.__cells:
            for cell in row:
                cell.visited = False
                # Clear any temporary markers from generation
                center_x = cell._Cell__x + self.__cell_size // 2
                center_y = cell._Cell__y + self.__cell_size // 2
                # Assuming visited markers are small ovals, delete them
                self.__window.canvas.delete(
                    self.__window.canvas.find_overlapping(center_x - 5, center_y - 5, center_x + 5, center_y + 5)
                )

    def draw(self):
        """Empty placeholder as cells draw themselves during generation."""
        # Initial drawing is handled by generate_maze now
        pass
    def solve_dfs(self):
        """Solve the maze using recursive depth-first search from (0,0) to (rows-1,cols-1).
        Draws the path as it explores and keeps the successful path visible.
        Returns True if a path to the exit was found.
        """
        # reset visited flags and any previous move drawings
        for row in self.__cells:
            for cell in row:
                cell.visited = False
                cell.clear_move()

        def _dfs_r(i, j):
            cell = self.__cells[i][j]
            cell.visited = True

            # If we've reached the exit, success
            if i == self.__rows - 1 and j == self.__cols - 1:
                return True

            # Determine available neighbours (no wall between)
            neighbours = []
            if j > 0 and not cell.has_left_wall:
                neighbours.append((i, j - 1))
            if j < self.__cols - 1 and not cell.has_right_wall:
                neighbours.append((i, j + 1))
            if i > 0 and not cell.has_top_wall:
                neighbours.append((i - 1, j))
            if i < self.__rows - 1 and not cell.has_bottom_wall:
                neighbours.append((i + 1, j))

            for ni, nj in neighbours:
                neighbour = self.__cells[ni][nj]
                if neighbour.visited:
                    continue

                # draw move from current cell to neighbour
                cell.draw_move(neighbour, undo=False)
                # ensure the UI updates so the move is visible
                try:
                    self.__window.update_idletasks()
                    self.__window.update()
                    time.sleep(self.__window.get_delay()) # Small delay for solving animation
                except tk.TclError:
                    return False

                if _dfs_r(ni, nj):
                    return True

                # backtrack: remove the move drawing and continue
                cell.draw_move(neighbour, undo=True)
                try:
                    self.__window.update_idletasks()
                    self.__window.update()
                    time.sleep(self.__window.get_delay() / 3) # Small delay for backtracking animation
                except tk.TclError:
                    return False
            return False

        return _dfs_r(0, 0)

if __name__ == "__main__":
    window = Window(800, 600)
    window.mainloop()