import requests
import time
import subprocess
import os

BASE = 'http://127.0.0.1:5000'

if __name__ == '__main__':
    # start Flask app
    p = subprocess.Popen(['python', 'app.py'])
    time.sleep(1.5)
    try:
        r = requests.get(BASE + '/api/tasks')
        print('GET /api/tasks', r.status_code, r.json())
        r = requests.post(BASE + '/api/tasks', json={'name': 'pytest task'})
        print('POST /api/tasks', r.status_code, r.json())
        tid = r.json().get('id')
        r = requests.put(BASE + f'/api/tasks/{tid}', json={'name': 'updated by test'})
        print('PUT', r.status_code, r.json())
        r = requests.delete(BASE + f'/api/tasks/{tid}')
        print('DELETE', r.status_code, r.json())
    finally:
        p.terminate()
        p.wait()
