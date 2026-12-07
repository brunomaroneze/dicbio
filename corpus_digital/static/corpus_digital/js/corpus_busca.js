// corpus_digital/static/corpus_digital/js/corpus_busca.js
// Página de busca: botões "todas" e "nenhuma" das obras.

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('[data-marcar]').forEach(botao => {
        botao.addEventListener('click', () => {
            const marcar = botao.dataset.marcar === '1';
            document.querySelectorAll('input[name="obra"]').forEach(c => { c.checked = marcar; });
        });
    });
});
