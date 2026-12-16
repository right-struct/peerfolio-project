import { api, setToken, isLoggedIn } from './api.js';

const themeKey = 'peerfolio-theme';
const applyTheme = () => {
  const theme = localStorage.getItem(themeKey) || 'light';
  document.documentElement.dataset.theme = theme;
  document.querySelectorAll('.logo img').forEach(img => {
    img.src = theme === 'dark' ? '/assets/nightLogoPeefolio.png' : '/assets/logo.png';
  });
};
applyTheme();

const header = document.querySelector('.header-content');
if (header) {
  let nav = header.querySelector('.nav');
  if (!nav) { nav = document.createElement('nav'); nav.className = 'nav'; header.append(nav); }
  nav.setAttribute('aria-label', 'Main navigation');
  const link = (text, href) => { const a=document.createElement('a'); a.textContent=text; a.href=href; return a; };
  const button = (text, fn) => { const b=document.createElement('button'); b.type='button'; b.className='btn btn-secondary btn-small'; b.textContent=text; b.addEventListener('click',fn); return b; };
  const currentPage = () => {
    const path = location.pathname.replace(/\/$/, '') || '/';
    return path === '/' || path.endsWith('/index.html') ? '/' : path.split('/').pop();
  };
  const draw = (me, admin) => {
    nav.replaceChildren(link('Explore','/'));
    if (me) {
      nav.append(link('Create Project','/project-form.html'),link('My Projects','/my-projects.html'),link('Profile','/profile.html'));
      if(admin) nav.append(link('Admin Panel','/admin.html'));
      nav.append(button('Log out',()=>{setToken(null);location.href='/'}));
    } else nav.append(link('Log in','/login.html'),link('Register','/register.html'));
    nav.append(button(document.documentElement.dataset.theme==='dark'?'Light theme':'Dark theme',()=>{}));
    nav.lastElementChild.onclick=()=>{const value=document.documentElement.dataset.theme==='dark'?'light':'dark';localStorage.setItem(themeKey,value);applyTheme();nav.lastElementChild.textContent=value==='dark'?'Light theme':'Dark theme';};
    const active = currentPage();
    for (const item of nav.querySelectorAll('a')) {
      const target = new URL(item.href).pathname.replace(/\/$/, '') || '/';
      const page = target === '/' || target.endsWith('/index.html') ? '/' : target.split('/').pop();
      if (page === active) { item.classList.add('active'); item.setAttribute('aria-current','page'); }
    }
    nav.dataset.ready = 'true';
  };
  const hasSession = isLoggedIn();
  draw(hasSession ? { pending: true } : null,false);
  if(hasSession) {
    api.get('/auth/me').then(async me=>{let admin=false;try{await api.get('/admin/stats');admin=true}catch(e){if(e.status===401)throw e;}draw(me,admin);}).catch(e=>{if(e.status===401){setToken(null);draw(null,false);}});
  }
}
