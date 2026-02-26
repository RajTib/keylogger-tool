import tkinter as tk
from tkinter import ttk
import keyboard
import threading
import time
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Global state
logging_active = False
key_counter = Counter()
total_keys = 0
start_time = None
LOG_FILE = "log.txt"

# ===== Keyboard Event Handler =====
def on_key_event(event):
    global total_keys

    if not logging_active or event.event_type != "down":
        return

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    key_name = event.name
    event_type = event.event_type.upper()

    total_keys += 1
    key_counter[key_name] += 1

    if key_name == "space":
        key_name = " "
    if key_name == "enter":
        key_name = "\n"

    line = f"[{timestamp}] {event_type} : {key_name}\n"
    key = f"{key_name}"

    # ===== Write to file =====
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(key)

    # ===== Update UI =====
    log_text.insert(tk.END, line)
    log_text.see(tk.END)

    update_stats()


# ===== Logging Controls =====
def start_logging():
    global logging_active, start_time
    logging_active = True
    start_time = time.time()

    # Clear file at start of session
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("=== New Session ===\n")

    status_label.config(text="Monitoring Active", foreground="red")


def stop_logging():
    global logging_active
    logging_active = False
    status_label.config(text="Monitoring Stopped", foreground="green")


def clear_logs():
    global key_counter, total_keys
    log_text.delete(1.0, tk.END)
    key_counter.clear()
    total_keys = 0
    update_stats()


# ===== Stats Update =====
def update_stats():
    elapsed = time.time() - start_time if start_time else 1
    wpm = (total_keys / 5) / (elapsed / 60) if elapsed > 0 else 0

    total_label.config(text=f"Total Keys: {total_keys}")
    wpm_label.config(text=f"WPM (approx): {round(wpm, 2)}")

    if key_counter:
        most_common = key_counter.most_common(1)[0][0]
        common_label.config(text=f"Most Used Key: {most_common}")


# ===== Graph Display =====
def show_graph():
    if not key_counter:
        return

    fig, ax = plt.subplots()
    keys = list(key_counter.keys())
    counts = list(key_counter.values())

    ax.bar(keys, counts)
    ax.set_title("Key Frequency")
    ax.set_ylabel("Count")
    ax.set_xticklabels(keys, rotation=45)

    graph_window = tk.Toplevel(root)
    graph_window.title("Key Frequency Chart")

    canvas = FigureCanvasTkAgg(fig, master=graph_window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


# ===== UI Setup =====
root = tk.Tk()
root.title("Keyboard Behavior Research Dashboard")
root.geometry("900x600")

banner = tk.Label(
    root,
    text="Keyboard Monitoring Active",
    bg="black",
    fg="white",
    font=("Arial", 12)
)
banner.pack(fill=tk.X)

controls_frame = tk.Frame(root)
controls_frame.pack(pady=5)

tk.Button(controls_frame, text="Start", command=start_logging).pack(side=tk.LEFT, padx=5)
tk.Button(controls_frame, text="Stop", command=stop_logging).pack(side=tk.LEFT, padx=5)
tk.Button(controls_frame, text="Clear", command=clear_logs).pack(side=tk.LEFT, padx=5)
tk.Button(controls_frame, text="Show Graph", command=show_graph).pack(side=tk.LEFT, padx=5)

status_label = tk.Label(root, text="Monitoring Stopped", fg="green")
status_label.pack()

stats_frame = tk.Frame(root)
stats_frame.pack(pady=5)

total_label = tk.Label(stats_frame, text="Total Keys: 0")
total_label.pack()

wpm_label = tk.Label(stats_frame, text="WPM (approx): 0")
wpm_label.pack()

common_label = tk.Label(stats_frame, text="Most Used Key: None")
common_label.pack()

log_text = tk.Text(root, height=20)
log_text.pack(fill=tk.BOTH, expand=True)

# Hook keyboard in background
keyboard.hook(on_key_event)

root.mainloop()
