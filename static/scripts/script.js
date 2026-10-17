    const modalElements = {
      login: document.getElementById('login-modal'),
      register: document.getElementById('register-modal')
    };

    function openModal(name) {
      closeModal(false);
      const modal = modalElements[name];
      modal.setAttribute('aria-hidden', 'false');
      modal.classList.add('is-open');
      document.body.classList.add('overflow-hidden');
      const firstInput = modal.querySelector('input');
      window.setTimeout(() => firstInput.focus(), 60);
    }

    function closeModal(restoreFocus = true) {
      Object.values(modalElements).forEach((modal) => {
        modal.classList.remove('is-open');
        modal.setAttribute('aria-hidden', 'true');
      });
      document.body.classList.remove('overflow-hidden');
      if (restoreFocus) document.querySelector('[data-open-modal]')?.focus();
    }

    document.querySelectorAll('[data-open-modal]').forEach((button) => {
      button.addEventListener('click', () => openModal(button.dataset.openModal));
    });
    document.querySelectorAll('[data-close-modal]').forEach((button) => {
      button.addEventListener('click', () => closeModal());
    });
    document.querySelectorAll('[data-switch-modal]').forEach((button) => {
      button.addEventListener('click', () => openModal(button.dataset.switchModal));
    });
    Object.values(modalElements).forEach((modal) => {
      modal.addEventListener('click', (event) => { if (event.target === modal) closeModal(); });
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && Object.values(modalElements).some((modal) => modal.classList.contains('is-open'))) closeModal();
    });

    function showMessage(form, message, type = 'error') {
      const element = form.querySelector('.form-message');
      element.textContent = message;
      element.className = `form-message rounded-xl px-4 py-3 text-sm ${type === 'success' ? 'border border-emerald-200 bg-emerald-50 text-emerald-800' : 'border border-rose-200 bg-rose-50 text-rose-700'}`;
    }

    function formatApiError(payload, status, mode) {
      if (status === 400 && mode === 'login') return 'Неверный email или пароль.';
      if (status === 400 && mode === 'register') return 'Этот email уже зарегистрирован.';
      if (status === 422) {
        if (Array.isArray(payload.detail)) return payload.detail.map((item) => item.msg).join(' ');
        return typeof payload.detail === 'string' ? payload.detail : 'Проверьте правильность введенных данных.';
      }
      return typeof payload.detail === 'string' ? payload.detail : 'Не удалось выполнить запрос. Попробуйте еще раз.';
    }

    async function submitRequest(form, mode) {
      const submitButton = form.querySelector('.submit-button');
      const label = form.querySelector('.button-label');
      const spinner = form.querySelector('.spinner');
      const originalLabel = label.textContent;
      const values = new FormData(form);
      const email = String(values.get('email') || '').trim();
      const password = String(values.get('password') || '');
      const messageElement = form.querySelector('.form-message');
      messageElement.classList.add('hidden');

      if (!form.reportValidity()) return;
      if (mode === 'register' && password !== values.get('password_confirm')) {
        showMessage(form, 'Пароли не совпадают. Проверьте оба поля.');
        return;
      }

      submitButton.disabled = true;
      label.textContent = mode === 'login' ? 'Входим…' : 'Создаем аккаунт…';
      spinner.classList.remove('hidden');

      try {
        const requestOptions = { method: 'POST', credentials: 'include', headers: {} };
        if (mode === 'login') {
          requestOptions.headers['Content-Type'] = 'application/x-www-form-urlencoded';
          requestOptions.body = new URLSearchParams({ username: email, password });
        } else {
          requestOptions.headers['Content-Type'] = 'application/json';
          requestOptions.body = JSON.stringify({ email, password });
        }

        const response = await fetch(`/auth/${mode}`, requestOptions);
        const payload = response.status === 204 ? {} : await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(formatApiError(payload, response.status, mode));

        if (mode === 'register') {
          form.reset();
          showMessage(form, 'Аккаунт создан. Теперь войдите с вашим email и паролем.', 'success');
          return;
        }

        form.reset();
        closeModal(false);
        const sessionMessage = document.getElementById('session-message');
        sessionMessage.textContent = 'Вы успешно вошли. Сессия сохранена в защищенной cookie.';
        sessionMessage.classList.remove('hidden');
      } catch (error) {
        showMessage(form, error.message || 'Не удалось выполнить запрос. Попробуйте еще раз.');
      } finally {
        submitButton.disabled = false;
        label.textContent = originalLabel;
        spinner.classList.add('hidden');
      }
    }

    document.getElementById('login-form').addEventListener('submit', (event) => {
      event.preventDefault();
      submitRequest(event.currentTarget, 'login');
    });
    document.getElementById('register-form').addEventListener('submit', (event) => {
      event.preventDefault();
      submitRequest(event.currentTarget, 'register');
    });
