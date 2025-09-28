"""Terrain generation using Wave Function Collapse with image-based tile adjacency."""

import cv2
from wfc import WaveFunctionCollapse, Cell
from itertools import product
from collections import defaultdict
import numpy as np

PATH: str = "images/city.png"

image: np.ndarray = cv2.imread(PATH)  # type: ignore
H: int = image.shape[0]  # Height (number of rows)
W: int = image.shape[1]  # Width (number of columns)

indices = list(product(range(W), range(H)))

# Pre-compute all tiles for better performance
tiles_cache = {}


def get_tile(x: int, y: int) -> np.ndarray:
    """Extract 3x3 tile from image with wrap-around sampling."""
    if (x, y) not in tiles_cache:
        # Use advanced indexing for better performance
        row_indices = np.array([(x + i) % H for i in range(3)])
        col_indices = np.array([(y + j) % W for j in range(3)])
        tiles_cache[(x, y)] = image[np.ix_(row_indices, col_indices)]
    return tiles_cache[(x, y)]


# Build adjacency using overlapping regions
adjacency: dict[tuple[int, int], dict[str, set[tuple[int, int]]]] = defaultdict(
    lambda: defaultdict(set)
)

# Pre-compute all tiles
print("Pre-computing tiles...")
for x, y in indices:
    get_tile(x, y)

print("Building adjacency relationships...")
for i, (t1x, t1y) in enumerate(indices):
    if i % 100 == 0:  # Progress indicator
        print(f"Processing tile {i}/{len(indices)}")

    tile1 = get_tile(t1x, t1y)

    for t2x, t2y in indices:
        if (t1x, t1y) == (t2x, t2y):
            continue

        tile2 = get_tile(t2x, t2y)

        # Use overlapping regions for adjacency checking
        # Right adjacency: tile1's right 2 columns overlap with tile2's left 2 columns
        if (tile1[:, 1:] == tile2[:, :2]).all():
            adjacency[(t1x, t1y)]["right"].add((t2x, t2y))
            adjacency[(t2x, t2y)]["left"].add((t1x, t1y))

        # Down adjacency: tile1's bottom 2 rows overlap with tile2's top 2 rows
        if (tile1[1:, :] == tile2[:2, :]).all():
            adjacency[(t1x, t1y)]["down"].add((t2x, t2y))
            adjacency[(t2x, t2y)]["up"].add((t1x, t1y))

        # Left adjacency: tile1's left 2 columns overlap with tile2's right 2 columns
        if (tile1[:, :2] == tile2[:, 1:]).all():
            adjacency[(t1x, t1y)]["left"].add((t2x, t2y))
            adjacency[(t2x, t2y)]["right"].add((t1x, t1y))

        # Up adjacency: tile1's top 2 rows overlap with tile2's bottom 2 rows
        if (tile1[:2, :] == tile2[1:, :]).all():
            adjacency[(t1x, t1y)]["up"].add((t2x, t2y))
            adjacency[(t2x, t2y)]["down"].add((t1x, t1y))


class AdjContraint:
    """Constraint for tile adjacency based on overlapping regions."""

    def __init__(
        self, adjacency: dict[tuple[int, int], dict[str, set[tuple[int, int]]]]
    ):
        self.adjacency = adjacency
        self.direction_offsets = {
            "up": (-1, 0),
            "down": (1, 0),
            "left": (0, -1),
            "right": (0, 1),
        }

    def get_compatible(
        self, tile: tuple[int, int], direction: str
    ) -> set[tuple[int, int]]:
        return self.adjacency.get(tile, {}).get(direction, set())

    def getEffectedIndices(
        self, row: int, col: int, grid: list[list[Cell]]
    ) -> set[tuple[int, int]]:
        grid_height, grid_width = len(grid), len(grid[0])
        effected = set()
        for dr, dc in self.direction_offsets.values():
            ni, nj = row + dr, col + dc
            if 0 <= ni < grid_height and 0 <= nj < grid_width:
                effected.add((ni, nj))
        return effected

    def propagate(
        self,
        idx: tuple[int, int],
        val: tuple[int, int],
        grid: list[list[Cell]],
    ) -> dict[tuple[int, int], set[tuple[int, int]]]:
        visited = set()
        queue = [idx]
        grid_height, grid_width = len(grid), len(grid[0])

        state_change: dict[tuple[int, int], set[tuple[int, int]]] = {}

        while queue:
            ci, cj = queue.pop(0)
            if (ci, cj) in visited:
                continue
            visited.add((ci, cj))

            for direction, (dr, dc) in self.direction_offsets.items():
                ni, nj = ci + dr, cj + dc
                if not (0 <= ni < grid_height and 0 <= nj < grid_width):
                    continue
                if (ni, nj) in visited:
                    continue

                # More efficient set operations
                valid_options = set()
                current_options = grid[ci][cj].options - state_change.get(
                    (ci, cj), set()
                )
                for option in current_options:
                    valid_options.update(self.get_compatible(option, direction))

                old_size = len(current_options)
                if (ni, nj) not in state_change:
                    state_change[(ni, nj)] = set()
                state_change[(ni, nj)].update(current_options - valid_options)
                # Only add to queue if options changed
                if len(valid_options) < old_size:
                    queue.append((ni, nj))
        print(state_change)
        return state_change


grid_width = 10
grid_height = 10
all_tiles = list(adjacency.keys())
grid = [[Cell(set(all_tiles)) for _ in range(grid_width)] for _ in range(grid_height)]

constraint = AdjContraint(adjacency)
wfc = WaveFunctionCollapse(grid, constraint)
wfc.collapse()
collapsed = wfc.collapsedGrid()

# Create output image more efficiently
print("Generating output image...")
new_img = np.zeros((grid_height * 3, grid_width * 3, 3), dtype=np.uint8)

# Vectorized image generation - place full tiles instead of just center pixels
for i in range(grid_height):
    for j in range(grid_width):
        tile_x, tile_y = collapsed[i][j]
        tile = get_tile(tile_x, tile_y)
        new_img[i * 3 : (i + 1) * 3, j * 3 : (j + 1) * 3] = tile[1][1]

# Scale up for better visibility
scale_factor = max(1, 800 // max(new_img.shape[0], new_img.shape[1]))
if scale_factor > 1:
    new_img = cv2.resize(
        new_img, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_NEAREST
    )

cv2.imshow("WFC Terrain", new_img)
print(f"Generated terrain of size {new_img.shape[:2]}")
cv2.waitKey(0)
cv2.destroyAllWindows()
