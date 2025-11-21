#!/bin/bash

# Todo Task Management Dashboard - Test Runner

echo "🧪 Running Tests for Todo Task Management Dashboard..."
echo ""

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Install pytest if not already installed
pip install pytest pytest-flask requests > /dev/null 2>&1

# Run unit tests
echo ""
echo "📝 Running unit tests..."
python -m pytest test_cases.py -v

# Store test result
TEST_RESULT=$?

# Start the Flask application in background for integration tests
echo ""
echo "🌐 Starting Flask application for integration tests..."
python app.py > /dev/null 2>&1 &
APP_PID=$!

# Wait for the application to start
sleep 3

# Check if app is running
if curl -s http://localhost:5000 > /dev/null; then
    echo "✅ Flask application is running"
    
    # Run integration tests
    echo ""
    echo "🔗 Running integration tests..."
    python -c "
import requests
import json

print('Testing API endpoints...')

# Test 1: Create a task
print('  ➤ Creating a task...')
response = requests.post('http://localhost:5000/api/tasks', json={
    'name': 'Test Task',
    'description': 'This is a test task',
    'deadline': '2025-12-31T23:59',
    'color': 'blue'
})
assert response.status_code == 201, f'Failed to create task: {response.status_code}'
task = response.json()
task_id = task['id']
print('    ✅ Task created successfully')

# Test 2: Get all tasks
print('  ➤ Fetching all tasks...')
response = requests.get('http://localhost:5000/api/tasks')
assert response.status_code == 200, f'Failed to get tasks: {response.status_code}'
tasks = response.json()
assert len(tasks) > 0, 'No tasks found'
print(f'    ✅ Found {len(tasks)} task(s)')

# Test 3: Get specific task
print('  ➤ Fetching specific task...')
response = requests.get(f'http://localhost:5000/api/tasks/{task_id}')
assert response.status_code == 200, f'Failed to get task: {response.status_code}'
print('    ✅ Task fetched successfully')

# Test 4: Update task
print('  ➤ Updating task...')
response = requests.put(f'http://localhost:5000/api/tasks/{task_id}', json={
    'name': 'Updated Test Task',
    'description': 'Updated description',
    'color': 'green'
})
assert response.status_code == 200, f'Failed to update task: {response.status_code}'
print('    ✅ Task updated successfully')

# Test 5: Archive task
print('  ➤ Archiving task...')
response = requests.post(f'http://localhost:5000/api/tasks/{task_id}/archive')
assert response.status_code == 200, f'Failed to archive task: {response.status_code}'
print('    ✅ Task archived successfully')

# Test 6: Unarchive task
print('  ➤ Unarchiving task...')
response = requests.post(f'http://localhost:5000/api/tasks/{task_id}/unarchive')
assert response.status_code == 200, f'Failed to unarchive task: {response.status_code}'
print('    ✅ Task unarchived successfully')

# Test 7: Reorder tasks
print('  ➤ Reordering tasks...')
response = requests.post('http://localhost:5000/api/tasks/reorder', json={
    'task_ids': [task_id]
})
assert response.status_code == 200, f'Failed to reorder tasks: {response.status_code}'
print('    ✅ Tasks reordered successfully')

# Test 8: Delete task
print('  ➤ Deleting task...')
response = requests.delete(f'http://localhost:5000/api/tasks/{task_id}')
assert response.status_code == 200, f'Failed to delete task: {response.status_code}'
print('    ✅ Task deleted successfully')

print('')
print('✅ All integration tests passed!')
"
    
    INTEGRATION_RESULT=$?
else
    echo "❌ Flask application failed to start"
    INTEGRATION_RESULT=1
fi

# Stop the Flask application
echo ""
echo "🛑 Stopping Flask application..."
kill $APP_PID 2>/dev/null
sleep 1

# Clean up test data
if [ -f "tasks.jsonl" ]; then
    > tasks.jsonl
    echo "🧹 Test data cleaned up"
fi

echo ""
echo "========================================"
if [ $TEST_RESULT -eq 0 ] && [ $INTEGRATION_RESULT -eq 0 ]; then
    echo "✅ All tests passed successfully!"
    echo "========================================"
    exit 0
else
    echo "❌ Some tests failed"
    echo "========================================"
    exit 1
fi
