import os
from parser.dataset_parser import DatasetParser

def main():
    raw_data_dir = "../data/raw/"
    parsed_data_dir = "../data/parsed/"

    for filename in os.listdir(raw_data_dir):
        if filename.endswith(".in"):
            dataset_path = os.path.join(raw_data_dir, filename)
            output_filename = filename.replace(".in", ".txt")
            output_path = os.path.join(parsed_data_dir, output_filename)

            parser = DatasetParser(dataset_path)
            data = parser.parse()

            with open(output_path, 'w') as file:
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

if __name__ == "__main__":
    main()