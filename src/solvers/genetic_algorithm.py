import random
import copy
from deap import base, creator, tools, algorithms
from models.drone import Drone
from models.order import Order
from models.warehouse import Warehouse
from models.map import Map
from solvers.greedy_solver import GreedySolver

class GeneticSolver:
    def __init__(self, parsed_data):
        # System state initialization
        self.map = parsed_data["map"]
        self.drones = parsed_data["drones"]
        self.orders = parsed_data["orders"] 
        self.warehouses = parsed_data["warehouses"]
        self.deadline = parsed_data["deadline"]
        self.products = parsed_data["products"]
        self.product_weights = {p.product_id: p.weight for p in self.products}

        # Preserve original state templates
        self.original_warehouse_states = {
            w.warehouse_id: copy.deepcopy(w.inventory) for w in self.warehouses
        }
        self.original_order_states = {
            o.order_id: copy.deepcopy(o.items) for o in self.orders
        }
        self.original_drone_states = {
            d.drone_id: (copy.deepcopy(d.position), d.max_payload) for d in self.drones
        }

        # DEAP framework setup
        creator.create("FitnessMax", base.Fitness, weights=(1.0,))
        creator.create("Individual", list, fitness=creator.FitnessMax)

        self.toolbox = base.Toolbox()
        self.toolbox.register("individual", self.init_individual)
        self.toolbox.register("population", tools.initRepeat, list, self.toolbox.individual)
        self.toolbox.register("evaluate", self.evaluate_individual)
        self.toolbox.register("mate", self.crossover)
        self.toolbox.register("mutate", self.mutate_individual)
        self.toolbox.register("select", tools.selTournament, tournsize=3)

    def init_individual(self):
        """Generate initial individual with validity guarantees"""
        max_retries = 5
        for _ in range(max_retries):
            greedy_solver = GreedySolver({
                "map": self.map,
                "drones": copy.deepcopy(self.drones),
                "orders": copy.deepcopy(self.orders),
                "warehouses": copy.deepcopy(self.warehouses),
                "deadline": self.deadline,
                "products": self.products
            })
            solution = greedy_solver.solve()
            if solution:
                commands = solution.split("\n")[1:-1]  # Remove header/footer
                if len(commands) > 0:
                    return creator.Individual(commands)
        return creator.Individual([])

    def reset_system_state(self):
        """Reset all entities to their original state"""
        # Reset drones
        for drone in self.drones:
            original_pos, original_payload = self.original_drone_states[drone.drone_id]
            drone.position = original_pos
            drone.inventory = {}
            drone.turns_used = 0
            drone.max_payload = original_payload

        # Reset warehouses
        for warehouse in self.warehouses:
            warehouse.inventory = copy.deepcopy(
                self.original_warehouse_states[warehouse.warehouse_id]
            )

        # Reset orders
        for order in self.orders:
            order.items = copy.deepcopy(self.original_order_states[order.order_id])
            order.fullfill_turn = None

    def validate_command(self, parts):
        """Ensure command structure and IDs are valid"""
        if len(parts) < 5:
            return False
        try:
            drone_id = int(parts[0])
            action = parts[1]
            
            # Validate drone exists
            if drone_id >= len(self.drones) or drone_id < 0:
                return False

            if action == "L":
                warehouse_id = int(parts[2])
                product_id = int(parts[3])
                quantity = int(parts[4])
                return (
                    warehouse_id < len(self.warehouses) and
                    product_id < len(self.products) and
                    quantity > 0
                )
                
            elif action == "D":
                order_id = int(parts[2])
                product_id = int(parts[3])
                quantity = int(parts[4])
                return (
                    order_id < len(self.orders) and
                    product_id < len(self.products) and
                    quantity > 0
                )
                
            return False
        except ValueError:
            return False

    def evaluate_individual(self, individual):
        """Fitness evaluation with state protection"""
        self.reset_system_state()
        total_score = 0
        
        try:
            for command in individual:
                if not command.strip():
                    continue
                    
                parts = command.split()
                if not self.validate_command(parts):
                    continue

                drone_id = int(parts[0])
                action = parts[1]
                drone = self.drones[drone_id]

                if action == "L":
                    warehouse_id = int(parts[2])
                    product_id = int(parts[3])
                    quantity = int(parts[4])
                    warehouse = self.warehouses[warehouse_id]

                    if warehouse.has_product(product_id, quantity):
                        required_weight = quantity * self.product_weights[product_id]
                        if (sum(self.product_weights[p] * q for p, q in drone.inventory.items()) 
                            + required_weight) <= drone.max_payload:
                            drone.load(warehouse, product_id, quantity, self.map)

                elif action == "D":
                    order_id = int(parts[2])
                    product_id = int(parts[3])
                    quantity = int(parts[4])
                    order = self.orders[order_id]

                    if drone.inventory.get(product_id, 0) >= quantity:
                        drone.deliver(order, product_id, quantity, self.map)

            # Calculate actual fulfilled orders
            for order in self.orders:
                if order.is_fulfilled() and order.fullfill_turn is not None:
                    if order.fullfill_turn <= self.deadline:
                        score = ((self.deadline - order.fullfill_turn) / self.deadline) * 100
                        total_score += score

        except Exception as e:
            print(f"Evaluation error: {str(e)}")
            
        return (total_score,)

    def crossover(self, ind1, ind2):
        """Safe crossover with command validation"""
        if len(ind1) < 2 or len(ind2) < 2:
            return ind1, ind2

        try:
            max_cx_point = min(len(ind1), len(ind2)) - 1
            if max_cx_point < 1:
                return ind1, ind2

            cx_point = random.randint(1, max_cx_point)
            ind1[cx_point:], ind2[cx_point:] = ind2[cx_point:], ind1[cx_point:]
            
            # Validate crossover results
            ind1[:] = [cmd for cmd in ind1 if self.validate_command(cmd.split())]
            ind2[:] = [cmd for cmd in ind2 if self.validate_command(cmd.split())]
            
        except Exception as e:
            print(f"Crossover error: {str(e)}")
            
        return ind1, ind2

    def mutate_individual(self, individual):
        """Targeted mutation with validity checks"""
        if len(individual) == 0:
            return individual,

        valid_indices = [
            i for i, cmd in enumerate(individual) 
            if self.validate_command(cmd.split())
        ]
        
        if not valid_indices:
            return individual,

        idx = random.choice(valid_indices)
        parts = individual[idx].split()
        
        try:
            # Mutation type 1: Change warehouse
            if parts[1] == "L" and random.random() < 0.7:
                product_id = int(parts[3])
                quantity = int(parts[4])
                candidate_warehouses = [
                    w for w in self.warehouses
                    if w.has_product(product_id, quantity)
                ]
                if candidate_warehouses:
                    new_warehouse = random.choice(candidate_warehouses)
                    parts[2] = str(new_warehouse.warehouse_id)
                    
            # Mutation type 2: Optimize quantity
            elif parts[1] in ("L", "D") and random.random() < 0.3:
                max_quantity = int(parts[4])
                new_quantity = random.randint(1, max_quantity)
                parts[4] = str(new_quantity)
                
            # Mutation type 3: Drone reassignment
            elif random.random() < 0.4:
                new_drone = random.choice([
                    d for d in self.drones 
                    if d.max_payload >= int(parts[4]) * self.product_weights[int(parts[3])]
                ])
                parts[0] = str(new_drone.drone_id)
                
            individual[idx] = " ".join(parts)
            
            if not self.validate_command(parts):
                individual.pop(idx)  # Remove invalid mutations
                
        except Exception as e:
            print(f"Mutation error: {str(e)}")
            
        return individual,

    def solve(self, log_callback=None):
        """Evolutionary process with enhanced validation"""
        # Population initialization
        population = []
        while len(population) < 50:
            ind = self.toolbox.individual()
            if len(ind) > 0 and self.evaluate_individual(ind)[0] > 0:
                population.append(ind)

        # Evolutionary setup
        hof = tools.HallOfFame(1)
        stats = tools.Statistics(lambda ind: ind.fitness.values[0])
        stats.register("avg", lambda x: sum(x)/len(x) if x else 0)
        stats.register("max", max)
        stats.register("min", min)

        # Run evolution
        algorithms.eaSimple(
            population, self.toolbox,
            cxpb=0.6, mutpb=0.3, ngen=25,
            stats=stats, halloffame=hof, verbose=True
        )

        # Final validation and output
        best_commands = [
            cmd for cmd in hof[0] 
            if self.validate_command(cmd.split())
        ]
        
        # Verify final score matches reported
        final_score = self.evaluate_individual(best_commands)[0]
        
        output = [
            str(len(best_commands)),
            *best_commands,
            f"Total Score: {final_score}"
        ]
        
        return "\n".join(output)