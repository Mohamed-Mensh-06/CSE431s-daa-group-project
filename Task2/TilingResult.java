public class TilingResult {
    public final boolean possible;
    public final Cell[] dominoes;

    public TilingResult(boolean possible, Cell[] dominoes) {
        this.possible = possible;
        this.dominoes = dominoes;
    }
}