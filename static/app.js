// Basic front-end logic for the Todo Dashboard

async function api(path, method='GET', body=null){
  const opts = {method, headers:{'Content-Type':'application/json'}}
  if (body) opts.body = JSON.stringify(body)
  const res = await fetch(path, opts)
  return res.ok ? res.json() : Promise.reject(await res.json())
}

function $(s) { return document.querySelector(s) }

function buildTaskNode(t){
  const el = document.createElement('div')
  el.className = 'task-item flex items-center gap-3 p-3 rounded-xl shadow-sm'
  el.dataset.id = t.id
  el.style.borderLeft = `6px solid ${t.color || '#60A5FA'}`
  el.innerHTML = `
    <div class='flex-grow'>
      <a href='/task/${t.id}' class='text-sm font-medium text-slate-900 hover:underline'>${t.name}</a>
      ${t.deadline ? `<div class='text-xs text-slate-500'>Due: ${t.deadline}</div>` : ''}
    </div>
    <div class='flex gap-2 items-center'>
      <button data-action='archive' class='text-xs px-3 py-1 rounded-md bg-emerald-100 hover:bg-emerald-200'>${t.archived ? 'Unarchive' : 'Archive'}</button>
      <button data-action='edit' class='text-xs px-3 py-1 rounded-md bg-yellow-100 hover:bg-yellow-200'>Edit</button>
      <button data-action='delete' class='text-xs px-3 py-1 rounded-md bg-rose-100 hover:bg-rose-200'>Delete</button>
    </div>`
  return el
}

async function refreshTasks(){
  const list = $('#tasks-list')
  list.innerHTML = ''
  const tasks = await api('/api/tasks')
  tasks.sort((a,b)=> (a.order||0)-(b.order||0))
  if (tasks.length===0) {
    list.innerHTML = `<div class='text-slate-500 italic'>No tasks yet, create one with the button above.</div>`
    return
  }
  for (const t of tasks){
    list.appendChild(buildTaskNode(t))
  }
  // attach handlers
  list.querySelectorAll('[data-action]').forEach(btn=>{
    btn.onclick = async (ev)=>{
      const action = ev.target.dataset.action
      const id = ev.target.closest('[data-id]').dataset.id
      if (action==='delete'){
        if (!confirm('Delete task?')) return
        await api(`/api/tasks/${id}`, 'DELETE')
        await refreshTasks()
      } else if (action==='archive'){
        const to = ev.target.textContent.trim() === 'Archive'
        await api(`/api/tasks/${id}`, 'PUT', {archived: to})
        await refreshTasks()
      } else if (action==='edit'){
        const tasks = await api('/api/tasks')
        const t = tasks.find(x=>x.id===id)
        if (!t) return
        $('#task-id').value = t.id
        $('#name').value = t.name
        $('#deadline').value = t.deadline || ''
        $('#color').value = t.color || '#60A5FA'
        $('#notes').value = t.notes || ''
      }
    }
  })
}

// Drag and drop using SortableJS
function initDrag(){
  const el = document.getElementById('tasks-list')
  if (!el) return
  Sortable.create(el, {
    animation: 150,
    onEnd: async ()=>{
      const ids = Array.from(el.children).map(n=>n.dataset.id)
      await api('/api/tasks/reorder', 'POST', {order: ids})
    }
  })
}

window.addEventListener('load', async ()=>{
  await refreshTasks()
  initDrag()
  $('#new-btn').onclick = ()=>{
    $('#task-id').value = ''
    $('#name').value = ''
    $('#deadline').value = ''
    $('#color').value = '#60A5FA'
    $('#notes').value = ''
  }
  $('#clear-btn').onclick = ()=>{ $('#new-btn').click() }
  $('#save-btn').onclick = async (ev)=>{
    ev.preventDefault()
    const id = $('#task-id').value
    const data = {
      name: $('#name').value.trim(),
      deadline: $('#deadline').value || null,
      color: $('#color').value,
      notes: $('#notes').value
    }
    if (!data.name){ alert('Name required'); return }
    if (id){
      await api(`/api/tasks/${id}`, 'PUT', data)
    } else {
      await api('/api/tasks', 'POST', data)
    }
    $('#new-btn').click()
    await refreshTasks()
  }
})
