const tasksListEl = document.querySelector('#tasks-list');
const archivedListEl = document.querySelector('#archived-list');
const emptyEl = document.querySelector('#empty');
const modalEl = document.querySelector('#task-modal');
const btnNew = document.querySelector('#btn-new');
const btnCancel = document.querySelector('#btn-cancel');
const form = document.querySelector('#task-form');

let tasks = [];

function formatDate(d) {
  if (!d) return '';
  try {
    const dObj = new Date(d);
    return dObj.toLocaleDateString();
  } catch(e) {
    return d;
  }
}

function render() {
  tasksListEl.innerHTML = '';
  archivedListEl.innerHTML = '';
  const active = tasks.filter(t => !t.archived);
  const archived = tasks.filter(t => t.archived);
  if (active.length === 0) {
    emptyEl.classList.remove('hidden');
  } else {
    emptyEl.classList.add('hidden');
  }

  active.forEach(t => tasksListEl.appendChild(card(t)));
  archived.forEach(t => archivedListEl.appendChild(card(t, true)));

  // enable drag and drop
  new Sortable(tasksListEl, {
    animation: 200,
    onEnd: () => syncOrder()
  });

  new Sortable(archivedListEl, { animation: 150 });
}

function card(t, isArchive=false) {
  const el = document.createElement('div');
  el.className = 'rounded border p-3 flex items-start gap-3 transition hover:shadow-md cursor-grab';
  const color = document.createElement('div');
  color.style.backgroundColor = t.color || '#60a5fa';
  color.className = 'w-3 h-12 rounded';
  const body = document.createElement('div');
  body.className = 'flex-1';
  const title = document.createElement('div');
  title.className = 'font-semibold text-slate-800';
  title.textContent = t.name;
  const meta = document.createElement('div');
  meta.className = 'text-sm text-slate-500';
  meta.textContent = t.deadline ? `Due: ${formatDate(t.deadline)}` : '';
  const actions = document.createElement('div');
  actions.className = 'flex gap-2 items-center';

  const btnView = document.createElement('button');
  btnView.textContent = 'View';
  btnView.className = 'text-sm px-2 py-1 rounded bg-slate-100';
  btnView.onclick = () => window.location = `/task/${t.id}`;

  const btnEdit = document.createElement('button');
  btnEdit.textContent = 'Edit';
  btnEdit.className = 'text-sm px-2 py-1 rounded bg-amber-100';
  btnEdit.onclick = () => openEdit(t);

  const btnArchive = document.createElement('button');
  btnArchive.className = `text-sm px-2 py-1 rounded ${isArchive ? 'bg-green-100' : 'bg-slate-100'}`;
  btnArchive.textContent = isArchive ? 'Unarchive' : 'Archive';
  btnArchive.onclick = () => toggleArchive(t.id, isArchive);

  const btnDelete = document.createElement('button');
  btnDelete.textContent = 'Delete';
  btnDelete.className = 'text-sm px-2 py-1 rounded bg-red-100';
  btnDelete.onclick = () => deleteTask(t.id);

  actions.appendChild(btnView);
  actions.appendChild(btnEdit);
  actions.appendChild(btnArchive);
  actions.appendChild(btnDelete);

  body.appendChild(title);
  body.appendChild(meta);
  el.appendChild(color);
  el.appendChild(body);
  el.appendChild(actions);
  el.dataset.id = t.id;
  return el;
}

async function fetchTasks() {
  const r = await fetch('/api/tasks');
  tasks = await r.json();
  render();
}

async function createTask(payload) {
  const r = await fetch('/api/tasks', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
  const t = await r.json();
  tasks.push(t);
  render();
}

async function updateTask(id, payload) {
  const r = await fetch(`/api/tasks/${id}`, { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
  const t = await r.json();
  tasks = tasks.map(x => x.id === t.id ? t : x);
  render();
}

async function deleteTask(id) {
  if (!confirm('Delete this task?')) return;
  await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
  tasks = tasks.filter(t => t.id !== id);
  render();
}

async function toggleArchive(id, isArchive) {
  const method = isArchive ? 'POST' : 'POST';
  const url = `/api/tasks/${id}/${isArchive ? 'unarchive' : 'archive'}`;
  const r = await fetch(url, { method });
  const t = await r.json();
  tasks = tasks.map(x => x.id === t.id ? t : x);
  render();
}

async function syncOrder() {
  const ids = Array.from(tasksListEl.children).map(c => c.dataset.id);
  await fetch('/api/tasks/reorder', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ order: ids }) });
  await fetchTasks();
}

function openNew() {
  modalEl.classList.remove('hidden');
  modalEl.classList.add('flex');
  document.getElementById('modal-title').textContent = 'New Task';
  form.reset();
  document.getElementById('task-id').value = '';
}

function openEdit(t) {
  modalEl.classList.remove('hidden');
  modalEl.classList.add('flex');
  document.getElementById('modal-title').textContent = 'Edit Task';
  document.getElementById('task-id').value = t.id;
  document.getElementById('task-name').value = t.name;
  document.getElementById('task-desc').value = t.description || '';
  document.getElementById('task-deadline').value = t.deadline ? t.deadline.split('T')[0] : '';
  document.getElementById('task-color').value = t.color || '#60a5fa';
}

function closeModal() {
  modalEl.classList.add('hidden');
  modalEl.classList.remove('flex');
}

btnNew.addEventListener('click', openNew);
btnCancel.addEventListener('click', () => closeModal());
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const id = document.getElementById('task-id').value;
  const payload = {
    name: document.getElementById('task-name').value,
    description: document.getElementById('task-desc').value,
    deadline: document.getElementById('task-deadline').value || null,
    color: document.getElementById('task-color').value
  };
  if (id) {
    await updateTask(id, payload);
  } else {
    await createTask(payload);
  }
  closeModal();
});

// Load tasks on startup
fetchTasks();
