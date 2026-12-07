// corpus_digital/static/corpus_digital/js/corpus_destaque.js
// Vindo da busca (?q=...#ancora): realça o trecho encontrado e marca nele as ocorrências.

document.addEventListener('DOMContentLoaded', function () {
    const dado = document.getElementById('expressao-busca');
    const alvo = window.location.hash && document.getElementById(decodeURIComponent(window.location.hash.slice(1)));

    // "Voltar aos resultados" volta à mesma página de resultados, se veio dela.
    const voltar = document.getElementById('voltar-busca');
    if (voltar && document.referrer.includes('/corpus/busca/')) voltar.href = document.referrer;

    if (!dado || !alvo) return;
    alvo.classList.add('trecho-encontrado');

    // Minúsculas e sem acentos, um caractere por caractere, como no servidor
    // (busca.normalizar): as posições no texto normalizado valem para o original.
    const normalizar = c => c.toLowerCase().normalize('NFD')[0] || c;

    // Junta os textos do trecho (sem os marcadores de página) e guarda de que nó veio cada parte.
    const nos = [];
    const percurso = document.createTreeWalker(alvo, NodeFilter.SHOW_TEXT, {
        acceptNode: n => n.parentElement.closest('.page-break-indicator')
            ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT,
    });
    let texto = '';
    for (let n = percurso.nextNode(); n; n = percurso.nextNode()) {
        nos.push({ no: n, inicio: texto.length });
        texto += Array.from(n.data, normalizar).join('');
    }

    // Cada ocorrência pode atravessar nós (por exemplo, um termo marcado no meio da frase).
    const regex = new RegExp(JSON.parse(dado.textContent), 'gu');
    const trechos = []; // [nó, início, fim] dentro do nó
    for (const m of texto.matchAll(regex)) {
        if (!m[0]) continue;
        const fim = m.index + m[0].length;
        for (const { no, inicio } of nos) {
            const a = Math.max(m.index, inicio), b = Math.min(fim, inicio + no.data.length);
            if (a < b) trechos.push([no, a - inicio, b - inicio]);
        }
    }
    // Do fim para o começo, para não deslocar as posições ainda a marcar.
    for (const [no, a, b] of trechos.reverse()) {
        const meio = no.splitText(a);
        meio.splitText(b - a);
        const marca = document.createElement('mark');
        marca.className = 'ocorrencia-busca';
        meio.parentNode.replaceChild(marca, meio);
        marca.appendChild(meio);
    }

    // Rola o texto até o trecho (com um respiro acima); a imagem da página acompanha a rolagem.
    const container = document.getElementById('texto-obra-container');
    const rolaSozinho = container && container.scrollHeight > container.clientHeight + 1 &&
        getComputedStyle(container).overflowY !== 'visible';
    setTimeout(() => {
        if (rolaSozinho) {
            // O navegador, ao seguir a âncora, também rola a janela e esconde o cabeçalho do site.
            window.scrollTo(0, 0);
            container.scrollTop += alvo.getBoundingClientRect().top - container.getBoundingClientRect().top
                - container.clientHeight * 0.2;
        } else {
            alvo.scrollIntoView({ block: 'center' });
        }
    }, 150);
});
