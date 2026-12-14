(() => {
    const dialog = document.getElementById('delete-dialog');
    if (!dialog || typeof dialog.showModal !== 'function') return;

    const form = document.getElementById('delete-dialog-form');
    const name = document.getElementById('delete-dialog-name');
    const cancel = document.getElementById('delete-dialog-cancel');
    let trigger;

    document.querySelectorAll('[data-delete-specialty]').forEach(link => {
        link.addEventListener('click', event => {
            if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
            event.preventDefault();
            trigger = link;
            name.textContent = link.dataset.deleteSpecialty;
            form.action = link.href;
            dialog.showModal();
            cancel.focus();
        });
    });

    cancel.addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => {
        form.removeAttribute('action');
        if (trigger) trigger.focus();
    });
})();
