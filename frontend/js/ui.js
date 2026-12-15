export function showMessage(container, message, type = 'error') {
  clearMessage(container);
  const div = document.createElement('div');
  div.className = `message message-${type}`;
  div.textContent = message;
  container.insertBefore(div, container.firstChild);
}

export function clearMessage(container) {
  const msg = container.querySelector('.message');
  if (msg) msg.remove();
}

export function showLoading(container) {
  container.innerHTML = '<div class="loading">Loading...</div>';
}

export function showEmpty(container, title, description) {
  container.innerHTML = `
    <div class="empty-state">
      <h2>${title}</h2>
      <p>${description}</p>
    </div>
  `;
}

export function showError(container, message = 'Something went wrong') {
  const state = document.createElement('div');
  state.className = 'empty-state';
  state.setAttribute('role', 'alert');
  const heading = document.createElement('h2');
  heading.textContent = 'Error';
  const detail = document.createElement('p');
  detail.textContent = message;
  state.append(heading, detail);
  container.replaceChildren(state);
}

export function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

export function clearErrors(form) {
  form.querySelectorAll('.form-error').forEach(el => el.remove());
  form.querySelectorAll('input, textarea, select').forEach(el => {
    el.style.borderColor = '';
  });
}

export function showFieldError(input, message) {
  input.style.borderColor = '#DC2626';
  const error = document.createElement('div');
  error.className = 'form-error';
  error.textContent = message;
  input.parentNode.appendChild(error);
}

export function setButtonLoading(button, loading) {
  if (loading) {
    button.disabled = true;
    button.dataset.originalText = button.textContent;
    button.textContent = 'Loading...';
  } else {
    button.disabled = false;
    button.textContent = button.dataset.originalText || 'Submit';
  }
}
