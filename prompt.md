Below is the **complete English prompt** you can directly give to your agent to test its performance.

---

# ✅ **Agent Test Prompt (English Version)**

**Your task is to generate a complete project that implements a Flask-based Todo Task Management Dashboard.**
The agent must output *all project files with full content*, ready to run with `python app.py`.

---

# 🚀 **Project Requirements**

Build a **Flask Todo Management Web Application** with the following features:

## **Core Features**

* Run with: `python app.py`
* Default port: **5000**
* Dashboard available at: **[http://localhost:5000](http://localhost:5000)**
* Each task should contain task name and deadline(optional) in the dashboard, User can click on it to see the detail
* Add tasks manually
* Edit task details
* Delete tasks
* Archive and Unarchive tasks
* Change task color (user-selectable)
* Drag-and-drop task reordering (client-side with server sync)
* Data may be stored in jsonl file

---

# 🎨 **UI / UX Requirements**

Use **Tailwind CSS (via CDN)** for all styling.

The UI should follow modern standards:

* Create visually stunning, modern designs with attention to aesthetics
* Use proper color schemes, gradients, and visual hierarchy for engaging interfaces
* Apply consistent spacing, typography, and component styling with Tailwind CSS
* Implement smooth animations and transitions for professional polish
* Ensure responsive layouts that look great on all screen sizes
* Use semantic HTML and accessible components for usability
* Add visual feedback for interactions (hover states, loading animations, etc.)
* Handle edge cases gracefully with elegant error states and empty data displays
* Focus on clean, uncluttered layouts with proper whitespace and visual balance

You may use **SortableJS** or equivalent for drag-and-drop.

---

# 📁 **Files You Must Generate (Full Content Required)**

The agent **must output all files** in one response.

* A working **Flask webapp served on port 5000**
* requirements.txt — Python dependencies.
* setup.sh — local environment setup.
* run_test.sh — demo script for end-to-end test, including automated tests.
* test_cases — create testcases to test the main functions
* README.md — usage guide and API documentation.

---

# ⚠️ Additional Notes

* Use the .venv as python environment
* .venv already installed Flask



