"""
Wave Function Collapse (WFC) Algorithm Implementation

Generic implementation of the WFC constraint satisfaction algorithm.
Maintains a grid where cells have multiple possible states, then iteratively
collapses them using minimum entropy heuristic and constraint propagation.

Classes:
    Cell[T]: Represents a cell with multiple possible states
    Constraint[T]: Protocol defining constraint propagation behavior
    WaveFunctionCollapse[T]: Main algorithm implementation

Example:
    ```python
    grid = [[Cell({1, 2, 3}) for _ in range(3)] for _ in range(3)]
    wfc = WaveFunctionCollapse(grid, MyConstraint())
    if wfc.collapse():
        result = wfc.collapsedGrid()
    ```
"""

import random
from collections import defaultdict
from typing import Protocol
from copy import deepcopy


class Cell[T]:
    """
    Represents a cell with multiple possible states.

    Attributes:
        options (set[T]): Possible values for this cell
        collapsed (bool): Whether cell has single value

    Properties:
        entropy: Number of possible states
    """

    def __init__(self, options: set[T]) -> None:
        """Initialize cell with possible options."""
        self.options = options
        self.collapsed = False


class Constraint[T](Protocol):
    """
    Protocol for implementing constraint propagation.

    Defines how constraints are applied when cells collapse and
    how to backtrack when contradictions occur.
    """

    def propagate(
        self,
        idx: tuple[int, int],
        val: T,
        setIdxs: set[tuple[int, int]],
        grid: list[list[Cell[T]]],
    ) -> dict[tuple[int, int], set[T]]:
        """
        Apply constraints after a cell is collapsed to a value.

        Args:
            idx: Coordinates of collapsed cell
            val: Value the cell was collapsed to
            setIdxs: Set of already collapsed cell coordinates
            grid: Current grid state

        Returns:
            Dict mapping cell coordinates to sets of values to remove
        """
        ...


class WaveFunctionCollapse[T]:
    """
    Main WFC algorithm implementation with backtracking.

    Uses minimum entropy heuristic to select cells for collapse and
    systematically explores the solution space with backtracking.

    Attributes:
        grid: 2D grid of cells
        constraint: Constraint implementation for propagation rules
        collapsed: Whether grid has been successfully collapsed
    """

    def __init__(self, grid: list[list[Cell[T]]], constraint: Constraint[T]) -> None:
        """Initialize the WFC algorithm with a grid and constraint."""
        self.grid = grid
        self.constraint = constraint
        self.collapsed = False

    def getRemIdxs(self, setIdxs: set[tuple[int, int]]) -> set[tuple[int, int]]:
        idxs: set[tuple[int, int]] = set()
        for i in range(len(self.grid)):
            for j in range(len(self.grid[0])):
                if (i, j) not in setIdxs:
                    idxs.add((i, j))
        return idxs

    def getCandidate(self, setIdxs: set[tuple[int, int]]) -> tuple[int, int]:
        """Select next cell to collapse using minimum entropy heuristic."""
        counter: dict[int, list[tuple[int, int]]] = defaultdict(list)
        avail_idxs = self.getRemIdxs(setIdxs)
        if len(avail_idxs) == 0:
            return (-1, -1)
        for i, j in avail_idxs:
            counter[len(self.grid[i][j].options)].append((i, j))
        min_entropy = min(counter.keys())
        pos_candidates = counter[min_entropy]
        return random.choice(pos_candidates)

    def update(self, changes: dict[tuple[int, int], set[T]]) -> None:
        for (i, j), opts in changes.items():
            self.grid[i][j].options -= opts

    def backtrack(self, changes: dict[tuple[int, int], set[T]]) -> None:
        for (i, j), opts in changes.items():
            self.grid[i][j].options |= opts

    def addChanges(
        self,
        prev_changes: dict[tuple[int, int], set[T]],
        new_changes: dict[tuple[int, int], set[T]],
    ) -> dict[tuple[int, int], set[T]]:
        combined_changes = deepcopy(prev_changes)
        for (i, j), opts in new_changes.items():
            if (i, j) in combined_changes:
                combined_changes[(i, j)] |= opts
            else:
                combined_changes[(i, j)] = opts
        return combined_changes

    def collapse(self) -> bool:
        """Execute WFC algorithm with backtracking. Returns True if solution found."""
        stack = [({}, set())]
        full_options = self.grid[0][0].options.copy()
        while stack:
            changes, setIdxs = stack.pop()
            cur_changes = changes.copy()
            self.update(cur_changes)
            ci, cj = self.getCandidate(setIdxs)
            if (ci, cj) == (-1, -1):
                self.collapsed = True
                return True
            pos_values = list(self.grid[ci][cj].options)
            if len(pos_values) == 0:
                self.backtrack(cur_changes)
                continue
            random.shuffle(pos_values)
            next_setIdxs = setIdxs.copy()
            next_setIdxs.add((ci, cj))
            for val in pos_values:
                changes[(ci, cj)] = full_options - {val}
                self.grid[ci][cj].options = {val}
                state_change = self.constraint.propagate(
                    (ci, cj), val, next_setIdxs, self.grid
                )
                new_changes = self.addChanges(changes, state_change)
                stack.append((new_changes, next_setIdxs))
            self.grid[ci][cj].options = set(pos_values)
            self.backtrack(cur_changes)
        return False

    def collapsedGrid(self) -> list[list[T]]:
        """Extract final collapsed grid values."""
        if not self.collapsed:
            raise Exception("Grid not collapsed yet")
        return [[list(cell.options)[0] for cell in row] for row in self.grid]
