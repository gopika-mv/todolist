from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "supersecretkey"

# In-memory storage
users = {}  # username: password
tasks = {}  # username: list of dicts: {'id': ..., 'content': ...}

# ---------------- DEFAULT ROUTE -----------------
@app.route('/')
def home():
    # Redirect / to the login page
    return redirect(url_for('login'))

# ---------------- REGISTER -----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users:
            flash("Username already exists!")
            return redirect(url_for('register'))
        users[username] = password
        tasks[username] = []
        flash("Registered successfully! Please login.")
        return redirect(url_for('login'))
    return render_template('register.html')

# ---------------- LOGIN -----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password!")
            return redirect(url_for('login'))
    return render_template('login.html')

# ---------------- DASHBOARD -----------------
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']

    if request.method == 'POST':
        task_content = request.form['content']
        task_id = len(tasks[username])
        tasks[username].append({'id': task_id, 'content': task_content})
        return redirect(url_for('dashboard'))

    user_tasks = tasks.get(username, [])
    return render_template('dashboard.html', tasks=user_tasks, username=username)

# ---------------- DELETE TASK -----------------
@app.route('/delete/<int:task_id>')
def delete(task_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    tasks[username] = [t for t in tasks[username] if t['id'] != task_id]
    return redirect(url_for('dashboard'))

# ---------------- EDIT TASK -----------------
@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit(task_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    user_tasks = tasks[username]
    task = next((t for t in user_tasks if t['id'] == task_id), None)
    if not task:
        flash("Task not found!")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        new_content = request.form['content']
        task['content'] = new_content
        return redirect(url_for('dashboard'))

    return render_template('edit.html', task=task)

# ---------------- CLEAR ALL -----------------
@app.route('/clear')
def clear():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    tasks[username] = []
    return redirect(url_for('dashboard'))

# ---------------- LOGOUT -----------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)
