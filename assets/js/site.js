// Highlight the current section in the "On this page" list
const tocLinks = [...document.querySelectorAll('.sidebar-toc a')];
const tocSections = tocLinks.map(a => document.getElementById(a.hash.slice(1)));

function updateToc() {
  let current = 0;
  tocSections.forEach((s, i) => {
    if (s.getBoundingClientRect().top <= 120) current = i;
  });
  if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) {
    current = tocSections.length - 1;
  }
  tocLinks.forEach((a, i) => a.classList.toggle('active', i === current));
}
window.addEventListener('scroll', updateToc, { passive: true });
updateToc();

// Side drawer on small screens
const menuBtn = document.getElementById('mobileMenuBtn');
const sidebar = document.getElementById('docSidebar');
const backdrop = document.getElementById('sidebarBackdrop');

function setMenu(open) {
  sidebar.classList.toggle('open', open);
  backdrop.classList.toggle('open', open);
  document.body.style.overflow = open ? 'hidden' : '';
}
menuBtn.addEventListener('click', () => setMenu(!sidebar.classList.contains('open')));
document.getElementById('sidebarCloseBtn').addEventListener('click', () => setMenu(false));
backdrop.addEventListener('click', () => setMenu(false));
sidebar.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
