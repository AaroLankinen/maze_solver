
import unittest

from main import Maze
from main import Cell
from main import Point
from main import Line
from main import Window


class Tests(unittest.TestCase):
    """Unit tests for Point, Line, Cell, and Maze classes."""
    def test_point_init(self):
        """Tests that Point coordinates are initialized correctly."""
        p1 = Point(5, 10)
        self.assertEqual(p1.x, 5)
        self.assertEqual(p1.y, 10)

    def test_line_init(self):
        """Tests that Line start and end points are initialized correctly."""
        p1 = Point(0, 0)
        p2 = Point(10, 10)
        line = Line(p1, p2)
        self.assertEqual(line.start, p1)
        self.assertEqual(line.end, p2)

    def test_cell_init(self):
        """Tests that Cell properties and default wall statuses are initialized correctly."""
        window = Window(800, 600)
        cell = Cell(window, 10, 20, 50, 0, 0)
        # Accessing mangled names for verification
        self.assertEqual(cell._Cell__x, 10)
        self.assertEqual(cell._Cell__y, 20)
        self.assertEqual(cell._Cell__size, 50)
        self.assertTrue(cell.has_left_wall)
        self.assertTrue(cell.has_right_wall)
        self.assertTrue(cell.has_top_wall)
        self.assertTrue(cell.has_bottom_wall)

    def test_maze_create_cells(self):
        """Tests that the Maze grid is created with the correct dimensions."""
        window = Window(800, 600)
        num_cols = 12
        num_rows = 10
        m1 = Maze(window, 10)
        m1.generate_maze(num_rows, num_cols)
        
        # In the current implementation:
        # self.__cells is a list of rows
        # len(m1.__cells) == num_rows
        # len(m1.__cells[0]) == num_cols
        
        self.assertEqual(
            len(m1._Maze__cells),
            num_rows,
        )
        self.assertEqual(
            len(m1._Maze__cells[0]),
            num_cols,
        )
        self.assertEqual(
            m1._Maze__cell_size,
            10,
        )

    def test_maze_break_entrance_and_exit(self):
        """Tests that the entrance and exit walls are correctly removed."""
        window = Window(800, 600)
        num_cols = 12
        num_rows = 10
        m1 = Maze(window, 10)
        m1.generate_maze(num_rows, num_cols)
        self.assertFalse(m1._Maze__cells[0][0].has_top_wall)
        self.assertFalse(m1._Maze__cells[num_rows - 1][num_cols - 1].has_bottom_wall)

    def test_maze_reset_cells_visited(self):
        """Tests that the visited status of all cells is reset after generation."""
        window = Window(800, 600)
        num_cols = 12
        num_rows = 10
        m1 = Maze(window, 10)
        m1.generate_maze(num_rows, num_cols)
        for row in m1._Maze__cells:
            for cell in row:
                self.assertFalse(
                    cell.visited,
                )

if __name__ == "__main__":
    unittest.main()