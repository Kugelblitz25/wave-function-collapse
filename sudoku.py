from wfc import Cell, WaveFunctionCollapse


class SudokuConstraint:
    """
    Implements Sudoku-specific constraints for the Wave Function Collapse algorithm.

    This class enforces the three fundamental Sudoku rules:
    1. No duplicate numbers in any row
    2. No duplicate numbers in any column
    3. No duplicate numbers in any 3x3 sub-grid

    The constraint propagation removes invalid options from affected cells
    when a value is assigned, and backtracking restores those options if needed.
    """

    def getEffectedIndices(
        self, row: int, col: int, val: int, grid: list[list[Cell[int]]]
    ) -> set[tuple[int, int]]:
        srow = (row // 3) * 3
        scol = (col // 3) * 3
        idxs: set[tuple[int, int]] = set()
        for i in range(9):
            if val in grid[row][i].options and len(grid[row][i].options) > 1:
                idxs.add((row, i))
            if val in grid[i][col].options and len(grid[i][col].options) > 1:
                idxs.add((i, col))
            r, c = srow + i // 3, scol + i % 3
            if val in grid[r][c].options and len(grid[r][c].options) > 1:
                idxs.add((r, c))
        return idxs

    def propagate(
        self, idxs: set[tuple[int, int]], val: int, grid: list[list[Cell[int]]]
    ) -> None:
        for i, j in idxs:
            grid[i][j].options.discard(val)

    def backtrack(
        self, idxs: set[tuple[int, int]], val: int, grid: list[list[Cell[int]]]
    ) -> None:
        for i, j in idxs:
            grid[i][j].options.add(val)


def gen_full_board() -> list[list[int]]:
    grid = [[Cell(set(range(1, 10))) for _ in range(9)] for _ in range(9)]
    constraint = SudokuConstraint()
    wfc = WaveFunctionCollapse(grid, constraint)
    wfc.collapse()
    return wfc.collapsedGrid()


def pretty_print(board: list[list[int]]) -> None:
    thick = "+" + ("=" * 3 + "+") * 9
    thin = "+" + ("-" * 3 + "+") * 9
    print(thick)
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print(thick)
        elif i != 0:
            print(thin)
        print("║", end=" ")
        for j in range(9):
            if j % 3 == 0 and j != 0:
                print("\b\b║", end=" ")
            print(board[i][j], end=" | ")
        print("\b\b║")

    print(thick)


pretty_print(gen_full_board())
