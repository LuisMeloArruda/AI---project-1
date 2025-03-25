import tkinter as tk
from tkinter import ttk
import os

class Visualizer:
    num = 0
    def __init__(self, root, data, selected_solver, solution_dir, filename):
        self.filename = filename
        self.root = root
        self.data = data  # Pass data to Visualizer
        self.selected_solver = selected_solver  # Pass selected solver to Visualizer
        self.solution_dir = solution_dir  # Directory to save the solution file
        self.root.title("Drone Delivery Visualizer")

        self.map = self.data["map"]
        # Scale canvas size directly based on map's rows and cols (2px per cell)
        self.canvas_width = self.map.rows * 1.5  # 2px per column
        self.canvas_height = self.map.cols * 1.5  # 2px per row

        self.simulation_complete = False  # Flag to track simulation completion
        self.solution = None  # Store the solution for later use

        self.setup_ui()

    def setup_ui(self):
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(pady=10)

        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=self.canvas_width/1.5, mode="determinate")
        self.progress.pack(pady=10)

        self.start_button = tk.Button(self.root, text="Start Simulation", command=self.start_simulation)
        self.start_button.pack(pady=5)

        self.status_label = tk.Label(self.root, text="", font=("Arial", 12))
        self.status_label.pack(pady=5)

    def start_simulation(self):
        # Disable the "Start Simulation" button to prevent multiple clicks
        self.start_button.config(state=tk.DISABLED)

        # Use the data passed to Visualizer
        self.map = self.data["map"]
        self.drones = self.data["drones"]
        self.orders = self.data["orders"]
        self.warehouses = self.data["warehouses"]

        # Normalize coordinates to canvas (2px per cell)
        self.cell_width = self.canvas_width / self.map.rows
        self.cell_height = self.canvas_height / self.map.cols

        # Draw static elements (warehouses + orders)
        self.order_circles = {}
        for order in self.orders:
            x, y = order.position
            canvas_x = x * self.cell_width
            canvas_y = y * self.cell_height
            circle = self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="red", outline="")
            self.order_circles[order.order_id] = circle

        for warehouse in self.warehouses:
            x, y = warehouse.position
            canvas_x = x * self.cell_width
            canvas_y = y * self.cell_height
            self.canvas.create_rectangle(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="blue", outline="")

        # Draw drones
        self.drone_shapes = {}
        for drone in self.drones:
            x, y = drone.position
            canvas_x = x * self.cell_width
            canvas_y = y * self.cell_height
            shape = self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="yellow", outline="")
            self.drone_shapes[drone.drone_id] = shape

        self.fulfilled_orders = 0
        self.progress["maximum"] = len(self.orders)

        # Start solver
        solver = self.selected_solver(self.data)
        self.solution = solver.solve(self.update_visuals)  # Capture the solution

        # Write the solution to the output file
        self.write_solution_to_file()

        self.status_label.config(text="Simulation Completed...")
        self.simulation_complete = True

    def write_solution_to_file(self):
        if self.solution is None:
            print("Warning: No solution to write.")
            return

        # Define the output file path
        solution_output_filename = f"{self.filename}_solution_{self.selected_solver.__name__}.txt"  # You can customize the filename  # You can customize the filename
        solution_output_path = os.path.join(self.solution_dir, solution_output_filename)

        # Write the solution to the file
        with open(solution_output_path, "w") as solution_file:
            solution_file.write(self.solution)

        print(f"Solution written to: {solution_output_path}")

    def update_visuals(self, drone, event_type, related_obj):
        if drone is None:
            #print("Warning: Received None as drone in update_visuals.")
            return  # Early exit if drone is None

        # If simulation is not complete, update GUI for the current event
        if not self.simulation_complete:
            self._update_gui(drone, event_type, related_obj)

    def _update_gui(self, drone, event_type, related_obj):
        try:
            if drone.position is None:
                print(f"Warning: Drone {drone.drone_id} has no position.")
                return  # Skip if drone has no position

            # Move drone icon on the canvas
            canvas_x = drone.position[0] * self.cell_width
            canvas_y = drone.position[1] * self.cell_height
            self.canvas.coords(self.drone_shapes[drone.drone_id], canvas_x-2, canvas_y-2, canvas_x+2, canvas_y+2)

            if event_type == "DELIVER" and isinstance(related_obj, type(self.orders[0])):
                if related_obj.is_fulfilled():
                    circle = self.order_circles[related_obj.order_id]
                    self.canvas.itemconfig(circle, fill="green")
                    self.fulfilled_orders += 1
                    self.progress["value"] = self.fulfilled_orders
                    self.root.update()

            # If all orders are fulfilled, mark the simulation as complete
            if self.fulfilled_orders == len(self.orders):
                self.simulation_complete = True
                self.status_label.config(text="Simulation Complete!")
                return  # Stop further updates

            self.root.update_idletasks()

        except Exception as e:
            # Log the error and continue with the simulation
            print(f"Error in _update_gui: {e}")
            return