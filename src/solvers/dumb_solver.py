import random
import copy
import matplotlib.pyplot as plt  # Import matplotlib

class DumbSolver:
    def __init__(self, parsed_data):
        self.map = parsed_data["map"]
        self.drones = parsed_data["drones"]
        self.orders = parsed_data["orders"]
        self.warehouses = parsed_data["warehouses"]
        self.deadline = parsed_data["deadline"]
        self.products = parsed_data["products"]
        self.product_weights = {p.product_id: p.weight for p in self.products}

    def solve(self, log_callback=None):
        Scores = []
        for i in range(100):
            random.seed(i)  # Seed for reproducibility

            # Make deep copies of the data structures
            orders = copy.deepcopy(self.orders)
            drones = copy.deepcopy(self.drones)
            warehouses = copy.deepcopy(self.warehouses)

            commands = []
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

                            # Generate commands
                            commands.append(f"{drone.drone_id} L {warehouse.warehouse_id} {product_id} {max_possible}")
                            commands.append(f"{drone.drone_id} D {order.order_id} {product_id} {max_possible}")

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
        
        avg_score = sum(Scores) / len(Scores)
        print(f"Average Score: {avg_score}")
        # Generate boxplot
        plt.boxplot(Scores, vert=False)
        plt.title('Scores Distribution')
        plt.xlabel('Scores')
        plt.show()
