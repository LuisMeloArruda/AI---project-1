from typing import Tuple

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