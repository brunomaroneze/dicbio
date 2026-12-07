// corpus_digital/static/corpus_digital/js/corpus_sumario.js
// Lista suspensa de obras e sumário (árvore das divisões) da obra aberta.

document.addEventListener('DOMContentLoaded', function () {
    const seletor = document.getElementById('seletor-obra');
    if (seletor) {
        seletor.addEventListener('change', () => {
            if (seletor.value) window.location.href = seletor.value;
        });
    }

    const sumario = document.getElementById('sumario-obra');
    const textoContainer = document.getElementById('texto-obra-container');
    if (!sumario || !textoContainer) return;

    // Em telas largas rola o próprio sumário; no celular, a barra lateral inteira.
    const barraLateral = sumario.closest('.corpus-sidebar');
    function caixaQueRola() {
        return sumario.scrollHeight > sumario.clientHeight + 1 ? sumario : barraLateral;
    }
    const links = Array.from(sumario.querySelectorAll('a[href^="#"]'));
    // Seções na ordem do texto (a mesma dos links), com o link de cada uma.
    const secoes = links
        .map(link => ({ link, alvo: document.getElementById(link.hash.slice(1)) }))
        .filter(s => s.alvo);

    // Em telas largas o texto rola dentro da sua coluna; nas estreitas, a página inteira.
    function textoRolaSozinho() {
        return textoContainer.scrollHeight > textoContainer.clientHeight + 1 &&
            getComputedStyle(textoContainer).overflowY !== 'visible';
    }

    function rolarAte(alvo) {
        if (textoRolaSozinho()) {
            const topo = alvo.getBoundingClientRect().top -
                textoContainer.getBoundingClientRect().top + textoContainer.scrollTop - 8;
            textoContainer.scrollTo({ top: topo, behavior: 'smooth' });
        } else {
            alvo.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    }

    // Mantém o item visível na barra lateral sem rolar a página.
    function mostrarNoSumario(link) {
        const rolavel = caixaQueRola();
        if (!rolavel) return;
        const caixa = rolavel.getBoundingClientRect();
        const item = link.getBoundingClientRect();
        if (item.top < caixa.top || item.bottom > caixa.bottom) {
            rolavel.scrollTop += item.top - caixa.top - caixa.height / 3;
        }
    }

    let linkAtivo = null;
    function ativar(link) {
        if (link === linkAtivo) return;
        if (linkAtivo) linkAtivo.classList.remove('secao-ativa');
        linkAtivo = link;
        if (!link) return;
        link.classList.add('secao-ativa');
        for (let d = link.parentElement.closest('details'); d; d = d.parentElement.closest('details')) {
            // O próprio item só abre quando é clicado; os ancestrais, sempre.
            if (d.querySelector(':scope > summary') !== link.parentElement) d.open = true;
        }
        mostrarNoSumario(link);
    }

    links.forEach(link => {
        link.addEventListener('click', evento => {
            const alvo = document.getElementById(link.hash.slice(1));
            if (!alvo) return;
            evento.preventDefault();
            const detalhes = link.parentElement.tagName === 'SUMMARY' && link.parentElement.parentElement;
            if (detalhes) detalhes.open = true;
            history.replaceState(null, '', link.hash);
            ativar(link);
            segurar();
            rolarAte(alvo);
        });
    });

    // Seção atual: a última que começa acima de uma linha a 25% da área do texto.
    // Durante a rolagem pedida por um clique, vale a seção clicada.
    let rolagemPedida = null;
    function segurar() {
        clearTimeout(rolagemPedida);
        rolagemPedida = setTimeout(() => { rolagemPedida = null; }, 300);
    }

    function ativarSecaoVisivel() {
        const area = textoRolaSozinho()
            ? textoContainer.getBoundingClientRect()
            : { top: 0, height: window.innerHeight };
        const linha = area.top + area.height * 0.25;
        let atual = null;
        for (const s of secoes) {
            if (s.alvo.getBoundingClientRect().top > linha) break;
            atual = s;
        }
        ativar(atual && atual.link);
    }

    let quadroPedido = false;
    function aoRolar() {
        if (rolagemPedida !== null) { segurar(); return; }
        if (quadroPedido) return;
        quadroPedido = true;
        requestAnimationFrame(() => {
            quadroPedido = false;
            if (rolagemPedida === null) ativarSecaoVisivel();
        });
    }
    textoContainer.addEventListener('scroll', aoRolar);
    window.addEventListener('scroll', aoRolar);

    const inicial = links.find(l => l.hash === window.location.hash);
    if (inicial) ativar(inicial); else ativarSecaoVisivel();
});
