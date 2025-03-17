from models.map import Map
from models.product import Product
from models.warehouse import Warehouse
from models.order import Order
from models.drone import Drone

class DatasetParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.rows = 0
        self.cols = 0
        self.num_drones = 0
        self.deadline = 0
        self.max_payload = 0
        self.products = []
        self.warehouses = []
        self.orders = []

    def parse(self):
        with open(self.file_path, "r") as file:
            lines = file.readlines()
        
        index = 0
        
        # Read simulation parameters
        self.rows, self.cols, self.num_drones, self.deadline, self.max_payload = map(int, lines[index].split())
        index += 1

        # Read product types and weights
        num_products = int(lines[index])
        index += 1
        product_weights = list(map(int, lines[index].split()))
        index += 1
        
        self.products = [Product(i, weight) for i, weight in enumerate(product_weights)]

        # Read warehouses
        num_warehouses = int(lines[index])
        index += 1
        for i in range(num_warehouses):
            row, col = map(int, lines[index].split())
            index += 1
            inventory = list(map(int, lines[index].split()))
            index += 1
            self.warehouses.append(Warehouse(i, (row, col), {p: inventory[p] for p in range(num_products)}))

        # Read orders
        num_orders = int(lines[index])
        index += 1
        for i in range(num_orders):
            row, col = map(int, lines[index].split())
            index += 1
            num_items = int(lines[index])
            index += 1
            items = list(map(int, lines[index].split()))
            index += 1
            order_items = {}
            for item in items:
                order_items[item] = order_items.get(item, 0) + 1
            self.orders.append(Order(i, (row, col), order_items))

        # Create the Map object with products
        map_obj = Map(self.rows, self.cols, self.products)

        return {
            "map": map_obj,
            "drones": [Drone(i, self.warehouses[0].position, self.max_payload) for i in range(self.num_drones)],
            "products": self.products,
            "warehouses": self.warehouses,
            "orders": self.orders,
            "deadline": self.deadline
        }