/**
 * AgroSense AI — bottom sheets, dialogs and prompts
 *
 * Built on the existing `.modal-overlay` / `.modal` / `.modal-handle` styles in
 * styles.css. Adds what those styles cannot: focus trapping, Escape/backdrop
 * dismissal, scroll locking and a promise-based API so callers can `await` an answer.
 * This replaces every `alert()` and `confirm()` in the prototype.
 */

import { t } from '../core/i18n.js';

let openCount = 0;

/**
 * Open a sheet.
 *
 * @param {object} opts
 *   title      heading text (plain string)
 *   body       HTML string for the content area
 *   actions    [{ label, kind: 'primary'|'secondary'|'danger'|'ghost', value, close }]
 *   dismissible backdrop / Escape / handle close (default true)
 *   onMount    (sheetEl, close) => void — wire up controls inside `body`
 * @returns {Promise<any>} the chosen action's `value`, or null when dismissed.
 */
export function sheet({
  title = '',
  body = '',
  actions = [],
  dismissible = true,
  onMount = null,
  size = 'auto',
} = {}) {
  return new Promise((resolve) => {
    const previouslyFocused = document.activeElement;

    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
      <div class="modal sheet-${size}" role="dialog" aria-modal="true"${title ? ' aria-label=""' : ''}>
        ${dismissible ? '<div class="modal-handle" aria-hidden="true"></div>' : ''}
        ${title ? '<h3 class="sheet-title"></h3>' : ''}
        <div class="sheet-body"></div>
        ${actions.length ? '<div class="sheet-actions"></div>' : ''}
      </div>`;

    const modal = overlay.querySelector('.modal');
    if (title) {
      modal.querySelector('.sheet-title').textContent = title;
      modal.setAttribute('aria-label', title);
    }
    modal.querySelector('.sheet-body').innerHTML = body;

    let settled = false;
    const close = (value = null) => {
      if (settled) return;
      settled = true;
      overlay.classList.remove('active');
      document.removeEventListener('keydown', onKey, true);
      openCount = Math.max(0, openCount - 1);
      if (!openCount) document.body.classList.remove('sheet-open');
      setTimeout(() => {
        overlay.remove();
        if (previouslyFocused?.focus) previouslyFocused.focus();
      }, 240); // matches --transition-spring
      resolve(value);
    };

    if (actions.length) {
      const row = modal.querySelector('.sheet-actions');
      actions.forEach((action) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `btn-${action.kind || 'secondary'}${actions.length > 2 ? '' : ' btn-full'}`;
        btn.textContent = action.label;
        btn.addEventListener('click', async () => {
          if (typeof action.onClick === 'function') {
            const keepOpen = await action.onClick(modal, close);
            if (keepOpen === false) return;
          }
          if (action.close === false) return;
          close(action.value ?? action.label);
        });
        row.appendChild(btn);
      });
    }

    // Focus trap: Tab cycles inside the sheet, Escape dismisses.
    const onKey = (event) => {
      if (event.key === 'Escape' && dismissible) {
        event.preventDefault();
        close(null);
        return;
      }
      if (event.key !== 'Tab') return;
      const focusable = [...modal.querySelectorAll(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])',
      )].filter((el) => !el.disabled && el.offsetParent !== null);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };

    if (dismissible) {
      overlay.addEventListener('click', (event) => {
        if (event.target === overlay) close(null);
      });
      overlay.querySelector('.modal-handle')?.addEventListener('click', () => close(null));
    }

    document.body.appendChild(overlay);
    openCount++;
    document.body.classList.add('sheet-open');
    document.addEventListener('keydown', onKey, true);

    // One frame so the CSS transition has a starting state to animate from.
    requestAnimationFrame(() => {
      overlay.classList.add('active');
      if (typeof onMount === 'function') onMount(modal, close);
      const target = modal.querySelector('[autofocus]')
        || modal.querySelector('input, select, textarea')
        || modal.querySelector('.sheet-actions button')
        || modal;
      target.focus?.();
    });
  });
}

/** Replacement for `confirm()`. Resolves true/false. */
export async function confirmSheet({
  title,
  body = '',
  confirmLabel = null,
  cancelLabel = null,
  danger = false,
} = {}) {
  const value = await sheet({
    title,
    body: body ? `<p class="sheet-text">${body}</p>` : '',
    actions: [
      { label: cancelLabel || t('common.cancel'), kind: 'ghost', value: false },
      { label: confirmLabel || t('common.confirm'), kind: danger ? 'danger' : 'primary', value: true },
    ],
  });
  return value === true;
}

/** Replacement for `alert()`. */
export function alertSheet({ title, body = '', kind = 'info', okLabel = null } = {}) {
  const icon = { success: '✅', warning: '⚠️', danger: '⛔', info: 'ℹ️' }[kind] || 'ℹ️';
  return sheet({
    title,
    body: `<div class="sheet-icon" aria-hidden="true">${icon}</div>${body ? `<p class="sheet-text">${body}</p>` : ''}`,
    actions: [{ label: okLabel || t('common.ok'), kind: 'primary', value: true }],
  });
}

/**
 * Replacement for `prompt()`. Resolves the trimmed string, or null on cancel.
 * `validate` returns an error message string (shown inline) or null when valid.
 */
export function promptSheet({
  title,
  label = '',
  value = '',
  placeholder = '',
  type = 'text',
  hint = '',
  inputMode = null,
  validate = null,
  confirmLabel = null,
} = {}) {
  return sheet({
    title,
    body: `
      <div class="form-group">
        ${label ? `<label class="form-label" for="sheetInput">${label}</label>` : ''}
        <input class="form-input" id="sheetInput" type="${type}"${inputMode ? ` inputmode="${inputMode}"` : ''}
               placeholder="${escapeAttr(placeholder)}" value="${escapeAttr(value)}" autofocus>
        ${hint ? `<p class="form-hint">${hint}</p>` : ''}
        <p class="form-error" id="sheetInputError" role="alert" hidden></p>
      </div>`,
    actions: [
      { label: t('common.cancel'), kind: 'ghost', value: null },
      {
        label: confirmLabel || t('common.save'),
        kind: 'primary',
        onClick: (modal, close) => {
          const input = modal.querySelector('#sheetInput');
          const errorEl = modal.querySelector('#sheetInputError');
          const raw = input.value.trim();
          const error = validate ? validate(raw) : null;
          if (error) {
            errorEl.textContent = error;
            errorEl.hidden = false;
            input.focus();
            return false; // keep the sheet open
          }
          close(raw);
          return false;
        },
      },
    ],
    onMount: (modal, close) => {
      modal.querySelector('#sheetInput')?.addEventListener('keydown', (event) => {
        if (event.key !== 'Enter') return;
        event.preventDefault();
        modal.querySelectorAll('.sheet-actions button')[1]?.click();
      });
      void close;
    },
  });
}

/**
 * A list of choices. Resolves the chosen option's `value`, or null.
 * options: [{ label, sublabel, icon, value, badge }]
 */
export function chooseSheet({ title, options = [], selected = null } = {}) {
  const rows = options.map((opt, i) => `
    <button type="button" class="choice-row${opt.value === selected ? ' selected' : ''}" data-index="${i}">
      ${opt.icon ? `<span class="choice-icon" aria-hidden="true">${opt.icon}</span>` : ''}
      <span class="choice-text">
        <span class="choice-label">${escapeHtml(opt.label)}</span>
        ${opt.sublabel ? `<span class="choice-sub">${escapeHtml(opt.sublabel)}</span>` : ''}
      </span>
      ${opt.badge ? `<span class="badge-green">${escapeHtml(opt.badge)}</span>` : ''}
      ${opt.value === selected ? '<span class="choice-check" aria-hidden="true">✓</span>' : ''}
    </button>`).join('');

  return sheet({
    title,
    body: `<div class="choice-list" role="listbox">${rows}</div>`,
    onMount: (modal, close) => {
      modal.querySelectorAll('.choice-row').forEach((row) => {
        row.addEventListener('click', () => close(options[Number(row.dataset.index)].value));
      });
    },
  });
}

function escapeAttr(str) {
  return String(str ?? '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
