from tkinter import Tk, BOTH, Canvas

class Window(Tk):
    def __init__(self, width, height):
        super().__init__()
        self.title("Maze Solver")
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.canvas = Canvas(self, width=width, height=height, bg="white")
        self.canvas.pack(fill=BOTH, expand=True)

    def redraw(self):
        self.canvas.delete("all")
        # Here you would add code to redraw the maze and the solution path

    def wait_for_close(self):
        self.state = True
        while self.state:
            self.redraw()
            self.update_idletasks()
            self.update()

    def close(self):
        self.state = False
        self.destroy()    

    def draw_line(self, start, end):
        self.canvas.create_line(start.x, start.y, end.x, end.y)

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    def __init__(self, start, end):
        self.start = start
        self.end = end

    def draw(self, canvas):
        canvas.create_line(self.start.x, self.start.y, self.end.x, self.end.y)



if __name__ == "__main__":
    window = Window(800,600)
    start = Point(100, 100)
    end = Point(200, 200)
    window.draw_line(start, end)
    window.mainloop()