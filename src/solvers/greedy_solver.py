from models.drone import Drone
from models.order import Order
from models.warehouse import Warehouse
from models.product import Product
from models.map import Map
import math  # For math.ceil

class GreedySolver:
    def __init__(self, parsed_data):
        self.map = parsed_data["map"]
        self.drones = parsed_data["drones"]
        self.orders = parsed_data["orders"]
        self.warehouses = parsed_data["warehouses"]
        self.deadline = parsed_data["deadline"]
        self.products = parsed_data["products"]  # List of Product objects
        self.product_weights = {p.product_id: p.weight for p in self.products}

    def solve(self, log_callback=None):
        commands = []
        # Sort orders by the number of items (ascending) to handle smaller orders first
        self.orders.sort(key=lambda o: sum(o.items.values()))
        
        for order in self.orders:
            # Create a copy of items to track remaining
            remaining_items = order.items.copy()
            # Process each product type in the order
            for product_id in list(remaining_items.keys()):
                needed = remaining_items[product_id]
                if needed <= 0:
                    continue
                # Find all warehouses that have this product
                candidate_warehouses = [w for w in self.warehouses if w.has_product(product_id, 1)]
                if not candidate_warehouses:
                    if log_callback:
                        log_callback(None, "NO_WAREHOUSE", order)  # Log if no warehouse
                    continue  # No warehouse has this product
                # Sort warehouses by distance to order's position (closest first)
                candidate_warehouses.sort(key=lambda w: self.map.distance(w.position, order.position))
                
                for warehouse in candidate_warehouses:
                    while needed > 0 and warehouse.has_product(product_id, 1):
                        # Find a drone that can handle this
                        # Sort drones by their current turns + time to fulfill
                        possible_drones = []
                        for drone in self.drones:
                            # Calculate the required weight for 1 item
                            product_weight = self.product_weights[product_id]
                            # Check if drone can carry at least one
                            current_load = sum(qty * self.product_weights[pid] for pid, qty in drone.inventory.items())
                            if current_load + product_weight > drone.max_payload:
                                continue  # Can't carry even one
                            # Compute max possible to carry
                            max_possible = min(
                                needed,
                                warehouse.inventory[product_id],
                                (drone.max_payload - current_load) // product_weight
                            )
                            if max_possible <= 0:
                                continue
                            # Calculate time
                            distance_to_warehouse = self.map.distance(drone.position, warehouse.position)
                            distance_to_order = self.map.distance(warehouse.position, order.position)
                            total_time = distance_to_warehouse + 1 + distance_to_order + 1
                            if drone.turns_used + total_time > self.deadline:
                                continue
                            possible_drones.append((drone, max_possible, total_time))
                        
                        if not possible_drones:
                            if log_callback:
                                log_callback(None, "NO_DRONE", order)  # Log if no drone available
                            break  # No drones can handle this now
                        # Select the drone with the earliest completion time
                        possible_drones.sort(key=lambda x: (x[0].turns_used + x[2], -x[1]))
                        best_drone, max_possible, total_time = possible_drones[0]
                        
                        # Determine actual quantity to load (max possible)
                        quantity = min(max_possible, needed, warehouse.inventory[product_id])
                        if quantity <= 0:
                            break
                        
                        # Generate commands
                        # Load command
                        commands.append(f"{best_drone.drone_id} L {warehouse.warehouse_id} {product_id} {quantity}")
                        # Deliver command
                        commands.append(f"{best_drone.drone_id} D {order.order_id} {product_id} {quantity}")
                        
                        # Update drone's state (simulate the operations)
                        # Move to warehouse
                        best_drone.move_to(warehouse.position, self.map)
                        # Load
                        best_drone.load(warehouse, product_id, quantity, self.map)
                        # Move to order
                        best_drone.move_to(order.position, self.map)
                        # Deliver
                        best_drone.deliver(order, product_id, quantity, self.map)
                        
                        # Log the actions for the visualizer
                        if log_callback:
                            log_callback(best_drone, "LOAD", order)  # Log loading
                            log_callback(best_drone, "DELIVER", order)  # Log delivery
                        
                        # Update remaining items
                        needed -= quantity
                        remaining_items[product_id] -= quantity
                        if remaining_items[product_id] == 0:
                            del remaining_items[product_id]
                        if needed == 0:
                            break
                    if needed == 0:
                        break

        # Calculate the score
        total_score = 0
        for order in self.orders:
            if order.is_fulfilled() and order.fullfill_turn is not None:
                # Calculate the score for this order
                score = math.ceil((self.deadline - order.fullfill_turn) / self.deadline * 100)
                total_score += score

                # Log fulfilled order for visualizer
                if log_callback:
                    log_callback(None, "ORDER_FULFILLED", order)  # Log fulfilled order

        # Prepare the output
        output = [str(len(commands))]
        output.extend(commands)
        output.append(f"\nTotal Score: {total_score}")
        if log_callback:
            log_callback(None, "FINISHED", None)  # Log finished
        return '\n'.join(output)
