// corpus_digital/static/corpus_digital/js/corpus_destaque.js
// Realce de um trecho encontrado pela busca e das ocorrências dentro dele.
// Usado por corpus_busca_obra.js (window.corpusDestaque).

(function () {
    // Minúsculas e sem acentos, um caractere por caractere, como no servidor
    // (busca.normalizar): as posições no texto normalizado valem para o original.
    const normalizar = c => c.toLowerCase().normalize('NFD')[0] || c;

    function limpar() {
        document.querySelectorAll('.trecho-encontrado').forEach(el => el.classList.remove('trecho-encontrado'));
        document.querySelectorAll('mark.ocorrencia-busca').forEach(marca => {
            const pai = marca.parentNode;
            while (marca.firstChild) pai.insertBefore(marca.firstChild, marca);
            pai.removeChild(marca);
            pai.normalize();
        });
    }

    function marcar(alvo, padrao) {
        limpar();
        alvo.classList.add('trecho-encontrado');
        if (!padrao) return;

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
        const pedacos = []; // [nó, início, fim] dentro do nó
        for (const m of texto.matchAll(new RegExp(padrao, 'gu'))) {
            if (!m[0]) continue;
            const fim = m.index + m[0].length;
            for (const { no, inicio } of nos) {
                const a = Math.max(m.index, inicio), b = Math.min(fim, inicio + no.data.length);
                if (a < b) pedacos.push([no, a - inicio, b - inicio]);
            }
        }
        // Do fim para o começo, para não deslocar as posições ainda a marcar.
        for (const [no, a, b] of pedacos.reverse()) {
            const meio = no.splitText(a);
            meio.splitText(b - a);
            const marca = document.createElement('mark');
            marca.className = 'ocorrencia-busca';
            meio.parentNode.replaceChild(marca, meio);
            marca.appendChild(meio);
        }
    }

    // Rola o texto até o trecho, com um respiro acima; a imagem da página acompanha a rolagem.
    function rolarAte(alvo, suave) {
        const container = document.getElementById('texto-obra-container');
        const rolaSozinho = container && container.scrollHeight > container.clientHeight + 1 &&
            getComputedStyle(container).overflowY !== 'visible';
        if (rolaSozinho) {
            // O navegador, ao seguir uma âncora, também rola a janela e esconde o cabeçalho do site.
            if (!suave) window.scrollTo(0, 0);
            const topo = container.scrollTop + alvo.getBoundingClientRect().top
                - container.getBoundingClientRect().top - container.clientHeight * 0.2;
            container.scrollTo({ top: topo, behavior: suave ? 'smooth' : 'auto' });
        } else {
            alvo.scrollIntoView({ block: 'center', behavior: suave ? 'smooth' : 'auto' });
        }
    }

    window.corpusDestaque = { marcar, limpar, rolarAte };
})();
