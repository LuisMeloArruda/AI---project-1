class Drone:
    def __init__(self, drone_id, position, max_payload):
        self.drone_id = drone_id
        self.position = position  # (row, col)
        self.max_payload = max_payload
        self.inventory = {}  # {product_id: quantity}
        self.turns_used = 0

    def move_to(self, destination, grid):
        distance = grid.distance(self.position, destination)
        self.position = destination
        self.turns_used += distance
        return distance

    def load(self, warehouse, product_id, quantity, grid):
        if warehouse.has_product(product_id, quantity):
            # Get the weight of the product from the Map class
            product_weight = grid.get_product_weight(product_id)
            total_weight = quantity * product_weight
            
            # Calculate the current load of the drone
            current_load = sum(
                self.inventory.get(pid, 0) * grid.get_product_weight(pid) for pid in self.inventory
            )
            
            # Check if the drone can carry the additional weight
            if current_load + total_weight <= self.max_payload:
                # Move to the warehouse and load the product
                self.turns_used += self.move_to(warehouse.position, grid) + 1
                warehouse.remove_product(product_id, quantity)
                self.inventory[product_id] = self.inventory.get(product_id, 0) + quantity

    def deliver(self, order, product_id, quantity, grid):
        if self.inventory.get(product_id, 0) >= quantity:
            self.turns_used += self.move_to(order.position, grid) + 1
            self.inventory[product_id] -= quantity
            order.fulfill_item(product_id, quantity)
            if order.is_fulfilled():
                order.fullfill_turn = self.turns_used

    def unload(self, warehouse, product_id, quantity, grid):
        if self.inventory.get(product_id, 0) >= quantity:
            self.turns_used += self.move_to(warehouse.position, grid) + 1
            self.inventory[product_id] -= quantity
            warehouse.add_product(product_id, quantity)

    def wait(self, turns):
        self.turns_used += turns