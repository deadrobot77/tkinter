import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import sqlite3
import os
from datetime import datetime, timedelta
from PIL import Image, ImageTk

class ProgressChartView:
    def __init__(self, root, previous_frame, play_sound_callback):
        self.root = root
        self.previous_frame = previous_frame
        self.play_sound = play_sound_callback
        self.chart_frame = None
        self.bg_label = None
        self.notebook = None
        self.last_tab_index = None
        self.skill_colors = {}
        self.color_palette = [
            "#FFD700", "#00CED1", "#FF6347", "#32CD32", "#9370DB",
            "#FF8C00", "#1E90FF", "#DC143C", "#00FF7F", "#8B4513"
        ]
        self.back_button = None
        self.build_ui()

    def build_ui(self):
        self.play_sound()

        # === Background Image ===
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "templates", "page1bg.jpg")
        bg_image = Image.open(bg_path).resize((500, 750), Image.Resampling.LANCZOS)
        self.bg_image = ImageTk.PhotoImage(bg_image)
        self.bg_label = tk.Label(self.root, image=self.bg_image)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # === Chart Frame with visible margins ===
        self.chart_frame = tk.Frame(self.root, bg="#2C1E13")
        self.chart_frame.place(relx=0.5, rely=0.5, relwidth=0.85, relheight=0.9, anchor="center")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background="#2C1E13", borderwidth=0)
        style.configure("TNotebook.Tab",
                        background="#3E2B1C",
                        foreground="white",
                        padding=[20, 10],
                        font=("Arial", 14))
        style.map("TNotebook.Tab",
                  background=[("selected", "#B58C5A")],
                  foreground=[("selected", "black")])

        self.notebook = ttk.Notebook(self.chart_frame, style="TNotebook")
        self.notebook.pack(fill="both", expand=True)
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.generate_progress_summary()

        for period in ['daily', 'weekly', 'monthly', 'all_time']:
            tab = tk.Frame(self.notebook, bg="#2C1E13")
            self.notebook.add(tab, text=period.replace("_", " ").capitalize())
            self.render_pie_chart(tab, period)

        # === BACK button outside chart frame ===
        self.back_button = tk.Button(self.root, text="BACK", font=("Arial", 14),
                                     bg="#B58C5A", fg="white", relief="raised",
                                     command=self.go_back)
        self.back_button.place(relx=0.5, rely=0.96, anchor="center")

    def on_tab_change(self, event):
        current_index = self.notebook.index(self.notebook.select())
        if self.last_tab_index is not None and current_index != self.last_tab_index:
            self.play_sound("click.mp3")
        self.last_tab_index = current_index

    def render_pie_chart(self, parent, period):
        data = self.get_progress_data(period)
        if not data:
            tk.Label(parent, text="No data available", font=("Arial", 12),
                     bg="#2C1E13", fg="gray").pack(pady=20)
            return

        labels = [name for name, seconds in data]
        sizes = [seconds for name, seconds in data]

        # Assign consistent colors per skill
        for name in labels:
            if name not in self.skill_colors:
                index = len(self.skill_colors) % len(self.color_palette)
                self.skill_colors[name] = self.color_palette[index]
        colors = [self.skill_colors[name] for name in labels]

        # === Scrollable Canvas ===
        canvas = tk.Canvas(parent, bg="#2C1E13", highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame = tk.Frame(canvas, bg="#2C1E13")
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        # === Chart Container centered and smaller ===
        chart_container = tk.Frame(scroll_frame, bg="#2C1E13")
        chart_container.pack(pady=(10, 0), anchor="center", padx=20)

        fig, ax = plt.subplots(figsize=(3.5, 3.5))  # Smaller chart
        wedges, _ = ax.pie(sizes, labels=None, startangle=90, colors=colors)
        ax.axis('equal')
        fig.patch.set_facecolor('#2C1E13')

        chart_canvas = FigureCanvasTkAgg(fig, master=chart_container)
        chart_canvas.draw()
        chart_canvas.get_tk_widget().pack()

        # === Legend ===
        legend_container = tk.Frame(scroll_frame, bg="#2C1E13")
        legend_container.pack(pady=(10, 30))

        tk.Label(legend_container, text="Activities", font=("Arial", 12, "bold"),
                 bg="#2C1E13", fg="white").pack(anchor="w", padx=20, pady=(0, 10))

        for (label, seconds) in zip(labels, sizes):
            color = self.skill_colors[label]
            formatted = self.format_duration(seconds)
            tk.Label(legend_container,
                     text=f"{label}: {formatted}",
                     font=("Arial", 11),
                     bg="#2C1E13",
                     fg=color,
                     anchor="w", justify="left").pack(fill="x", padx=20, pady=2)

    def format_duration(self, total_seconds):
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        parts = []
        if days > 0: parts.append(f"{days}d")
        if hours > 0: parts.append(f"{hours}h")
        if minutes > 0: parts.append(f"{minutes}m")
        if seconds > 0 or not parts: parts.append(f"{seconds}s")
        return " ".join(parts)
    
    def get_progress_data(self, period):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        if period == "all_time":
            c.execute("""
                SELECT s.name, SUM(ps.duration_seconds)
                FROM practice_sessions ps
                JOIN skills s ON ps.skill_id = s.id
                GROUP BY s.name
                ORDER BY SUM(ps.duration_seconds) DESC
            """)
        else:
            c.execute("""
                SELECT s.name, ps.total_seconds
                FROM progress_summary ps
                JOIN skills s ON ps.skill_id = s.id
                WHERE ps.period = ?
                ORDER BY ps.total_seconds DESC
            """, (period,))
        data = c.fetchall()
        conn.close()
        return data
 

    def generate_progress_summary(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("DELETE FROM progress_summary")
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())
        month_start = today_start.replace(day=1)
        periods = {
            'daily': today_start,
            'weekly': week_start,
            'monthly': month_start
        }
        for period, start_time in periods.items():
            start_str = start_time.strftime('%Y-%m-%d %H:%M:%S')
            c.execute("""
                SELECT skill_id, SUM(duration_seconds)
                FROM practice_sessions
                WHERE date >= ?
                GROUP BY skill_id
            """, (start_str,))
            for skill_id, total_seconds in c.fetchall():
                c.execute("""
                    INSERT INTO progress_summary (skill_id, period, total_seconds)
                    VALUES (?, ?, ?)
                """, (skill_id, period, total_seconds))
        conn.commit()
        conn.close()

    def go_back(self):
        self.play_sound()
        if self.chart_frame:
            self.chart_frame.place_forget()
        if self.bg_label:
            self.bg_label.place_forget()
        if self.back_button:
            self.back_button.place_forget()
        self.previous_frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")
