"""Sudoku generation using Wave Function Collapse algorithm."""

from wfc import Cell, WaveFunctionCollapse

GRID_SIZE = 9
BLOCK_SIZE = 3


class SudokuConstraint:
    """Implements Sudoku constraint propagation for WFC algorithm."""

    def getEffectedIndices(
        self,
        row: int,
        col: int,
        val: int,
        setIdxs: set[tuple[int, int]],
        grid: list[list[Cell[int]]],
    ) -> set[tuple[int, int]]:
        """Find all cells affected by assigning a value to the given position."""
        srow = (row // BLOCK_SIZE) * BLOCK_SIZE
        scol = (col // BLOCK_SIZE) * BLOCK_SIZE
        idxs: set[tuple[int, int]] = set()
        for i in range(GRID_SIZE):
            if val in grid[row][i].options and (row, i) not in setIdxs:
                idxs.add((row, i))
            if val in grid[i][col].options and (i, col) not in setIdxs:
                idxs.add((i, col))
            r, c = srow + i // BLOCK_SIZE, scol + i % BLOCK_SIZE
            if val in grid[r][c].options and (r, c) not in setIdxs:
                idxs.add((r, c))
        return idxs

    def propagate(
        self,
        idx: tuple[int, int],
        val: int,
        setIdxs: set[tuple[int, int]],
        grid: list[list[Cell[int]]],
    ) -> dict[tuple[int, int], set[int]]:
        """Propagate Sudoku constraints after a cell collapse."""
        self.affected_idxs = self.getEffectedIndices(idx[0], idx[1], val, setIdxs, grid)
        state_change: dict[tuple[int, int], set[int]] = {}
        for i, j in self.affected_idxs:
            state_change[(i, j)] = {val}
        return state_change


def gen_full_board() -> list[list[int]]:
    """Generate a complete, valid 9×9 Sudoku board using WFC algorithm."""
    grid = [
        [Cell(set(range(1, GRID_SIZE + 1))) for _ in range(GRID_SIZE)]
        for _ in range(GRID_SIZE)
    ]
    constraint = SudokuConstraint()
    wfc = WaveFunctionCollapse(grid, constraint)
    wfc.collapse()
    return wfc.collapsedGrid()


def pretty_print(board: list[list[int]]) -> None:
    """Display a Sudoku board with formatted ASCII art grid."""
    thick = "+" + ("=" * 3 + "+") * GRID_SIZE
    thin = "+" + ("-" * 3 + "+") * GRID_SIZE
    print(thick)
    for i in range(GRID_SIZE):
        if i % BLOCK_SIZE == 0 and i != 0:
            print(thick)
        elif i != 0:
            print(thin)
        print("║", end=" ")
        for j in range(GRID_SIZE):
            if j % BLOCK_SIZE == 0 and j != 0:
                print("\b\b║", end=" ")
            print(board[i][j], end=" | ")
        print("\b\b║")

    print(thick)


def verify_board(board: list[list[int]]) -> bool:
    """Verify that a Sudoku board satisfies all constraints (no duplicates in rows, columns, or blocks)."""
    for i in range(GRID_SIZE):
        row = set()
        col = set()
        box = set()
        for j in range(GRID_SIZE):
            # Check row
            if board[i][j] in row:
                print(f"Row {i} has duplicates")
                return False
            if board[i][j] != 0:
                row.add(board[i][j])
            # Check column
            if board[j][i] in col:
                print(f"Column {i} has duplicates")
                return False
            if board[j][i] != 0:
                col.add(board[j][i])
            # Check 3x3 box
            r = BLOCK_SIZE * (i // BLOCK_SIZE) + j // BLOCK_SIZE
            c = BLOCK_SIZE * (i % BLOCK_SIZE) + j % BLOCK_SIZE
            if board[r][c] in box:
                print(
                    f"Box starting at ({BLOCK_SIZE * (i // BLOCK_SIZE)}, {BLOCK_SIZE * (i % BLOCK_SIZE)}) has duplicates"
                )
                return False
            if board[r][c] != 0:
                box.add(board[r][c])
    return True


# Example usage and demonstration
if __name__ == "__main__":
    """Generate and display a valid Sudoku board using WFC."""
    print("Generating Sudoku board using Wave Function Collapse algorithm...")
    print("=" * 60)

    # Generate a complete board
    board = gen_full_board()

    # Verify the board is valid
    if verify_board(board):
        print("✓ Generated board is valid!")
        print()
        pretty_print(board)
        print()
        print("Board satisfies all Sudoku constraints:")
        print("  ✓ Each row contains digits 1-9 exactly once")
        print("  ✓ Each column contains digits 1-9 exactly once")
        print("  ✓ Each 3×3 block contains digits 1-9 exactly once")
    else:
        print("✗ Generated board failed validation!")
        print("This should never happen with correct WFC implementation.")
