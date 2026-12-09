import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
# NOTE: matplotlib is intentionally NOT imported here at the top of the file.
# Importing matplotlib.pyplot before the Tkinter window exists can make it
# grab a GUI backend that fights with Tkinter's event loop, which is a very
# common cause of a Tkinter window opening blank/white and never painting.
# We import it lazily inside show_trend(), only when the chart is actually needed.



DATABASE = "bmi_database.db"


def create_database():
    try:
        connection = sqlite3.connect(DATABASE)
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bmi_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                weight REAL NOT NULL,
                height REAL NOT NULL,
                bmi REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL
            )
        """)

        connection.commit()
        connection.close()

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not create database.\n\n{error}"
        )



def get_bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"

    elif bmi < 25:
        return "Normal"

    elif bmi < 30:
        return "Overweight"

    else:
        return "Obese"


def get_category_color(category):
    if category == "Underweight":
        return "#3498db"

    elif category == "Normal":
        return "#27ae60"

    elif category == "Overweight":
        return "#f39c12"

    else:
        return "#e74c3c"



def calculate_bmi():
    try:
        name = name_entry.get().strip()
        weight = float(weight_entry.get())
        height = float(height_entry.get())

        if not name:
            messagebox.showwarning(
                "Missing Name",
                "Please enter the user's name."
            )
            return

        if weight <= 0:
            messagebox.showwarning(
                "Invalid Weight",
                "Weight must be greater than 0."
            )
            return

        if height <= 0:
            messagebox.showwarning(
                "Invalid Height",
                "Height must be greater than 0."
            )
            return

        bmi = weight / (height ** 2)

        category = get_bmi_category(bmi)
        color = get_category_color(category)

        bmi_value_label.config(
            text=f"{bmi:.2f}",
            fg=color
        )

        category_label.config(
            text=category,
            fg=color
        )

        status_label.config(
            text="✓ BMI calculated successfully",
            fg="#27ae60"
        )

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter valid numbers for weight and height."
        )




def save_record():
    try:
        name = name_entry.get().strip()
        weight = float(weight_entry.get())
        height = float(height_entry.get())

        if not name:
            messagebox.showwarning(
                "Missing Name",
                "Please enter the user's name."
            )
            return

        if weight <= 0 or height <= 0:
            messagebox.showwarning(
                "Invalid Input",
                "Weight and height must be positive values."
            )
            return

        bmi = weight / (height ** 2)
        category = get_bmi_category(bmi)

        current_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        connection = sqlite3.connect(DATABASE)
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO bmi_records
            (name, weight, height, bmi, category, date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            weight,
            height,
            bmi,
            category,
            current_date
        ))

        connection.commit()
        connection.close()

        messagebox.showinfo(
            "Record Saved",
            f"BMI record for {name} was saved successfully."
        )

        clear_fields()
        load_history()

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter valid numeric values."
        )

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not save the record.\n\n{error}"
        )


def load_history():
    for item in history_tree.get_children():
        history_tree.delete(item)

    try:
        connection = sqlite3.connect(DATABASE)
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, weight, height, bmi, category, date
            FROM bmi_records
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        connection.close()

        for record in records:
            record_id, name, weight, height, bmi, category, date = record

            history_tree.insert(
                "",
                "end",
                values=(
                    record_id,
                    name,
                    f"{weight:.1f}",
                    f"{height:.2f}",
                    f"{bmi:.2f}",
                    category,
                    date
                )
            )

        record_count_label.config(
            text=f"{len(records)} record(s)"
        )

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not read records.\n\n{error}"
        )



def delete_record():
    selected = history_tree.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a record to delete."
        )
        return

    item = history_tree.item(selected[0])
    record_id = item["values"][0]

    confirm = messagebox.askyesno(
        "Delete Record",
        "Are you sure you want to delete this record?"
    )

    if not confirm:
        return

    try:
        connection = sqlite3.connect(DATABASE)
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM bmi_records WHERE id = ?",
            (record_id,)
        )

        connection.commit()
        connection.close()

        load_history()

        messagebox.showinfo(
            "Deleted",
            "Record deleted successfully."
        )

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not delete record.\n\n{error}"
        )



def show_trend():
    # Lazy import: only load matplotlib when the user actually asks to see
    # a trend chart, so it never interferes with the Tkinter window opening.
    import matplotlib.pyplot as plt

    name = name_entry.get().strip()

    if not name:
        messagebox.showwarning(
            "Enter Name",
            "Enter a user's name to view their BMI trend."
        )
        return

    try:
        connection = sqlite3.connect(DATABASE)
        cursor = connection.cursor()

        cursor.execute("""
            SELECT date, bmi
            FROM bmi_records
            WHERE name = ?
            ORDER BY date
        """, (name,))

        records = cursor.fetchall()

        connection.close()

        if not records:
            messagebox.showinfo(
                "No Records",
                f"No BMI records found for {name}."
            )
            return

        dates = []
        bmi_values = []

        for date, bmi in records:
            dates.append(date)
            bmi_values.append(bmi)

        plt.figure(figsize=(9, 5))

        plt.plot(
            dates,
            bmi_values,
            marker="o",
            linewidth=2
        )

        plt.axhline(
            y=18.5,
            linestyle="--",
            linewidth=1
        )

        plt.axhline(
            y=25,
            linestyle="--",
            linewidth=1
        )

        plt.axhline(
            y=30,
            linestyle="--",
            linewidth=1
        )

        plt.title(
            f"BMI Trend for {name}",
            fontsize=16,
            fontweight="bold"
        )

        plt.xlabel("Date")
        plt.ylabel("BMI")

        plt.xticks(
            rotation=45,
            ha="right"
        )

        plt.grid(True, alpha=0.3)

        plt.tight_layout()

        plt.show()

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not load BMI trend.\n\n{error}"
        )




def clear_fields():
    name_entry.delete(0, tk.END)
    weight_entry.delete(0, tk.END)
    height_entry.delete(0, tk.END)

    bmi_value_label.config(
        text="--",
        fg="#34495e"
    )

    category_label.config(
        text="Waiting for calculation",
        fg="#7f8c8d"
    )

    status_label.config(
        text=""
    )




create_database()

root = tk.Tk()

root.title("Smart BMI Health Tracker")

root.geometry("1100x750")

root.minsize(950, 650)

root.configure(
    bg="#f4f7fb"
)

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#2c3e50",
    rowheight=30,
    fieldbackground="white",
    font=("Segoe UI", 10)
)

style.configure(
    "Treeview.Heading",
    font=("Segoe UI", 10, "bold"),
    background="#34495e",
    foreground="white"
)

style.map(
    "Treeview",
    background=[
        ("selected", "#d6eaf8")
    ],
    foreground=[
        ("selected", "#2c3e50")
    ]
)



header = tk.Frame(
    root,
    bg="#2c3e50",
    height=90
)

header.pack(
    fill="x"
)

header.pack_propagate(False)


title = tk.Label(
    header,
    text="⚕  SMART BMI HEALTH TRACKER",
    font=("Segoe UI", 23, "bold"),
    bg="#2c3e50",
    fg="white"
)

title.pack(
    pady=(18, 0)
)


subtitle = tk.Label(
    header,
    text="Calculate • Track • Understand",
    font=("Segoe UI", 10),
    bg="#2c3e50",
    fg="#bdc3c7"
)

subtitle.pack()


# =========================================================
# MAIN CONTENT
# =========================================================

main_frame = tk.Frame(
    root,
    bg="#f4f7fb"
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=20
)


# =========================================================
# LEFT PANEL
# =========================================================

left_panel = tk.Frame(
    main_frame,
    bg="white",
    bd=1,
    relief="solid"
)

left_panel.pack(
    side="left",
    fill="y",
    padx=(0, 15)
)

left_panel.config(
    width=330
)

left_panel.pack_propagate(False)


form_title = tk.Label(
    left_panel,
    text="Personal Details",
    font=("Segoe UI", 17, "bold"),
    bg="white",
    fg="#2c3e50"
)

form_title.pack(
    anchor="w",
    padx=25,
    pady=(25, 20)
)


# Name
tk.Label(
    left_panel,
    text="User Name",
    font=("Segoe UI", 10, "bold"),
    bg="white",
    fg="#566573"
).pack(
    anchor="w",
    padx=25
)

name_entry = tk.Entry(
    left_panel,
    font=("Segoe UI", 12),
    bd=1,
    relief="solid"
)

name_entry.pack(
    fill="x",
    padx=25,
    pady=(6, 18),
    ipady=7
)


# Weight
tk.Label(
    left_panel,
    text="Weight (kg)",
    font=("Segoe UI", 10, "bold"),
    bg="white",
    fg="#566573"
).pack(
    anchor="w",
    padx=25
)

weight_entry = tk.Entry(
    left_panel,
    font=("Segoe UI", 12),
    bd=1,
    relief="solid"
)

weight_entry.pack(
    fill="x",
    padx=25,
    pady=(6, 18),
    ipady=7
)


# Height
tk.Label(
    left_panel,
    text="Height (m)",
    font=("Segoe UI", 10, "bold"),
    bg="white",
    fg="#566573"
).pack(
    anchor="w",
    padx=25
)

height_entry = tk.Entry(
    left_panel,
    font=("Segoe UI", 12),
    bd=1,
    relief="solid"
)

height_entry.pack(
    fill="x",
    padx=25,
    pady=(6, 20),
    ipady=7
)


# Calculate button
calculate_button = tk.Button(
    left_panel,
    text="⚡  Calculate BMI",
    command=calculate_bmi,
    font=("Segoe UI", 11, "bold"),
    bg="#3498db",
    fg="white",
    activebackground="#2980b9",
    activeforeground="white",
    bd=0,
    cursor="hand2"
)

calculate_button.pack(
    fill="x",
    padx=25,
    pady=5,
    ipady=9
)


# Save button
save_button = tk.Button(
    left_panel,
    text="💾  Save Record",
    command=save_record,
    font=("Segoe UI", 11, "bold"),
    bg="#27ae60",
    fg="white",
    activebackground="#229954",
    activeforeground="white",
    bd=0,
    cursor="hand2"
)

save_button.pack(
    fill="x",
    padx=25,
    pady=8,
    ipady=9
)


# Trend button
trend_button = tk.Button(
    left_panel,
    text="📈  View BMI Trend",
    command=show_trend,
    font=("Segoe UI", 11, "bold"),
    bg="#8e44ad",
    fg="white",
    activebackground="#71368a",
    activeforeground="white",
    bd=0,
    cursor="hand2"
)

trend_button.pack(
    fill="x",
    padx=25,
    pady=5,
    ipady=9
)


# Clear button
clear_button = tk.Button(
    left_panel,
    text="↻  Clear",
    command=clear_fields,
    font=("Segoe UI", 10),
    bg="#ecf0f1",
    fg="#2c3e50",
    bd=0,
    cursor="hand2"
)

clear_button.pack(
    fill="x",
    padx=25,
    pady=(8, 20),
    ipady=7
)




right_panel = tk.Frame(
    main_frame,
    bg="#f4f7fb"
)

right_panel.pack(
    side="right",
    fill="both",
    expand=True
)




result_card = tk.Frame(
    right_panel,
    bg="white",
    bd=1,
    relief="solid"
)

result_card.pack(
    fill="x",
    pady=(0, 15)
)


tk.Label(
    result_card,
    text="YOUR BMI RESULT",
    font=("Segoe UI", 11, "bold"),
    bg="white",
    fg="#7f8c8d"
).pack(
    pady=(18, 5)
)


bmi_value_label = tk.Label(
    result_card,
    text="--",
    font=("Segoe UI", 38, "bold"),
    bg="white",
    fg="#34495e"
)

bmi_value_label.pack()


category_label = tk.Label(
    result_card,
    text="Waiting for calculation",
    font=("Segoe UI", 15, "bold"),
    bg="white",
    fg="#7f8c8d"
)

category_label.pack(
    pady=(0, 5)
)


status_label = tk.Label(
    result_card,
    text="",
    font=("Segoe UI", 9),
    bg="white"
)

status_label.pack(
    pady=(0, 15)
)



reference_card = tk.Frame(
    right_panel,
    bg="white",
    bd=1,
    relief="solid"
)

reference_card.pack(
    fill="x",
    pady=(0, 15)
)


tk.Label(
    reference_card,
    text="BMI REFERENCE",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#2c3e50"
).pack(
    pady=(12, 8)
)


reference_text = tk.Label(
    reference_card,
    text=(
        "Underweight     < 18.5\n"
        "Normal          18.5 – 24.9\n"
        "Overweight      25.0 – 29.9\n"
        "Obese           ≥ 30.0"
    ),
    font=("Segoe UI", 10),
    justify="left",
    bg="white",
    fg="#566573"
)

reference_text.pack(
    pady=(0, 15)
)


# =========================================================
# HISTORY SECTION
# =========================================================

history_card = tk.Frame(
    right_panel,
    bg="white",
    bd=1,
    relief="solid"
)

history_card.pack(
    fill="both",
    expand=True
)


history_top = tk.Frame(
    history_card,
    bg="white"
)

history_top.pack(
    fill="x",
    padx=15,
    pady=12
)


tk.Label(
    history_top,
    text="BMI HISTORY",
    font=("Segoe UI", 13, "bold"),
    bg="white",
    fg="#2c3e50"
).pack(
    side="left"
)


record_count_label = tk.Label(
    history_top,
    text="0 record(s)",
    font=("Segoe UI", 9),
    bg="white",
    fg="#7f8c8d"
)

record_count_label.pack(
    side="right"
)


table_frame = tk.Frame(
    history_card,
    bg="white"
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(0, 10)
)


columns = (
    "ID",
    "Name",
    "Weight",
    "Height",
    "BMI",
    "Category",
    "Date"
)


history_tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)


for column in columns:
    history_tree.heading(
        column,
        text=column
    )


history_tree.column(
    "ID",
    width=40,
    anchor="center"
)

history_tree.column(
    "Name",
    width=100,
    anchor="center"
)

history_tree.column(
    "Weight",
    width=70,
    anchor="center"
)

history_tree.column(
    "Height",
    width=70,
    anchor="center"
)

history_tree.column(
    "BMI",
    width=70,
    anchor="center"
)

history_tree.column(
    "Category",
    width=100,
    anchor="center"
)

history_tree.column(
    "Date",
    width=150,
    anchor="center"
)


scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=history_tree.yview
)

history_tree.configure(
    yscrollcommand=scrollbar.set
)


history_tree.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)


delete_button = tk.Button(
    history_card,
    text="🗑  Delete Selected Record",
    command=delete_record,
    font=("Segoe UI", 10, "bold"),
    bg="#e74c3c",
    fg="white",
    activebackground="#c0392b",
    activeforeground="white",
    bd=0,
    cursor="hand2"
)

delete_button.pack(
    padx=15,
    pady=(0, 15),
    ipadx=10,
    ipady=7
)



footer = tk.Label(
    root,
    text="BMI Health Tracker  •  Python + Tkinter + SQLite + Matplotlib",
    font=("Segoe UI", 9),
    bg="#f4f7fb",
    fg="#95a5a6"
)

footer.pack(
    pady=(0, 8)
)



load_history()

# Force a full initial paint before entering the event loop. On some
# systems (remote desktops, VMs, certain graphics drivers) a freshly built
# Tk window can otherwise sit blank/white until the user interacts with it.
root.update_idletasks()
root.update()

root.mainloop()