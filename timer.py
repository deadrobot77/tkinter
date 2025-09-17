import tkinter as tk
from tkinter import filedialog
import time
import sqlite3
import os
import pygame

class TimerView:
    def __init__(self, root, previous_frame, skill_id, play_sound_callback):
        self.root = root
        self.previous_frame = previous_frame  # This should be the frame to return to
        self.skill_id = skill_id
        self.play_sound = play_sound_callback
        self.selected_music = None

        # Get the base directory where the script is located
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.music_dir = os.path.join(self.base_dir, "music")
        self.sfx_dir = os.path.join(self.base_dir, "sfx")

        self.timer_running = False
        self.start_time = None
        self.elapsed_time = 0
        self.timer_id = None

        self.timer_frame = tk.Frame(self.root, bg="#3E2B1C")
        self.timer_frame.place(relx=0.5, rely=0.5, relwidth=0.85, relheight=0.75, anchor="center")

        self.confirm_frame = None
        self.music_frame = None
        self.message_label = None
        self.build_ui()

    def build_ui(self):
        title = tk.Label(self.timer_frame, text="Activity Timer", font=("Arial", 24, "bold"),
                         bg="#3E2B1C", fg="white")
        title.pack(pady=10)

        self.time_display = tk.Label(self.timer_frame, text="00:00:00", font=("Arial", 48, "bold"),
                                     bg="#3E2B1C", fg="#F4A261")
        self.time_display.pack(pady=20)

        # Main button container
        self.button_frame = tk.Frame(self.timer_frame, bg="#3E2B1C")
        self.button_frame.pack(pady=30)

        # Control buttons frame (for PAUSE, STOP)
        self.control_frame = tk.Frame(self.button_frame, bg="#3E2B1C")
        
        # Music button frame
        self.music_button_frame = tk.Frame(self.button_frame, bg="#3E2B1C")

        # Individual buttons
        self.start_btn = tk.Button(self.button_frame, text="START", font=("Arial", 20, "bold"),
                                   bg="#F4A261", fg="black", width=12, height=2,
                                   command=self.start_timer)
        
        self.pause_btn = tk.Button(self.control_frame, text="PAUSE", font=("Arial", 16, "bold"),
                                   bg="#C79F6D", fg="black", width=8, height=1,
                                   command=self.pause_timer)
        
        self.music_btn = tk.Button(self.music_button_frame, text="MUSIC", font=("Arial", 16, "bold"),
                                  bg="#6B8E23", fg="white", width=8, height=1,
                                  command=self.toggle_music_selection)
        
        self.stop_btn = tk.Button(self.control_frame, text="STOP", font=("Arial", 16, "bold"),
                                  bg="#B58C5A", fg="white", width=8, height=1,
                                  command=self.stop_timer)
        
        self.resume_btn = tk.Button(self.control_frame, text="RESUME", font=("Arial", 16, "bold"),
                                    bg="#F4A261", fg="black", width=8, height=1,
                                    command=self.resume_timer)

        # Initially show only START button
        self.start_btn.pack()

        # Back button below container
        self.back_btn = tk.Button(self.root, text="Back", font=("Arial", 14),
                                  bg="#B58C5A", fg="white", command=self.go_back)
        self.back_btn.place(relx=0.5, rely=0.95, anchor="center")

    def start_timer(self):
        self.play_sound("click.mp3")
        if not self.timer_running:
            # Start the timer immediately
            self.start_time = time.time()
            self.timer_running = True
            self.update_timer()
            
            # Remove any existing message
            self.remove_message()
            
            # Update button layout - hide START, show control buttons
            self.start_btn.pack_forget()
            self.control_frame.pack(pady=10)
            self.music_button_frame.pack(pady=(0, 10))
            self.pause_btn.grid(row=0, column=0, padx=10, pady=5)
            self.stop_btn.grid(row=0, column=1, padx=10, pady=5)
            self.music_btn.pack()
            
    def toggle_music_selection(self):
        self.play_sound("click.mp3")
        if self.music_frame and self.music_frame.winfo_ismapped():
            # Hide music selection if it's visible
            self.music_frame.pack_forget()
        else:
            # Show music selection if it's hidden
            self.show_music_selection()
            
    def show_music_selection(self):
        # Remove existing music frame if any
        if self.music_frame:
            self.music_frame.destroy()
            
        # Create new music selection frame
        self.music_frame = tk.Frame(self.timer_frame, bg="#3E2B1C")
        self.music_frame.pack(pady=(5, 10))
        
        label = tk.Label(self.music_frame, text="Select Background Music:", 
                        font=("Arial", 14), bg="#3E2B1C", fg="white")
        label.pack(pady=(5, 8))
        
        # Music buttons frame with grid layout
        music_btn_frame = tk.Frame(self.music_frame, bg="#3E2B1C")
        music_btn_frame.pack(pady=(0, 5))
        
        # Music options - 2 columns, 3 rows (Changed Focus to Meditation)
        music_options = [
            ("Chill", "Chill.mp3"),
            ("Hype", "Hype.mp3"), 
            ("Meditation", "Meditation.mp3"),  # Changed from Focus to Meditation
            ("Nature", "Nature.mp3")
        ]
        
        # Create buttons in 2 columns
        for i, (name, file) in enumerate(music_options):
            row = i // 2  # 0, 0, 1, 1
            col = i % 2   # 0, 1, 0, 1
            
            btn = tk.Button(music_btn_frame, text=name, font=("Arial", 12),
                          bg="#6B8E23", fg="white", width=8,
                          command=lambda f=file: self.select_music(f))
            btn.grid(row=row, column=col, padx=5, pady=3)
        
        # Browse Custom Music button
        browse_btn = tk.Button(music_btn_frame, text="Browse...", font=("Arial", 12),
                              bg="#4A4A4A", fg="white", width=8,
                              command=self.browse_custom_music)
        browse_btn.grid(row=2, column=0, padx=5, pady=3)
            
        # No music button
        no_music_btn = tk.Button(music_btn_frame, text="No Music", font=("Arial", 12),
                               bg="#8B4513", fg="white", width=8,
                               command=lambda: self.select_music(None))
        no_music_btn.grid(row=2, column=1, padx=5, pady=3)

    def browse_custom_music(self):
        """Open file dialog to browse for custom music files"""
        self.play_sound("click.mp3")
        
        # Define supported audio file types
        filetypes = [
            ("Audio files", "*.mp3 *.wav *.ogg *.m4a *.flac *.aac"),
            ("MP3 files", "*.mp3"),
            ("WAV files", "*.wav"),
            ("OGG files", "*.ogg"),
            ("All files", "*.*")
        ]
        
        # Open file dialog
        file_path = filedialog.askopenfilename(
            title="Select Music File",
            filetypes=filetypes,
            initialdir=os.path.expanduser("~")  # Start in user's home directory
        )
        
        if file_path:
            # Use the selected file directly
            self.selected_music = file_path
            
            # Hide music selection UI
            if self.music_frame:
                self.music_frame.pack_forget()
            
            # Start playing the selected music
            self.play_custom_background_music(file_path)

    def select_music(self, music_file):
        self.play_sound("click.mp3")
        self.selected_music = music_file
        
        # Hide music selection UI
        if self.music_frame:
            self.music_frame.pack_forget()
        
        # Start playing selected music if any
        if self.selected_music:
            self.play_background_music(self.selected_music)
        else:
            # Stop music if "No Music" is selected
            pygame.mixer.music.stop()

    def play_background_music(self, music_file):
        try:
            # Stop any currently playing music
            pygame.mixer.music.stop()
            
            # Load and play the selected music in a loop (-1 means infinite loop)
            music_path = os.path.join(self.music_dir, music_file)
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                print(f"Playing music: {music_file} (looping)")
            else:
                print(f"Music file not found: {music_path}")
        except Exception as e:
            print(f"Error playing music: {e}")

    def play_custom_background_music(self, file_path):
        """Play custom music file from user's local directory"""
        try:
            # Stop any currently playing music
            pygame.mixer.music.stop()
            
            # Load and play the custom music file
            if os.path.exists(file_path):
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                filename = os.path.basename(file_path)
                print(f"Playing custom music: {filename} (looping)")
            else:
                print(f"Custom music file not found: {file_path}")
        except Exception as e:
            print(f"Error playing custom music: {e}")
            # Show error message to user
            self.show_music_error(f"Error loading music file: {str(e)}")

    def resume_timer(self):
        self.play_sound("click.mp3")
        if not self.timer_running:
            self.start_time = time.time() - self.elapsed_time
            self.timer_running = True
            self.update_timer()

            # Switch back to pause button
            self.resume_btn.grid_forget()
            self.pause_btn.grid(row=0, column=0, padx=10, pady=5)
            
            # Resume music if it was playing
            if self.selected_music:
                pygame.mixer.music.unpause()

    def pause_timer(self):
        self.play_sound("click.mp3")
        if self.timer_running:
            self.timer_running = False
            self.elapsed_time = time.time() - self.start_time
            if self.timer_id:
                self.root.after_cancel(self.timer_id)

            # Switch to resume button
            self.pause_btn.grid_forget()
            self.resume_btn.grid(row=0, column=0, padx=10, pady=5)
            
            # Pause music if it's playing
            if self.selected_music:
                pygame.mixer.music.pause()

    def stop_timer(self):
        self.play_sound("click.mp3")
        if self.timer_running:
            # Update elapsed time before stopping
            current_time = time.time()
            self.elapsed_time = current_time - self.start_time
            self.timer_running = False
            
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        
        # Stop any playing music
        pygame.mixer.music.stop()

        # Hide music selection if visible
        if self.music_frame:
            self.music_frame.pack_forget()

        duration_seconds = int(self.elapsed_time)
        self.elapsed_time = 0
        self.time_display.config(text="00:00:00")

        # Remove any existing message
        self.remove_message()

        # Reset button layout
        self.control_frame.pack_forget()
        self.music_button_frame.pack_forget()
        self.start_btn.pack()

        if duration_seconds > 0:
            self.show_confirmation(duration_seconds)

    def show_confirmation(self, seconds):
        if self.confirm_frame:
            self.confirm_frame.destroy()

        self.confirm_frame = tk.Frame(self.timer_frame, bg="#3E2B1C")
        self.confirm_frame.pack(pady=10)

        msg = tk.Label(self.confirm_frame, text=f"Save {seconds} seconds to your progress?",
                       font=("Arial", 16), bg="#3E2B1C", fg="white")
        msg.pack(pady=10)

        btn_row = tk.Frame(self.confirm_frame, bg="#3E2B1C")
        btn_row.pack()

        yes_btn = tk.Button(btn_row, text="YES", font=("Arial", 14, "bold"),
                            bg="#F4A261", fg="black", width=8, command=lambda: self.save_session(seconds))
        no_btn = tk.Button(btn_row, text="NO", font=("Arial", 14, "bold"),
                           bg="#B58C5A", fg="white", width=8, command=self.cancel_save)

        yes_btn.pack(side="left", padx=10)
        no_btn.pack(side="right", padx=10)

    def save_session(self, seconds):
        try:
            # Use relative path for the sound effect
            sfx_path = os.path.join(self.sfx_dir, "skilladded.mp3")
            if os.path.exists(sfx_path):
                # Use a separate mixer for sound effects to avoid interrupting music
                sound_effect = pygame.mixer.Sound(sfx_path)
                sound_effect.play()
                print("Played save sound effect")
            else:
                print(f"Sound file not found: {sfx_path}")
        except Exception as e:
            print(f"Error playing save sound: {e}")
        
        try:
            # Use relative path for database
            db_path = os.path.join(self.base_dir, "database.db")
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("""
                INSERT INTO practice_sessions (skill_id, duration_seconds, date)
                VALUES (?, ?, datetime('now'))
            """, (self.skill_id, seconds))
            conn.commit()
            conn.close()
            self.show_saved_message()
        except Exception as e:
            self.show_error_message(str(e))

    def cancel_save(self):
        self.play_sound("click.mp3")
        if self.confirm_frame:
            self.confirm_frame.destroy()

    def remove_message(self):
        """Remove any existing message label"""
        if self.message_label:
            self.message_label.destroy()
            self.message_label = None

    def show_saved_message(self):
        if self.confirm_frame:
            self.confirm_frame.destroy()
        
        # Remove any existing message first
        self.remove_message()
        
        self.message_label = tk.Label(self.timer_frame, text="Session saved successfully!",
                       font=("Arial", 14), bg="#3E2B1C", fg="#F4A261")
        self.message_label.pack(pady=10)

    def show_error_message(self, error_text):
        if self.confirm_frame:
            self.confirm_frame.destroy()
        
        # Remove any existing message first
        self.remove_message()
        
        self.message_label = tk.Label(self.timer_frame, text=f"Error saving session: {error_text}",
                       font=("Arial", 14), bg="#3E2B1C", fg="red")
        self.message_label.pack(pady=10)

    def show_music_error(self, error_text):
        """Show error message for music loading issues"""
        # Remove any existing message first
        self.remove_message()
        
        self.message_label = tk.Label(self.timer_frame, text=error_text,
                       font=("Arial", 12), bg="#3E2B1C", fg="red")
        self.message_label.pack(pady=5)
        
        # Auto-hide error message after 3 seconds
        self.root.after(3000, self.remove_message)

    def go_back(self):
        self.play_sound("click.mp3")
        # Stop any playing music when going back
        pygame.mixer.music.stop()
        
        # Hide timer frame and back button
        self.timer_frame.place_forget()
        self.back_btn.place_forget()
        
        # Show the previous frame that was passed to the constructor
        if hasattr(self.previous_frame, 'place'):
            self.previous_frame.place(relx=0.5, rely=0.5, relwidth=0.8, relheight=0.4, anchor="center")
        else:
            # If previous_frame doesn't have place method, it might be a different type of object
            # In that case, we need to handle it differently based on how it's supposed to be shown
            print("Warning: previous_frame doesn't have place method")

    def update_timer(self):
        if self.timer_running:
            current_time = time.time()
            self.elapsed_time = current_time - self.start_time
            formatted = self.format_time(self.elapsed_time)
            self.time_display.config(text=formatted)
            self.timer_id = self.root.after(1000, self.update_timer)

    def format_time(self, seconds):
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hrs:02}:{mins:02}:{secs:02}"

    def play_custom_sound(self, path):
        try:
            if os.path.exists(path):
                # Use Sound for short effects instead of music
                sound = pygame.mixer.Sound(path)
                sound.play()
            else:
                print(f"Sound file not found: {path}")
        except Exception as e:
            print(f"Sound error: {e}")