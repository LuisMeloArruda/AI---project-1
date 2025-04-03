import random
import math
from typing import List, Tuple, Dict
from collections import defaultdict

class Order:
    def __init__(self, order_id: int, position: Tuple[int, int], items: int):
        self.order_id = order_id
        self.position = position
        self.items = items

class Warehouse:
    def __init__(self, warehouse_id: int, position: Tuple[int, int]):
        self.warehouse_id = warehouse_id
        self.position = position

class Drone:
    def __init__(self, drone_id: int, position: Tuple[int, int]):
        self.drone_id = drone_id
        self.position = position
        self.time_used = 0

def distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    return math.ceil(math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2))

def evaluate(chromosome: List[Tuple[int, int]], warehouse: Warehouse, 
             orders: List[Order], drones: List[Drone], deadline: int) -> Tuple[float, float]:
    drone_times = [0] * len(drones)
    drone_positions = [warehouse.position for _ in drones]
    order_requirements = {order.order_id: order.items for order in orders}
    order_deliveries = {order.order_id: 0 for order in orders}
    order_completion = {order.order_id: -1 for order in orders}

    for drone_id, order_id in chromosome:
        if order_deliveries[order_id] >= order_requirements[order_id]:
            continue
            
        order = next((o for o in orders if o.order_id == order_id), None)
        if not order:
            continue
            
        if drone_positions[drone_id] != warehouse.position:
            dist = distance(drone_positions[drone_id], warehouse.position)
            drone_times[drone_id] += dist
            drone_positions[drone_id] = warehouse.position
            
        dist = distance(warehouse.position, order.position)
        drone_times[drone_id] += dist + 2
        drone_positions[drone_id] = order.position
        
        order_deliveries[order_id] += 1
        
        if order_deliveries[order_id] == order_requirements[order_id]:
            order_completion[order_id] = drone_times[drone_id]

    total_score = 0.0
    for order in orders:
        if order_completion[order.order_id] == -1:
            continue
        t = order_completion[order.order_id]
        if t > deadline:
            continue
        score = math.ceil((deadline - t) / deadline * 100)
        total_score += score

    makespan = max(drone_times)
    
    unfulfilled = sum(1 for oid in order_requirements if order_completion[oid] == -1)
    late = sum(1 for oid in order_requirements if order_completion[oid] > deadline and order_completion[oid] != -1)
    
    penalty = (unfulfilled + late) * 1000
    return (max(0, total_score - penalty), makespan)

def generate_initial_population(pop_size: int, num_drones: int, orders: List[Order]) -> List[List[Tuple[int, int]]]:
    population = []
    order_ids = [oid for o in orders for oid in [o.order_id] * o.items]
    
    for _ in range(pop_size):
        chromosome = [(random.randint(0, num_drones-1), oid) for oid in order_ids]
        random.shuffle(chromosome)
        population.append(chromosome)
    return population


def hill_climbing(warehouse: Warehouse, orders: List[Order], drones: List[Drone], 
                 deadline: int, max_iterations: int = 1000) -> List[Tuple[int, int]]:
    # Generate initial solution
    order_ids = [oid for o in orders for oid in [o.order_id] * o.items]
    current_solution = [(random.randint(0, len(drones)-1), oid) for oid in order_ids]
    random.shuffle(current_solution)
    current_score, _ = evaluate(current_solution, warehouse, orders, drones, deadline)
    
    for iteration in range(max_iterations):
        # Generate neighbor by swapping two random deliveries
        neighbor = current_solution.copy()
        i, j = random.sample(range(len(neighbor)), 2)
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        
        # Randomly change a drone assignment
        if random.random() < 0.3:
            idx = random.randint(0, len(neighbor)-1)
            neighbor[idx] = (random.randint(0, len(drones)-1), neighbor[idx][1])
        
        neighbor_score, _ = evaluate(neighbor, warehouse, orders, drones, deadline)
        
        if neighbor_score > current_score:
            current_solution = neighbor
            current_score = neighbor_score
            
        if iteration % 100 == 0:
            print(f"Iteration {iteration}: Current Score = {current_score}")
    
    return current_solution


