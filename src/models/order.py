class Order:
    def __init__(self, order_id, position, items):
        self.order_id = order_id
        self.position = position  # (row, col)
        self.items = items  # {product_id: quantity}
        self.fullfill_turn = None

    def is_fulfilled(self):
        return all(qty == 0 for qty in self.items.values())

    def fulfill_item(self, product_id, quantity):
        if product_id in self.items and self.items[product_id] >= quantity:
            self.items[product_id] -= quantity
