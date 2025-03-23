# main.py
import tkinter as tk
from solver_app import SolverApp  # Import SolverApp

def main():
    root = tk.Tk()  # Create the main window
    app = SolverApp(root)  # Instantiate SolverApp
    root.mainloop()  # Start the application event loop

if __name__ == "__main__":
    main()
