import numpy as np
import os


class Generate:
    """
    Generates synthetic fuzzy context matrices for benchmarking purposes
    based on row, column, alpha levels, and specified proportions of zeros and ones,
    and saves them directly to a CSV file.
    """

    def __init__(self, row, column, alphas, zeros, ones, fname):
        self.row = row
        self.column = column
        self.alphas = sorted(alphas)
        self.zeros = zeros  # e.g., 0.2 for 20%
        self.ones = ones  # e.g., 0.3 for 30%
        self.fname = fname

        if self.zeros + self.ones > 1.0:
            raise ValueError("The sum of zeros and ones proportions cannot exceed 1.0 (100%).")

    def generate_matrix(self) -> np.ndarray:
        """
        Generates and returns a 2D numpy array representing the fuzzy context.
        """
        total_elements = self.row * self.column

        # Identify intermediate alpha levels (excluding 0 and 1)
        intermediate_alphas = [a for a in self.alphas if 0.0 < a < 1.0]
        rem_proportion = 1.0 - (self.zeros + self.ones)

        # Assign probabilities to each alpha level
        probabilities = []
        for alpha in self.alphas:
            if alpha == 0.0:
                probabilities.append(self.zeros)
            elif alpha == 1.0:
                probabilities.append(self.ones)
            else:
                # Distribute the remaining probability evenly among intermediate alphas
                p = rem_proportion / len(intermediate_alphas) if intermediate_alphas else 0.0
                probabilities.append(p)

        # Normalize to ensure probabilities sum precisely to 1.0
        probabilities = np.array(probabilities, dtype=float)
        probabilities /= probabilities.sum()

        # Generate random choices based on defined probabilities
        flat_matrix = np.random.choice(self.alphas, size=total_elements, p=probabilities)

        # Reshape into (row, column) matrix
        fuzzy_matrix = flat_matrix.reshape((self.row, self.column))
        return fuzzy_matrix

    def save_to_csv(self, matrix: np.ndarray):
        """
        Saves the generated fuzzy matrix to a CSV file with object (row)
        and attribute (column) headers.
        """
        # Ensure directory exists if fname includes a path
        directory = os.path.dirname(self.fname)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        # Append .csv extension if not already present
        filepath = self.fname if self.fname.endswith('.csv') else f"{self.fname}.csv"

        # Generate standard labels: Objects as x1, x2... and Attributes as a, b...
        obj_labels = [f"x{i + 1}" for i in range(self.row)]
        attr_labels = [chr(97 + j) for j in range(self.column)]  # 'a', 'b', 'c', etc.

        # Format rows for CSV writing
        csv_data = []
        # Header row: empty corner cell followed by attributes
        header = [""] + attr_labels
        csv_data.append(header)

        for i, obj_name in enumerate(obj_labels):
            row_data = [obj_name] + [str(val) for val in matrix[i]]
            csv_data.append(row_data)

        # Write out to file manually or via numpy
        with open(filepath, mode='w', encoding='utf-8') as f:
            for row in csv_data:
                f.write(",".join(row) + "\n")

        print(f"Successfully saved generated fuzzy context to: {filepath}")


# --- Example Usage ---
if __name__ == "__main__":
    # Parameters for testing
    rows = 10
    cols = 5
    alphas = [0.0, 0.1, 0.3, 0.5, 0.8, 1.0]

    # 30% zeros, 40% ones (leaving 30% to be distributed among 0.1, 0.3, 0.5, 0.8)
    generator = Generate(
        row=rows,
        column=cols,
        alphas=alphas,
        zeros=0.3,
        ones=0.4,
        fname=f"../data/gen{rows}x{cols}"
    )

    matrix = generator.generate_matrix()
    generator.save_to_csv(matrix)