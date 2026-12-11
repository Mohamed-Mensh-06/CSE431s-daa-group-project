import java.util.ArrayList;
import java.util.List;

public class DominoSolver {
    private static boolean isInsideBoard(int n, Cell cell) {
        return cell != null && cell.row >= 0 && cell.row < n && cell.col >= 0 && cell.col < n;
    }

    private static void validateInput(int n, Cell missing1, Cell missing2) {
        if (n < 2 || n > 8) {
            throw new IllegalArgumentException("Board size n must be between 2 and 8.");
        }
        if (!isInsideBoard(n, missing1) || !isInsideBoard(n, missing2)) {
            throw new IllegalArgumentException("Missing squares must be inside the board.");
        }
        if (missing1.equalsCell(missing2)) {
            throw new IllegalArgumentException("Missing squares must be distinct.");
        }
        if ((missing1.row + missing1.col) % 2 == (missing2.row + missing2.col) % 2) {
            throw new IllegalArgumentException("Missing squares must have opposite colors.");
        }
    }

    private static boolean searchTiling(int n, boolean[][] occupied, int cellIndex, List<Cell> dominoList) {
        int totalCells = n * n;
        while (cellIndex < totalCells && occupied[cellIndex / n][cellIndex % n]) {
            cellIndex++;
        }
        if (cellIndex == totalCells) {
            return true;
        }

        int row = cellIndex / n;
        int col = cellIndex % n;

        // Try horizontal placement
        if (col + 1 < n && !occupied[row][col + 1]) {
            occupied[row][col] = occupied[row][col + 1] = true;
            dominoList.add(new Cell(row, col));
            dominoList.add(new Cell(row, col + 1));

            if (searchTiling(n, occupied, cellIndex + 1, dominoList)) {
                return true;
            }

            dominoList.remove(dominoList.size() - 1);
            dominoList.remove(dominoList.size() - 1);
            occupied[row][col] = occupied[row][col + 1] = false;
        }

        // Try vertical placement
        if (row + 1 < n && !occupied[row + 1][col]) {
            occupied[row][col] = occupied[row + 1][col] = true;
            dominoList.add(new Cell(row, col));
            dominoList.add(new Cell(row + 1, col));

            if (searchTiling(n, occupied, cellIndex + 1, dominoList)) {
                return true;
            }

            dominoList.remove(dominoList.size() - 1);
            dominoList.remove(dominoList.size() - 1);
            occupied[row][col] = occupied[row + 1][col] = false;
        }

        return false;
    }

    public static TilingResult tileDominoes(int n, Cell missing1, Cell missing2) {
        validateInput(n, missing1, missing2);

        if ((n * n - 2) % 2 != 0) {
            return new TilingResult(false, new Cell[0]);
        }

        boolean[][] occupied = new boolean[n][n];
        occupied[missing1.row][missing1.col] = true;
        occupied[missing2.row][missing2.col] = true;

        List<Cell> dominoList = new ArrayList<>();
        boolean possible = searchTiling(n, occupied, 0, dominoList);
        return possible ? new TilingResult(true, dominoList.toArray(new Cell[0]))
                        : new TilingResult(false, new Cell[0]);
    }
}