// ── UTILS ────────────────────────────────────────────────────
const page = document.body.dataset.page;

function fmt(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}
function today() { return new Date().toISOString().split('T')[0]; }
function addDays(dateStr, days) {
  const d = new Date(dateStr); d.setDate(d.getDate() + days);
  return d.toISOString().split('T')[0];
}

// ── TOAST ────────────────────────────────────────────────────
function toast(msg, icon = '✅') {
  const t = document.getElementById('toast');
  t.innerHTML = `<span>${icon}</span> ${msg}`;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 3200);
}

// ── ALERT ────────────────────────────────────────────────────
function showAlert(msg, type = 'success') {
  const el = document.getElementById('alert-box');
  if (!el) return;
  el.className = `alert alert-${type} show`;
  el.innerHTML = (type === 'success' ? '✅' : '❌') + ' ' + msg;
  setTimeout(() => el.classList.remove('show'), 4000);
}

// ── MODAL ────────────────────────────────────────────────────
function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }
document.querySelectorAll('.modal-overlay').forEach(el => {
  el.addEventListener('click', e => { if (e.target === el) el.classList.remove('open'); });
});

// ── API HELPER ───────────────────────────────────────────────
async function api(url, method = 'GET', body = null) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(url, opts);
  return res.json();
}

// ── STATUS BADGE ─────────────────────────────────────────────
function statusBadge(status) {
  const map = { Borrowed: 'blue', Returned: 'green', Overdue: 'red' };
  return `<span class="badge badge-${map[status]||'blue'}">${status}</span>`;
}

