from models.drone import Drone
from models.order import Order
from models.warehouse import Warehouse
from models.product import Product
from models.map import Map
import math  # For math.ceil
import random  # For random.shuffle
import copy  # For deep copying data structures
import matplotlib.pyplot as plt  # Import matplotlib
import numpy as np  # Import numpy for numerical operations

class GreedyRandomWarehouse:
    def __init__(self, parsed_data, filename):
        self.map = parsed_data["map"]
        self.drones = parsed_data["drones"]
        self.orders = parsed_data["orders"]
        self.warehouses = parsed_data["warehouses"]
        self.deadline = parsed_data["deadline"]
        self.products = parsed_data["products"]  # List of Product objects
        self.product_weights = {p.product_id: p.weight for p in self.products}
        self.filename = filename

    def solve(self, log_callback=None):
        Scores = []
        for i in range(100):
            random.seed(i)

            # Make deep copies of the data structures
            orders = copy.deepcopy(self.orders)
            drones = copy.deepcopy(self.drones)
            warehouses = copy.deepcopy(self.warehouses)

            orders.sort(key=lambda o: sum(o.items.values()))
            
            for order in orders:
                remaining_items = order.items.copy()
                
                while remaining_items:
                    candidate_warehouses = [w for w in warehouses if any(w.has_product(pid, 1) for pid in remaining_items)]
                    if not candidate_warehouses:
                        if log_callback:
                            log_callback(None, "NO_WAREHOUSE", order)
                        break
                    random.shuffle(candidate_warehouses)  # Randomize the order of warehouses
                    
                    for warehouse in candidate_warehouses:
                        possible_drones = []
                        for drone in drones:
                            if drone.turns_used >= self.deadline:
                                continue
                            
                            current_load = sum(qty * self.product_weights[pid] for pid, qty in drone.inventory.items())
                            available_capacity = drone.max_payload - current_load
                            
                            if available_capacity <= 0:
                                continue
                            
                            selected_items = {}
                            for product_id in warehouse.inventory.keys():
                                if product_id not in remaining_items:
                                    continue
                                needed = remaining_items.get(product_id, 0)
                                if needed <= 0:
                                    continue
                                if warehouse.has_product(product_id, 1):
                                    max_possible = min(needed, warehouse.inventory[product_id], available_capacity // self.product_weights[product_id])
                                    if max_possible > 0:
                                        selected_items[product_id] = max_possible
                                        available_capacity -= max_possible * self.product_weights[product_id]
                                    
                            if not selected_items:
                                continue
                            
                            distance_to_warehouse = self.map.distance(drone.position, warehouse.position)
                            distance_to_order = self.map.distance(warehouse.position, order.position)
                            total_time = distance_to_warehouse + 1 + distance_to_order + 1
                            
                            if drone.turns_used + total_time > self.deadline:
                                continue
                            
                            possible_drones.append((drone, selected_items, total_time))
                        
                        if not possible_drones:
                            if log_callback:
                                log_callback(None, "NO_DRONE", order)
                            continue
                        
                        possible_drones.sort(key=lambda x: (x[0].turns_used + x[2], -sum(x[1].values())))
                        best_drone, selected_items, total_time = possible_drones[0]
                        
                        best_drone.move_to(warehouse.position, self.map)
                        for product_id, quantity in selected_items.items():
                            best_drone.load(warehouse, product_id, quantity, self.map)
                        
                        best_drone.move_to(order.position, self.map)
                        for product_id, quantity in selected_items.items():
                            best_drone.deliver(order, product_id, quantity, self.map)
                        
                        if log_callback:
                            log_callback(best_drone, "LOAD", order)
                            log_callback(best_drone, "DELIVER", order)
                        
                        for product_id, quantity in selected_items.items():
                            remaining_items[product_id] -= quantity
                            if remaining_items[product_id] == 0:
                                del remaining_items[product_id]
                        
                        if not remaining_items:
                            break
            
            total_score = 0
            for order in orders:
                if order.is_fulfilled() and order.fullfill_turn is not None:
                    score = math.ceil((self.deadline - order.fullfill_turn) / self.deadline * 100)
                    total_score += score
                    if log_callback:
                        log_callback(None, "ORDER_FULFILLED", order)
            
            Scores.append(total_score)
            print(f"Iteration {i + 1}: Score = {total_score}")
            
        solution_path_dir = "../data/solutions/"
        output_path = solution_path_dir + self.filename + "_solution_GreedyRandomWareshouse.txt"
        with open(output_path, "w") as file:
            for i in range(len(Scores)):
                score = Scores[i]
                file.write(f"Iteration {i} score: {score}\n")
            avg_score = sum(Scores) / len(Scores)
            file.write(f"Average score: {avg_score}\n")

            # Calculate median and quartiles
            median = np.median(Scores)
            q1 = np.percentile(Scores, 25)
            q3 = np.percentile(Scores, 75)

            # Write median and quartiles to the file
            file.write(f"Median score: {median:.2f}\n")
            file.write(f"Q1 (25th percentile): {q1:.2f}\n")
            file.write(f"Q3 (75th percentile): {q3:.2f}\n")

        # Generate boxplot with median and quartiles
        plt.boxplot(Scores, vert=False, patch_artist=True, showmeans=True)
        plt.title('Scores Distribution')
        plt.xlabel('Scores')

        # Calculate and annotate median and quartiles
        median = np.median(Scores)
        q1 = np.percentile(Scores, 25)
        q3 = np.percentile(Scores, 75)
        plt.annotate(f'Median: {median:.2f}', xy=(median, 1), xytext=(median, 1.2),
                    arrowprops=dict(facecolor='black', arrowstyle='->'), ha='center')
        plt.annotate(f'Q1: {q1:.2f}', xy=(q1, 1), xytext=(q1, 1.2),
                    arrowprops=dict(facecolor='blue', arrowstyle='->'), ha='center')
        plt.annotate(f'Q3: {q3:.2f}', xy=(q3, 1), xytext=(q3, 1.2),
                    arrowprops=dict(facecolor='green', arrowstyle='->'), ha='center')

        plt.show()
                

