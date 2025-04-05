import os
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

if __name__ == "__main__":
    # Directory containing dataset files
    raw_data_dir = "../data/raw/"
    parsed_data_dir = "../data/parsed/"
    
    # Iterate over all files in the dataset directory
    for filename in os.listdir(raw_data_dir):
        if filename.endswith(".in"):  # Check for input files
            file_path = os.path.join(raw_data_dir, filename)
            output_filename = filename.replace(".in", "_parsed.txt")
            output_path = os.path.join(parsed_data_dir, output_filename)
            if os.path.isfile(file_path):  # Ensure it's a file
                print(f"Parsing file: {file_path}")
                parser = DatasetParser(file_path)
                data = parser.parse()
                with open(output_path, "w") as file:
                    file.write(f"Map size: {data['map'].rows}x{data['map'].cols}\n")
                    file.write(f"Number of drones: {len(data['drones'])}\n")
                    file.write(f"Simulation deadline: {data['deadline']}\n")
                    file.write(f"Max drone payload: {data['drones'][0].max_payload}\n")

                    file.write(f"\nProducts:\n")
                    for product in data['products']:
                        file.write(f"- Product {product.product_id}: {product.weight}u\n")

                    file.write(f"\nWarehouses:\n")
                    for warehouse in data['warehouses']:
                        file.write(f"- Warehouse {warehouse.warehouse_id} at {warehouse.position} with inventory {warehouse.inventory}\n")

                    file.write(f"\nOrders:\n")
                    for order in data['orders']:
                        file.write(f"- Order {order.order_id} at {order.position} with items {order.items}\n")