def simulated_annealing(warehouse: Warehouse, orders: List[Order], drones: List[Drone],
                       deadline: int, max_iterations: int = 5000) -> List[Tuple[int, int]]:
    # Generate initial solution
    order_ids = [oid for o in orders for oid in [o.order_id] * o.items]
    current_solution = [(random.randint(0, len(drones)-1), oid) for oid in order_ids]
    random.shuffle(current_solution)
    current_score, _ = evaluate(current_solution, warehouse, orders, drones, deadline)
    
    best_solution = current_solution.copy()
    best_score = current_score
    
    # Initial temperature and cooling rate
    temperature = 1000.0
    cooling_rate = 0.003
    
    for iteration in range(max_iterations):
        # Generate neighbor
        neighbor = current_solution.copy()
        
        # Apply different mutation operations randomly
        mutation_type = random.random()
        if mutation_type < 0.3:  # Swap two deliveries
            i, j = random.sample(range(len(neighbor)), 2)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        elif mutation_type < 0.6:  # Change drone assignment
            idx = random.randint(0, len(neighbor)-1)
            neighbor[idx] = (random.randint(0, len(drones)-1), neighbor[idx][1])
        else:  # Reverse a random segment
            i, j = sorted(random.sample(range(len(neighbor)), 2))
            neighbor[i:j+1] = reversed(neighbor[i:j+1])
        
        neighbor_score, _ = evaluate(neighbor, warehouse, orders, drones, deadline)
        
        # Calculate acceptance probability
        if neighbor_score > current_score:
            acceptance_prob = 1.0
        else:
            score_diff = current_score - neighbor_score
            acceptance_prob = math.exp(-score_diff / temperature)
        
        if random.random() < acceptance_prob:
            current_solution = neighbor
            current_score = neighbor_score
            
            if current_score > best_score:
                best_solution = current_solution.copy()
                best_score = current_score
        
        # Cool down
        temperature *= 1 - cooling_rate
        
        if iteration % 500 == 0:
            print(f"Iteration {iteration}: Temp={temperature:.2f}, Best Score={best_score}")
    
    return best_solution


