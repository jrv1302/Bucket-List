// ─── Theme Toggle ─────────────────────────────────────────────
const themeToggle = document.getElementById('themeToggle');
const themeIcon = document.getElementById('themeIcon');
const html = document.documentElement;

function setTheme(theme) {
  html.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  if (themeIcon) {
    themeIcon.className = theme === 'dark' ? 'bi bi-moon-stars-fill' : 'bi bi-sun-fill';
  }
}

// Init theme
const savedTheme = localStorage.getItem('theme') || 'dark';
setTheme(savedTheme);

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-theme');
    setTheme(current === 'dark' ? 'light' : 'dark');
  });
}

// ─── Auto-dismiss flash messages ─────────────────────────────
setTimeout(() => {
  document.querySelectorAll('.flash-toast').forEach(el => {
    el.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateX(40px)';
    setTimeout(() => el.remove(), 400);
  });
}, 4000);

// ─── Item Toggle (Checkbox) ───────────────────────────────────
document.querySelectorAll('.item-checkbox').forEach(btn => {
  btn.addEventListener('click', async function () {
    const itemId = this.dataset.itemId;
    const listId = this.dataset.listId;
    const card = this.closest('.item-card');

    try {
      const res = await fetch(`/list/${listId}/item/${itemId}/toggle`, { method: 'POST' });
      const data = await res.json();

      if (data.status === 'completed') {
        this.classList.add('checked');
        this.innerHTML = '<i class="bi bi-check-lg"></i>';
        card.classList.add('completed');
      } else {
        this.classList.remove('checked');
        this.innerHTML = '';
        card.classList.remove('completed');
      }

      // Update progress bar
      const progressBar = document.getElementById('progressBar');
      const progressText = document.getElementById('progressText');
      const progressCount = document.getElementById('progressCount');
      if (progressBar) progressBar.style.width = data.progress + '%';
      if (progressText) progressText.textContent = data.progress + '%';
      if (progressCount) progressCount.textContent = `${data.completed} / ${data.total} completed`;

      // Update status tag
      const statusTag = card.querySelector('.item-status-tag');
      if (statusTag) {
        statusTag.textContent = data.status === 'completed' ? 'Completed' : 'Pending';
        statusTag.className = 'meta-tag item-status-tag ' + (data.status === 'completed' ? 'status-completed' : 'status-pending');
      }
    } catch (err) {
      console.error('Toggle failed', err);
    }
  });
});

// ─── Delete Confirmation Modal ────────────────────────────────
const deleteModal = document.getElementById('deleteModal');
if (deleteModal) {
  deleteModal.addEventListener('show.bs.modal', function (e) {
    const btn = e.relatedTarget;
    const action = btn.dataset.action;
    const name = btn.dataset.name;
    document.getElementById('deleteItemName').textContent = name;
    document.getElementById('deleteForm').action = action;
  });
}

// ─── Color Swatch Picker ──────────────────────────────────────
const swatches = document.querySelectorAll('.color-swatch');
const colorInput = document.getElementById('colorInput');

swatches.forEach(swatch => {
  swatch.addEventListener('click', function () {
    swatches.forEach(s => s.classList.remove('selected'));
    this.classList.add('selected');
    if (colorInput) colorInput.value = this.dataset.color;
  });
});

// Mark initial selected swatch
if (colorInput) {
  const currentColor = colorInput.value;
  swatches.forEach(s => {
    if (s.dataset.color === currentColor) s.classList.add('selected');
  });
}

// ─── Animate cards on load ────────────────────────────────────
const cards = document.querySelectorAll('.bl-card, .item-card, .stat-card');
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry, i) => {
    if (entry.isIntersecting) {
      setTimeout(() => {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }, i * 60);
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.05 });

cards.forEach(card => {
  card.style.opacity = '0';
  card.style.transform = 'translateY(16px)';
  card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
  observer.observe(card);
});