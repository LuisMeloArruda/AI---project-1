import math

class Map:
    def __init__(self, rows, cols, products):
        self.rows = rows
        self.cols = cols
        self.products = products  # List of Product objects

    def is_valid_position(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def distance(self, pos1, pos2):
        return math.ceil(math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2))

    def get_product_weight(self, product_id):
        # Retrieve the weight of a product by its ID
        for product in self.products:
            if product.product_id == product_id:
                return product.weight
        raise ValueError(f"Product with ID {product_id} not found")