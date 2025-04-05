import random
import copy
import matplotlib.pyplot as plt  # Import matplotlib
import numpy as np  # Import numpy for numerical operations

class DumbSolver:
    def __init__(self, parsed_data, filename):
        self.map = parsed_data["map"]
        self.drones = parsed_data["drones"]
        self.orders = parsed_data["orders"]
        self.warehouses = parsed_data["warehouses"]
        self.deadline = parsed_data["deadline"]
        self.products = parsed_data["products"]
        self.product_weights = {p.product_id: p.weight for p in self.products}
        self.filename = filename

    def solve(self, log_callback=None):
        Scores = []
        for i in range(100):
            random.seed(i)  # Seed for reproducibility

            # Make deep copies of the data structures
            orders = copy.deepcopy(self.orders)
            drones = copy.deepcopy(self.drones)
            warehouses = copy.deepcopy(self.warehouses)

            random.shuffle(orders)  # Randomize the order of orders

            for order in orders:
                remaining_items = order.items.copy()
                rdm_list = list(remaining_items.keys())
                random.shuffle(rdm_list)  # Randomize the order of items
                for product_id in rdm_list:
                    needed = remaining_items[product_id]
                    if needed <= 0:
                        continue

                    # Find all warehouses that have this product
                    candidate_warehouses = [w for w in warehouses if w.has_product(product_id, 1)]
                    if not candidate_warehouses:
                        if log_callback:
                            log_callback(None, "NO_WAREHOUSE", order)  # Log if no warehouse has the product
                        continue  # Skip if no warehouse has the product

                    random.shuffle(candidate_warehouses)  # Randomize the order of warehouses

                    for warehouse in candidate_warehouses:
                        while needed > 0 and warehouse.has_product(product_id, 1):
                            # Find a drone that can carry the product
                            possible_drones = []
                            random.shuffle(drones)  # Randomize the order of drones
                            for drone in drones:
                                # Calculate the required weight for 1 item
                                product_weight = self.product_weights[product_id]
                                # Check if the drone can carry at least one item
                                current_load = sum(qty * self.product_weights[pid] for pid, qty in drone.inventory.items())
                                if current_load + product_weight > drone.max_payload:
                                    continue  # Skip if the drone cannot carry even one item
                                # Calculate the maximum quantity the drone can carry
                                max_possible = min(
                                    needed,
                                    warehouse.inventory[product_id],
                                    (drone.max_payload - current_load) // product_weight
                                )
                                if max_possible <= 0:
                                    continue  # Skip if no items can be carried
                                # Calculate the total time required for this trip
                                distance_to_warehouse = self.map.distance(drone.position, warehouse.position)
                                distance_to_order = self.map.distance(warehouse.position, order.position)
                                total_time = distance_to_warehouse + 1 + distance_to_order + 1
                                if drone.turns_used + total_time > self.deadline:
                                    continue  # Skip if the drone cannot complete the trip before the deadline
                                possible_drones.append((drone, max_possible, total_time))

                            if not possible_drones:
                                if log_callback:
                                    log_callback(None, "NO_DRONE", order)  # Log if no drone can handle this
                                break  # Skip to the next warehouse if no drone can handle this

                            # Randomly select a drone from the possible drones
                            drone, max_possible, total_time = random.choice(possible_drones)

                            # Update drone's state
                            drone.move_to(warehouse.position, self.map)
                            drone.load(warehouse, product_id, max_possible, self.map)
                            if log_callback:
                                log_callback(drone, "LOAD", order)  # Log loading action

                            drone.move_to(order.position, self.map)
                            drone.deliver(order, product_id, max_possible, self.map)
                            if log_callback:
                                log_callback(drone, "DELIVER", order)  # Log delivery action

                            # Update remaining items
                            needed -= max_possible
                            remaining_items[product_id] -= max_possible
                            if remaining_items[product_id] == 0:
                                del remaining_items[product_id]
                            if needed == 0:
                                if log_callback:
                                    log_callback(None, "ORDER_FULFILLED", order)  # Log order fulfillment
                                break  # Move to the next order if this one is fulfilled

            # Calculate the score
            total_score = 0
            for order in orders:
                if order.is_fulfilled() and order.fullfill_turn is not None:
                    score = (self.deadline - order.fullfill_turn) / self.deadline * 100
                    total_score += score

                    if log_callback:
                        log_callback(None, "ORDER_FULFILLED", order)  # Log fulfilled order

            Scores.append(total_score)
            print(f"Iteration {i + 1}: Score = {total_score}")
        
        solution_path_dir = "../data/solutions/"
        output_path = solution_path_dir + self.filename + "_solution_DumbSolver.txt"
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
