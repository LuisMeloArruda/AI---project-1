# solver_app.py
import os
import tkinter as tk
from tkinter import messagebox, scrolledtext
from parser.dataset_parser import DatasetParser
from solvers.greedy_solver import GreedySolver
from gui.visualizer import Visualizer  # Import Visualizer to show the simulation
from gui.MetaHeuristicVIsualizer import MetaheuristicVisualizer
from solvers.dumb_solver import DumbSolver
from solvers.greedy_multiple_products import GreedySolverMultipleProducts
from solvers.greedy_big_orders import GreedyBigOrdersFirst
from solvers.greedy_more_turns import GreedyMoreTurns
from solvers.greedy_far_warehouse import GreedyFarWarehouse
from solvers.meta_heuristics import hill_climbing, simulated_annealing, improved_genetic_algorithm
from solvers.greedy_random_warehouse import GreedyRandomWarehouse

class SolverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Solver Application")
        self.root.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}+0+0")
        self.root.configure(bg="#f0f0f0")

        self.solvers = {
            "GreedySolver": GreedySolver,
            "DumbSolver": DumbSolver,
            "GreedySolverMultipleProducts": GreedySolverMultipleProducts,
            "GreedyBigOrdersFirst": GreedyBigOrdersFirst,
            "GreedyMoreTurns": GreedyMoreTurns,
            "GreedyFarWarehouse": GreedyFarWarehouse,
            "Hill Climbing": hill_climbing,
            "Simulated Annealing": simulated_annealing,
            "Genetic Algorithm": improved_genetic_algorithm,
            "GreedyRandomWarehouse": GreedyRandomWarehouse
        }

        self.metaheuristics = {
            "Hill Climbing": hill_climbing,
            "Simulated Annealing": simulated_annealing,
            "Genetic Algorithm": improved_genetic_algorithm
        }

        self.raw_data_dir = "../data/raw/"
        self.parsed_data_dir = "../data/parsed/"
        self.solution_dir = "../data/solutions/"

        os.makedirs(self.solution_dir, exist_ok=True)

        # Store parsed data and selected solver for later use
        self.parsed_data = None
        self.selected_solver = None

        self.create_solver_buttons()

    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_solver_buttons(self):
        self.clear_frame()

        header = tk.Label(self.root, text="Select an Algorithm", font=("Arial", 16, "bold"), bg="#f0f0f0")
        header.pack(pady=20)

        # Regular solvers frame
        regular_frame = tk.Frame(self.root, bg="#f0f0f0")
        regular_frame.pack(pady=10)
        
        tk.Label(regular_frame, text="Deterministic Solvers", font=("Arial", 12)).pack()
        
        for solver_name in self.solvers.keys():
            btn = tk.Button(regular_frame, text=solver_name, width=25, height=2,
                          bg="#4CAF50", fg="white", font=("Arial", 12),
                          command=lambda name=solver_name: self.select_solver(name))
            btn.pack(pady=5)

        # Metaheuristics frame
        meta_frame = tk.Frame(self.root, bg="#f0f0f0")
        meta_frame.pack(pady=10)
        
        tk.Label(meta_frame, text="Metaheuristics", font=("Arial", 12)).pack()
        
        for meta_name in self.metaheuristics.keys():
            btn = tk.Button(meta_frame, text=meta_name, width=25, height=2,
                          bg="#2196F3", fg="white", font=("Arial", 12),
                          command=lambda name=meta_name: self.start_metaheuristic(name))
            btn.pack(pady=5)

    def select_solver(self, solver_name):
        self.selected_solver = self.solvers[solver_name]
        self.create_dataset_buttons()

    def create_dataset_buttons(self):
        self.clear_frame()

        header = tk.Label(self.root, text="Select a Dataset", font=("Arial", 16, "bold"), bg="#f0f0f0")
        header.pack(pady=20)

        dataset_files = [f for f in os.listdir(self.raw_data_dir) if f.endswith(".in")]

        button_frame = tk.Frame(self.root, bg="#f0f0f0")
        button_frame.pack()

        if not dataset_files:
            messagebox.showerror("Error", "No dataset files found.")
            return

        for dataset_file in dataset_files:
            btn = tk.Button(button_frame, text=dataset_file, width=30, height=2,
                            bg="#2196F3", fg="white", font=("Arial", 11, "bold"),
                            command=lambda file=dataset_file: self.load_dataset(file))
            btn.pack(pady=5)

        back_btn = tk.Button(self.root, text="Back", width=15, bg="#f44336", fg="white",
                             font=("Arial", 11, "bold"),
                             command=self.create_solver_buttons)
        back_btn.pack(pady=20)

    def load_dataset(self, filename):
        # Load and parse the dataset
        dataset_path = os.path.join(self.raw_data_dir, filename)
        parser = DatasetParser(dataset_path)
        self.parsed_data = parser.parse()

        # Open the visualization window
        self.start_visualization(filename[:-3])

    def start_visualization(self, filename):
        # Create a new window and start the Visualizer
        if self.selected_solver == DumbSolver or self.selected_solver == GreedyRandomWarehouse:
            # Start solver
            solver = self.selected_solver(self.parsed_data, filename)
            self.solution = solver.solve()  # Capture the solution
            self.simulation_complete = True
        elif self.selected_solver in [hill_climbing, simulated_annealing, improved_genetic_algorithm]:
            # Handle metaheuristics with special visualizer
            root = tk.Tk()
            app = MetaheuristicVisualizer(root, self.parsed_data, self.selected_solver, 
                                         self.solution_dir, filename)
            root.mainloop()
        else:
            # Handle regular solvers with standard visualizer
            root = tk.Tk()
            app = Visualizer(root, self.parsed_data, self.selected_solver, 
                            self.solution_dir, filename)
            root.mainloop()

    def start_metaheuristic(self, meta_name):
        """Start the metaheuristic visualizer directly with hardcoded dataset"""
        selected_algorithm = self.metaheuristics[meta_name]
        
        # Create new window for visualization
        root = tk.Toplevel(self.root)
        app = MetaheuristicVisualizer(
            root, 
            selected_algorithm, 
            self.solution_dir
        )