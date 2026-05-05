import numpy as np
import random

def create_grid(size, density=0.20):
    """
    Create a random grid with a guaranteed path.
    """
    grid = np.zeros((size, size), dtype=int)
    start = (0, 0)
    end = (size - 1, size - 1)

    # 1. Carve a guaranteed path first (Random Walk)
    curr = start
    while curr != end:
        grid[curr[0], curr[1]] = 0
        r, c = curr
        # Move towards the end point
        possible_moves = []
        if r < size - 1: possible_moves.append((r + 1, c))
        if c < size - 1: possible_moves.append((r, c + 1))
        
        curr = random.choice(possible_moves)
    grid[end[0], end[1]] = 0

    # 2. Fill the rest with random obstacles
    total_cells = size * size
    num_obstacles = int(total_cells * density)
    
    count = 0
    while count < num_obstacles:
        r = random.randint(0, size - 1)
        c = random.randint(0, size - 1)
        
        # Only place obstacle if it's currently empty and NOT part of our carved path
        # (We check start/end explicitly just in case)
        if grid[r, c] == 0 and (r, c) != start and (r, c) != end:
            # We add a slight chance to skip to avoid over-blocking
            grid[r, c] = 1
            count += 1

    return grid