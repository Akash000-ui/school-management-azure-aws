(function () {
  const toggle = document.querySelector('[data-menu-toggle]');
  const sidebar = document.querySelector('#app-sidebar');
  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      const isOpen = sidebar.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(isOpen));
    });
  }
  document.querySelectorAll('.flash button').forEach(function (button) {
    button.addEventListener('click', function () { button.closest('.flash').remove(); });
  });

  const pendingSearch = document.querySelector('[data-pending-search]');
  const pendingRows = Array.from(document.querySelectorAll('[data-pending-list] .pending-row'));
  if (pendingSearch && pendingRows.length) {
    const pendingEmpty = document.querySelector('[data-pending-empty]');
    pendingSearch.addEventListener('input', function () {
      const query = pendingSearch.value.trim().toLowerCase();
      let visibleRows = 0;
      pendingRows.forEach(function (row) {
        const matches = !query || row.dataset.studentName.includes(query);
        row.hidden = !matches;
        if (matches) visibleRows += 1;
      });
      if (pendingEmpty) pendingEmpty.hidden = visibleRows !== 0;
    });
  }

  if (document.querySelector('[data-dashboard]')) {
    document.querySelectorAll('.search-box, .notification-button').forEach(function (control) {
      control.classList.add('dashboard-control-muted');
      control.setAttribute('aria-hidden', 'true');
    });
    document.querySelectorAll('.sidebar-nav .nav-item[href="#"], .sidebar-bottom .nav-item[href="#"]').forEach(function (control) {
      control.remove();
    });
  }
})();
