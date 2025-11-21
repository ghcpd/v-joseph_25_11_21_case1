# 📋 Todo Task Management Dashboard

A modern, feature-rich Flask-based web application for managing your tasks with a beautiful, intuitive interface.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- **📝 Task Management**: Create, edit, and delete tasks with ease
- **📅 Deadline Tracking**: Optional deadline assignment for each task
- **🎨 Color Customization**: Choose from 8 different color themes for your tasks
- **🔄 Drag-and-Drop**: Reorder tasks with intuitive drag-and-drop functionality
- **📦 Archive System**: Archive completed tasks to keep your active list clean
- **💾 Data Persistence**: All data stored in JSONL format for easy backup and portability
- **📱 Responsive Design**: Beautiful UI that works on all screen sizes
- **🎯 Modern UI/UX**: Built with Tailwind CSS for a sleek, professional appearance
- **⚡ Real-time Updates**: Instant feedback for all actions with smooth animations

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   cd Claude-sonnet-4.5
   ```

2. **Run the setup script**
   
   **On Windows (PowerShell):**
   ```powershell
   # If using bash in Git Bash or WSL
   bash setup.sh
   
   # Or manually:
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
   
   **On Linux/Mac:**
   ```bash
   bash setup.sh
   ```

3. **Activate the virtual environment**
   
   **Windows:**
   ```powershell
   .venv\Scripts\activate
   ```
   
   **Linux/Mac:**
   ```bash
   source .venv/bin/activate
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   
   Navigate to: **http://localhost:5000**

## 📖 Usage Guide

### Creating a Task

1. Click the **"Add Task"** button in the header
2. Fill in the task details:
   - **Task Name** (required)
   - **Description** (optional)
   - **Deadline** (optional)
   - **Color Theme** (select from 8 colors)
3. Click **"Save Task"**

### Viewing Task Details

- Click on any task card's colored header to view full details
- See creation date, last updated date, and complete description

### Editing a Task

- Click the **"Edit"** button on any task card
- Or view the task details and click **"Edit"** from the detail modal
- Update the fields and save

### Archiving Tasks

- Click **"Archive"** on any active task to move it to the archived list
- Switch to the **"Archived"** tab to view archived tasks
- Click **"Restore"** to move tasks back to active

### Deleting Tasks

- Click the **"Delete"** button on any task
- Confirm the deletion (this action cannot be undone)

### Reordering Tasks

- Simply drag and drop task cards to reorder them
- The new order is automatically saved

## 🧪 Testing

The project includes comprehensive unit and integration tests.

### Run All Tests

**On Windows (PowerShell with Git Bash or WSL):**
```bash
bash run_test.sh
```

**Or manually:**
```bash
# Activate virtual environment first
.venv\Scripts\activate

# Install test dependencies
pip install pytest pytest-flask requests

# Run tests
python -m pytest test_cases.py -v
```

**On Linux/Mac:**
```bash
bash run_test.sh
```

### Test Coverage

The test suite includes:
- ✅ API endpoint testing
- ✅ Task CRUD operations
- ✅ Data persistence validation
- ✅ Archive/Unarchive functionality
- ✅ Task reordering
- ✅ Error handling
- ✅ Edge cases

## 📁 Project Structure

```
Claude-sonnet-4.5/
├── app.py                 # Flask application (main entry point)
├── templates/
│   └── index.html        # Dashboard HTML template
├── tasks.jsonl           # Data storage (auto-generated)
├── requirements.txt      # Python dependencies
├── test_cases.py        # Unit and integration tests
├── setup.sh             # Setup script
├── run_test.sh          # Test runner script
└── README.md            # This file
```

## 🔌 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### Get All Tasks
```http
GET /api/tasks
```

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Task name",
    "description": "Task description",
    "deadline": "2025-12-31T23:59",
    "color": "blue",
    "archived": false,
    "order": 0,
    "created_at": "2025-11-21T10:00:00",
    "updated_at": "2025-11-21T10:00:00"
  }
]
```

