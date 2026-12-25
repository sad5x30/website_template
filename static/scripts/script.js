(() => {
  const modalElements = {
    login: document.getElementById('login-modal'),
    register: document.getElementById('register-modal'),
    profile: document.getElementById('profile-modal'),
  };

  function openModal(name) {
    closeModal(false);
    const modal = modalElements[name];
    if (!modal) return;
    modal.setAttribute('aria-hidden', 'false');
    modal.classList.add('is-open');
    document.body.classList.add('overflow-hidden');
    window.setTimeout(() => modal.querySelector('input, button')?.focus(), 60);
  }

  function closeModal(restoreFocus = true) {
    Object.values(modalElements).forEach((modal) => {
      modal.classList.remove('is-open');
      modal.setAttribute('aria-hidden', 'true');
    });
    document.body.classList.remove('overflow-hidden');
    if (restoreFocus) document.querySelector('[data-open-modal], #open-profile')?.focus();
  }

  document.querySelectorAll('[data-open-modal]').forEach((button) => button.addEventListener('click', () => openModal(button.dataset.openModal)));
  document.querySelectorAll('[data-close-modal]').forEach((button) => button.addEventListener('click', () => closeModal()));
  document.querySelectorAll('[data-switch-modal]').forEach((button) => button.addEventListener('click', () => openModal(button.dataset.switchModal)));
  Object.values(modalElements).forEach((modal) => modal.addEventListener('click', (event) => { if (event.target === modal) closeModal(); }));
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && Object.values(modalElements).some((modal) => modal.classList.contains('is-open'))) closeModal();
  });

  function showMessage(form, message, type = 'error') {
    const element = form.querySelector('.form-message');
    element.textContent = message;
    element.className = `form-message rounded-xl px-4 py-3 text-sm ${type === 'success' ? 'border border-emerald-200 bg-emerald-50 text-emerald-800' : 'border border-rose-200 bg-rose-50 text-rose-700'}`;
  }

  async function submitForm(form, mode) {
    if (!form.reportValidity()) return;
    const values = new FormData(form);
    const email = String(values.get('email') || '').trim();
    const password = String(values.get('password') || '');
    if (mode === 'register' && password !== values.get('password_confirm')) {
      showMessage(form, 'Пароли не совпадают. Проверьте оба поля.');
      return;
    }
    const button = form.querySelector('.submit-button');
    const label = button.querySelector('.button-label');
    const spinner = button.querySelector('.spinner');
    const initialLabel = label.textContent;
    form.querySelector('.form-message').classList.add('hidden');
    button.disabled = true;
    label.textContent = mode === 'login' ? 'Входим…' : 'Создаем аккаунт…';
    spinner.classList.remove('hidden');
    try {
      if (mode === 'login') await authApi.login(email, password);
      else await authApi.register(email, password);
      form.reset();
      if (mode === 'register') {
        showMessage(form, 'Аккаунт создан. Теперь войдите с вашим email и паролем.', 'success');
      } else {
        closeModal(false);
        const message = document.getElementById('session-message');
        message.textContent = 'Вы успешно вошли. Сессия сохранена в защищенной cookie.';
        message.classList.remove('hidden');
      }
    } catch (error) {
      showMessage(form, error.message || 'Не удалось выполнить запрос. Попробуйте еще раз.');
    } finally {
      button.disabled = false;
      label.textContent = initialLabel;
      spinner.classList.add('hidden');
    }
  }

  document.getElementById('login-form').addEventListener('submit', (event) => {
    event.preventDefault();
    submitForm(event.currentTarget, 'login');
  });
  document.getElementById('register-form').addEventListener('submit', (event) => {
    event.preventDefault();
    submitForm(event.currentTarget, 'register');
  });

  document.querySelectorAll('[data-google-login]').forEach((button) => button.addEventListener('click', async () => {
    const label = button.querySelector('span');
    const initialLabel = label.textContent;
    const form = button.closest('.modal-panel').querySelector('form');
    button.disabled = true;
    label.textContent = 'Подключаем Google…';
    try {
      await authApi.googleAuthorize();
    } catch (error) {
      if (form) showMessage(form, error.message || 'Не удалось начать вход через Google.');
      button.disabled = false;
      label.textContent = initialLabel;
    }
  }));

  async function showProfile() {
    openModal('profile');
    const message = document.getElementById('profile-message');
    const data = document.getElementById('profile-data');
    const logoutButton = document.getElementById('logout-button');
    data.classList.add('hidden');
    logoutButton.classList.add('hidden');
    message.textContent = 'Загружаем профиль…';
    message.className = 'mt-5 rounded-xl bg-slate-50 px-4 py-3 text-sm text-slate-600';
    try {
      const user = await authApi.me();
      document.getElementById('profile-email').textContent = user.email || '—';
      document.getElementById('profile-username').textContent = user.username || user.name || '—';
      document.getElementById('profile-status').textContent = user.is_active === false ? 'Неактивен' : 'Активен';
      message.classList.add('hidden');
      data.classList.remove('hidden');
      logoutButton.classList.remove('hidden');
    } catch (error) {
      message.textContent = error.message || 'Не удалось загрузить профиль. Войдите в аккаунт.';
      message.className = 'mt-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700';
    }
  }
  document.getElementById('open-profile').addEventListener('click', showProfile);
  document.getElementById('logout-button').addEventListener('click', async (event) => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      await authApi.logout();
      closeModal(false);
      window.location.href = '/';
    } catch (error) {
      const message = document.getElementById('profile-message');
      message.textContent = error.message || 'Не удалось выйти из аккаунта.';
      message.className = 'mt-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700';
      button.disabled = false;
    }
  });

  if (new URLSearchParams(window.location.search).get('profile') === '1') showProfile();
})();

document.addEventListener("DOMContentLoaded", async () => {
  try {
    const response = await fetch("/auth/status");
    const data = await response.json();

    const loginBtn = document.querySelector('.btn-login'); // Замените на ваши селекторы
    const registerBtn = document.querySelector('.btn-register');
    const profileBtn = document.querySelector('.btn-profile');
    const welcomeText = document.querySelector('.welcome-text');

    if (data.authenticated) {
      if (loginBtn) loginBtn.style.display = 'none';
      if (registerBtn) registerBtn.style.display = 'none';
      if (profileBtn) profileBtn.style.display = 'block';
      if (welcomeText) welcomeText.textContent = `Добро пожаловать, ${data.email}!`;
    } else {
      if (loginBtn) loginBtn.style.display = 'block';
      if (registerBtn) registerBtn.style.display = 'block';
      if (profileBtn) profileBtn.style.display = 'none'; 
    }
  } catch (error) {
    console.error('Error fetching auth status:', error);
  }
});