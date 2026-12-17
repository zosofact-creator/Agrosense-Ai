/**
 * AgroSense AI — service worker registration
 *
 * Registered with a relative scope so the app works from a subpath
 * (GitHub Pages project sites) as well as from the domain root.
 */

export function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) return;
  if (location.protocol === 'file:') return; // SW is not available from file://

  const register = () => {
    // pages/*.html sit one level down; index.html is at the root.
    const inPages = location.pathname.includes('/pages/');
    const swUrl = inPages ? '../sw.js' : './sw.js';
    const scope = inPages ? '../' : './';

    let reloadingForUpdate = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => {
      if (reloadingForUpdate) return;
      reloadingForUpdate = true;
      // Only reload automatically on splash (index.html); never interrupt active user forms/chats
      const p = (location.pathname || '').split('/').pop() || 'index.html';
      if (p === 'index.html' || p === '') {
        if (sessionStorage.getItem('agro_sw_updated_once') !== '1') {
          sessionStorage.setItem('agro_sw_updated_once', '1');
          window.location.reload();
        }
      }
    });

    navigator.serviceWorker.register(swUrl, { scope, updateViaCache: 'none' }).then((reg) => {
      reg?.update?.().catch(() => {});
    }).catch((err) => {
      console.warn('[sw] registration failed:', err.message);
    });
  };

  if (document.readyState === 'complete') {
    register();
  } else {
    window.addEventListener('load', register, { once: true });
  }
}

/** Online/offline banner. Returns an unsubscribe function. */
export function watchConnection(onChange) {
  const emit = () => onChange(navigator.onLine);
  window.addEventListener('online', emit);
  window.addEventListener('offline', emit);
  emit();
  return () => {
    window.removeEventListener('online', emit);
    window.removeEventListener('offline', emit);
  };
}