def improved_genetic_algorithm(warehouse: Warehouse, orders: List[Order], 
                             drones: List[Drone], pop_size: int, 
                             generations: int, deadline: int) -> List[Tuple[int, int]]:
    
        # Dynamic mutation parameters
        initial_mutation_rate = 0.4
        min_mutation_rate = 0.1
        mutation_decay = 0.99
        
        # Initialize population
        population = generate_initial_population(pop_size, len(drones), orders)
        best_score = -float('inf')
        best_chromosome = None
        mutation_rate = initial_mutation_rate
        
        for gen in range(generations):
            # Evaluate population
            scores = []
            for chromo in population:
                score, _ = evaluate(chromo, warehouse, orders, drones, deadline)
                scores.append(score)
                if score > best_score:
                    best_score = score
                    best_chromosome = chromo.copy()
            
            # Adaptive mutation rate
            mutation_rate = max(min_mutation_rate, mutation_rate * mutation_decay)
            
            # Tournament selection with size 3
            parents = []
            for _ in range(pop_size):
                candidates = random.sample(list(zip(population, scores)), k=3)
                parents.append(max(candidates, key=lambda x: x[1])[0])
            
            # Enhanced crossover and mutation
            new_population = []
            for i in range(0, pop_size, 2):
                if i+1 >= pop_size:
                    new_population.append(parents[i])
                    continue
                    
                p1, p2 = parents[i], parents[i+1]
                
                # Order-based crossover
                if random.random() < 0.8:  # High crossover probability
                    # Select random segment from p1
                    start, end = sorted(random.sample(range(len(p1)), 2))
                    segment = p1[start:end]
                    
                    # Create child by preserving order from p2 while keeping p1's segment
                    remaining = [gene for gene in p2 if gene not in segment]
                    child = remaining[:start] + segment + remaining[start:]
                else:
                    child = p1.copy()
                
                # Apply smart mutation
                child = smart_mutation(child, mutation_rate, len(drones), orders)
                new_population.append(child)
            
            # Elitism - keep best solution
            population = new_population
            if gen % 10 == 0:
                population[-1] = best_chromosome
            
            # Diversity injection if stagnating
            if gen > 50 and len(set(scores)) < 5:
                population.extend(generate_initial_population(pop_size//4, len(drones), orders))
                population = population[:pop_size]  # Trim back to original size
            
            if gen % 50 == 0:
                print(f"Gen {gen}: Best={best_score}, Avg={sum(scores)/len(scores):.1f}, Mut={mutation_rate:.3f}")
        
        return best_chromosome

def smart_mutation(chromosome: List[Tuple[int, int]], rate: float, 
                    num_drones: int, orders: List[Order]) -> List[Tuple[int, int]]:
        """Enhanced mutation operator"""
        mutated = chromosome.copy()
        
        # Mutation type 1: Swap deliveries
        if random.random() < rate:
            i, j = random.sample(range(len(mutated)), 2)
            mutated[i], mutated[j] = mutated[j], mutated[i]
        
        # Mutation type 2: Change drone assignment
        if random.random() < rate:
            idx = random.randint(0, len(mutated)-1)
            mutated[idx] = (random.randint(0, num_drones-1), mutated[idx][1])
        
        # Mutation type 3: Cluster similar orders
        if random.random() < rate/3:
            order_groups = defaultdict(list)
            for idx, (_, oid) in enumerate(mutated):
                order_groups[oid].append(idx)
            
            for oid, indices in order_groups.items():
                if len(indices) > 1 and random.random() < 0.7:
                    # Group these deliveries together
                    start_pos = random.randint(0, len(mutated)-len(indices))
                    for new_pos, idx in enumerate(indices, start=start_pos):
                        if new_pos < len(mutated):
                            mutated[new_pos], mutated[idx] = mutated[idx], mutated[new_pos]
        
        return mutated


def main():
    warehouse = Warehouse(0, (0, 0))

    orders = [
        Order(0, (2, 3), 2),
        Order(1, (5, 5), 3),
        Order(2, (8, 2), 1),
        Order(3, (7, 9), 4),
        Order(4, (10, 10), 2),
        Order(5, (12, 4), 3),
        Order(6, (15, 5), 1),
        Order(7, (18, 8), 2),
        Order(8, (20, 3), 5),
        Order(9, (4, 14), 2),
        Order(10, (3, 18), 1),
        Order(11, (6, 16), 3),
        Order(12, (8, 19), 4),
        Order(13, (11, 17), 2),
        Order(14, (14, 15), 1),
        Order(15, (17, 13), 5),
        Order(16, (19, 12), 3),
        Order(17, (1, 7), 4),
        Order(18, (5, 8), 2),
        Order(19, (9, 6), 3),
        Order(20, (13, 3), 1),
        Order(21, (16, 2), 2),
        Order(22, (18, 1), 4),
        Order(23, (19, 7), 3),
        Order(24, (3, 10), 5),
        Order(25, (7, 12), 2),
        Order(26, (10, 14), 1),
        Order(27, (12, 18), 3),
        Order(28, (14, 20), 4),
        Order(29, (17, 17), 2),
        Order(30, (19, 15), 1),
        Order(31, (2, 19), 3),
        Order(32, (4, 5), 4),
        Order(33, (6, 3), 2),
        Order(34, (9, 1), 5),
        Order(35, (11, 7), 3),
        Order(36, (13, 9), 2),
        Order(37, (15, 12), 1),
        Order(38, (18, 14), 4),
        Order(39, (20, 10), 3),
        Order(40, (1, 2), 5),
        Order(41, (3, 4), 2),
        Order(42, (6, 6), 1),
        Order(43, (9, 8), 3),
        Order(44, (11, 11), 4),
        Order(45, (14, 13), 2),
        Order(46, (16, 16), 1),
        Order(47, (19, 18), 3),
        Order(48, (2, 12), 4),
        Order(49, (5, 14), 2),
        Order(50, (8, 16), 5),
        Order(51, (11, 19), 3),
        Order(52, (13, 20), 1),
        Order(53, (16, 18), 2),
        Order(54, (18, 17), 4),
        Order(55, (20, 15), 3),
        Order(56, (1, 9), 5),
        Order(57, (4, 7), 2),
        Order(58, (7, 5), 1),
        Order(59, (10, 3), 3),
        Order(60, (12, 6), 4),
        Order(61, (15, 8), 2),
        Order(62, (17, 11), 1),
        Order(63, (19, 13), 5),
        Order(64, (20, 20), 3),
        Order(65, (2, 17), 4),
        Order(66, (5, 19), 2),
        Order(67, (8, 14), 1),
        Order(68, (11, 12), 3),
        Order(69, (13, 10), 4),
        Order(70, (16, 7), 2),
        Order(71, (18, 5), 1),
        Order(72, (20, 2), 5),
        Order(73, (3, 15), 3),
        Order(74, (6, 17), 4),
        Order(75, (9, 20), 2),
        Order(76, (12, 15), 1),
        Order(77, (15, 13), 5),
        Order(78, (18, 10), 3),
        Order(79, (20, 8), 4),
        Order(80, (1, 6), 2),
        Order(81, (4, 8), 1),
        Order(82, (7, 11), 3),
        Order(83, (10, 13), 4),
        Order(84, (13, 16), 2),
        Order(85, (16, 19), 1),
        Order(86, (18, 20), 5),
        Order(87, (20, 18), 3),
        Order(88, (2, 10), 4),
        Order(89, (5, 12), 2),
        Order(90, (8, 9), 1),
        Order(91, (11, 6), 3),
        Order(92, (14, 4), 4),
        Order(93, (17, 2), 2),
        Order(94, (19, 1), 1),
        Order(95, (20, 5), 5),
        Order(96, (3, 18), 3),
        Order(97, (6, 15), 4),
        Order(98, (9, 17), 2),
        Order(99, (12, 14), 1),
    ]

    drones = [Drone(i, warehouse.position) for i in range(20)]

    deadline = 10000

    
    print("Running Hill Climbing:")
    hc_solution = hill_climbing(warehouse, orders, drones, deadline)
    hc_score, hc_makespan = evaluate(hc_solution, warehouse, orders, drones, deadline)
    print(f"\nHill Climbing - Score: {hc_score}, Makespan: {hc_makespan}")
    
    print("\nRunning Simulated Annealing:")
    sa_solution = simulated_annealing(warehouse, orders, drones, deadline)
    sa_score, sa_makespan = evaluate(sa_solution, warehouse, orders, drones, deadline)
    print(f"\nSimulated Annealing - Score: {sa_score}, Makespan: {sa_makespan}")

    print("\nRunning Improved Genetic Algorithm:")
    ig_solution = improved_genetic_algorithm(warehouse, orders, drones, 75, 2000, deadline)
    ig_score, ig_makespan = evaluate(ig_solution, warehouse, orders, drones, deadline)
    print(f"\nImproved Genetic Algorithm - Score: {ig_score}, Makespan: {ig_makespan}")

if __name__ == "__main__":
    main()