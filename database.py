import sqlite3
import os
from datetime import datetime, timedelta

# Get the base directory where the script is located
base_dir = os.path.dirname(os.path.abspath(__file__))

# Connect to new database file named "database" using relative path
conn = sqlite3.connect(os.path.join(base_dir, "database.db"))
c = conn.cursor()

# skill_icons
c.execute("""
CREATE TABLE IF NOT EXISTS skill_icons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    icon_name TEXT NOT NULL,
    icon_path TEXT NOT NULL
)
""")

# Use relative paths for icons
icons = [
    ("art", "templates/icons/art.png"),
    ("book", "templates/icons/book.png"),
    ("computer", "templates/icons/computer.png"),
    ("cook", "templates/icons/cook.png"),
    ("exercise", "templates/icons/exercise.png"),
    ("files", "templates/icons/files.png"),
    ("gaming", "templates/icons/gaming.png"),
    ("jogging", "templates/icons/jogging.png"),
    ("movie", "templates/icons/movie.png"),
    ("music", "templates/icons/music.png"),
    ("socialmedia", "templates/icons/socialmedia.png"),
    ("sports", "templates/icons/sports.png"),
    ("tinker", "templates/icons/tinker.png"),
    ("work", "templates/icons/work.png")
]
c.executemany("INSERT INTO skill_icons (icon_name, icon_path) VALUES (?, ?)", icons)

# skills
c.execute("""
CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    skill_icon_id INTEGER,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY(skill_icon_id) REFERENCES skill_icons(id) ON DELETE SET NULL
)
""")

def get_icon_id(icon_name):
    c.execute("SELECT id FROM skill_icons WHERE icon_name = ?", (icon_name,))
    result = c.fetchone()
    return result[0] if result else None

activities = [
    ("Sketching", "art"),
    ("Reading", "book"),
    ("Coding", "computer"),
    ("Cooking", "cook"),
    ("Fitness", "exercise")
]

for name, icon_name in activities:
    icon_id = get_icon_id(icon_name)
    if icon_id:
        c.execute("INSERT INTO skills (name, skill_icon_id) VALUES (?, ?)", (name, icon_id))

# practice_sessions
c.execute("""
CREATE TABLE IF NOT EXISTS practice_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_id INTEGER NOT NULL,
    duration_seconds INTEGER NOT NULL,
    notes TEXT,
    date TEXT NOT NULL,
    FOREIGN KEY(skill_id) REFERENCES skills(id) ON DELETE CASCADE
)
""")

c.execute("SELECT id FROM skills")
skill_ids = c.fetchall()
durations_minutes = [60, 1440, 10080, 43200, 525600]  # 1 hour to 1 year
durations_seconds = [d * 60 for d in durations_minutes]

for skill_id, duration in zip(skill_ids, durations_seconds):
    c.execute("""
        INSERT INTO practice_sessions (skill_id, duration_seconds, notes, date)
        VALUES (?, ?, ?, datetime('now'))
    """, (skill_id[0], duration, "Auto-generated for badge test"))

# badges
c.execute("""
CREATE TABLE IF NOT EXISTS badges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    criteria TEXT NOT NULL,
    earned_at TEXT,
    image_path TEXT
)
""")

# Use relative paths for badges
badges = [
    ("Bronze Badge", "Awarded for completing 1 hour of practice", "Complete 1 hour of practice", None, "templates/badges/bronze.png"),
    ("Silver Badge", "Awarded for completing 1 day of practice", "Complete 1 day of practice", None, "templates/badges/silver.png"),
    ("Gold Badge", "Awarded for completing 1 week of practice", "Complete 1 week of practice", None, "templates/badges/gold.png"),
    ("Platinum Badge", "Awarded for completing 1 month of practice", "Complete 1 month of practice", None, "templates/badges/platinum.png"),
    ("Diamond Badge", "Awarded for completing 1 year of practice", "Complete 1 year of practice", None, "templates/badges/diamond.png")
]
c.executemany("INSERT INTO badges (name, description, criteria, earned_at, image_path) VALUES (?, ?, ?, ?, ?)", badges)

# progress_summary
c.execute("""
CREATE TABLE IF NOT EXISTS progress_summary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_id INTEGER NOT NULL,
    period TEXT CHECK(period IN ('daily','weekly','monthly')),
    total_seconds INTEGER DEFAULT 0,
    FOREIGN KEY(skill_id) REFERENCES skills(id) ON DELETE CASCADE
)
""")

conn.commit()
conn.close()

# Calculate yesterday's date
yesterday = datetime.now() - timedelta(days=1)
yesterday_str = yesterday.strftime('%Y-%m-%d %H:%M:%S')

# Reconnect to update dates
conn = sqlite3.connect(os.path.join(base_dir, "database.db"))
c = conn.cursor()

# Update all entries in practice_sessions to have yesterday's date
c.execute("UPDATE practice_sessions SET date = ?", (yesterday_str,))

conn.commit()
conn.close()

print("All practice session dates updated to yesterday.")

# Reconnect to add description column
conn = sqlite3.connect(os.path.join(base_dir, "database.db"))
c = conn.cursor()

# Add new column for optional description
try:
    c.execute("ALTER TABLE skills ADD COLUMN description TEXT")
    print("Column 'description' added successfully.")
except sqlite3.OperationalError:
    print("Column 'description' already exists.")

# Add description to pre-generated skills
description_text = "Pre-generated skill for badge demonstration purposes."
c.execute("UPDATE skills SET description = ?", (description_text,))

conn.commit()
conn.close()

print("Descriptions added to pre-generated skills.")
print("Database setup completed successfully!")