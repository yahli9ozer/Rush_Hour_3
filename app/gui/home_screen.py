import tkinter as tk


class HomeScreen(tk.Frame):
    def __init__(self, master, on_open_rush_hour, on_open_ga):
        super().__init__(master, bg="#1e1e1e")

        title = tk.Label(
            self,
            text="AI Solver Lab",
            font=("Arial", 22, "bold"),
            bg="#1e1e1e",
            fg="white"
        )
        title.pack(pady=(50, 12))

        subtitle = tk.Label(
            self,
            text="Choose which app to run",
            font=("Arial", 12),
            bg="#1e1e1e",
            fg="#d0d0d0"
        )
        subtitle.pack(pady=(0, 30))

        tk.Button(
            self,
            text="Rush Hour",
            font=("Arial", 14),
            width=20,
            height=2,
            command=on_open_rush_hour
        ).pack(pady=10)

        tk.Button(
            self,
            text="GA Generator",
            font=("Arial", 14),
            width=20,
            height=2,
            command=on_open_ga
        ).pack(pady=10)