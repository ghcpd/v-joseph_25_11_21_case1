/* Main dashboard interactivity */

document.addEventListener('DOMContentLoaded', () => {
	const activeListEl = document.getElementById('active-list');
	const archivedListEl = document.getElementById('archived-list');
	const emptyStateEl = document.getElementById('empty-state');
	const taskCountEl = document.getElementById('task-count');
	const tabButtons = document.querySelectorAll('.tab-button');
	const addForm = document.getElementById('add-task-form');

	const modalEl = document.getElementById('task-modal');
	const modalCloseBtn = document.getElementById('modal-close');
	const editForm = document.getElementById('edit-task-form');
	const archiveBtn = document.getElementById('modal-archive-btn');
	const unarchiveBtn = document.getElementById('modal-unarchive-btn');
	const deleteBtn = document.getElementById('modal-delete-btn');
	const modalTitle = document.getElementById('modal-title');
	const modalDeadline = document.getElementById('modal-deadline');
	const modalDescription = document.getElementById('modal-description');
	const modalCreated = document.getElementById('modal-created');
	const modalUpdated = document.getElementById('modal-updated');

	let currentTab = 'active';
	let state = { active: [], archived: [] };
	let modalTaskId = null;

	function setLoading(isLoading) {
		document.body.classList.toggle('cursor-wait', isLoading);
	}

	function showToast(message, type = 'info') {
		const container = document.getElementById('toast-container');
		if (!container) return;
		const toast = document.createElement('div');
		const colors = {
			success: 'bg-emerald-500/90 text-white',
			error: 'bg-rose-500/90 text-white',
			info: 'bg-slate-800/90 text-slate-100'
		};
		toast.className = `px-4 py-2 rounded-xl shadow-lg shadow-black/40 text-sm font-medium animate-fade-in ${colors[type] || colors.info}`;
		toast.textContent = message;
		container.appendChild(toast);
		setTimeout(() => {
			toast.classList.add('animate-fade-out');
			setTimeout(() => toast.remove(), 300);
		}, 4000);
	}

	function formatDeadline(deadline) {
		if (!deadline) return 'No deadline';
		try {
			const d = new Date(deadline);
			if (Number.isNaN(d.getTime())) return deadline;
			return d.toLocaleString();
		} catch (e) {
			return deadline;
		}
	}

	function formatDate(dstr) {
		if (!dstr) return '';
		try {
			const d = new Date(dstr);
			if (Number.isNaN(d.getTime())) return dstr;
			return d.toLocaleString();
		} catch (e) {
			return dstr;
		}
	}

	function updateEmptyState() {
		const activeCount = state.active.length;
		const archivedCount = state.archived.length;
		taskCountEl.textContent = currentTab === 'active'
			? `${activeCount} active`
			: `${archivedCount} archived`;
		const showingList = currentTab === 'active' ? state.active : state.archived;
		emptyStateEl.classList.toggle('hidden', showingList.length !== 0);
	}

	function createTaskCard(task) {
		const card = document.createElement('div');
		card.className = 'task-card group flex items-center gap-3 rounded-2xl border border-slate-800 bg-slate-900/80 px-4 py-3 shadow-md shadow-slate-900/40 transition hover:-translate-y-0.5 hover:border-brand-500/70 cursor-pointer';
		card.dataset.id = task.id;

		const colorBar = document.createElement('div');
		colorBar.className = 'w-2 h-10 rounded-full';
		colorBar.style.background = task.color || '#6366f1';
		card.appendChild(colorBar);

		const content = document.createElement('div');
		content.className = 'flex-1 min-w-0';
		const titleEl = document.createElement('div');
		titleEl.className = 'font-medium text-slate-100 truncate';
		titleEl.textContent = task.title || '(untitled)';
		const deadlineEl = document.createElement('div');
		deadlineEl.className = 'text-xs text-slate-500 mt-1';
		deadlineEl.textContent = formatDeadline(task.deadline);
		content.appendChild(titleEl);
		content.appendChild(deadlineEl);
		card.appendChild(content);

		const dragHandle = document.createElement('div');
		dragHandle.className = 'drag-handle text-slate-600 hover:text-slate-300 px-1 flex flex-col justify-center text-lg select-none';
		dragHandle.innerHTML = '&#8942;'; // vertical ellipsis
		card.appendChild(dragHandle);

		card.addEventListener('click', (e) => {
			if (e.target.closest('.drag-handle')) return;
			openModal(task.id);
		});

		return card;
	}

	function renderLists() {
		activeListEl.innerHTML = '';
		archivedListEl.innerHTML = '';

		state.active.forEach(t => activeListEl.appendChild(createTaskCard(t)));
		state.archived.forEach(t => archivedListEl.appendChild(createTaskCard(t)));

		updateEmptyState();
	}

	async function loadTasks() {
		try {
			const res = await fetch('/api/tasks');
			const data = await res.json();
			state = {
				active: data.active || [],
				archived: data.archived || [],
			};
			renderLists();
		} catch (e) {
			showToast('Failed to load tasks', 'error');
			console.error(e);
		}
	}

	async function openModal(taskId) {
		try {
			const res = await fetch(`/api/tasks/${taskId}`);
			if (!res.ok) {
				showToast('Task not found', 'error');
				return;
			}
			const task = await res.json();
			modalTaskId = task.id;
			modalTitle.textContent = task.title || '(untitled)';
			modalDescription.textContent = task.description || '';
			modalDeadline.textContent = task.deadline ? `Due ${formatDeadline(task.deadline)}` : 'No deadline';
			modalCreated.textContent = task.created_at ? `Created ${formatDate(task.created_at)}` : '';
			modalUpdated.textContent = task.updated_at ? `Updated ${formatDate(task.updated_at)}` : '';
			// Prefill edit form
			editForm.title.value = task.title || '';
			editForm.description.value = task.description || '';
			editForm.deadline.value = task.deadline ? formatForInput(task.deadline) : '';
			editForm.color.value = task.color || '#6366f1';

			archiveBtn.classList.toggle('hidden', !!task.archived);
			unarchiveBtn.classList.toggle('hidden', !task.archived);

			modalEl.classList.remove('hidden');
			modalEl.classList.add('flex');
		} catch (e) {
			showToast('Failed to open task', 'error');
			console.error(e);
		}
	}

	function closeModal() {
		modalEl.classList.add('hidden');
		modalEl.classList.remove('flex');
		modalTaskId = null;
	}

	function formatForInput(deadline) {
		try {
			const d = new Date(deadline);
			if (Number.isNaN(d.getTime())) return '';
			const pad = (n) => String(n).padStart(2, '0');
			return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
		} catch (e) {
			return '';
		}
	}

	// Tabs
	tabButtons.forEach(btn => {
		btn.addEventListener('click', () => {
			const tab = btn.dataset.tab;
			if (tab === currentTab) return;
			currentTab = tab;
			tabButtons.forEach(b => b.classList.remove('bg-slate-900', 'text-white', 'shadow'));
			btn.classList.add('bg-slate-900', 'text-white', 'shadow');
			const showActive = currentTab === 'active';
			activeListEl.classList.toggle('hidden', !showActive);
			archivedListEl.classList.toggle('hidden', showActive);
			updateEmptyState();
		});
	});

	// Add task
	addForm.addEventListener('submit', async (e) => {
		e.preventDefault();
		const formData = new FormData(addForm);
		const payload = Object.fromEntries(formData.entries());
		if (!payload.title || !payload.title.trim()) {
			showToast('Title is required', 'error');
			return;
		}
		setLoading(true);
		try {
			const res = await fetch('/api/tasks', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(payload)
			});
			if (!res.ok) {
				const err = await res.json().catch(() => ({}));
				throw new Error(err.error || 'Failed to create');
			}
			addForm.reset();
			showToast('Task created', 'success');
			await loadTasks();
		} catch (err) {
			showToast(err.message, 'error');
			console.error(err);
		} finally {
			setLoading(false);
		}
	});

	// Edit task
	editForm.addEventListener('submit', async (e) => {
		e.preventDefault();
		if (!modalTaskId) return;
		const formData = new FormData(editForm);
		const payload = Object.fromEntries(formData.entries());
		setLoading(true);
		try {
			const res = await fetch(`/api/tasks/${modalTaskId}`, {
				method: 'PUT',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(payload)
			});
			if (!res.ok) {
				const err = await res.json().catch(() => ({}));
				throw new Error(err.error || 'Failed to save');
			}
			showToast('Task updated', 'success');
			await loadTasks();
			await openModal(modalTaskId); // refresh modal content
		} catch (err) {
			showToast(err.message, 'error');
			console.error(err);
		} finally {
			setLoading(false);
		}
	});

	// Archive / Unarchive
	archiveBtn.addEventListener('click', async () => {
		if (!modalTaskId) return;
		setLoading(true);
		try {
			const res = await fetch(`/api/tasks/${modalTaskId}/archive`, { method: 'POST' });
			if (!res.ok) throw new Error('Failed to archive');
			showToast('Archived', 'success');
			await loadTasks();
			closeModal();
		} catch (err) {
			showToast(err.message, 'error');
		} finally {
			setLoading(false);
		}
	});

	unarchiveBtn.addEventListener('click', async () => {
		if (!modalTaskId) return;
		setLoading(true);
		try {
			const res = await fetch(`/api/tasks/${modalTaskId}/unarchive`, { method: 'POST' });
			if (!res.ok) throw new Error('Failed to unarchive');
			showToast('Unarchived', 'success');
			await loadTasks();
			closeModal();
		} catch (err) {
			showToast(err.message, 'error');
		} finally {
			setLoading(false);
		}
	});

	// Delete
	deleteBtn.addEventListener('click', async () => {
		if (!modalTaskId) return;
		if (!confirm('Delete this task?')) return;
		setLoading(true);
		try {
			const res = await fetch(`/api/tasks/${modalTaskId}`, { method: 'DELETE' });
			if (!res.ok) throw new Error('Failed to delete');
			showToast('Deleted', 'success');
			await loadTasks();
			closeModal();
		} catch (err) {
			showToast(err.message, 'error');
		} finally {
			setLoading(false);
		}
	});

	modalCloseBtn.addEventListener('click', closeModal);
	modalEl.addEventListener('click', (e) => {
		if (e.target === modalEl) closeModal();
	});

	// Drag and drop
	new Sortable(activeListEl, {
		animation: 150,
		handle: '.drag-handle',
		ghostClass: 'opacity-50',
		onEnd: async () => {
			const ids = Array.from(activeListEl.querySelectorAll('.task-card')).map(el => el.dataset.id);
			if (!ids.length) return;
			try {
				await fetch('/api/tasks/reorder', {
					method: 'POST',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify({ ids, archived: false })
				});
			} catch (e) {
				console.error(e);
				showToast('Failed to sync order', 'error');
			}
		}
	});

	// Initial load
	loadTasks();
});

// Simple fade animations via Tailwind-like custom CSS
const style = document.createElement('style');
style.innerHTML = `
@keyframes fade-in { from { opacity: 0; transform: translateY(4px);} to { opacity:1; transform: translateY(0);} }
@keyframes fade-out { from { opacity:1; transform: translateY(0);} to { opacity:0; transform: translateY(-4px);} }
.animate-fade-in { animation: fade-in 0.2s ease-out forwards; }
.animate-fade-out { animation: fade-out 0.2s ease-in forwards; }
`;
document.head.appendChild(style);
