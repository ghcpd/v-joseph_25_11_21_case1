(() => {
  // Utility
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function api(path, opts = {}){
    opts.headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
    return fetch(path, opts).then(async r => {
      const text = await r.text();
      try { return JSON.parse(text); } catch(e) { return text; }
    });
  }

  // Quick add form (sidebar)
  const quick = $('#quickAdd');
  if (quick) {
    quick.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const fd = new FormData(quick);
      const payload = Object.fromEntries(fd.entries());
      await api('/api/tasks', { method: 'POST', body: JSON.stringify(payload) });
      location.reload();
    });
  }

  // Modal add
  const addOpen = $('#addTaskOpen');
  const modal = $('#modal');
  const addForm = $('#addForm');
  const closeModal = $('#closeModal');
  const cancelAdd = $('#cancelAdd');

  if (addOpen) addOpen.addEventListener('click', () => modal.classList.remove('hidden'));
  if (closeModal) closeModal.addEventListener('click', () => modal.classList.add('hidden'));
  if (cancelAdd) cancelAdd.addEventListener('click', () => modal.classList.add('hidden'));
  if (addForm) {
    addForm.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const payload = Object.fromEntries(new FormData(addForm).entries());
      await api('/api/tasks', { method: 'POST', body: JSON.stringify(payload) });
      modal.classList.add('hidden');
      // optimistic reload
      location.reload();
    });
  }

  // Sortable — tasks
  const list = $('#tasksList');
  if (list) {
    const sortable = new Sortable(list, {
      animation: 150,
      draggable: '.task-card',
      onEnd: async (evt) => {
        const ids = $$('.task-card').map(li => li.dataset.id);
        await api('/api/reorder', { method: 'POST', body: JSON.stringify({ order: ids }) });
      }
    });
  }

  // Task detail page operations
  if (typeof taskId !== 'undefined') {
    const editForm = $('#editForm');
    const delBtn = $('#deleteTask');
    const toggleArchive = $('#toggleArchive');

    if (editForm) {
      editForm.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const payload = Object.fromEntries(new FormData(editForm).entries());
        await api(`/api/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify(payload) });
        location.reload();
      });
    }

    if (delBtn) {
      delBtn.addEventListener('click', async (ev) => {
        if (!confirm('Delete this task?')) return;
        await api(`/api/tasks/${taskId}`, { method: 'DELETE' });
        location.href = '/';
      });
    }

    if (toggleArchive) {
      toggleArchive.addEventListener('click', async () => {
        const isArch = toggleArchive.textContent.trim().toLowerCase() === 'unarchive';
        await api(`/api/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify({ archived: !isArch }) });
        location.reload();
      });
    }
  }
})();