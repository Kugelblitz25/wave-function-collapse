# Wave Function Collapse

A Python implementation of the Wave Function Collapse (WFC) algorithm for procedural generation and constraint satisfaction problems.

## Overview

Wave Function Collapse is a constraint satisfaction algorithm originally used for procedural generation. It works by maintaining a grid where each cell has multiple possible states, then iteratively "collapses" cells to single states while respecting defined constraints. The algorithm uses entropy (number of possible states) to guide the collapse order and employs backtracking when contradictions arise.

## Features

- **Generic WFC Implementation**: Type-safe, reusable WFC algorithm that works with any constraint system
- **Constraint Protocol**: Flexible interface for defining custom constraint propagation rules
- **Entropy-Based Selection**: Prioritizes cells with fewer options to improve efficiency
- **Backtracking Support**: Automatically handles contradictions by backtracking to previous states
- **Sudoku Example**: Complete implementation demonstrating WFC applied to Sudoku puzzle generation

## Installation

This project requires Python 3.12 or higher.

### From Source

```bash
git clone <repository-url>
cd wfc
pip install -e .
```

## Usage

### Basic WFC Usage

```python
from wfc import Cell, WaveFunctionCollapse, Constraint

# Define your constraint implementation
class MyConstraint(Constraint[int]):
    def getEffectedIndices(self, row, col, val, grid):
        # Return indices of cells affected by placing val at (row, col)
        pass
    
    def propagate(self, idxs, val, grid):
        # Remove invalid options from affected cells
        pass
    
    def backtrack(self, idxs, val, grid):
        # Restore options during backtracking
        pass

# Create a grid with initial possibilities
grid = [[Cell({1, 2, 3}) for _ in range(3)] for _ in range(3)]

# Run WFC algorithm
constraint = MyConstraint()
wfc = WaveFunctionCollapse(grid, constraint)
success = wfc.collapse()

if success:
    result = wfc.collapsedGrid()
    print(result)
```

### Sudoku Generation Example

The project includes a complete Sudoku implementation:

```python
from sudoku import gen_full_board, pretty_print

# Generate a complete 9x9 Sudoku board
board = gen_full_board()

# Display the board with nice formatting
pretty_print(board)
```

## Algorithm Details

### Core Components

1. **Cell**: Represents a grid position with multiple possible states
2. **Constraint**: Protocol defining how constraints propagate through the grid
3. **WaveFunctionCollapse**: Main algorithm that manages the collapse process

### How It Works

1. **Initialization**: Start with a grid where each cell has multiple possible states
2. **Selection**: Choose the cell with minimum entropy (fewest possible states)
3. **Collapse**: Randomly select one state for the chosen cell
4. **Propagation**: Apply constraints to update affected cells
5. **Recursion**: Repeat until all cells are collapsed or contradictions occur
6. **Backtracking**: When contradictions arise, undo changes and try alternative states

### Key Features

- **Minimum Entropy Heuristic**: Always collapses cells with the fewest options first
- **Constraint Propagation**: Efficiently updates affected cells when values are assigned
- **Backtracking**: Handles impossible states by reverting to previous valid configurations
- **Type Safety**: Generic implementation works with any value type

## Sudoku Implementation

The included Sudoku example demonstrates a complete constraint implementation:

### Sudoku Rules Enforced

- No duplicate numbers in any row
- No duplicate numbers in any column  
- No duplicate numbers in any 3×3 sub-grid

### Features

- Generates complete, valid 9×9 Sudoku boards
- Pretty-printed output with grid formatting
- Efficient constraint propagation for all Sudoku rules

### Example Output

```
+===+===+===+===+===+===+===+===+===+
║ 5 | 3 | 2 ║ 9 | 8 | 4 ║ 7 | 6 | 1 ║ 
+---+---+---+---+---+---+---+---+---+
║ 4 | 9 | 1 ║ 7 | 3 | 6 ║ 8 | 5 | 2 ║ 
+---+---+---+---+---+---+---+---+---+
║ 7 | 8 | 6 ║ 2 | 5 | 1 ║ 4 | 9 | 3 ║ 
+===+===+===+===+===+===+===+===+===+
║ 2 | 1 | 8 ║ 5 | 9 | 7 ║ 6 | 3 | 4 ║ 
+---+---+---+---+---+---+---+---+---+
║ 9 | 5 | 7 ║ 4 | 6 | 3 ║ 2 | 1 | 8 ║ 
+---+---+---+---+---+---+---+---+---+
║ 6 | 4 | 3 ║ 1 | 2 | 8 ║ 5 | 7 | 9 ║ 
+===+===+===+===+===+===+===+===+===+
║ 8 | 7 | 5 ║ 3 | 1 | 2 ║ 9 | 4 | 6 ║ 
+---+---+---+---+---+---+---+---+---+
║ 3 | 6 | 4 ║ 8 | 7 | 9 ║ 1 | 2 | 5 ║ 
+---+---+---+---+---+---+---+---+---+
║ 1 | 2 | 9 ║ 6 | 4 | 5 ║ 3 | 8 | 7 ║ 
+===+===+===+===+===+===+===+===+===+
```

## API Reference

### Cell[T]

Represents a cell with multiple possible states.

**Constructor:**
- `Cell(options: set[T])`: Initialize with possible values

**Attributes:**
- `options: set[T]`: Current possible values for this cell

### Constraint[T] Protocol

Interface for implementing constraint propagation.

**Methods:**
- `getEffectedIndices(row, col, val, grid) -> set[tuple[int, int]]`: Get affected cell indices
- `propagate(idxs, val, grid) -> None`: Apply constraint propagation
- `backtrack(idxs, val, grid) -> None`: Reverse propagation during backtracking

### WaveFunctionCollapse[T]

Main WFC algorithm implementation.

**Constructor:**
- `WaveFunctionCollapse(grid, constraint)`: Initialize with grid and constraint

**Methods:**
- `collapse() -> bool`: Run the WFC algorithm
- `collapsedGrid() -> list[list[T]]`: Get the final collapsed grid
- `getCandidate() -> tuple[int, int]`: Select next cell to collapse (internal)

## Use Cases

The WFC algorithm is versatile and can be applied to various problems:

- **Puzzle Generation**: Sudoku, crosswords, logic puzzles
- **Procedural Generation**: Tile-based maps, textures, levels
- **Constraint Satisfaction**: Any problem with local consistency requirements
- **Graph Coloring**: Assigning colors/values with adjacency constraints

## Performance Considerations

- **Entropy Heuristic**: Choosing minimum entropy cells first dramatically improves performance
- **Constraint Efficiency**: Efficient constraint implementation is crucial for large grids
- **Memory Usage**: Each cell stores all possible options; consider optimization for large state spaces
- **Random Seed**: Use `random.seed()` for reproducible results

## Author

Vighnesh Nayak

## References

- [Wave Function Collapse Algorithm](https://github.com/mxgmn/WaveFunctionCollapse) - Original implementation
- [Constraint Satisfaction Problems](https://en.wikipedia.org/wiki/Constraint_satisfaction_problem)
- [Backtracking Algorithms](https://en.wikipedia.org/wiki/Backtracking)
