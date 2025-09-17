import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import sqlite3
import os

class AddSkillView:
    def __init__(self, root, previous_frame, play_sound_callback):
        self.root = root
        self.previous_frame = previous_frame
        self.play_sound = play_sound_callback
        self.selected_icon_id = None
        self.icon_images = []
        self.entry_frame = None
        self.icons_frame = None
        self.create_button = None
        self.back_button = None
        self.build_ui()

    # ========================
    # UI SETUP
    # ========================
    def build_ui(self):
        if self.create_button and self.create_button.winfo_exists():
            self.create_button.destroy()
        if self.back_button and self.back_button.winfo_exists():
            self.back_button.destroy()

        # Entry frame for skill name and description - slightly smaller container
        self.entry_frame = tk.Frame(self.root, bg="#3E2B1C")
        self.entry_frame.place(relx=0.5, rely=0.15, anchor="center", relwidth=0.6, relheight=0.22)  # Slightly smaller container

        # Skill Name Label + Entry (same size)
        label = tk.Label(self.entry_frame, text="Enter skill name:",
                         bg="#3E2B1C", fg="white", font=("Arial", 14, "bold"))  # Same font size
        label.pack(pady=(5, 3))  # Slightly less padding

        self.skill_name_entry = tk.Entry(self.entry_frame, font=("Arial", 14),  # Same font size
                                         width=22, bg="#fff8dc", fg="black",
                                         relief="solid", bd=2)
        self.skill_name_entry.pack(pady=5, padx=15)  # Slightly less padding

        # Skill Description Label + Entry (optional) (same size)
        desc_label = tk.Label(self.entry_frame, text="Enter description (optional):",
                              bg="#3E2B1C", fg="white", font=("Arial", 14, "bold"))  # Same font size
        desc_label.pack(pady=(10, 5))  # Slightly less padding

        self.skill_desc_entry = tk.Entry(self.entry_frame, font=("Arial", 14),  # Same font size
                                         width=22, bg="#fff8dc", fg="black",
                                         relief="solid", bd=2)
        self.skill_desc_entry.pack(pady=5, padx=15)  # Slightly less padding

        # Icons Section
        self.icons_frame = tk.Frame(self.root, bg="#3E2B1C")
        self.icons_frame.place(relx=0.5, rely=0.55, anchor="center")

        icon_label = tk.Label(self.icons_frame, text="Choose an icon:",
                              bg="#3E2B1C", fg="white", font=("Arial", 12, "bold"))
        icon_label.grid(row=0, column=0, columnspan=4, pady=(0, 10))

        icons = self.get_icons_from_db()
        
        # Create a frame to hold the icon buttons for proper centering
        icon_buttons_frame = tk.Frame(self.icons_frame, bg="#3E2B1C")
        icon_buttons_frame.grid(row=1, column=0, columnspan=4)
        
        for idx, (icon_name, icon_path, icon_id) in enumerate(icons):
            if os.path.exists(icon_path):
                try:
                    icon_img = Image.open(icon_path).resize((56, 56), Image.Resampling.LANCZOS)
                    icon_tk = ImageTk.PhotoImage(icon_img)
                    self.icon_images.append(icon_tk)

                    btn = tk.Button(icon_buttons_frame, image=icon_tk,
                                    command=lambda i=icon_id: self.select_icon(i),
                                    bg="#3E2B1C", relief="flat", bd=0)
                    
                    # Arrange icons in 4 columns
                    btn.grid(row=idx // 4, column=idx % 4, padx=10, pady=10)
                    
                except Exception as e:
                    print(f"Error loading {icon_path}: {e}")
            else:
                print(f"Missing file: {icon_path}")

        # Create + Back buttons
        self.create_button = tk.Button(self.root, text="Create", font=("Arial", 16),
                                       bg="#4D8B5E", fg="white", relief="raised",
                                       command=self.create_skill)
        self.create_button.place(relx=0.5, rely=0.88, anchor="center")

        self.back_button = tk.Button(self.root, text="Back", font=("Arial", 16),
                                     bg="#B58C5A", fg="white", relief="raised",
                                     command=self.go_back)
        self.back_button.place(relx=0.5, rely=0.95, anchor="center")

    # ========================
    # EVENT HANDLERS
    # ========================
    def select_icon(self, icon_id):
        self.selected_icon_id = icon_id
        self.play_sound()
        print(f"Selected icon ID: {icon_id}")

    def create_skill(self):
        name = self.skill_name_entry.get().strip()
        description = self.skill_desc_entry.get().strip()
        if not name or self.selected_icon_id is None:
            messagebox.showerror("Error", "Please provide a skill name and select an icon.")
            return

        self.insert_skill_to_db(name, description, self.selected_icon_id)
        self.play_sound("skilladded.mp3")
        self.show_toast(f"Skill '{name}' created!")

        self.cleanup_ui()
        self.previous_frame.place(relx=0.5, rely=0.5,
                                  relwidth=0.8, relheight=0.4, anchor="center")

    def go_back(self):
        self.play_sound()
        self.cleanup_ui()
        self.previous_frame.place(relx=0.5, rely=0.5,
                                  relwidth=0.8, relheight=0.4, anchor="center")

    def cleanup_ui(self):
        if self.entry_frame:
            self.entry_frame.place_forget()
        if self.icons_frame:
            self.icons_frame.place_forget()
        if self.create_button and self.create_button.winfo_exists():
            self.create_button.place_forget()
        if self.back_button and self.back_button.winfo_exists():
            self.back_button.destroy()

    # ========================
    # DATABASE METHODS
    # ========================
    def get_icons_from_db(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT icon_name, icon_path, id FROM skill_icons")
        icons = c.fetchall()
        conn.close()
        return icons

    def insert_skill_to_db(self, name, description, icon_id):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()

        if description:
            c.execute("INSERT INTO skills (name, description, skill_icon_id) VALUES (?, ?, ?)",
                      (name, description, icon_id))
        else:
            c.execute("INSERT INTO skills (name, skill_icon_id) VALUES (?, ?)",
                      (name, icon_id))

        conn.commit()
        conn.close()

    # ========================
    # TOAST POPUP
    # ========================
    def show_toast(self, message):
        toast = tk.Toplevel(self.root)
        toast.overrideredirect(True)
        toast.configure(bg="#3E2B1C")
        toast.geometry("300x60+{}+{}".format(self.root.winfo_x() + 100,
                                             self.root.winfo_y() + 700))

        label = tk.Label(toast, text=message,
                         bg="#3E2B1C", fg="white",
                         font=("Arial", 12, "bold"))
        label.pack(expand=True, fill="both", padx=10, pady=10)

        toast.after(2000, toast.destroy)