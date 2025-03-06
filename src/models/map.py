import math

class Map:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
    
    def is_valid_position(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def distance(self, pos1, pos2):
        return math.ceil(math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2))
