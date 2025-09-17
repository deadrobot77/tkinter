import tkinter as tk
from PIL import Image, ImageTk
import os
import pygame

from add_skill import AddSkillView
from start_activity import StartActivityView
from progress_chart import ProgressChartView  # Correctly linked

# ========================
# MARQUEE CLASS
# ========================
class Marquee(tk.Frame):
    def __init__(self, parent, text, font=None, fps=60, step=2, direction="left"):
        super().__init__(parent, bg="#8B4513")  # brown border
        self.canvas = tk.Canvas(self, bg="#F4A07D", highlightthickness=0)
        self.canvas.pack(padx=4, pady=4, fill="both", expand=True)

        self.text = text
        self.font = font or ("Arial", 14, "bold")
        self.fps = fps
        self.step = step
        self.direction = direction
        self.running = False

        self.text_id = self.canvas.create_text(
            0, 0, text=self.text, font=self.font, fill="black", anchor="w"
        )

        self.canvas.update_idletasks()
        bbox = self.canvas.bbox(self.text_id)
        text_height = bbox[3] - bbox[1]
        self.canvas.coords(self.text_id, self.canvas.winfo_width(), text_height // 2)

        self.inner_border = self.canvas.create_rectangle(0, 0, 0, 0, outline="#FF8C00", width=3)
        self.canvas.bind("<Configure>", self._resize_border)

        self.running = True
        self._animate()

    def _resize_border(self, event=None):
        pad = 5
        self.canvas.coords(
            self.inner_border,
            pad, pad,
            self.canvas.winfo_width() - pad,
            self.canvas.winfo_height() - pad,
        )
        self.canvas.coords(self.text_id, self.canvas.winfo_width(), self.canvas.winfo_height() // 2)

    def _animate(self):
        if not self.running:
            return

        if self.direction == "left":
            self.canvas.move(self.text_id, -self.step, 0)
            x1, _, x2, _ = self.canvas.bbox(self.text_id)
            if x2 < 0:
                self.canvas.move(self.text_id, self.canvas.winfo_width() - x1, 0)
        else:
            self.canvas.move(self.text_id, self.step, 0)
            x1, _, x2, _ = self.canvas.bbox(self.text_id)
            if x1 > self.canvas.winfo_width():
                self.canvas.move(self.text_id, -(x2 + self.canvas.winfo_width()), 0)

        self.after(int(1000 / self.fps), self._animate)

# ========================
# MAIN MENU CLASS
# ========================
class MainMenu:
    def __init__(self, root):
        self.root = root
        self.frame = None
        self.bg_image = None
        self.marquee = None  # Track marquee so we can hide it
        
        # Get the base directory where the script is located
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.sfx_dir = os.path.join(self.base_dir, "sfx")
        
        self.setup_sound()
        self.setup_ui()

    def setup_sound(self):
        pygame.mixer.init()
        pygame.mixer.music.set_volume(1.0)

    def play_sound(self, filename="click.mp3"):
        # Use relative path for sound effects
        path = os.path.join(self.sfx_dir, filename)
        if os.path.exists(path):
            try:
                # Use Sound for short effects
                sound = pygame.mixer.Sound(path)
                sound.play()
            except Exception as e:
                print(f"Error playing sound: {e}")
        else:
            print(f"Sound file not found: {path}")

    def setup_ui(self):
        self.root.title("Skill Tracker")
        self.root.geometry("500x750")

        # Use relative path for background image
        bg_path = os.path.join(self.base_dir, "templates", "page1bg.jpg")
        if os.path.exists(bg_path):
            bg_image = Image.open(bg_path).resize((500, 800), Image.Resampling.LANCZOS)
            self.bg_image = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(self.root, image=self.bg_image)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            print("Background image not found:", bg_path)

        self.frame = tk.Frame(self.root, bg="#3E2B1C", bd=10, relief="raised", padx=10, pady=10)
        self.frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")

        self.create_buttons()

        # Add marquee to root to cover Back button only on main menu
        self.marquee = Marquee(
            self.root,
            text="This Skill Tracker App is made by DrewSenpai",
            font=("Arial", 12, "bold"),
            fps=60,
            step=2,
            direction="left"
        )
        self.marquee.canvas.config(height=36)
        self.marquee.place(relx=0.5, rely=0.97, anchor="center", relwidth=0.6)

    def create_buttons(self):
        start_btn = tk.Button(self.frame, text="START ACTIVITY",
            command=lambda: [self.play_sound(), self.open_start_activity()],
            bg="#F4A261", fg="black", font=("Arial", 14), relief="raised", bd=10)
        start_btn.pack(fill="both", expand=True, padx=20, pady=10)

        add_skill_btn = tk.Button(self.frame, text="ADD SKILL",
            command=lambda: [self.play_sound(), self.open_add_skill()],
            bg="#C79F6D", fg="black", font=("Arial", 14), relief="raised", bd=10)
        add_skill_btn.pack(fill="both", expand=True, padx=20, pady=10)

        view_progress_btn = tk.Button(self.frame, text="VIEW PROGRESS",
            command=lambda: [self.play_sound(), self.open_progress_chart()],
            bg="#B58C5A", fg="black", font=("Arial", 14), relief="raised", bd=10)
        view_progress_btn.pack(fill="both", expand=True, padx=20, pady=10)

    def open_add_skill(self):
        self.frame.place_forget()
        if self.marquee:
            self.marquee.place_forget()
        AddSkillView(self.root, self.frame, self.play_sound)

    def open_start_activity(self):
        self.frame.place_forget()
        if self.marquee:
            self.marquee.place_forget()
        StartActivityView(self.root, self.frame, self.play_sound)

    def open_progress_chart(self):
        self.frame.place_forget()
        if self.marquee:
            self.marquee.place_forget()
        ProgressChartView(self.root, self.frame, self.play_sound)

# ========================
# MAIN EXECUTION
# ========================
if __name__ == "__main__":
    root = tk.Tk()
    app = MainMenu(root)
    root.mainloop()