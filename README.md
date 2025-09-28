# Wave Function Collapse

Python implementation of the Wave Function Collapse algorithm for procedural generation and constraint satisfaction problems.

## Overview

WFC is a constraint satisfaction algorithm that maintains a grid of cells with multiple possible states, then iteratively collapses them to single states while respecting constraints. It uses minimum entropy selection and backtracking to find solutions.

## Installation

Requires Python 3.12+.

```bash
git clone <repository-url>
cd wfc
pip install -e .
```

## Usage

### Basic Example

```python
from wfc import Cell, WaveFunctionCollapse, Constraint

class MyConstraint(Constraint[int]):
    def propagate(self, idx, val, grid):
        # Remove invalid options from affected cells
        pass
    
    def backtrack(self, idx, val, grid):
        # Restore options during backtracking
        pass

grid = [[Cell({1, 2, 3}) for _ in range(3)] for _ in range(3)]
wfc = WaveFunctionCollapse(grid, MyConstraint())
if wfc.collapse():
    result = wfc.collapsedGrid()
```

### Sudoku Generation

```python
from sudoku import gen_full_board, pretty_print

board = gen_full_board()
pretty_print(board)
```

## API

### Cell[T]
- `Cell(options: set[T])`: Initialize cell with possible values
- `options: set[T]`: Current possible values
- `entropy`: Number of possible states

### Constraint[T] Protocol
- `propagate(idx, val, grid)`: Apply constraints when value is set
- `backtrack(idx, val, grid)`: Reverse constraints during backtracking

### WaveFunctionCollapse[T]
- `WaveFunctionCollapse(grid, constraint)`: Initialize algorithm
- `collapse() -> bool`: Run WFC, returns success status
- `collapsedGrid()`: Get final result grid

## Author

Vighnesh Nayak

## References

- [Wave Function Collapse Algorithm](https://github.com/mxgmn/WaveFunctionCollapse) - Original implementation
- [Constraint Satisfaction Problems](https://en.wikipedia.org/wiki/Constraint_satisfaction_problem)
- [Backtracking Algorithms](https://en.wikipedia.org/wiki/Backtracking)
