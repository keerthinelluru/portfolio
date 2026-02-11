from flask import Flask, render_template, redirect, url_for, request, session, flash
import os
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# Default admin credentials
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# Ensure folders exist
os.makedirs('static/images', exist_ok=True)
os.makedirs('static/resumes', exist_ok=True)
os.makedirs('static/project_images', exist_ok=True)

def init_db():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()

    # Content table (Hero section)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS content (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        intro TEXT,
        roles TEXT,
        image_path TEXT,
        resume_path TEXT
    )
    ''')

    cursor.execute('SELECT COUNT(*) FROM content')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
        INSERT INTO content (name, email, intro, roles, image_path, resume_path)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            'Nelluru Keerthi',
            'nellurukeerthi6@gmail.com',
            'Full-Stack Developer passionate about Flask apps.',
            '["Full-Stack Developer", "Flask Enthusiast", "UI/UX Explorer"]',
            'images/profile.png',
            'resumes/myresume.pdf'
        ))

    # About table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS about (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        about_text TEXT
    )
    ''')

    cursor.execute('SELECT COUNT(*) FROM about')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
        INSERT INTO about (about_text)
        VALUES (?)
        ''', ("I'm Keerthi, a passionate Full-Stack Developer...",))

    # Skills table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        icon_class TEXT
    )
    ''')

    # Projects table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        link TEXT,
        image_path TEXT
    )
    ''')

    cursor.execute('''
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    message TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')


    conn.commit()
    conn.close()

init_db()

# -------------------- ROUTES ---------------------- #

@app.route('/')
def home():
    content = get_hero_content()
    about = get_about_content()
    skills = get_skills()
    projects = get_projects()
    return render_template('index.html', content=content, about=about, skills=skills, projects=projects)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials.', 'danger')
    return render_template('admin/login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin/dashboard.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('admin_login'))

# -------------- HERO SECTION ---------------- #

def get_hero_content():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM content LIMIT 1')
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'intro': row[3],
            'roles': row[4],
            'image_path': row[5],
            'resume_path': row[6]
        }
    return {}

@app.route('/admin/edit-hero', methods=['GET', 'POST'])
def edit_hero():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        intro = request.form['intro']
        roles = request.form['roles']
        image_file = request.files['image']
        image_path = request.form['existing_image']
        if image_file and image_file.filename != '':
            image_path = f'images/{image_file.filename.replace(" ", "_")}'
            image_file.save(os.path.join('static', image_path))

        resume_file = request.files['resume']
        resume_path = request.form['existing_resume']
        if resume_file and resume_file.filename != '':
            resume_path = f'resumes/{resume_file.filename.replace(" ", "_")}'
            resume_file.save(os.path.join('static', resume_path))

        cursor.execute('''
            UPDATE content SET name=?, email=?, intro=?, roles=?, image_path=?, resume_path=? WHERE id=1
        ''', (name, email, intro, roles, image_path, resume_path))
        conn.commit()
        conn.close()
        flash('Hero section updated.', 'success')
        return redirect(url_for('admin_dashboard'))

    cursor.execute('SELECT * FROM content WHERE id=1')
    content = cursor.fetchone()
    conn.close()
    return render_template('admin/edit_hero.html', content=content)

# -------------- ABOUT SECTION ---------------- #

def get_about_content():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT about_text FROM about WHERE id = 1')
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""

@app.route('/admin/edit-about', methods=['GET', 'POST'])
def edit_about():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        text = request.form['about_text']
        cursor.execute('UPDATE about SET about_text = ? WHERE id = 1', (text,))
        conn.commit()
        conn.close()
        flash("About section updated.", 'success')
        return redirect(url_for('admin_dashboard'))
    cursor.execute('SELECT about_text FROM about WHERE id = 1')
    about_text = cursor.fetchone()[0]
    conn.close()
    return render_template('admin/edit_about.html', about_text=about_text)

# -------------- SKILLS SECTION ---------------- #

def get_skills():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM skills')
    skills = cursor.fetchall()
    conn.close()
    return skills

@app.route('/admin/manage-skills', methods=['GET', 'POST'])
def manage_skills():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        icon = request.form['icon_class']
        cursor.execute('INSERT INTO skills (name, icon_class) VALUES (?, ?)', (name, icon))
        conn.commit()
        flash('Skill added!', 'success')
    cursor.execute('SELECT * FROM skills')
    skills = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_skills.html', skills=skills)

@app.route('/admin/delete-skill/<int:id>', methods=['POST'])
def delete_skill(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM skills WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Skill deleted!', 'info')
    return redirect(url_for('manage_skills'))


# -------------- PROJECTS SECTION ---------------- #

def get_projects():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM projects')
    projects = cursor.fetchall()
    conn.close()
    return projects

@app.route('/admin/projects', methods=['GET', 'POST'])
def manage_projects():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']
        link = request.form['link']
        image = request.files['image']
        image_path = ''
        if image and image.filename != '':
            image_path = f'project_images/{image.filename.replace(" ", "_")}'
            image.save(os.path.join('static', image_path))
        cursor.execute('INSERT INTO projects (title, description, link, image_path) VALUES (?, ?, ?, ?)', (title, desc, link, image_path))
        conn.commit()
        flash('Project added!', 'success')
    cursor.execute('SELECT * FROM projects')
    projects = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_projects.html', projects=projects)

@app.route('/admin/delete-project/<int:id>')
def delete_project(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM projects WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Project deleted!', 'info')
    return redirect(url_for('manage_projects'))

@app.route('/admin/edit-project/<int:id>', methods=['GET', 'POST'])
def edit_project(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']
        link = request.form['link']
        existing_image = request.form['existing_image']
        image = request.files['image']
        image_path = existing_image
        if image and image.filename != '':
            image_path = f'project_images/{image.filename.replace(" ", "_")}'
            image.save(os.path.join('static', image_path))
        cursor.execute('''
            UPDATE projects SET title=?, description=?, link=?, image_path=?
            WHERE id=?
        ''', (title, desc, link, image_path, id))
        conn.commit()
        conn.close()
        flash('Project updated.', 'success')
        return redirect(url_for('manage_projects'))

    cursor.execute('SELECT * FROM projects WHERE id = ?', (id,))
    project = cursor.fetchone()
    conn.close()
    return render_template('admin/edit_project.html', project=project)

@app.route('/admin/contacts')
def view_contacts():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts ORDER BY timestamp DESC')
    contacts = cursor.fetchall()
    conn.close()
    return render_template('admin/view_contacts.html', contacts=contacts)

@app.route('/contact', methods=['POST'])
def submit_contact():
    name = request.form['name']
    email = request.form['email']
    message = request.form['message']

    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO contacts (name, email, message)
        VALUES (?, ?, ?)
    ''', (name, email, message))
    conn.commit()
    conn.close()

    flash('Message sent successfully!', 'success')
    return redirect(url_for('home'))


# ------------------- RUN ------------------- #
if __name__ == '__main__':
    app.run(debug=True)
