from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

init_db()
print("Database initialized")

def get_tasks(filter_type='all'):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    if filter_type == 'done':
        cursor.execute('SELECT id, task, done FROM tasks WHERE done = 1 ORDER BY id DESC')
    elif filter_type == 'not_done':
        cursor.execute('SELECT id, task, done FROM tasks WHERE done = 0 ORDER BY id DESC')
    else:
        cursor.execute('SELECT id, task, done FROM tasks ORDER BY id DESC')
    tasks = cursor.fetchall()
    conn.close()
    return tasks

def get_single_task(task_id):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('SELECT task FROM tasks WHERE id = ?', (task_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def add_task(task):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (task) VALUES (?)', (task,))
    conn.commit()
    conn.close()

def update_task(task_id, new_task):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET task = ? WHERE id = ?', (new_task, task_id))
    conn.commit()
    conn.close()

def toggle_done(task_id):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET done = 1 - done WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect('todo.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        task = request.form.get('task')
        if task:
            add_task(task)
        return redirect('/')
    filter_type = request.args.get('filter', 'all')
    tasks = get_tasks(filter_type)
    editing_task = request.args.get('editing_task', None)
    task_id = request.args.get('task_id', None)
    return render_template('index.html', tasks=tasks, editing_task=editing_task, task_id=task_id, filter_type=filter_type)

@app.route('/toggle/<int:task_id>')
def toggle(task_id):
    toggle_done(task_id)
    return redirect('/')

@app.route('/delete/<int:task_id>')
def delete(task_id):
    delete_task(task_id)
    return redirect('/')

@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit(task_id):
    if request.method == 'POST':
        new_task = request.form.get('task')
        if new_task:
            update_task(task_id, new_task)
        return redirect('/')
    task = get_single_task(task_id)
    tasks = get_tasks()
    return render_template('index.html', tasks=tasks, editing_task=task, task_id=task_id)

if __name__ == '__main__':
    app.run(debug=True)