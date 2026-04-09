import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import subprocess
import shutil

ROOT = Path(__file__).parent
RAW_DIR = ROOT / "raw"

RAW_DIR.mkdir(exist_ok=True)

selected_file = None

def choose_file():
    global selected_file

    file_path = filedialog.askopenfilename(
        title="Select data file",
        filetypes=[
            ("All supported", "*.csv *.xlsx *.xls *.json *.xml *.parquet *.feather *.txt"),
            ("All files", "*.*")
        ]
    )

    if file_path:
        selected_file = Path(file_path)
        label.config(text=f"Selected: {selected_file.name}")

def run_encode():
    global selected_file

    if not selected_file:
        messagebox.showerror("Error", "No file selected")
        return

    try:
        # Copy file into raw/
        dest = RAW_DIR / selected_file.name
        shutil.copy(selected_file, dest)

        # Run pipeline
        cmd = ["python", "oce_package_runner.py", "encode", f"raw/{selected_file.name}"]
        subprocess.run(cmd, check=True)

        messagebox.showinfo("Success", "OCE encoding complete!")

    except Exception as e:
        messagebox.showerror("Error", str(e))


# -------------------- GUI --------------------
root = tk.Tk()
root.title("OCE Encoder")
root.geometry("400x200")

label = tk.Label(root, text="No file selected", wraplength=350)
label.pack(pady=20)

btn_select = tk.Button(root, text="Select File", command=choose_file)
btn_select.pack(pady=10)

btn_encode = tk.Button(root, text="Encode to OCE", command=run_encode)
btn_encode.pack(pady=10)

root.mainloop()