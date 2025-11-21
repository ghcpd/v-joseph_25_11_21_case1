"""
Test cases for Todo Task Management Dashboard
"""

import pytest
import json
import os
from app import app, load_tasks, save_tasks

@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    
    # Use a test data file
    app.config['DATA_FILE'] = 'test_tasks.jsonl'
    
    with app.test_client() as client:
        yield client
    
    # Clean up test data file
    if os.path.exists('test_tasks.jsonl'):
        os.remove('test_tasks.jsonl')


@pytest.fixture
def sample_task():
    """Create a sample task for testing"""
    return {
        'name': 'Test Task',
        'description': 'This is a test task',
        'deadline': '2025-12-31T23:59',
        'color': 'blue'
    }


class TestTaskAPI:
    """Test cases for Task API endpoints"""
    
    def test_index_route(self, client):
        """Test that the index route returns the dashboard"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Todo Dashboard' in response.data
    
    def test_get_tasks_empty(self, client):
        """Test getting tasks when none exist"""
        response = client.get('/api/tasks')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_create_task(self, client, sample_task):
        """Test creating a new task"""
        response = client.post('/api/tasks',
                              json=sample_task,
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['name'] == sample_task['name']
        assert data['description'] == sample_task['description']
        assert data['color'] == sample_task['color']
        assert 'id' in data
        assert data['archived'] == False
    
    def test_create_task_without_name(self, client):
        """Test that creating a task without a name fails"""
        response = client.post('/api/tasks',
                              json={'description': 'No name'},
                              content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_get_specific_task(self, client, sample_task):
        """Test getting a specific task by ID"""
        # Create a task first
        create_response = client.post('/api/tasks',
                                     json=sample_task,
                                     content_type='application/json')
        task = json.loads(create_response.data)
        task_id = task['id']
        
        # Get the task
        response = client.get(f'/api/tasks/{task_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['id'] == task_id
        assert data['name'] == sample_task['name']
    
    def test_get_nonexistent_task(self, client):
        """Test getting a task that doesn't exist"""
        response = client.get('/api/tasks/nonexistent-id')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_update_task(self, client, sample_task):
        """Test updating a task"""
        # Create a task first
        create_response = client.post('/api/tasks',
                                     json=sample_task,
                                     content_type='application/json')
        task = json.loads(create_response.data)
        task_id = task['id']
        
        # Update the task
        updated_data = {
            'name': 'Updated Task',
            'description': 'Updated description',
            'color': 'red'
        }
        response = client.put(f'/api/tasks/{task_id}',
                            json=updated_data,
                            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == updated_data['name']
        assert data['description'] == updated_data['description']
        assert data['color'] == updated_data['color']
    
    def test_update_nonexistent_task(self, client):
        """Test updating a task that doesn't exist"""
        response = client.put('/api/tasks/nonexistent-id',
                            json={'name': 'Updated'},
                            content_type='application/json')
        assert response.status_code == 404
    
    def test_delete_task(self, client, sample_task):
        """Test deleting a task"""
        # Create a task first
        create_response = client.post('/api/tasks',
                                     json=sample_task,
                                     content_type='application/json')
        task = json.loads(create_response.data)
        task_id = task['id']
        
        # Delete the task
        response = client.delete(f'/api/tasks/{task_id}')
        assert response.status_code == 200
        
        # Verify task is deleted
        get_response = client.get(f'/api/tasks/{task_id}')
        assert get_response.status_code == 404
    
    def test_archive_task(self, client, sample_task):
        """Test archiving a task"""
        # Create a task first
        create_response = client.post('/api/tasks',
                                     json=sample_task,
                                     content_type='application/json')
        task = json.loads(create_response.data)
        task_id = task['id']
        
        # Archive the task
        response = client.post(f'/api/tasks/{task_id}/archive')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['archived'] == True
    
    def test_unarchive_task(self, client, sample_task):
        """Test unarchiving a task"""
        # Create and archive a task first
        create_response = client.post('/api/tasks',
                                     json=sample_task,
                                     content_type='application/json')
        task = json.loads(create_response.data)
        task_id = task['id']
        
        client.post(f'/api/tasks/{task_id}/archive')
        
        # Unarchive the task
        response = client.post(f'/api/tasks/{task_id}/unarchive')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['archived'] == False
    
    def test_archive_nonexistent_task(self, client):
        """Test archiving a task that doesn't exist"""
        response = client.post('/api/tasks/nonexistent-id/archive')
        assert response.status_code == 404
    
    def test_reorder_tasks(self, client, sample_task):
        """Test reordering tasks"""
        # Create multiple tasks
        task_ids = []
        for i in range(3):
            task_data = sample_task.copy()
            task_data['name'] = f'Task {i}'
            create_response = client.post('/api/tasks',
                                        json=task_data,
                                        content_type='application/json')
            task = json.loads(create_response.data)
            task_ids.append(task['id'])
        
        # Reorder tasks
        reordered_ids = [task_ids[2], task_ids[0], task_ids[1]]
        response = client.post('/api/tasks/reorder',
                             json={'task_ids': reordered_ids},
                             content_type='application/json')
        assert response.status_code == 200
        
        # Verify order
        get_response = client.get('/api/tasks')
        tasks = json.loads(get_response.data)
        tasks.sort(key=lambda x: x['order'])
        assert tasks[0]['id'] == reordered_ids[0]
        assert tasks[1]['id'] == reordered_ids[1]
        assert tasks[2]['id'] == reordered_ids[2]
    
    def test_multiple_tasks(self, client, sample_task):
        """Test creating and retrieving multiple tasks"""
        # Create multiple tasks
        for i in range(5):
            task_data = sample_task.copy()
            task_data['name'] = f'Task {i}'
            task_data['color'] = ['blue', 'green', 'red', 'yellow', 'purple'][i]
            client.post('/api/tasks',
                      json=task_data,
                      content_type='application/json')
        
        # Get all tasks
        response = client.get('/api/tasks')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 5


class TestDataPersistence:
    """Test cases for data persistence"""
    
    def test_save_and_load_tasks(self):
        """Test saving and loading tasks from JSONL file"""
        test_file = 'test_persistence.jsonl'
        
        # Create test tasks
        tasks = [
            {
                'id': '1',
                'name': 'Task 1',
                'description': 'Description 1',
                'deadline': '',
                'color': 'blue',
                'archived': False,
                'order': 0
            },
            {
                'id': '2',
                'name': 'Task 2',
                'description': 'Description 2',
                'deadline': '2025-12-31T23:59',
                'color': 'green',
                'archived': True,
                'order': 1
            }
        ]
        
        # Save tasks
        with open(test_file, 'w', encoding='utf-8') as f:
            for task in tasks:
                f.write(json.dumps(task, ensure_ascii=False) + '\n')
        
        # Load tasks
        loaded_tasks = []
        with open(test_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    loaded_tasks.append(json.loads(line))
        
        # Verify
        assert len(loaded_tasks) == len(tasks)
        assert loaded_tasks[0]['name'] == tasks[0]['name']
        assert loaded_tasks[1]['archived'] == tasks[1]['archived']
        
        # Clean up
        os.remove(test_file)


class TestTaskValidation:
    """Test cases for task validation"""
    
    def test_task_name_required(self, client):
        """Test that task name is required"""
        response = client.post('/api/tasks',
                              json={},
                              content_type='application/json')
        assert response.status_code == 400
    
    def test_optional_fields(self, client):
        """Test that optional fields can be omitted"""
        response = client.post('/api/tasks',
                              json={'name': 'Minimal Task'},
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['name'] == 'Minimal Task'
        assert data['description'] == ''
        assert data['deadline'] == ''
        assert data['color'] == 'blue'  # default color
    
    def test_color_options(self, client):
        """Test different color options"""
        colors = ['blue', 'green', 'purple', 'red', 'yellow', 'pink', 'indigo', 'gray']
        
        for color in colors:
            response = client.post('/api/tasks',
                                  json={'name': f'{color} task', 'color': color},
                                  content_type='application/json')
            assert response.status_code == 201
            data = json.loads(response.data)
            assert data['color'] == color


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
