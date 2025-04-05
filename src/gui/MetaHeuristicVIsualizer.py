import tkinter as tk
from tkinter import ttk, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time
import os
import threading
from solvers.meta_heuristics import (hill_climbing, simulated_annealing, 
                                         improved_genetic_algorithm, evaluate, Warehouse, Order, Drone)

class MetaheuristicVisualizer:
    def __init__(self, root, selected_algorithm, solution_dir):
        self.root = root
        self.selected_algorithm = selected_algorithm
        self.solution_dir = solution_dir
        self.filename = "metaheuristic_dataset"
        
        self.root.title(f"Metaheuristic Visualizer - {selected_algorithm.__name__}")
        self.root.geometry("1100x800")
        
        # Load the hardcoded dataset
        self.warehouse, self.orders, self.drones, self.deadline = self.load_hardcoded_dataset()
        
        # Setup UI components
        self.setup_ui()
        
        # Algorithm tracking variables
        self.scores_history = []
        self.iterations_history = []
        self.current_iteration = 0
        self.best_solution = None
        self.best_score = -float('inf')
        self.start_time = time.time()
        self.running = True
        
        # Start the algorithm in a separate thread
        self.algorithm_thread = threading.Thread(
            target=self.run_algorithm,
            daemon=True
        )
        self.algorithm_thread.start()
        
        # Start UI updates
        self.update_ui()
    
    def load_hardcoded_dataset(self):
        """Load the hardcoded dataset for metaheuristics"""
        warehouse = Warehouse(0, (0, 0))

        orders = [
            Order(0, (2, 3), 2),
            Order(1, (5, 5), 3),
            Order(2, (8, 2), 1),
            Order(3, (7, 9), 4),
            Order(4, (10, 10), 2),
            Order(5, (12, 4), 3),
            Order(6, (15, 5), 1),
            Order(7, (18, 8), 2),
            Order(8, (20, 3), 5),
            Order(9, (4, 14), 2),
            Order(10, (3, 18), 1),
            Order(11, (6, 16), 3),
            Order(12, (8, 19), 4),
            Order(13, (11, 17), 2),
            Order(14, (14, 15), 1),
            Order(15, (17, 13), 5),
            Order(16, (19, 12), 3),
            Order(17, (1, 7), 4),
            Order(18, (5, 8), 2),
            Order(19, (9, 6), 3),
            Order(20, (13, 3), 1),
            Order(21, (16, 2), 2),
            Order(22, (18, 1), 4),
            Order(23, (19, 7), 3),
            Order(24, (3, 10), 5),
            Order(25, (7, 12), 2),
            Order(26, (10, 14), 1),
            Order(27, (12, 18), 3),
            Order(28, (14, 20), 4),
            Order(29, (17, 17), 2),
            Order(30, (19, 15), 1),
            Order(31, (2, 19), 3),
            Order(32, (4, 5), 4),
            Order(33, (6, 3), 2),
            Order(34, (9, 1), 5),
            Order(35, (11, 7), 3),
            Order(36, (13, 9), 2),
            Order(37, (15, 12), 1),
            Order(38, (18, 14), 4),
            Order(39, (20, 10), 3),
            Order(40, (1, 2), 5),
            Order(41, (3, 4), 2),
            Order(42, (6, 6), 1),
            Order(43, (9, 8), 3),
            Order(44, (11, 11), 4),
            Order(45, (14, 13), 2),
            Order(46, (16, 16), 1),
            Order(47, (19, 18), 3),
            Order(48, (2, 12), 4),
            Order(49, (5, 14), 2),
            Order(50, (8, 16), 5),
            Order(51, (11, 19), 3),
            Order(52, (13, 20), 1),
            Order(53, (16, 18), 2),
            Order(54, (18, 17), 4),
            Order(55, (20, 15), 3),
            Order(56, (1, 9), 5),
            Order(57, (4, 7), 2),
            Order(58, (7, 5), 1),
            Order(59, (10, 3), 3),
            Order(60, (12, 6), 4),
            Order(61, (15, 8), 2),
            Order(62, (17, 11), 1),
            Order(63, (19, 13), 5),
            Order(64, (20, 20), 3),
            Order(65, (2, 17), 4),
            Order(66, (5, 19), 2),
            Order(67, (8, 14), 1),
            Order(68, (11, 12), 3),
            Order(69, (13, 10), 4),
            Order(70, (16, 7), 2),
            Order(71, (18, 5), 1),
            Order(72, (20, 2), 5),
            Order(73, (3, 15), 3),
            Order(74, (6, 17), 4),
            Order(75, (9, 20), 2),
            Order(76, (12, 15), 1),
            Order(77, (15, 13), 5),
            Order(78, (18, 10), 3),
            Order(79, (20, 8), 4),
            Order(80, (1, 6), 2),
            Order(81, (4, 8), 1),
            Order(82, (7, 11), 3),
            Order(83, (10, 13), 4),
            Order(84, (13, 16), 2),
            Order(85, (16, 19), 1),
            Order(86, (18, 20), 5),
            Order(87, (20, 18), 3),
            Order(88, (2, 10), 4),
            Order(89, (5, 12), 2),
            Order(90, (8, 9), 1),
            Order(91, (11, 6), 3),
            Order(92, (14, 4), 4),
            Order(93, (17, 2), 2),
            Order(94, (19, 1), 1),
            Order(95, (20, 5), 5),
            Order(96, (3, 18), 3),
            Order(97, (6, 15), 4),
            Order(98, (9, 17), 2),
            Order(99, (12, 14), 1),
        ]

        drones = [Drone(i, warehouse.position) for i in range(20)]
        deadline = 10000
        
        return warehouse, orders, drones, deadline
    
    def setup_ui(self):
        # Main frame
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Control panel
        control_frame = tk.Frame(self.main_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        # Algorithm info
        self.algorithm_label = tk.Label(
            control_frame, 
            text=f"Algorithm: {self.selected_algorithm.__name__} | Dataset: Example",
            font=("Arial", 12, "bold")
        )
        self.algorithm_label.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            control_frame, 
            orient="horizontal", 
            length=300, 
            mode="determinate"
        )
        self.progress.pack(side=tk.LEFT, padx=20)
        
        # Stats frame
        stats_frame = tk.Frame(control_frame)
        stats_frame.pack(side=tk.RIGHT)
        
        self.iterations_label = tk.Label(stats_frame, text="Iterations: 0")
        self.iterations_label.pack(anchor="e")
        
        self.score_label = tk.Label(stats_frame, text="Best Score: 0")
        self.score_label.pack(anchor="e")
        
        self.time_label = tk.Label(stats_frame, text="Elapsed Time: 0s")
        self.time_label.pack(anchor="e")
        
        # Visualization area
        vis_frame = tk.Frame(self.main_frame)
        vis_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create matplotlib figure with 3 subplots
        self.fig = plt.Figure(figsize=(10, 8))
        self.ax1 = self.fig.add_subplot(221)  # Score progression
        self.ax2 = self.fig.add_subplot(222)  # Solution map
        self.ax3 = self.fig.add_subplot(212)  # Algorithm-specific visualization
        
        self.fig.tight_layout(pad=3.0)
        
        # Initialize plots
        self.ax1.set_title('Score Progression')
        self.ax1.set_xlabel('Iteration')
        self.ax1.set_ylabel('Score')
        self.score_line, = self.ax1.plot([], [], 'b-')
        
        self.ax2.set_title('Solution Map')
        self.ax2.set_xlabel('X')
        self.ax2.set_ylabel('Y')
        
        self.ax3.set_title('Algorithm Visualization')
        
        # Add canvas to Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=vis_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Solution display
        solution_frame = tk.Frame(self.main_frame)
        solution_frame.pack(fill=tk.X, pady=5)
        
        self.solution_text = scrolledtext.ScrolledText(solution_frame, height=8)
        self.solution_text.pack(fill=tk.X, expand=True)
        self.solution_text.insert(tk.END, "Solution will appear here...")
        
        # Control buttons
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(pady=5)
        
        self.save_button = tk.Button(
            button_frame, 
            text="Save Solution", 
            command=self.save_solution,
            state=tk.DISABLED
        )
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(
            button_frame, 
            text="Stop Early", 
            command=self.stop_algorithm,
            bg="#ff9999"
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)
    
    def run_algorithm(self):
        """Run the selected metaheuristic algorithm with progress tracking"""
        try:
            if self.selected_algorithm == hill_climbing:
                max_iter = 2000
                self.progress["maximum"] = max_iter
                
                def callback(solution, score, iteration):
                    print(f"Iteration {iteration}: Score {score}")
                    if not self.running:
                        return False  # Stop if user requested early termination
                    self.scores_history.append(score)
                    self.iterations_history.append(iteration)
                    self.current_iteration = iteration
                    self.best_solution = solution
                    self.best_score = score
                    return True
                
                solution = hill_climbing(
                    self.warehouse, self.orders, self.drones, 
                    self.deadline, max_iter, callback
                )
                
            elif self.selected_algorithm == simulated_annealing:
                max_iter = 5000
                self.progress["maximum"] = max_iter
                
                def callback(solution, score, iteration, temp):
                    print(f"Iteration {iteration}: Score {score}, Temp {temp}")
                    if not self.running:
                        return False
                    self.scores_history.append(score)
                    self.iterations_history.append(iteration)
                    self.current_iteration = iteration
                    self.best_solution = solution
                    self.best_score = score
                    return True
                
                solution = simulated_annealing(
                    self.warehouse, self.orders, self.drones,
                    self.deadline, max_iter, callback
                )
                
            elif self.selected_algorithm == improved_genetic_algorithm:
                generations = 2000
                pop_size = 75
                self.progress["maximum"] = generations
                
                def callback(solution, score, generation, pop_stats):
                    print(f"Generation {generation}: Score {score}")
                    if not self.running:
                        return False
                    self.scores_history.append(score)
                    self.iterations_history.append(generation)
                    self.current_iteration = generation
                    self.best_solution = solution
                    self.best_score = score
                    return True
                
                solution = improved_genetic_algorithm(
                    self.warehouse, self.orders, self.drones,
                    pop_size, generations, self.deadline, callback
                )
            
            # Final evaluation
            if solution and self.running:
                score, _ = evaluate(solution, self.warehouse, self.orders, self.drones, self.deadline)
                self.best_solution = solution
                self.best_score = score
                self.save_button.config(state=tk.NORMAL)
                
        except Exception as e:
            print(f"Algorithm error: {e}")
        finally:
            self.running = False

    def update_ui(self):
        """Update the UI with current algorithm progress"""
        if self.running:
            # Update progress
            self.progress["value"] = self.current_iteration
            self.iterations_label.config(text=f"Iterations: {self.current_iteration}")
            
            # Update score if we have new data
            if self.scores_history:
                current_score = self.scores_history[-1]
                self.score_label.config(text=f"Current Score: {current_score:.1f}")
                
                # Update score plot without clearing
                self.score_line.set_xdata(self.iterations_history)
                self.score_line.set_ydata(self.scores_history)
                self.ax1.relim()  # Recalculate limits
                self.ax1.autoscale_view()  # Autoscale plot
                self.ax1.set_title('Score Progression')
                self.ax1.set_xlabel('Iteration')
                self.ax1.set_ylabel('Score')
                self.ax1.grid(True)
                
                # Update solution visualization
                self.update_solution_visualization()
            
            # Update time
            elapsed = int(time.time() - self.start_time)
            self.time_label.config(text=f"Elapsed Time: {elapsed}s")
            
            # Redraw canvas
            self.canvas.draw()
            
            # Schedule next update
            self.root.after(200, self.update_ui)
        else:
            # Algorithm completed
            self.progress["value"] = self.progress["maximum"]
            self.score_label.config(text=f"Final Score: {self.best_score:.1f}")
            self.time_label.config(text=f"Total Time: {int(time.time() - self.start_time)}s")
            self.stop_button.config(state=tk.DISABLED)
            
            # Display final solution
            self.solution_text.delete(1.0, tk.END)
            if self.best_solution:
                solution_str = self.format_solution(self.best_solution)
                self.solution_text.insert(tk.END, solution_str)
    
    def update_solution_visualization(self):
        """Update the solution visualization plots without full clearing"""
        # Remove previously drawn scatter and line elements
        for ax in [self.ax2, self.ax3]:
            for artist in list(ax.collections) + list(ax.lines):
                artist.remove()

        # Reuse or update titles and labels
        self.ax2.set_title("Map Visualization")
        self.ax2.set_xlabel("X")
        self.ax2.set_ylabel("Y")
        
        # Plot warehouse
        self.ax2.scatter(
            self.warehouse.position[0], self.warehouse.position[1], 
            c='blue', marker='s', s=100, label='Warehouse'
        )
        
        # Plot orders
        order_positions = {o.order_id: o.position for o in self.orders}
        order_requirements = {o.order_id: o.items for o in self.orders}
        
        if self.best_solution:
            order_deliveries = {}
            for drone_action in self.best_solution:
                if isinstance(drone_action, tuple) and len(drone_action) == 2:
                    _, order_id = drone_action
                    order_deliveries[order_id] = order_deliveries.get(order_id, 0) + 1

            for order in self.orders:
                x, y = order.position
                delivered = order_deliveries.get(order.order_id, 0)
                required = order.items
                
                if delivered >= required:
                    color = 'green'
                    alpha = 0.7
                elif delivered > 0:
                    color = 'orange'
                    alpha = 0.5 + (delivered/required)*0.2
                else:
                    color = 'red'
                    alpha = 0.3
                
                self.ax2.scatter(x, y, c=color, marker='o', s=50, alpha=alpha)
                
                if delivered > 0:
                    self.ax2.text(
                        x, y, f"{delivered}/{required}",
                        fontsize=8, ha='center', va='bottom'
                    )

            for drone in self.best_solution:
                if hasattr(drone, 'history') and len(drone.history) >= 2:
                    xs, ys = zip(*drone.history)
                    self.ax2.plot(xs, ys, linestyle='--', linewidth=1.5, alpha=0.6, label=f'Drone {drone.id}')
        else:
            for order in self.orders:
                x, y = order.position
                self.ax2.scatter(x, y, c='red', marker='o', s=50, alpha=0.3)

        # ax3 visualizations based on algorithm
        self.ax3.set_title('')
        self.ax3.set_xlabel('')
        self.ax3.set_ylabel('')
        
        if self.selected_algorithm == improved_genetic_algorithm:
            self.ax3.set_title('Population Fitness Distribution')
            if len(self.scores_history) > 10:
                recent_scores = self.scores_history[-100:] if len(self.scores_history) > 100 else self.scores_history
                self.ax3.hist(recent_scores, bins=20, color='skyblue', edgecolor='black')
                self.ax3.set_xlabel('Score')
                self.ax3.set_ylabel('Frequency')
        elif self.selected_algorithm == simulated_annealing:
            self.ax3.set_title('Temperature Cooling')
            if len(self.scores_history) > 10:
                temps = [1000 * (0.997**i) for i in range(len(self.scores_history))]
                self.ax3.plot(temps, 'r-', label='Temperature')
                self.ax3.set_xlabel('Iteration')
                self.ax3.set_ylabel('Temperature')
                self.ax3.legend()
        
        self.ax2.legend()
        self.ax2.grid(True)


    
    def format_solution(self, solution):
        """Format the solution for display"""
        # Group by drone
        drone_assignments = {}
        for drone_id, order_id in solution:
            if drone_id not in drone_assignments:
                drone_assignments[drone_id] = []
            drone_assignments[drone_id].append(order_id)
        
        # Count fulfilled orders
        order_deliveries = {}
        for _, order_id in solution:
            order_deliveries[order_id] = order_deliveries.get(order_id, 0) + 1
        
        fulfilled = sum(
            1 for order in self.orders 
            if order_deliveries.get(order.order_id, 0) >= order.items
        )
        
        # Create output string
        output = []
        output.append(f"=== Metaheuristic Solution ===")
        output.append(f"Algorithm: {self.selected_algorithm.__name__}")
        output.append(f"Dataset: Example Dataset")
        output.append(f"Score: {self.best_score:.1f}")
        output.append(f"Fulfilled Orders: {fulfilled}/{len(self.orders)}")
        output.append("\nDrone Assignments:")
        
        for drone_id, orders in drone_assignments.items():
            output.append(f"\nDrone {drone_id} ({len(orders)} deliveries):")
            # Group consecutive same orders
            from itertools import groupby
            grouped = [(k, len(list(g))) for k, g in groupby(orders)]
            output.append(", ".join(f"Order {k}×{v}" for k, v in grouped))
        
        return "\n".join(output)
    
    def save_solution(self):
        """Save the solution to a file"""
        if not self.best_solution:
            return
        
        solution_str = self.format_solution(self.best_solution)
        
        # Ensure solution directory exists
        os.makedirs(self.solution_dir, exist_ok=True)
        
        # Create filename
        filename = f"{example}_{self.selected_algorithm.__name__}_solution.txt"
        filepath = os.path.join(self.solution_dir, filename)
        
        # Write to file
        with open(filepath, 'w') as f:
            f.write(solution_str)
        
        tk.messagebox.showinfo(
            "Solution Saved", 
            f"Solution saved to:\n{filepath}"
        )
    
    def stop_algorithm(self):
        """Stop the algorithm early"""
        self.running = False
        self.stop_button.config(state=tk.DISABLED, text="Stopping...")