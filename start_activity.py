import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
import os
from timer import TimerView

class StartActivityView:
    def __init__(self, root, previous_frame, play_sound_callback):
        self.root = root
        self.previous_frame = previous_frame
        self.play_sound = play_sound_callback
        self.selected_skill_id = None
        self.icon_images = []
        self.activity_frame = None
        self.back_button = None
        self.edit_button = None
        self.tooltip = None
        self.is_edit_mode = False
        self.skill_edit_buttons = []  # Track edit buttons
        self.build_ui()

    def build_ui(self):
        self.play_sound()
        # Main activity container
        self.activity_frame = tk.Frame(self.root, bg="#3E2B1C")
        self.activity_frame.place(relx=0.5, rely=0.17, relheight=0.66, relwidth=1.0, anchor="n")

        title = tk.Label(self.activity_frame, text="Your Activities", font=("Arial", 18, "bold"),
                         bg="#3E2B1C", fg="white")
        title.pack(pady=10)

        canvas_frame = tk.Frame(self.activity_frame, bg="#3E2B1C")
        canvas_frame.pack(fill="both", expand=True)

        canvas = tk.Canvas(canvas_frame, bg="#3E2B1C", highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame = tk.Frame(canvas, bg="#3E2B1C")
        window_id = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(window_id, width=e.width))
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=scrollbar.set)

        grid_wrapper = tk.Frame(scroll_frame, bg="#3E2B1C")
        grid_wrapper.pack(anchor="center")
        grid_wrapper.grid_columnconfigure((0, 1, 2), weight=1)

        skills = self.get_skills_with_badges()

        for idx, (skill_id, skill_name, icon_path, total_seconds, description) in enumerate(skills):
            if not os.path.exists(icon_path):
                continue
            try:
                icon_img = Image.open(icon_path).resize((96, 96)).convert("RGBA")
                badge_path = self.get_badge_image_path(total_seconds)
                if badge_path and os.path.exists(badge_path):
                    badge_img = Image.open(badge_path).resize((28, 28)).convert("RGBA")
                    icon_img.alpha_composite(badge_img, (68, 68))
                icon_tk = ImageTk.PhotoImage(icon_img)
                self.icon_images.append(icon_tk)

                skill_frame = tk.Frame(grid_wrapper, bg="#3E2B1C")
                skill_frame.grid(row=idx // 3, column=idx % 3, padx=24, pady=24)

                skill_btn = tk.Button(skill_frame, image=icon_tk,
                                      command=lambda i=skill_id: self.open_skill_module(i),
                                      bg="#3E2B1C", relief="flat", bd=0)
                skill_btn.pack()
                skill_btn.bind("<Enter>", lambda e, desc=description, btn=skill_btn: self.show_description(e, desc, btn))
                skill_btn.bind("<Leave>", self.hide_description)

                tk.Label(skill_frame, text=skill_name, font=("Arial", 12), bg="#3E2B1C", fg="white").pack(pady=(5,0))

                # Edit button per skill (initially hidden)
                edit_btn = tk.Button(skill_frame, text="✏️ Edit", font=("Arial", 12, "bold"),
                                     command=lambda i=skill_id, n=skill_name, d=description: self.edit_skill(i,n,d),
                                     bg="#5C3B1E", fg="#F4A261", relief="raised", bd=2, width=8, height=1)
                edit_btn.pack(pady=(5,0))
                edit_btn.pack_forget()
                self.skill_edit_buttons.append(edit_btn)

            except Exception as e:
                print(f"Error loading icon or badge for {skill_name}: {e}")

        # Bottom buttons (Edit / Back)
        self.button_frame = tk.Frame(self.root, bg="#3E2B1C")
        self.button_frame.place(relx=0.5, rely=0.92, anchor="center")

        self.edit_button = tk.Button(self.button_frame, text="Edit", font=("Arial", 14), bg="#4D8B5E", fg="white",
                                     command=self.toggle_edit_mode, width=10)
        self.edit_button.pack(pady=(0,5))

        self.back_button = tk.Button(self.button_frame, text="Back", font=("Arial", 14), bg="#B58C5A", fg="white",
                                     command=self.go_back, width=10)
        self.back_button.pack()

    def toggle_edit_mode(self):
        self.play_sound("click.mp3")
        self.is_edit_mode = not self.is_edit_mode
        for btn in self.skill_edit_buttons:
            if self.is_edit_mode:
                btn.pack(pady=(5,0))
            else:
                btn.pack_forget()
        self.edit_button.config(text="Done Editing" if self.is_edit_mode else "Edit")

    def get_skills_with_badges(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("""
            SELECT s.id, s.name, i.icon_path,
                   COALESCE(SUM(ps.duration_seconds), 0) as total_seconds,
                   COALESCE(s.description, 'No description available') as description
            FROM skills s
            LEFT JOIN skill_icons i ON s.skill_icon_id = i.id
            LEFT JOIN practice_sessions ps ON s.id = ps.skill_id
            GROUP BY s.id
        """)
        skills = c.fetchall()
        conn.close()
        return skills

    def get_badge_image_path(self, seconds):
        minutes = seconds // 60
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "database.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        if minutes >= 525600: badge_name = "Diamond Badge"
        elif minutes >= 43200: badge_name = "Platinum Badge"
        elif minutes >= 10080: badge_name = "Gold Badge"
        elif minutes >= 1440: badge_name = "Silver Badge"
        elif minutes >= 60: badge_name = "Bronze Badge"
        else: badge_name = None
        if badge_name:
            c.execute("SELECT image_path FROM badges WHERE name = ?", (badge_name,))
            result = c.fetchone()
            conn.close()
            return result[0] if result else None
        else:
            conn.close()
            return None

    def show_description(self, event, description, button):
        if self.tooltip: self.tooltip.destroy()
        x = button.winfo_rootx() + button.winfo_width() // 2
        y = button.winfo_rooty() - 10
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        frame = tk.Frame(self.tooltip, bg="#F4A261", relief="solid", borderwidth=1)
        frame.pack()
        label = tk.Label(frame, text=description, justify="left",
                         background="#F4A261", foreground="black",
                         font=("Arial", 10), wraplength=200)
        label.pack(padx=5, pady=5)
        self.tooltip.attributes("-topmost", True)

    def hide_description(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

    def edit_skill(self, skill_id, current_name, current_description):
        try:
            self.play_sound("click.mp3")
        except: pass
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Skill")
        edit_window.configure(bg="#3E2B1C")
        edit_window.geometry("450x350")
        edit_window.resizable(False, False)
        edit_window.transient(self.root)
        edit_window.grab_set()

        content_frame = tk.Frame(edit_window, bg="#3E2B1C", padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        tk.Label(content_frame, text="Skill Name:", bg="#3E2B1C", fg="white",
                 font=("Arial", 12, "bold")).pack(pady=(10,5), anchor="w")
        name_var = tk.StringVar(value=current_name)
        name_entry = tk.Entry(content_frame, textvariable=name_var, font=("Arial",12),
                              bg="#5C3B1E", fg="white", insertbackground="white")
        name_entry.pack(pady=5, fill="x", padx=10)

        tk.Label(content_frame, text="Description:", bg="#3E2B1C", fg="white",
                 font=("Arial", 12, "bold")).pack(pady=(15,5), anchor="w")
        desc_frame = tk.Frame(content_frame, bg="#5C3B1E", height=120)
        desc_frame.pack(pady=5, fill="x", padx=10)
        desc_frame.pack_propagate(False)
        desc_text = tk.Text(desc_frame, font=("Arial",11),
                            bg="#5C3B1E", fg="white", insertbackground="white",
                            wrap="word", relief="flat", borderwidth=0)
        desc_text.insert("1.0", current_description)
        desc_text.pack(fill="both", expand=True, padx=2, pady=2)

        button_frame = tk.Frame(content_frame, bg="#3E2B1C", pady=20)
        button_frame.pack(fill="x")

        save_btn = tk.Button(button_frame, text="Save", font=("Arial", 12, "bold"),
                             bg="#B58C5A", fg="white", width=12, height=1,
                             command=lambda: self.save_skill_changes(skill_id,
                                                                     name_var.get(),
                                                                     desc_text.get("1.0","end-1c"),
                                                                     edit_window))
        save_btn.pack(side="left", padx=10, expand=True)

        delete_btn = tk.Button(button_frame, text="Delete", font=("Arial", 12, "bold"),
                               bg="#D9534F", fg="white", width=12, height=1,
                               command=lambda: self.confirm_delete_skill(skill_id, edit_window))
        delete_btn.pack(side="left", padx=10, expand=True)

        cancel_btn = tk.Button(button_frame, text="Cancel", font=("Arial", 12, "bold"),
                               bg="#6C757D", fg="white", width=12, height=1,
                               command=edit_window.destroy)
        cancel_btn.pack(side="left", padx=10, expand=True)

    def confirm_delete_skill(self, skill_id, edit_window):
        # Show confirmation dialog
        result = messagebox.askyesno(
            "Confirm Delete", 
            "Are you sure you want to delete this skill?\n\nThis will also delete all associated practice sessions.",
            icon="warning"
        )
        
        if result:
            self.delete_skill(skill_id, edit_window)

    def save_skill_changes(self, skill_id, new_name, new_description, edit_window):
        if not new_name.strip(): return
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_dir, "database.db")
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("UPDATE skills SET name=?, description=?, updated_at=datetime('now') WHERE id=?",
                      (new_name.strip(), new_description.strip(), skill_id))
            conn.commit()
            conn.close()
            # Play the skilladded.mp3 sound
            self.play_sound("skilladded.mp3")
            edit_window.destroy()
            # Rebuild UI
            if self.activity_frame: self.activity_frame.destroy()
            if self.button_frame: self.button_frame.destroy()
            self.skill_edit_buttons.clear()
            self.build_ui()
        except Exception as e:
            print("Save failed:", e)

    def delete_skill(self, skill_id, edit_window):
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_dir, "database.db")
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("DELETE FROM practice_sessions WHERE skill_id=?", (skill_id,))
            c.execute("DELETE FROM skills WHERE id=?", (skill_id,))
            conn.commit()
            conn.close()
            self.play_sound("delete.mp3")
            edit_window.destroy()
            if self.activity_frame: self.activity_frame.destroy()
            if self.button_frame: self.button_frame.destroy()
            self.skill_edit_buttons.clear()
            self.build_ui()
        except Exception as e:
            print("Delete failed:", e)

    def open_skill_module(self, skill_id):
        self.selected_skill_id = skill_id
        self.play_sound("click.mp3")
        if self.tooltip: self.tooltip.destroy()
        if self.activity_frame: self.activity_frame.destroy()
        if self.button_frame: self.button_frame.destroy()
        self.skill_edit_buttons.clear()
        TimerView(self.root, self.previous_frame, skill_id, self.play_sound)

    def go_back(self):
        self.play_sound()
        if self.tooltip: self.tooltip.destroy()
        if self.activity_frame: self.activity_frame.destroy()
        if self.button_frame: self.button_frame.destroy()
        self.skill_edit_buttons.clear()
        self.previous_frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")