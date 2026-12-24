// Settings row offering to install JongClub as an app: the browser's own
// install dialog where it offers one, or the Add to Home Screen steps on iPhone
// and iPad. Shows nothing where installing is not possible (the Artifact
// preview, file://) or the app is already installed.

import { h } from '../ui/dom';
import { installState, onInstallChange, promptInstall } from './register';
import '../ui/accessibility.css';
import { tr } from '../i18n';

/** The row Settings showed last: each opening of Settings builds a new one, so the last one stops listening then. */
let stopLast: (() => void) | null = null;

export function installField(): HTMLElement {
  stopLast?.();
  const row = h('div', { class: 'field install-field' });
  let off = () => {};
  const render = () => {
    // Settings was closed: stop listening for this row (a row inside a removed Settings
    // still has its parent, so check whether it is on the page at all).
    if (!row.isConnected && row.dataset.drawn) return stop();
    row.dataset.drawn = '1';
    const state = installState();
    row.hidden = state === 'none' || state === 'installed';
    row.replaceChildren();
    if (row.hidden) return;
    row.append(h('span', {}, tr('Install app')));
    if (state === 'prompt') {
      row.append(
        h(
          'div',
          { class: 'install-row' },
          h('button', { type: 'button', class: 'btn sm', onclick: () => void promptInstall() }, tr('Install JongClub')),
          h('small', {}, tr('Opens full screen from your home screen or dock, and plays against AI offline.')),
        ),
      );
    } else {
      row.append(h('div', { class: 'install-row' }, h('small', {}, tr('In Safari, tap Share, then Add to Home Screen. JongClub then opens full screen and plays against AI offline.'))));
    }
  };
  const stop = () => {
    off();
    if (stopLast === stop) stopLast = null;
  };
  off = onInstallChange(render);
  stopLast = stop;
  render();
  return row;
}
