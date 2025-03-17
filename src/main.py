import os
from parser.dataset_parser import DatasetParser
from solvers.greedy_solver import GreedySolver  # Import the Solver class

def main():
    raw_data_dir = "../data/raw/"
    parsed_data_dir = "../data/parsed/"
    solution_dir = "../data/solutions/"  # Directory for solution files

    # Create the solutions directory if it doesn't exist
    os.makedirs(solution_dir, exist_ok=True)

    for filename in os.listdir(raw_data_dir):
        if filename.endswith(".in"):
            dataset_path = os.path.join(raw_data_dir, filename)
            parsed_output_filename = filename.replace(".in", "_parsed.txt")
            solution_output_filename = filename.replace(".in", "_solution.txt")
            
            # Paths for parsed and solution files
            parsed_output_path = os.path.join(parsed_data_dir, parsed_output_filename)
            solution_output_path = os.path.join(solution_dir, solution_output_filename)

            # Parse the dataset
            parser = DatasetParser(dataset_path)
            data = parser.parse()

            # Write basic simulation information to the parsed output file
            with open(parsed_output_path, 'w') as parsed_file:
                parsed_file.write(f"Map size: {data['map'].rows}x{data['map'].cols}\n")
                parsed_file.write(f"Number of drones: {len(data['drones'])}\n")
                parsed_file.write(f"Simulation deadline: {data['deadline']}\n")
                parsed_file.write(f"Max drone payload: {data['drones'][0].max_payload}\n")
                
                parsed_file.write(f"\nProducts:\n")
                for product in data['products']:
                    parsed_file.write(f"- Product {product.product_id}: {product.weight}u\n")

                parsed_file.write(f"\nWarehouses:\n")
                for warehouse in data['warehouses']:
                    parsed_file.write(f"- Warehouse {warehouse.warehouse_id} at {warehouse.position} with inventory {warehouse.inventory}\n")

                parsed_file.write(f"\nOrders:\n")
                for order in data['orders']:
                    parsed_file.write(f"- Order {order.order_id} at {order.position} with items {order.items}\n")

            # Solve the problem using the Solver
            solver = GreedySolver(data)
            commands = solver.solve()

            # Write the solver's output (commands and score) to the solution file
            with open(solution_output_path, 'w') as solution_file:
                solution_file.write(commands)


if __name__ == "__main__":
    main()