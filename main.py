from tkinter import Tk, BOTH, Canvas
import random

class Window(Tk):
    def __init__(self, width, height):
        super().__init__()
        self.title("Maze Solver")
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.canvas = Canvas(self, width=width, height=height, bg="white")
        self.canvas.pack(fill=BOTH, expand=True)
        self.running = False # Renamed from self.state for clarity
        self.protocol("WM_DELETE_WINDOW", self.close) # Bind close button

    def redraw(self):
        # With selective drawing, this method is no longer needed for continuous updates.
        # Individual cells are responsible for drawing/updating themselves.
        # It could be used for a full reset if necessary, but is empty for this model.
        pass

    def wait_for_close(self):
        self.running = True
        while self.running:
            # Updates to the canvas are now triggered directly by Cell methods.
            self.update_idletasks()
            self.update()

    def close(self):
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

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    def __init__(self, start, end):
        self.start = start
        self.end = end

    # The Line class is less critical with this approach as Cells directly manage canvas items.
    # Its draw method is no longer directly called by Cell.
    def draw(self, window_canvas):
        window_canvas.create_line(self.start.x, self.start.y, self.end.x, self.end.y)

class Cell:
    def __init__(self, window, x, y, size, col, row): # Added col, row
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.__size = size
        self.__window = window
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
        self.visited = False # New attribute for maze generation

    def draw(self):
        x1 = self.__x
        y1 = self.__y
        x2 = self.__x + self.__size
        y2 = self.__y + self.__size

        wall_color = "black"
        bg_color = "white" # Used to "erase" walls if not deleting

        # Left wall
        if self.has_left_wall:
            if self._wall_item_ids["left"] is None:
                self._wall_item_ids["left"] = self.__window.create_line_on_canvas(Point(x1, y1), Point(x1, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["left"], Point(x1, y1), Point(x1, y2), fill=wall_color)
        else:
            if self._wall_item_ids["left"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["left"])
                self._wall_item_ids["left"] = None

        # Right wall
        if self.has_right_wall:
            if self._wall_item_ids["right"] is None:
                self._wall_item_ids["right"] = self.__window.create_line_on_canvas(Point(x2, y1), Point(x2, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["right"], Point(x2, y1), Point(x2, y2), fill=wall_color)
        else:
            if self._wall_item_ids["right"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["right"])
                self._wall_item_ids["right"] = None

        # Top wall
        if self.has_top_wall:
            if self._wall_item_ids["top"] is None:
                self._wall_item_ids["top"] = self.__window.create_line_on_canvas(Point(x1, y1), Point(x2, y1), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["top"], Point(x1, y1), Point(x2, y1), fill=wall_color)
        else:
            if self._wall_item_ids["top"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["top"])
                self._wall_item_ids["top"] = None

        # Bottom wall
        if self.has_bottom_wall:
            if self._wall_item_ids["bottom"] is None:
                self._wall_item_ids["bottom"] = self.__window.create_line_on_canvas(Point(x1, y2), Point(x2, y2), fill=wall_color)
            else:
                self.__window.update_line_on_canvas(self._wall_item_ids["bottom"], Point(x1, y2), Point(x2, y2), fill=wall_color)
        else:
            if self._wall_item_ids["bottom"] is not None:
                self.__window.delete_item_on_canvas(self._wall_item_ids["bottom"])
                self._wall_item_ids["bottom"] = None

    

    def draw_move(self, to_cell, undo=False):
        x1 = self.__x + self.__size // 2
        y1 = self.__y + self.__size // 2
        x2 = to_cell.__x + to_cell.__size // 2
        y2 = to_cell.__y + to_cell.__size // 2

        move_color = "red" if not undo else "gray"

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
    def __init__(self, window, rows, cols, cell_size, seed=None):
        self.__window = window
        self.__rows = rows
        self.__cols = cols
        self.__cell_size = cell_size
        if seed is not None:
            random.seed(seed)
        self.__cells = [[Cell(window, col * cell_size, row * cell_size, cell_size, col, row) for col in range(cols)] for row in range(rows)]
        self._break_entrance_and_exit()
        self._break_walls_r(0, 0)
        self._reset_cells_visited()

    def _break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__cells[0][0].draw()
        self.__cells[self.__rows - 1][self.__cols - 1].has_bottom_wall = False
        self.__cells[self.__rows - 1][self.__cols - 1].draw()

    def _break_walls_r(self, i, j):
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

    def _reset_cells_visited(self):
        for row in self.__cells:
            for cell in row:
                cell.visited = False

    def draw(self):
        for row in self.__cells:
            for cell in row:
                cell.draw()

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
                except Exception:
                    pass

                if _dfs_r(ni, nj):
                    return True

                # backtrack: remove the move drawing and continue
                cell.clear_move()
                try:
                    self.__window.update_idletasks()
                    self.__window.update()
                except Exception:
                    pass

            return False

        return _dfs_r(0, 0)

if __name__ == "__main__":
    window = Window(800,600)
    maze = Maze(window, 10, 10, 50)

    # Explicitly draw cells initially. They now manage their own canvas items.
    maze.draw()

    # Solve the generated maze using recursive DFS and display the path
    maze.solve_dfs()

    window.wait_for_close()