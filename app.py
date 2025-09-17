import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import sqlite3
import os
import pygame

# ========================
# SOUND SETUP
# ========================
pygame.mixer.init()

def play_sound(filename):
    # Get the base directory where the script is located
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, "sfx", filename)
    if os.path.exists(path):
        try:
            sound = pygame.mixer.Sound(path)
            sound.play()
        except Exception as e:
            print(f"Error playing sound: {e}")
    else:
        print(f"Sound file not found: {path}")

# ========================
# DATABASE HELPER FUNCTIONS
# ========================

def get_icons_from_db():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT icon_name, icon_path, id FROM skill_icons")
    icons = c.fetchall()
    conn.close()
    return icons

def insert_skill_to_db(skill_name, icon_id):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "database.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        INSERT INTO skills (name, skill_icon_id)
        VALUES (?, ?)
    """, (skill_name, icon_id))
    conn.commit()
    conn.close()

# ========================
# GUI MAIN WINDOW FUNCTION
# ========================

def create_main_window():
    global root, frame, start_button, add_skill_button, view_progress_button
    root = tk.Tk()
    root.title("Skill Tracker")
    root.geometry("500x800")

    # Load and set the background image
    base_dir = os.path.dirname(os.path.abspath(__file__))
    bg_image_path = os.path.join(base_dir, "templates", "page1bg.jpg")
    if not os.path.exists(bg_image_path):
        print("Background image not found:", bg_image_path)
        return

    bg_image = Image.open(bg_image_path)
    bg_image = bg_image.resize((500, 800), Image.Resampling.LANCZOS)
    bg_image = ImageTk.PhotoImage(bg_image)

    background_label = tk.Label(root, image=bg_image)
    background_label.image = bg_image
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    # Frame for buttons
    frame = tk.Frame(root, bg="#3E2B1C", bd=10, relief="raised", padx=10, pady=10)
    frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")

    start_button = tk.Button(frame, text="START ACTIVITY",
        command=lambda: [play_sound("click.mp3"), print("Start Activity clicked")],
        bg="#F4A261", fg="black", font=("Arial", 14), relief="raised")
    start_button.pack(fill="both", expand=True, padx=20, pady=10)

    add_skill_button = tk.Button(frame, text="ADD SKILL",
        command=lambda: [play_sound("click.mp3"), open_add_skill_window()],
        bg="#C79F6D", fg="black", font=("Arial", 14), relief="raised")
    add_skill_button.pack(fill="both", expand=True, padx=20, pady=10)

    view_progress_button = tk.Button(frame, text="VIEW PROGRESS",
        command=lambda: [play_sound("click.mp3"), print("View Progress clicked")],
        bg="#B58C5A", fg="black", font=("Arial", 14), relief="raised")
    view_progress_button.pack(fill="both", expand=True, padx=20, pady=10)

    root.mainloop()

# =========================
# ADD SKILL VIEW FUNCTION
# =========================

def open_add_skill_window():
    frame.place_forget()

    entry_frame = tk.Frame(root, bg="#3E2B1C")
    entry_frame.place(relx=0.5, rely=0.15, anchor="center")

    skill_name_label = tk.Label(entry_frame, text="Enter skill name:", bg="#3E2B1C", fg="white", font=("Arial", 16, "bold"))
    skill_name_label.pack()

    skill_name_entry = tk.Entry(entry_frame, font=("Arial", 16), width=28, bg="#fff8dc", fg="black", relief="solid", bd=2)
    skill_name_entry.pack(pady=8)

    icons_frame = tk.Frame(root, bg="#3E2B1C")
    icons_frame.place(relx=0.5, rely=0.5, anchor="center")

    global icon_images
    icon_images = []
    selected_icon_id = [None]

    icons = get_icons_from_db()
    print("Fetched icons:", icons)

    def select_icon(icon_id):
        selected_icon_id[0] = icon_id
        play_sound("click.mp3")
        print(f"Selected icon ID: {icon_id}")

    for idx, (icon_name, icon_path, icon_id) in enumerate(icons):
        if os.path.exists(icon_path):
            try:
                icon_image = Image.open(icon_path)
                icon_image = icon_image.resize((64, 64), Image.Resampling.LANCZOS)
                icon_image = ImageTk.PhotoImage(icon_image)
                icon_images.append(icon_image)

                icon_button = tk.Button(icons_frame, image=icon_image,
                                        command=lambda i=icon_id: select_icon(i),
                                        bg="#3E2B1C", relief="flat", bd=0)
                icon_button.grid(row=idx // 3, column=idx % 3, padx=12, pady=12)
            except Exception as e:
                print(f"Error loading {icon_path}: {e}")
        else:
            print(f"Missing file: {icon_path}")

    def create_skill():
        skill_name = skill_name_entry.get()
        if not skill_name or selected_icon_id[0] is None:
            messagebox.showerror("Error", "Please provide a skill name and select an icon.")
        else:
            insert_skill_to_db(skill_name, selected_icon_id[0])
            play_sound("skilladded.mp3")
            show_toast(f"Skill '{skill_name}' created!")

            entry_frame.place_forget()
            icons_frame.place_forget()
            create_button.place_forget()
            frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")

    create_button = tk.Button(root, text="Create", font=("Arial", 16), bg="#4D8B5E", fg="white",
                              relief="raised", command=create_skill)
    create_button.place(relx=0.5, rely=0.88, anchor="center")

# =========================
# TOAST POPUP FUNCTION
# =========================

def show_toast(message):
    toast = tk.Toplevel(root)
    toast.overrideredirect(True)
    toast.configure(bg="#3E2B1C")
    toast.geometry("300x60+{}+{}".format(root.winfo_x() + 100, root.winfo_y() + 700))

    label = tk.Label(toast, text=message, bg="#3E2B1C", fg="white", font=("Arial", 12, "bold"))
    label.pack(expand=True, fill="both", padx=10, pady=10)

    toast.after(2000, toast.destroy)

# =========================
# MAIN EXECUTION
# =========================

if __name__ == "__main__":
    create_main_window()