#### Create Task
```http
POST /api/tasks
Content-Type: application/json

{
  "name": "Task name",
  "description": "Task description (optional)",
  "deadline": "2025-12-31T23:59 (optional)",
  "color": "blue (optional, default: blue)"
}
```

**Response:** `201 Created`

#### Get Task by ID
```http
GET /api/tasks/{task_id}
```

**Response:** `200 OK`

#### Update Task
```http
PUT /api/tasks/{task_id}
Content-Type: application/json

{
  "name": "Updated name",
  "description": "Updated description",
  "deadline": "2025-12-31T23:59",
  "color": "red"
}
```

**Response:** `200 OK`

#### Delete Task
```http
DELETE /api/tasks/{task_id}
```

**Response:** `200 OK`

#### Archive Task
```http
POST /api/tasks/{task_id}/archive
```

**Response:** `200 OK`

#### Unarchive Task
```http
POST /api/tasks/{task_id}/unarchive
```

**Response:** `200 OK`

#### Reorder Tasks
```http
POST /api/tasks/reorder
Content-Type: application/json

{
  "task_ids": ["uuid1", "uuid2", "uuid3"]
}
```

**Response:** `200 OK`

## 🎨 Color Themes

Available color options:
- 🔵 Blue
- 🟢 Green
- 🟣 Purple
- 🔴 Red
- 🟡 Yellow
- 🌸 Pink
- 🔷 Indigo
- ⚫ Gray

## 💾 Data Storage

Tasks are stored in `tasks.jsonl` (JSON Lines format):
- One task per line
- Human-readable JSON format
- Easy to backup and version control
- Portable across systems

Example:
```json
{"id": "abc-123", "name": "Task 1", "description": "...", "deadline": "", "color": "blue", "archived": false, "order": 0, "created_at": "2025-11-21T10:00:00", "updated_at": "2025-11-21T10:00:00"}
{"id": "def-456", "name": "Task 2", "description": "...", "deadline": "2025-12-31T23:59", "color": "green", "archived": false, "order": 1, "created_at": "2025-11-21T10:30:00", "updated_at": "2025-11-21T10:30:00"}
```

## 🛠️ Technology Stack

- **Backend**: Flask 3.0.0
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Tailwind CSS (via CDN)
- **Icons**: Font Awesome 6.4.0
- **Drag-and-Drop**: SortableJS 1.15.0
- **Testing**: pytest, pytest-flask
- **Data Format**: JSONL (JSON Lines)

## 🔧 Configuration

### Changing the Port

Edit `app.py` and modify the last line:
```python
app.run(debug=True, port=5000)  # Change 5000 to your desired port
```

### Data File Location

Edit `app.py` to change the data file path:
```python
DATA_FILE = 'tasks.jsonl'  # Change to your desired path
```

## 🐛 Troubleshooting

### Port Already in Use
If port 5000 is already in use, either:
1. Stop the process using port 5000
2. Change the port in `app.py`

### Virtual Environment Issues
If you have issues with the virtual environment:
```bash
# Delete the .venv folder
rm -rf .venv  # Linux/Mac
# or
Remove-Item -Recurse -Force .venv  # Windows PowerShell

# Run setup again
bash setup.sh
```

### Missing Dependencies
```bash
pip install -r requirements.txt
```

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## 📧 Support

If you encounter any issues or have questions, please:
1. Check the troubleshooting section
2. Review the API documentation
3. Run the test suite to verify your installation

## 🎯 Future Enhancements

Potential features for future versions:
- 🔍 Search and filter functionality
- 🏷️ Tags and categories
- 👥 User authentication and multi-user support
- 📊 Analytics and reporting
- 🔔 Deadline notifications
- 📤 Export/Import functionality
- 🌙 Dark mode
- 🔄 Recurring tasks

---

**Made with ❤️ using Flask and Tailwind CSS**
