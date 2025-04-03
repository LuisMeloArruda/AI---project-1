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

def selection(population: List[List[Tuple[int, int]]], warehouse: Warehouse, 
              orders: List[Order], drones: List[Drone], deadline: int) -> List[List[Tuple[int, int]]]:
    fitnesses = [evaluate(chromo, warehouse, orders, drones, deadline)[0] for chromo in population]
    max_fitness = max(fitnesses)
    if max_fitness <= 0:
        return random.choices(population, k=len(population))
    
    scaled = [f - min(fitnesses) + 1 for f in fitnesses]
    total = sum(scaled)
    probs = [s/total for s in scaled]
    return random.choices(population, weights=probs, k=len(population))

def crossover(p1: List[Tuple[int, int]], p2: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if len(p1) <= 1:  # Handle very short chromosomes
        return p1.copy()
    pt = random.randint(1, len(p1)-1)
    return p1[:pt] + p2[pt:]

def mutation(chromosome: List[Tuple[int, int]], rate: float, num_drones: int) -> List[Tuple[int, int]]:
    for i in range(len(chromosome)):
        if random.random() < rate:
            chromosome[i] = (random.randint(0, num_drones-1), chromosome[i][1])
    return chromosome

def genetic_algorithm(warehouse: Warehouse, orders: List[Order], 
                      drones: List[Drone], pop_size: int, 
                      generations: int, mutation_rate: float,
                      deadline: int) -> List[Tuple[int, int]]:
    
    population = generate_initial_population(pop_size, len(drones), orders)
    best_score = -float('inf')
    best_chromosome = None
    
    for gen in range(generations):
        scores = []
        for chromo in population:
            score, _ = evaluate(chromo, warehouse, orders, drones, deadline)
            scores.append(score)
            if score > best_score:
                best_score = score
                best_chromosome = chromo.copy()
        
        if gen % 10 == 0 or gen == generations-1:
            avg = sum(scores)/len(scores)
            print(f"Gen {gen}: Best={best_score}, Avg={avg:.1f}")
        
        parents = selection(population, warehouse, orders, drones, deadline)
        
        new_pop = []
        for i in range(0, len(parents), 2):
            if i+1 >= len(parents):
                new_pop.append(parents[i])
                continue
                
            p1, p2 = parents[i], parents[i+1]
            c1 = crossover(p1, p2)
            c2 = crossover(p2, p1)
            new_pop.extend([
                mutation(c1, mutation_rate, len(drones)),
                mutation(c2, mutation_rate, len(drones))
            ])
        population = new_pop
    
    return best_chromosome

def main():
    warehouse = Warehouse(0, (0, 0))
    
    orders = [
        Order(0, (5, 0), 3),    # 3 items
        Order(1, (0, 5), 2),    # 2 items
        Order(2, (8, 8), 4),    # 4 items
        Order(3, (2, 10), 1),   # 1 item
        Order(4, (10, 2), 2),   # 2 items
        Order(5, (7, 3), 3),    # 3 items
        Order(6, (3, 7), 2),    # 2 items
        Order(7, (12, 0), 1),   # 1 item
        Order(8, (0, 12), 3),   # 3 items
        Order(9, (6, 6), 2),    # 2 items
        Order(10, (9, 4), 1),   # 1 item
        Order(11, (4, 9), 2),   # 2 items
        Order(12, (15, 15), 1), # 1 item (far away)
        Order(13, (1, 14), 3),  # 3 items
        Order(14, (14, 1), 2)   # 2 items
    ]
    
    drones = [Drone(i, warehouse.position) for i in range(10)]
    
    # Genetic algorithm parameters
    pop_size = 200
    generations = 500
    mutation_rate = 0.5
    deadline = 200 
    
    print("Running genetic algorithm with:")
    print(f"- {len(orders)} orders")
    print(f"- {sum(o.items for o in orders)} total items")
    print(f"- {len(drones)} drones")
    print(f"- Deadline: {deadline} turns")
    
    solution = genetic_algorithm(
        warehouse, orders, drones, 
        pop_size, generations, mutation_rate,
        deadline
    )
    
    # Evaluation
    final_score, makespan = evaluate(solution, warehouse, orders, drones, deadline)
    print(f"\nFinal Score: {final_score}")
    print(f"Makespan: {makespan} turns")
    
    # Detailed statistics
    print("\nOrder fulfillment:")
    order_deliveries = defaultdict(int)
    for _, order_id in solution:
        order_deliveries[order_id] += 1
    
    for order in orders:
        fulfilled = order_deliveries.get(order.order_id, 0)
        print(f"Order {order.order_id}: {fulfilled}/{order.items} items")
    
    print("\nDrone workloads:")
    drone_work = defaultdict(int)
    for drone_id, _ in solution:
        drone_work[drone_id] += 1
    
    for drone_id in sorted(drone_work.keys()):
        print(f"Drone {drone_id}: {drone_work[drone_id]} deliveries")

if __name__ == "__main__":
    main()