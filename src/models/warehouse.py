class Warehouse:
    def __init__(self, warehouse_id, position, inventory):
        self.warehouse_id = warehouse_id
        self.position = position  # (row, col)
        self.inventory = inventory  # {product_id: quantity}

    def has_product(self, product_id, quantity):
        return self.inventory.get(product_id, 0) >= quantity

    def remove_product(self, product_id, quantity):
        if self.has_product(product_id, quantity):
            self.inventory[product_id] -= quantity

    def add_product(self, product_id, quantity):
        self.inventory[product_id] = self.inventory.get(product_id, 0) + quantity
