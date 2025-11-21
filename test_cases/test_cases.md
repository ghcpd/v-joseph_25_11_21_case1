# Manual Test Cases

1. **Create Task**
   - Open the dashboard, click “Add Task”.
   - Fill name, description, deadline, and pick a color.
   - Submit; verify task appears in Active column with correct color and deadline.

2. **Detail Drawer**
   - Click anywhere on a task card (not the buttons).
   - Drawer should slide in with metadata, description formatting, and status chip.

3. **Edit & Archive**
   - Use the Edit button, change fields, and toggle “Archived”.
   - Saved task should move between Active/Archived columns.

4. **Delete Task**
   - Click Delete, confirm prompt, ensure task disappears.

5. **Reorder**
   - Drag two or more active cards into a new order.
   - Refresh page; order should remain.

6. **API Smoke**
   - `curl -X POST http://localhost:5000/tasks -H "Content-Type: application/json" -d '{"name":"API","color":"#14b8a6"}'`
   - Follow up with GET, PUT (archive), and DELETE to confirm responses.

7. **Empty States**
   - Archive/delete all tasks to verify the empty placeholders render gracefully.
