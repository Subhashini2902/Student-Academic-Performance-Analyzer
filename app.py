
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np

import matplotlib
matplotlib.use("TkAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ---------------- SAMPLE DATA ----------------

SUBJECTS = ["Maths", "Science", "English", "Computer"]

sample_data = {
    "Student_ID": [101, 102, 103, 104, 105, 106, 107, 108],
    "Name": [
        "Arun", "Priya", "Kavin", "Divya",
        "Rahul", "Sneha", "Ajay", "Meena"
    ],
    "Maths": [90, 75, 65, 88, 45, 95, 55, 80],
    "Science": [85, 80, 70, 92, 50, 90, 60, 85],
    "English": [88, 78, 75, 85, 55, 92, 65, 82],
    "Computer": [95, 85, 80, 90, 60, 98, 70, 88]
}


# ---------------- MAIN APPLICATION ----------------

class PerformanceAnalyzer:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Academic Performance Analyzer")
        self.root.geometry("1100x700")
        self.root.configure(bg="#eef2f7")

        self.df = None
        self.results = None

        self.create_interface()

    def create_interface(self):

        title = tk.Label(
            self.root,
            text="STUDENT PERFORMANCE ANALYZER",
            font=("Arial", 22, "bold"),
            bg="#172554",
            fg="white",
            pady=18
        )
        title.pack(fill="x")

        subtitle = tk.Label(
            self.root,
            text="Analyze student marks, grades and academic performance",
            font=("Arial", 11),
            bg="#eef2f7",
            fg="#334155"
        )
        subtitle.pack(pady=10)

        button_frame = tk.Frame(self.root, bg="#eef2f7")
        button_frame.pack(pady=10)

        buttons = [
            ("Load Sample Data", self.load_sample),
            ("Upload CSV", self.upload_csv),
            ("Analyze Performance", self.analyze),
            ("Show Charts", self.show_charts),
            ("Export Results", self.export_results)
        ]

        for text, command in buttons:
            tk.Button(
                button_frame,
                text=text,
                command=command,
                bg="#2563eb",
                fg="white",
                font=("Arial", 10, "bold"),
                padx=12,
                pady=8,
                relief="flat",
                cursor="hand2"
            ).pack(side="left", padx=5)

        self.status = tk.Label(
            self.root,
            text="Load sample data or upload a CSV file to begin.",
            bg="#eef2f7",
            fg="#475569",
            font=("Arial", 10)
        )
        self.status.pack(pady=8)

        self.summary = tk.Label(
            self.root,
            text="Students: 0     Average: --     Top Performer: --",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#172554",
            pady=15
        )
        self.summary.pack(fill="x", padx=20, pady=10)

        # Student data table

        table_frame = tk.Frame(self.root, bg="white")
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree = ttk.Treeview(
            table_frame,
            show="headings"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Missing values information

        self.missing_label = tk.Label(
            self.root,
            text="Missing Values: --",
            font=("Arial", 10, "bold"),
            bg="#eef2f7",
            fg="#dc2626"
        )
        self.missing_label.pack(pady=10)

    def display_table(self, data):

        self.tree.delete(*self.tree.get_children())

        self.tree["columns"] = list(data.columns)

        for column in data.columns:
            self.tree.heading(column, text=column)
            self.tree.column(
                column,
                width=110,
                anchor="center"
            )

        for _, row in data.iterrows():
            values = [
                "--" if pd.isna(value) else value
                for value in row
            ]
            self.tree.insert("", "end", values=values)

    # ---------------- LOAD SAMPLE DATA ----------------

    def load_sample(self):

        self.df = pd.DataFrame(sample_data)
        self.results = None

        self.display_table(self.df)

        self.summary.config(
            text="Sample data loaded successfully!"
        )

        self.missing_label.config(text="Missing Values: Not analyzed")

        self.status.config(
            text="Sample student dataset loaded."
        )

    # ---------------- UPLOAD CSV ----------------

    def upload_csv(self):

        path = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return

        try:
            data = pd.read_csv(path)

            required = ["Name"] + SUBJECTS

            missing_columns = [
                col for col in required if col not in data.columns
            ]

            if missing_columns:
                messagebox.showerror(
                    "Invalid CSV",
                    "Your CSV must contain these columns:\n"
                    "Name, Maths, Science, English, Computer"
                )
                return

            self.df = data
            self.results = None

            self.display_table(self.df)

            self.summary.config(
                text="CSV data loaded. Click Analyze Performance."
            )

            self.missing_label.config(
                text="Missing Values: Not analyzed"
            )

            self.status.config(text="CSV uploaded successfully.")

        except Exception as error:
            messagebox.showerror("Error", str(error))

    # ---------------- ANALYZE DATA ----------------

    def analyze(self):

        if self.df is None:
            messagebox.showwarning(
                "Warning",
                "Please load data first."
            )
            return

        try:
            result = self.df.copy()

            # Convert marks into numeric values
            for subject in SUBJECTS:
                result[subject] = pd.to_numeric(
                    result[subject],
                    errors="coerce"
                )

                # Marks must be between 0 and 100
                invalid = (
                    result[subject].notna()
                    & ~result[subject].between(0, 100)
                )

                if invalid.any():
                    messagebox.showerror(
                        "Invalid Marks",
                        f"{subject} marks must be between 0 and 100."
                    )
                    return

            # Identify missing values
            missing = int(result[SUBJECTS].isna().sum().sum())

            # NumPy and Pandas calculations
            marks = result[SUBJECTS].to_numpy(dtype=float)

            result["Total"] = np.nansum(marks, axis=1)

            valid_counts = np.sum(~np.isnan(marks), axis=1)

            result["Average"] = np.divide(
                result["Total"],
                valid_counts,
                out=np.full(len(result), np.nan),
                where=valid_counts != 0
            )

            # Grade calculation
            def calculate_grade(avg):

                if pd.isna(avg):
                    return "N/A"
                elif avg >= 90:
                    return "A+"
                elif avg >= 80:
                    return "A"
                elif avg >= 70:
                    return "B"
                elif avg >= 60:
                    return "C"
                elif avg >= 50:
                    return "D"
                else:
                    return "F"

            result["Grade"] = result["Average"].apply(
                calculate_grade
            )

            self.results = result

            self.display_table(result)

            # Top performer
            if result["Average"].notna().any():

                top_index = result["Average"].idxmax()
                top_name = result.loc[top_index, "Name"]
                overall_avg = result["Average"].mean()

                self.summary.config(
                    text=(
                        f"Students: {len(result)}     "
                        f"Class Average: {overall_avg:.2f}%     "
                        f"Top Performer: {top_name}"
                    )
                )

            else:
                self.summary.config(
                    text="No valid marks available for analysis."
                )

            self.missing_label.config(
                text=f"Missing Subject Marks: {missing}"
            )

            self.status.config(
                text="Performance analysis completed successfully."
            )

        except Exception as error:
            messagebox.showerror("Analysis Error", str(error))

    # ---------------- SHOW CHARTS ----------------

    def show_charts(self):

        if self.results is None:
            messagebox.showwarning(
                "Warning",
                "Please analyze the data first."
            )
            return

        data = self.results

        chart_window = tk.Toplevel(self.root)
        chart_window.title("Academic Performance Charts")
        chart_window.geometry("950x650")

        figure = Figure(figsize=(10, 6), dpi=100)

        # Chart 1: Subject-wise average
        ax1 = figure.add_subplot(221)

        subject_averages = data[SUBJECTS].mean()

        ax1.bar(
            SUBJECTS,
            subject_averages,
            color="steelblue"
        )

        ax1.set_title("Subject-wise Average")
        ax1.set_ylabel("Average Marks")
        ax1.set_ylim(0, 100)

        # Chart 2: Grade distribution
        ax2 = figure.add_subplot(222)

        grade_counts = data["Grade"].value_counts()

        ax2.bar(
            grade_counts.index,
            grade_counts.values,
            color="orange"
        )

        ax2.set_title("Grade Distribution")
        ax2.set_ylabel("Number of Students")

        # Chart 3: Student average marks
        ax3 = figure.add_subplot(212)

        ax3.bar(
            data["Name"].astype(str),
            data["Average"],
            color="seagreen"
        )

        ax3.set_title("Student Performance")
        ax3.set_ylabel("Average Marks")
        ax3.set_ylim(0, 100)
        ax3.tick_params(axis="x", rotation=25)

        figure.tight_layout()

        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_window
        )

        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    # ---------------- EXPORT RESULTS ----------------

    def export_results(self):

        if self.results is None:
            messagebox.showwarning(
                "Warning",
                "Please analyze the data first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="student_analysis_results.csv"
        )

        if path:
            self.results.to_csv(path, index=False)

            messagebox.showinfo(
                "Success",
                "Analysis results exported successfully!"
            )


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = PerformanceAnalyzer(root)

    root.mainloop()
