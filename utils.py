import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Color palette ───────────────────────────────────────────────────────────
C_BG       = [6, 9, 18]      # Deep navy background
C_EMPTY    = [13, 18, 32]    # Dark cell
C_WALL     = [12, 14, 21]    # Near-black wall
C_VISITED  = [38, 64, 186]   # Blue
C_PATH     = [34, 199, 138]  # Green
C_START    = [240, 69, 69]   # Red
C_END      = [250, 165, 37]  # Amber

def get_path(parent, start, end):
    """Reconstruct path from parent map."""
    path = []
    node = end
    while node != start:
        path.append(node)
        node = parent.get(node)
        if node is None: return []
    path.append(start)
    return path[::-1]

def draw(grid, visited, path, start, end):
    """
    Render grid as a pixel array for consistent scaling.
    """
    rows, cols = grid.shape
    # Initialize image with background color (0-255 scale for stability)
    img = np.full((rows, cols, 3), C_EMPTY, dtype=np.uint8)

    # Convert lists to sets for O(1) lookup
    visited_set = set(visited)
    path_set = set(path)

    for r in range(rows):
        for c in range(cols):
            node = (r, c)
            if grid[r, c] == 1:
                img[r, c] = C_WALL
            elif node == start:
                img[r, c] = C_START
            elif node == end:
                img[r, c] = C_END
            elif node in path_set:
                img[r, c] = C_PATH
            elif node in visited_set:
                img[r, c] = C_VISITED

    # Create figure with fixed aspect ratio
    fig, ax = plt.subplots(figsize=(8, 8), dpi=100)
    fig.patch.set_facecolor('#060912')
    
    # Use imshow to make the grid fill the axes
    ax.imshow(img, interpolation='nearest')
    ax.axis("off")
    
    # Force the image to occupy the full figure area
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

    # Start/End Labels
    ax.text(start[1], start[0], "S", color="white", ha="center", va="center", weight="bold", fontsize=12)
    ax.text(end[1], end[0], "E", color="white", ha="center", va="center", weight="bold", fontsize=12)

    save_path = "output.png"
    plt.savefig(save_path, facecolor='#060912', bbox_inches=None)
    plt.close(fig)
    return save_path