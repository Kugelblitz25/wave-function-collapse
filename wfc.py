"""
Wave Function Collapse (WFC) Algorithm Implementation

This module provides a generic implementation of the Wave Function Collapse algorithm,
which is useful for constraint satisfaction problems and procedural generation.

The WFC algorithm works by:
1. Starting with a grid where each cell has multiple possible states
2. Iteratively collapsing cells to a single state (lowest entropy first)
3. Propagating constraints to affected cells
4. Backtracking when contradictions occur

Classes:
    Cell: Represents a cell with possible options/states
    Constraint: Protocol defining constraint propagation behavior
    WaveFunctionCollapse: Main algorithm implementation

Author: Vighnesh Nayak
"""

import random
from collections import defaultdict
from typing import Protocol


class Cell[T]:
    """
    Represents a cell in the WFC grid that can hold multiple possible states.

    Each cell maintains a set of possible options (states) that it can collapse to.
    As the algorithm progresses, constraints reduce the number of options until
    the cell collapses to a single state.

    Type Parameters:
        T: The type of values this cell can contain

    Attributes:
        options (set[T]): Set of possible values this cell can have
    """

    def __init__(self, options: set[T]) -> None:
        """
        Initialize a cell with a set of possible options.

        Args:
            options: Set of possible values this cell can contain
        """
        self.options = options


class Constraint[T](Protocol):
    """
    Protocol defining the interface for constraint implementations in WFC.

    Constraints define the rules that govern how values propagate through the grid
    and which cells are affected when a cell collapses to a specific value.

    Type Parameters:
        T: The type of values in the grid cells
    """

    def getEffectedIndices(
        self, row: int, col: int, val: T, grid: list[list[Cell[T]]]
    ) -> set[tuple[int, int]]:
        """
        Determine which cells are affected by setting a value at the given position.

        Args:
            row: Row index of the cell being collapsed
            col: Column index of the cell being collapsed
            val: Value being assigned to the cell
            grid: Current state of the WFC grid

        Returns:
            Set of (row, col) tuples representing affected cell indices
        """
        ...

    def propagate(
        self, idxs: set[tuple[int, int]], val: T, grid: list[list[Cell[T]]]
    ) -> None:
        """
        Apply constraint propagation to affected cells.

        This method removes invalid options from cells affected by the constraint
        when a value is assigned to a cell.

        Args:
            idxs: Set of cell indices affected by the constraint
            val: Value that was assigned, triggering the constraint
            grid: Current state of the WFC grid
        """
        ...

    def backtrack(
        self, idxs: set[tuple[int, int]], val: T, grid: list[list[Cell[T]]]
    ) -> None:
        """
        Reverse constraint propagation during backtracking.

        This method restores options to cells that were removed during
        constraint propagation, used when backtracking from failed branches.

        Args:
            idxs: Set of cell indices to restore options to
            val: Value to restore to the affected cells
            grid: Current state of the WFC grid
        """
        ...


class WaveFunctionCollapse[T]:
    """
    Main implementation of the Wave Function Collapse algorithm.

    This class manages the WFC process by maintaining a grid of cells with multiple
    possible states and iteratively collapsing them to single states while respecting
    constraints. The algorithm uses entropy (number of possible states) to guide
    the collapse order and employs backtracking when contradictions arise.

    Type Parameters:
        T: The type of values stored in grid cells

    Attributes:
        grid (list[list[Cell[T]]]): 2D grid of cells to be collapsed
        indexes (set[tuple[int, int]]): Set of uncollapsed cell indices
        constraint (Constraint[T]): Constraint implementation for propagation
        collapsed (bool): Whether the entire grid has been successfully collapsed
    """

    def __init__(self, grid: list[list[Cell[T]]], constraint: Constraint[T]) -> None:
        """
        Initialize the WFC algorithm with a grid and constraint.

        Args:
            grid: 2D grid of cells, each containing multiple possible options
            constraint: Constraint implementation defining propagation rules
        """
        self.grid = grid
        self.indexes: set[tuple[int, int]] = set()
        self.constraint = constraint
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                self.indexes.add((i, j))
        self.collapsed = False

    def getCandidate(self) -> tuple[int, int]:
        """
        Select the next cell to collapse based on minimum entropy principle.

        The WFC algorithm prioritizes cells with the fewest remaining options
        (lowest entropy) to minimize branching factor and improve efficiency.
        When multiple cells have the same minimum entropy, one is chosen randomly.

        Returns:
            Tuple of (row, col) indices for the cell to collapse next
        """
        counter: dict[int, list[tuple[int, int]]] = defaultdict(list)
        for i, j in self.indexes:
            counter[len(self.grid[i][j].options)].append((i, j))
        min_entropy = min(counter.keys())
        pos_candidates = counter[min_entropy]
        return random.choice(pos_candidates)

    def collapse(self) -> bool:
        """
        Perform the main WFC collapse operation.

        This method implements the core WFC algorithm:
        1. Check if all cells are collapsed (success condition)
        2. Select candidate cell with minimum entropy
        3. Try each possible value for the selected cell
        4. Propagate constraints and recursively collapse
        5. Backtrack if contradictions occur

        Returns:
            True if the grid was successfully collapsed, False if backtracking is needed
        """
        if len(self.indexes) == 0:
            self.collapsed = True
            return True

        ci, cj = self.getCandidate()
        self.indexes.remove((ci, cj))
        pos_values = list(self.grid[ci][cj].options)
        random.shuffle(pos_values)

        for val in pos_values:
            self.grid[ci][cj].options = {val}
            eff_idxs = self.constraint.getEffectedIndices(ci, cj, val, self.grid)
            self.constraint.propagate(eff_idxs, val, self.grid)
            if self.collapse():
                self.collapsed = True
                return True
            self.constraint.backtrack(eff_idxs, val, self.grid)

        self.grid[ci][cj].options = set(pos_values)
        self.indexes.add((ci, cj))
        return False

    def collapsedGrid(self) -> list[list[T]]:
        """
        Extract the final collapsed grid values.

        After successful collapse, each cell should contain exactly one option.
        This method extracts those single values to create the final solved grid.

        Returns:
            2D list containing the collapsed values from each cell

        Raises:
            Exception: If called before the grid has been successfully collapsed
        """
        if not self.collapsed:
            raise Exception("Grid not collapsed yet")
        return [[list(cell.options)[0] for cell in row] for row in self.grid]
