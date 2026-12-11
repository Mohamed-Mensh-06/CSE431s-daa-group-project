import java.io.File;
import java.io.FileNotFoundException;
import java.util.Scanner;

public class Main {
    private static void printDominoes(Cell[] dominoes) {
        StringBuilder output = new StringBuilder("[");
        for (int i = 0; i < dominoes.length; i += 2) {
            if (i > 0) {
                output.append(", ");
            }
            output.append("(").append(dominoes[i]).append(" - ").append(dominoes[i + 1]).append(")");
        }
        output.append("]");
        System.out.println("Dominoes: " + output);
    }

    public static void main(String[] args) {
        File inputFile = new File("testInputs.txt").exists()
                ? new File("testInputs.txt")
                : new File("Task2/testInputs.txt");

        int caseNumber = 1;
        try (Scanner scanner = new Scanner(inputFile)) {
            while (scanner.hasNextLine()) {
                String line = scanner.nextLine().trim();
                if (line.isEmpty() || line.startsWith("#")) {
                    continue;
                }

                String[] parts = line.split("\\s+");
                int n = Integer.parseInt(parts[0]);
                Cell missing1 = new Cell(Integer.parseInt(parts[1]), Integer.parseInt(parts[2]));
                Cell missing2 = new Cell(Integer.parseInt(parts[3]), Integer.parseInt(parts[4]));

                TilingResult result = DominoSolver.tileDominoes(n, missing1, missing2);
                System.out.println("\nTest Case " + caseNumber + ": n=" + n
                        + ", missing1=" + missing1 + ", missing2=" + missing2);
                System.out.println("Possible: " + result.possible);

                if (result.possible) {
                    printDominoes(result.dominoes);
                }
                caseNumber++;
            }
        } catch (FileNotFoundException exception) {
            System.out.println("Missing testInputs.txt: " + exception.getMessage());
        }
    }
}