(() => {
    const input = document.getElementById('specialty-search');
    const cards = [...document.querySelectorAll('[data-specialty]')];
    if (!input || !cards.length) return;
    document.getElementById('search-box').hidden = false;
    const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('fr').trim();
    const filter = () => {
        const query = normalize(input.value);
        let visible = 0;
        cards.forEach(card => {
            card.hidden = !normalize(card.dataset.specialty).includes(query);
            if (!card.hidden) visible++;
        });
        document.getElementById('no-results').hidden = visible !== 0;
        document.getElementById('results-note').textContent = `${visible} spécialité${visible === 1 ? '' : 's'} ${query ? 'trouvée' + (visible === 1 ? '' : 's') : 'dans votre répertoire'}`;
    };
    input.addEventListener('input', filter);
    document.getElementById('clear-search').addEventListener('click', () => {
        input.value = '';
        filter();
        input.focus();
    });
})();
