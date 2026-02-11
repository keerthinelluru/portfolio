import sqlite3

def init_db():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            roles TEXT NOT NULL,       -- Comma-separated roles
            intro TEXT,
            image_path TEXT,
            resume_path TEXT
        )
    ''')
    
    # Insert default record if table is empty
    cursor.execute('SELECT COUNT(*) FROM content')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO content (name, email, roles, intro, image_path, resume_path)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            'Nelluru Keerthi',
            'nellurukeerthi6@gmail.com',
            'Full-Stack Developer,Flask Enthusiast,UI/UX Explorer',
            'I’m a Full-Stack Developer who builds modern, scalable web apps with Flask, Python, and JavaScript.',
            'images/profile.png',
            ''
        ))
    
    conn.commit()
    conn.close()

# Run this once to initialize the database
if __name__ == '__main__':
    init_db()