// ════════════════════════════════════════════════════════════
//  DASHBOARD
// ════════════════════════════════════════════════════════════
if (page === 'dashboard') {
  async function loadDashboard() {
    const d = await api('/api/dashboard');
    document.getElementById('stat-books').textContent = d.total_books;
    document.getElementById('stat-members').textContent = d.total_members;
    document.getElementById('stat-loans').textContent = d.active_loans;
    document.getElementById('stat-overdue').textContent = d.overdue;

    document.getElementById('dash-active').innerHTML = d.active_list.length
      ? d.active_list.map(r => `<tr class="${r.status==='Overdue'?'overdue-row':''}">
          <td>${r.member}</td><td>${r.title}</td><td>${fmt(r.due_date)}</td>
          <td>${statusBadge(r.status)}</td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="4">No active loans</td></tr>`;

    document.getElementById('dash-overdue').innerHTML = d.overdue_list.length
      ? d.overdue_list.map(r => `<tr class="overdue-row">
          <td>${r.member}</td><td>${r.title}</td>
          <td><span class="badge badge-red">${r.days_late}d late</span></td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="3">No overdue books 🎉</td></tr>`;

    document.getElementById('dash-returned').innerHTML = d.returned_list.length
      ? d.returned_list.map(r => `<tr><td>${r.member}</td><td>${r.title}</td><td>${fmt(r.return_date)}</td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="3">No returns yet</td></tr>`;

    document.getElementById('dash-inventory').innerHTML = d.inventory
      .map(b => `<tr><td>${b.title}</td>
        <td><span class="avail-dot ${b.available_copies>0?'yes':'no'}"></span>${b.available_copies}</td>
        <td>${b.total_copies}</td></tr>`).join('');
  }
  loadDashboard();
}

// ════════════════════════════════════════════════════════════
//  BOOKS
// ════════════════════════════════════════════════════════════
if (page === 'books') {
  async function loadBooks() {
    const q = document.getElementById('book-filter').value;
    const genre = document.getElementById('genre-filter').value;
    const books = await api(`/api/books?q=${encodeURIComponent(q)}&genre=${encodeURIComponent(genre)}`);
    const tbody = document.getElementById('books-table');
    tbody.innerHTML = books.length ? books.map(b => `<tr>
      <td class="mono">${b.isbn}</td>
      <td><strong>${b.title}</strong></td>
      <td>${b.author}</td>
      <td><span class="badge badge-blue">${b.genre}</span></td>
      <td><span class="avail-dot ${b.available_copies>0?'yes':'no'}"></span>${b.available_copies}</td>
      <td>${b.total_copies}</td>
      <td>
        <button class="btn btn-danger btn-sm" onclick="deleteBook('${b.isbn}')">🗑 Delete</button>
      </td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="7">No books found</td></tr>`;
  }

  async function addBook() {
    const data = {
      isbn: document.getElementById('book-isbn').value.trim(),
      title: document.getElementById('book-title').value.trim(),
      author: document.getElementById('book-author').value.trim(),
      genre: document.getElementById('book-genre').value,
      total_copies: parseInt(document.getElementById('book-qty').value) || 0
    };
    if (!data.isbn || !data.title || !data.author || data.total_copies < 1) {
      toast('Please fill all fields', '⚠️'); return;
    }
    const res = await api('/api/books', 'POST', data);
    if (res.success) {
      closeModal('modal-add-book');
      ['book-isbn','book-title','book-author','book-qty'].forEach(id => document.getElementById(id).value = '');
      toast(res.message); loadBooks();
    } else { toast(res.message, '❌'); }
  }

  async function deleteBook(isbn) {
    if (!confirm('Delete this book?')) return;
    const res = await api(`/api/books/${isbn}`, 'DELETE');
    res.success ? (toast(res.message), loadBooks()) : toast(res.message, '❌');
  }

  loadBooks();
}

// ════════════════════════════════════════════════════════════
//  MEMBERS
// ════════════════════════════════════════════════════════════
if (page === 'members') {
  async function loadMembers() {
    const q = document.getElementById('member-filter').value;
    const members = await api(`/api/members?q=${encodeURIComponent(q)}`);
    const tbody = document.getElementById('members-table');
    tbody.innerHTML = members.length ? members.map(m => `<tr>
      <td class="mono">${m.member_id}</td>
      <td><strong>${m.name}</strong></td>
      <td>${m.email}</td>
      <td>${m.phone || '—'}</td>
      <td>${m.active_loans > 0
        ? `<span class="badge badge-blue">${m.active_loans} active</span>`
        : `<span class="badge badge-green">None</span>`}</td>
      <td>
        <a href="/loans?member=${encodeURIComponent(m.name)}" class="btn btn-ghost btn-sm">📋 History</a>
        <button class="btn btn-danger btn-sm" onclick="deleteMember('${m.member_id}')">🗑</button>
      </td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="6">No members found</td></tr>`;
  }

  async function addMember() {
    const data = {
      name: document.getElementById('member-name').value.trim(),
      email: document.getElementById('member-email').value.trim(),
      phone: document.getElementById('member-phone').value.trim()
    };
    if (!data.name || !data.email) { toast('Please fill name and email', '⚠️'); return; }
    const res = await api('/api/members', 'POST', data);
    if (res.success) {
      closeModal('modal-add-member');
      ['member-name','member-email','member-phone'].forEach(id => document.getElementById(id).value = '');
      toast(res.message); loadMembers();
    } else { toast(res.message, '❌'); }
  }

  async function deleteMember(id) {
    if (!confirm('Remove this member?')) return;
    const res = await api(`/api/members/${id}`, 'DELETE');
    res.success ? (toast(res.message), loadMembers()) : toast(res.message, '❌');
  }

  loadMembers();
}

// ════════════════════════════════════════════════════════════
//  SEARCH
// ════════════════════════════════════════════════════════════
if (page === 'search') {
  const params = new URLSearchParams(window.location.search);
  if (params.get('q')) document.getElementById('search-q').value = params.get('q');

  async function loadSearch() {
    const q = document.getElementById('search-q').value;
    const genre = document.getElementById('search-genre').value;
    const avail = document.getElementById('search-avail').value;
    const books = await api(`/api/search?q=${encodeURIComponent(q)}&genre=${encodeURIComponent(genre)}&avail=${avail}`);
    document.getElementById('search-count').textContent = `${books.length} result${books.length !== 1 ? 's' : ''} found`;
    const t = q.toLowerCase();
    const hl = str => t ? str.replace(new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'), m => `<span class="hl">${m}</span>`) : str;
    document.getElementById('search-table').innerHTML = books.length
      ? books.map(b => `<tr>
          <td class="mono">${hl(b.isbn)}</td>
          <td><strong>${hl(b.title)}</strong></td>
          <td>${hl(b.author)}</td>
          <td><span class="badge badge-blue">${b.genre}</span></td>
          <td>
            <span class="avail-dot ${b.available_copies>0?'yes':'no'}"></span>
            ${b.available_copies > 0
              ? `<span class="badge badge-green">${b.available_copies} Available</span>`
              : `<span class="badge badge-red">Unavailable</span>`}
          </td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="5">No books match your search</td></tr>`;
  }
  loadSearch();
}

// ════════════════════════════════════════════════════════════
//  BORROW
// ════════════════════════════════════════════════════════════
if (page === 'borrow') {
  async function loadBorrowForm() {
    const t = today();
    document.getElementById('borrow-date').value = t;
    document.getElementById('borrow-due').value = addDays(t, 14);
    const data = await api('/api/form-data');
    document.getElementById('borrow-member').innerHTML =
      '<option value="">— Choose Member —</option>' +
      data.members.map(m => `<option value="${m.member_id}">${m.member_id} — ${m.name}</option>`).join('');
    document.getElementById('borrow-book').innerHTML =
      '<option value="">— Choose Book —</option>' +
      data.books.map(b => `<option value="${b.isbn}">${b.title} (${b.available_copies} avail.)</option>`).join('');
  }

  async function loadActiveLoans() {
    const loans = await api('/api/loans/active');
    document.getElementById('active-loans-table').innerHTML = loans.length
      ? loans.map(l => `<tr class="${l.status==='Overdue'?'overdue-row':''}">
          <td class="mono">${l.loan_id}</td>
          <td>${l.member_name}</td>
          <td>${l.book_title}</td>
          <td>${fmt(l.borrow_date)}</td>
          <td>${fmt(l.due_date)}</td>
          <td>${statusBadge(l.status)}</td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="6">No active loans</td></tr>`;
  }

  async function issueLoan() {
    const member_id = document.getElementById('borrow-member').value;
    const isbn = document.getElementById('borrow-book').value;
    if (!member_id) { showAlert('Please select a member.', 'error'); return; }
    if (!isbn) { showAlert('Please select a book.', 'error'); return; }
    const res = await api('/api/borrow', 'POST', { member_id, isbn });
    if (res.success) {
      showAlert(res.message, 'success');
      toast(`📤 ${res.message}`);
      loadBorrowForm();
      loadActiveLoans();
    } else { showAlert(res.message, 'error'); }
  }
  window.issueLoan = issueLoan;

  loadBorrowForm();
  loadActiveLoans();
}

// ════════════════════════════════════════════════════════════
//  RETURN
// ════════════════════════════════════════════════════════════
if (page === 'return') {
  async function loadReturnTable() {
    const q = document.getElementById('return-filter').value;
    const loans = await api(`/api/loans/active?q=${encodeURIComponent(q)}`);
    document.getElementById('return-table').innerHTML = loans.length
      ? loans.map(l => `<tr class="${l.status==='Overdue'?'overdue-row':''}">
          <td class="mono">${l.loan_id}</td>
          <td>${l.member_name}</td>
          <td>${l.book_title}</td>
          <td>${fmt(l.borrow_date)}</td>
          <td>${fmt(l.due_date)}</td>
          <td>${statusBadge(l.status)}</td>
          <td><button class="btn btn-success btn-sm" onclick="returnBook(${l.loan_id})">📥 Return</button></td>
        </tr>`).join('')
      : `<tr class="empty-row"><td colspan="7">No active loans</td></tr>`;
  }

  async function returnBook(loanId) {
    const res = await api(`/api/return/${loanId}`, 'POST');
    if (res.success) {
      showAlert(res.message, 'success');
      toast(`📥 ${res.message}`);
      loadReturnTable();
    } else { showAlert(res.message, 'error'); }
  }
  window.returnBook = returnBook;

  loadReturnTable();
}

// ════════════════════════════════════════════════════════════
//  LOAN HISTORY
// ════════════════════════════════════════════════════════════
if (page === 'loans') {
  const params = new URLSearchParams(window.location.search);
  if (params.get('member')) document.getElementById('loans-filter').value = params.get('member');

  async function loadLoans() {
    const q = document.getElementById('loans-filter').value;
    const status = document.getElementById('loans-status').value;
    const loans = await api(`/api/loans?q=${encodeURIComponent(q)}&status=${encodeURIComponent(status)}`);
    document.getElementById('loans-table').innerHTML = loans.length
      ? loans.map(l => `<tr class="${l.status==='Overdue'?'overdue-row':''}">
          <td class="mono">${l.loan_id}</td>
          <td>${l.member_name}</td>
          <td>${l.book_title}</td>
          <td>${fmt(l.borrow_date)}</td>
          <td>${fmt(l.due_date)}</td>
          <td>${fmt(l.return_date)}</td>
          <td>${statusBadge(l.status)}</td></tr>`).join('')
      : `<tr class="empty-row"><td colspan="7">No loans found</td></tr>`;
  }
  loadLoans();
}
