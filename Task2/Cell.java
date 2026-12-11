public class Cell {
    public final int row;
    public final int col;

    public Cell(int row, int col) {
        this.row = row;
        this.col = col;
    }

    public boolean equalsCell(Cell other) {
        return other != null && this.row == other.row && this.col == other.col;
    }

    @Override
    public String toString() {
        return "(" + row + ", " + col + ")";
    }
}