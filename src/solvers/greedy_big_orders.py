from models.drone import Drone
from models.order import Order
from models.warehouse import Warehouse
from models.product import Product
from models.map import Map
import math  # For math.ceil

class GreedyBigOrdersFirst:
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
        # Sort orders by the number of items (descending) to handle bigger orders first
        self.orders.sort(key=lambda o: sum(o.items.values()), reverse=True)
        
        for order in self.orders:

            remaining_items = order.items.copy()
            
            while remaining_items:
                candidate_warehouses = [w for w in self.warehouses if any(w.has_product(pid, 1) for pid in remaining_items)]
                if not candidate_warehouses:
                    if log_callback:
                        log_callback(None, "NO_WAREHOUSE", order)
                    break
                candidate_warehouses.sort(key=lambda w: self.map.distance(w.position, order.position))
                
                warehouse = candidate_warehouses[0]  # Escolhe o armazém mais próximo
                
                for drone in sorted(self.drones, key=lambda d: d.turns_used):
                    if drone.turns_used >= self.deadline:
                        continue
                    
                    current_load = sum(qty * self.product_weights[pid] for pid, qty in drone.inventory.items())
                    available_capacity = drone.max_payload - current_load
                    
                    if available_capacity <= 0:
                        continue
                    
                    selected_items = {}
                    for product_id, needed in list(remaining_items.items()):
                        if warehouse.has_product(product_id, 1):
                            max_possible = min(needed, warehouse.inventory[product_id], available_capacity // self.product_weights[product_id])
                            if max_possible > 0:
                                selected_items[product_id] = max_possible
                                available_capacity -= max_possible * self.product_weights[product_id]
                            
                    if not selected_items:
                        continue
                    
                    drone.move_to(warehouse.position, self.map)
                    for product_id, quantity in selected_items.items():
                        commands.append(f"{drone.drone_id} L {warehouse.warehouse_id} {product_id} {quantity}")
                        drone.load(warehouse, product_id, quantity, self.map)
                    
                    drone.move_to(order.position, self.map)
                    for product_id, quantity in selected_items.items():
                        commands.append(f"{drone.drone_id} D {order.order_id} {product_id} {quantity}")
                        drone.deliver(order, product_id, quantity, self.map)
                    
                    if log_callback:
                        log_callback(drone, "LOAD", order)
                        log_callback(drone, "DELIVER", order)
                    
                    for product_id, quantity in selected_items.items():
                        remaining_items[product_id] -= quantity
                        if remaining_items[product_id] == 0:
                            del remaining_items[product_id]
                    
                    if not remaining_items:
                        break
        
        total_score = 0
        for order in self.orders:
            if order.is_fulfilled() and order.fullfill_turn is not None:
                score = math.ceil((self.deadline - order.fullfill_turn) / self.deadline * 100)
                total_score += score
                if log_callback:
                    log_callback(None, "ORDER_FULFILLED", order)
        
        output = [str(len(commands))]
        output.extend(commands)
        output.append(f"\nTotal Score: {total_score}")
        if log_callback:
            log_callback(None, "FINISHED", None)
        return '\n'.join(output)
