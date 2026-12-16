const tablist = document.querySelector('#views');
const tabs = [...tablist.querySelectorAll('button')];
tablist.setAttribute('role', 'tablist');
tablist.setAttribute('aria-label', 'Workspace views');
const panels = tabs.map(tab => {
  tab.setAttribute('role', 'tab');
  const panel = document.getElementById(tab.getAttribute('aria-controls'));
  panel.setAttribute('role', 'tabpanel');
  panel.setAttribute('aria-labelledby', tab.id);
  panel.tabIndex = 0;
  return panel;
});

function activate(index, focus = false) {
  tabs.forEach((tab, position) => {
    const selected = position === index;
    tab.setAttribute('aria-selected', String(selected));
    tab.tabIndex = selected ? 0 : -1;
    panels[position].hidden = !selected;
  });
  if (focus) tabs[index].focus();
}

tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => activate(index));
  tab.addEventListener('keydown', event => {
    const direction = getComputedStyle(tablist).direction === 'rtl' ? -1 : 1;
    const keys = {
      ArrowLeft: (index - direction + tabs.length) % tabs.length,
      ArrowRight: (index + direction + tabs.length) % tabs.length,
      Home: 0,
      End: tabs.length - 1,
    };
    if (!Object.hasOwn(keys, event.key)) return;
    event.preventDefault();
    activate(keys[event.key], true);
  });
});
activate(0);
tablist.hidden = false;

const dialog = document.querySelector('#review');
const trigger = document.querySelector('#open-review');
const approval = document.querySelector('#approval');
if (typeof dialog.showModal === 'function') {
  trigger.hidden = false;
  trigger.addEventListener('click', () => {
    dialog.returnValue = '';
    dialog.showModal();
  });
  dialog.addEventListener('close', () => {
    if (dialog.returnValue === 'approve') approval.textContent = 'Proof A approved and ready.';
  });
}
