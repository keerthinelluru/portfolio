import sqlite3

conn = sqlite3.connect('portfolio.db')
cursor = conn.cursor()

# Create content table
cursor.execute('''
CREATE TABLE IF NOT EXISTS content (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    roles TEXT NOT NULL,
    intro TEXT NOT NULL,
    image_path TEXT NOT NULL,
    resume_path TEXT
)
''')

# Insert default content
cursor.execute('DELETE FROM content')  # Clear if rerunning
cursor.execute('''
INSERT INTO content (name, email, roles, intro, image_path, resume_path)
VALUES (?, ?, ?, ?, ?, ?)
''', (
    'Nelluru Keerthi',
    'nellurukeerthi6@gmail.com',
    'Full-Stack Developer,Flask Enthusiast,UI/UX Explorer',
    'I’m a Full-Stack Developer who designs and builds dynamic web applications using Flask, Python, HTML, CSS, and JavaScript. I focus on user-first design, performance, and clean, scalable code to deliver modern, elegant user experiences.',
    'images/profile.png',
    'resume/keerthi_resume.pdf'
))

conn.commit()
conn.close()
print("Database initialized successfully.")
