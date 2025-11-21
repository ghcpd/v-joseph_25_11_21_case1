"""
Flask Todo Task Management Dashboard
A modern, feature-rich todo application with drag-and-drop, archiving, and color customization.
"""

from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime
import uuid

app = Flask(__name__)

# Data file path
DATA_FILE = 'tasks.jsonl'

def load_tasks():
    """Load tasks from JSONL file"""
    tasks = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        tasks.append(json.loads(line))
        except Exception as e:
            print(f"Error loading tasks: {e}")
    return tasks

def save_tasks(tasks):
    """Save tasks to JSONL file"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            for task in tasks:
                f.write(json.dumps(task, ensure_ascii=False) + '\n')
        return True
    except Exception as e:
        print(f"Error saving tasks: {e}")
        return False

@app.route('/')
def index():
    """Render the main dashboard"""
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks"""
    tasks = load_tasks()
    return jsonify(tasks)

@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Create a new task"""
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': 'Task name is required'}), 400
    
    tasks = load_tasks()
    
    # Create new task
    new_task = {
        'id': str(uuid.uuid4()),
        'name': data['name'],
        'description': data.get('description', ''),
        'deadline': data.get('deadline', ''),
        'color': data.get('color', 'blue'),
        'archived': False,
        'order': len(tasks),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    tasks.append(new_task)
    
    if save_tasks(tasks):
        return jsonify(new_task), 201
    else:
        return jsonify({'error': 'Failed to save task'}), 500

@app.route('/api/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task by ID"""
    tasks = load_tasks()
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if task:
        return jsonify(task)
    else:
        return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    """Update a task"""
    data = request.get_json()
    tasks = load_tasks()
    
    task_index = next((i for i, t in enumerate(tasks) if t['id'] == task_id), None)
    
    if task_index is None:
        return jsonify({'error': 'Task not found'}), 404
    
    # Update task fields
    task = tasks[task_index]
    task['name'] = data.get('name', task['name'])
    task['description'] = data.get('description', task['description'])
    task['deadline'] = data.get('deadline', task['deadline'])
    task['color'] = data.get('color', task['color'])
    task['archived'] = data.get('archived', task['archived'])
    task['updated_at'] = datetime.now().isoformat()
    
    if save_tasks(tasks):
        return jsonify(task)
    else:
        return jsonify({'error': 'Failed to update task'}), 500

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    tasks = load_tasks()
    
    tasks = [t for t in tasks if t['id'] != task_id]
    
    if save_tasks(tasks):
        return jsonify({'message': 'Task deleted successfully'})
    else:
        return jsonify({'error': 'Failed to delete task'}), 500

@app.route('/api/tasks/<task_id>/archive', methods=['POST'])
def archive_task(task_id):
    """Archive a task"""
    tasks = load_tasks()
    
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if task is None:
        return jsonify({'error': 'Task not found'}), 404
    
    task['archived'] = True
    task['updated_at'] = datetime.now().isoformat()
    
    if save_tasks(tasks):
        return jsonify(task)
    else:
        return jsonify({'error': 'Failed to archive task'}), 500

@app.route('/api/tasks/<task_id>/unarchive', methods=['POST'])
def unarchive_task(task_id):
    """Unarchive a task"""
    tasks = load_tasks()
    
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if task is None:
        return jsonify({'error': 'Task not found'}), 404
    
    task['archived'] = False
    task['updated_at'] = datetime.now().isoformat()
    
    if save_tasks(tasks):
        return jsonify(task)
    else:
        return jsonify({'error': 'Failed to unarchive task'}), 500

@app.route('/api/tasks/reorder', methods=['POST'])
def reorder_tasks():
    """Reorder tasks based on drag-and-drop"""
    data = request.get_json()
    task_ids = data.get('task_ids', [])
    
    if not task_ids:
        return jsonify({'error': 'Task IDs are required'}), 400
    
    tasks = load_tasks()
    
    # Create a mapping of task_id to task
    task_map = {t['id']: t for t in tasks}
    
    # Reorder tasks based on provided IDs
    reordered_tasks = []
    for order, task_id in enumerate(task_ids):
        if task_id in task_map:
            task = task_map[task_id]
            task['order'] = order
            reordered_tasks.append(task)
    
    # Add any tasks not in the reorder list at the end
    for task in tasks:
        if task['id'] not in task_ids:
            task['order'] = len(reordered_tasks)
            reordered_tasks.append(task)
    
    if save_tasks(reordered_tasks):
        return jsonify({'message': 'Tasks reordered successfully'})
    else:
        return jsonify({'error': 'Failed to reorder tasks'}), 500

if __name__ == '__main__':
    # Create data file if it doesn't exist
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            pass
    
    print("🚀 Starting Todo Task Management Dashboard...")
    print("📍 Dashboard available at: http://localhost:5000")
    app.run(debug=True, port=5000)
