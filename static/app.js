(() => {
  'use strict';

  const dataNode = document.getElementById('pageData');
  if (!dataNode) return;

  const endpoints = {
    create: dataNode.dataset.createUrl,
    reorder: dataNode.dataset.reorderUrl
  };
  const modal = document.getElementById('taskModal');
  const modalPanel = modal?.querySelector('[data-modal-panel]');
  const modalForm = document.getElementById('taskForm');
  const modalTitle = document.getElementById('modalTitle');
  const submitButton = document.getElementById('submitButton');
  const colorField = document.getElementById('colorField');
  const archiveToggleRow = document.getElementById('archiveToggleRow');
  const archiveCheckbox = document.getElementById('archivedField');
  const detailPanel = document.getElementById('detailPanel');
  const detailScrim = document.getElementById('detailScrim');
  const detailBody = document.getElementById('detailBody');
  const detailSubtitle = document.getElementById('detailSubtitle');
  const toast = document.getElementById('toast');
  const defaultColor = '#6366f1';
  let editingTaskId = null;

  const escapeHtml = (value = '') =>
    value.replace(/[&<>"']/g, char => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[char]));

  const showToast = (message, variant = 'info') => {
    if (!toast) return;
    toast.textContent = message;
    toast.dataset.variant = variant;
    toast.classList.remove('hidden', 'opacity-0', 'translate-y-2');
    toast.classList.add('flex');
    requestAnimationFrame(() => {
      toast.classList.add('opacity-100', 'translate-y-0');
    });
    clearTimeout(showToast.timeoutId);
    showToast.timeoutId = setTimeout(() => {
      toast.classList.remove('opacity-100', 'translate-y-0');
      toast.classList.add('opacity-0', 'translate-y-2');
      setTimeout(() => toast.classList.add('hidden'), 250);
    }, 3200);
  };

  const sendJSON = async (url, method, payload) => {
    const response = await fetch(url, {
      method,
      headers: payload ? {'Content-Type': 'application/json'} : undefined,
      body: payload ? JSON.stringify(payload) : undefined
    });
    if (!response.ok) {
      const text = await response.text();
      throw new Error(text || 'Request failed');
    }
    const contentType = response.headers.get('content-type') || '';
    if (contentType.includes('application/json')) {
      return response.json();
    }
    return null;
  };

  const toggleModal = (show) => {
    if (!modal || !modalPanel) return;
    if (show) {
      modal.classList.remove('hidden');
      modal.classList.add('flex');
      requestAnimationFrame(() => {
        modalPanel.classList.remove('opacity-0', 'scale-95');
        modalPanel.classList.add('opacity-100', 'scale-100');
      });
    } else {
      modalPanel.classList.remove('opacity-100', 'scale-100');
      modalPanel.classList.add('opacity-0', 'scale-95');
      setTimeout(() => {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
      }, 150);
    }
  };

  const openModal = (mode, task = null) => {
    modal.dataset.mode = mode;
    modalForm.reset();
    archiveCheckbox.checked = false;
    archiveToggleRow.classList.toggle('hidden', mode !== 'edit');
    if (mode === 'create') {
      modalTitle.textContent = 'Plan a new task';
      submitButton.textContent = 'Add task';
      editingTaskId = null;
      colorField.value = defaultColor;
    } else if (task) {
      modalTitle.textContent = 'Update task';
      submitButton.textContent = 'Save changes';
      editingTaskId = task.id;
      modalForm.elements.name.value = task.name || '';
      modalForm.elements.description.value = task.description || '';
      modalForm.elements.deadline.value = task.deadline || '';
      colorField.value = task.color || defaultColor;
      archiveCheckbox.checked = Boolean(task.archived);
    }
    toggleModal(true);
  };

  const closeModal = () => toggleModal(false);

  const formPayload = () => {
    const formData = new FormData(modalForm);
    return {
      name: formData.get('name')?.toString().trim(),
      description: formData.get('description')?.toString().trim(),
      deadline: formData.get('deadline') || null,
      color: formData.get('color') || defaultColor,
      archived: archiveCheckbox.checked
    };
  };

  modalForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    submitButton.disabled = true;
    try {
      const payload = formPayload();
      if (!payload.name) {
        showToast('Task name is required', 'error');
        submitButton.disabled = false;
        return;
      }
      const isEdit = modal.dataset.mode === 'edit';
      const url = isEdit ? `/tasks/${editingTaskId}` : endpoints.create;
      const body = {...payload};
      if (!isEdit) {
        delete body.archived;
      }
      await sendJSON(url, isEdit ? 'PUT' : 'POST', body);
      closeModal();
      window.location.reload();
    } catch (error) {
      showToast(error.message || 'Unable to save task', 'error');
    } finally {
      submitButton.disabled = false;
    }
  });

  modal?.addEventListener('click', (event) => {
    if (event.target === modal) {
      closeModal();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      closeModal();
      hideDetails();
    }
  });

  const handleArchiveToggle = async (card, archived) => {
    const taskId = card.dataset.taskId;
    try {
      await sendJSON(`/tasks/${taskId}`, 'PUT', {archived});
      window.location.reload();
    } catch (error) {
      showToast(error.message || 'Unable to toggle archive', 'error');
    }
  };

  const handleDelete = async (card) => {
    if (!confirm('Delete this task?')) return;
    const taskId = card.dataset.taskId;
    try {
      await sendJSON(`/tasks/${taskId}`, 'DELETE');
      window.location.reload();
    } catch (error) {
      showToast(error.message || 'Unable to delete task', 'error');
    }
  };

  const hideDetails = () => {
    if (!detailPanel) return;
    detailPanel.classList.add('translate-x-full');
    detailScrim?.classList.add('hidden');
    setTimeout(() => {
      detailPanel.dataset.taskId = '';
      detailBody.innerHTML = '<p class="text-slate-500">Select a task to peek inside.</p>';
    }, 200);
  };

  const renderDetail = (task) => {
    const description = task.description
      ? escapeHtml(task.description).replace(/\n/g, '<br>')
      : '<span class="text-slate-500">No description yet.</span>';
    const metadata = `
      <div class="rounded-2xl border border-white/5 bg-white/5 px-4 py-3 text-xs">
        <p><span class="text-slate-400">Created:</span> ${escapeHtml(task.created_at || '—')}</p>
        <p><span class="text-slate-400">Deadline:</span> ${escapeHtml(task.deadline_display || 'Not set')}</p>
        <p><span class="text-slate-400">Status:</span> ${task.archived ? 'Archived' : 'Active'}</p>
      </div>
    `;
    return `
      <div class="space-y-6">
        <div>
          <p class="text-xs uppercase tracking-[0.3em] text-slate-500">Task</p>
          <p class="mt-2 text-2xl font-semibold text-white">${escapeHtml(task.name || 'Untitled')}</p>
        </div>
        <div>
          <p class="text-xs uppercase tracking-[0.3em] text-slate-500">Description</p>
          <p class="mt-2 leading-relaxed">${description}</p>
        </div>
        ${metadata}
      </div>
    `;
  };

  const showDetails = async (card) => {
    if (!detailPanel || !detailBody) return;
    const taskId = card.dataset.taskId;
    detailPanel.dataset.taskId = taskId;
    detailScrim?.classList.remove('hidden');
    detailPanel.classList.remove('translate-x-full');
    detailBody.innerHTML = '<p class="animate-pulse text-sm text-slate-400">Loading details…</p>';
    try {
      const task = await sendJSON(`/tasks/${taskId}`, 'GET');
      detailSubtitle.textContent = task.deadline_display ? `Due ${task.deadline_display}` : 'No deadline set';
      detailPanel.querySelector('#detailChip').style.backgroundColor = task.color || defaultColor;
      detailPanel.querySelector('#detailChip').textContent = task.archived ? 'Archived' : 'Active';
      detailBody.innerHTML = renderDetail(task);
    } catch (error) {
      detailBody.innerHTML = '<p class="text-sm text-rose-400">Unable to load task.</p>';
      showToast(error.message || 'Unable to load task', 'error');
    }
  };

  detailScrim?.addEventListener('click', hideDetails);

  document.addEventListener('click', (event) => {
    const actionTrigger = event.target.closest('[data-action]');
    if (!actionTrigger) return;
    const card = actionTrigger.closest('[data-task-card]');
    switch (actionTrigger.dataset.action) {
      case 'open-create':
        openModal('create');
        break;
      case 'close-modal':
        closeModal();
        break;
      case 'edit-task':
        event.stopPropagation();
        if (card) {
          openModal('edit', JSON.parse(card.dataset.task));
        }
        break;
      case 'toggle-archive':
        event.stopPropagation();
        if (card) {
          const archived = actionTrigger.dataset.archived === 'true';
          handleArchiveToggle(card, archived);
        }
        break;
      case 'delete-task':
        event.stopPropagation();
        if (card) {
          handleDelete(card);
        }
        break;
      case 'close-detail':
        hideDetails();
        break;
      default:
        break;
    }
  });

  document.querySelectorAll('[data-task-card]').forEach((card) => {
    card.addEventListener('click', (event) => {
      if (event.target.closest('button')) return;
      showDetails(card);
    });
  });

  const activeColumn = document.getElementById('activeTasks');
  if (activeColumn && typeof Sortable !== 'undefined') {
    Sortable.create(activeColumn, {
      animation: 200,
      ghostClass: 'opacity-40',
      dragClass: 'scale-95',
      handle: '[data-task-card]',
      onEnd: async () => {
        const order = Array.from(activeColumn.querySelectorAll('[data-task-id]')).map((node) => node.dataset.taskId);
        try {
          await sendJSON(endpoints.reorder, 'POST', {order});
          showToast('New order saved', 'success');
        } catch (error) {
          showToast(error.message || 'Unable to save order', 'error');
        }
      }
    });
  }
})();
