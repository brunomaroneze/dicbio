// corpus_digital/static/corpus_digital/js/corpus_busca_obra.js
// Busca na obra aberta: resultados na barra lateral, numa aba ao lado do sumário.

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('form-busca-obra');
    const painel = document.getElementById('resultados-obra');
    if (!form || !painel) return;

    const campo = form.querySelector('input[name="q"]');
    const caixaAtual = form.querySelector('input[name="atual"]');
    const parametros = consulta => (caixaAtual && caixaAtual.checked ? { q: consulta, atual: '1' } : { q: consulta });
    const abas = document.getElementById('abas-laterais');
    const tituloSumario = document.getElementById('titulo-sumario');
    const resumo = painel.querySelector('.resumo-busca');
    const lista = painel.querySelector('ol');
    const linkCorpus = document.getElementById('link-busca-corpus');
    const destaque = window.corpusDestaque;
    let padrao = null;

    // --- Abas: Sumário | Resultados ---
    function mostrarPainel(id) {
        abas.querySelectorAll('[data-painel]').forEach(aba => {
            const ativo = aba.dataset.painel === id;
            aba.setAttribute('aria-selected', ativo);
            const alvo = document.getElementById(aba.dataset.painel);
            if (alvo) alvo.hidden = !ativo;
        });
    }
    abas.querySelectorAll('[data-painel]').forEach(aba => {
        if (!document.getElementById(aba.dataset.painel)) aba.hidden = true; // obra sem sumário
        aba.addEventListener('click', () => mostrarPainel(aba.dataset.painel));
    });
    function abrirResultados() {
        abas.hidden = false;
        if (tituloSumario) tituloSumario.hidden = true;
        mostrarPainel('resultados-obra');
    }

    // --- Ir a um trecho ---
    let itemAtivo = null;
    function irPara(ancora, item, suave) {
        const alvo = document.getElementById(ancora);
        if (!alvo) return false;
        destaque.marcar(alvo, padrao);
        destaque.rolarAte(alvo, suave);
        if (itemAtivo) itemAtivo.classList.remove('ativo');
        itemAtivo = item || lista.querySelector(`a[data-ancora="${CSS.escape(ancora)}"]`);
        if (itemAtivo) itemAtivo.classList.add('ativo');
        return true;
    }

    function endereco(consulta, ancora) {
        const url = new URL(window.location.href);
        url.searchParams.delete('atual');
        for (const [nome, valor] of Object.entries(parametros(consulta))) url.searchParams.set(nome, valor);
        url.hash = ancora || '';
        return url.pathname + url.search + url.hash;
    }

    // --- Busca ---
    async function buscar(consulta) {
        abrirResultados();
        resumo.textContent = 'Buscando…';
        lista.innerHTML = '';
        let dados;
        try {
            const resposta = await fetch(`${form.dataset.endereco}?${new URLSearchParams(parametros(consulta))}`);
            dados = await resposta.json();
        } catch (erro) {
            resumo.textContent = 'Não foi possível fazer a busca.';
            return;
        }
        if (dados.erro) {
            resumo.textContent = dados.erro;
            return;
        }
        padrao = dados.padrao;
        if (linkCorpus) linkCorpus.href = dados.busca_completa;

        if (!dados.trechos) {
            resumo.textContent = 'Nenhum resultado nesta obra.';
        } else {
            const s = n => (n === 1 ? '' : 's');
            resumo.textContent = `${dados.ocorrencias} ocorrência${s(dados.ocorrencias)} em ` +
                `${dados.trechos} trecho${s(dados.trechos)}` +
                (dados.resultados.length < dados.trechos
                    ? `; aqui, os ${dados.resultados.length} primeiros.` : '.');
        }
        for (const r of dados.resultados) {
            const li = document.createElement('li');
            const a = document.createElement('a');
            a.href = endereco(consulta, r.ancora);
            a.dataset.ancora = r.ancora;
            const pagina = document.createElement('span');
            pagina.className = 'pagina-resultado';
            pagina.textContent = r.pagina === 'folha de rosto' ? 'folha de rosto' : (r.pagina ? `p. ${r.pagina}` : '');
            const texto = document.createElement('span');
            texto.innerHTML = r.recorte; // já escapado no servidor, com <mark>
            a.append(pagina, ' ', texto);
            a.addEventListener('click', evento => {
                evento.preventDefault();
                history.replaceState(null, '', a.href);
                irPara(r.ancora, a, true);
            });
            li.appendChild(a);
            lista.appendChild(li);
        }
        history.replaceState(null, '', endereco(consulta, window.location.hash.slice(1)));
    }

    // Mudar a opção refaz a busca já feita.
    if (caixaAtual) {
        caixaAtual.addEventListener('change', () => {
            if (!painel.hidden && campo.value.trim()) buscar(campo.value.trim());
        });
    }

    form.addEventListener('submit', evento => {
        evento.preventDefault();
        const consulta = campo.value.trim();
        if (consulta) buscar(consulta);
    });

    // --- Vindo da busca geral (?q=...#ancora) ---
    const consultaInicial = new URLSearchParams(window.location.search).get('q');
    const padraoInicial = JSON.parse(document.getElementById('expressao-busca')?.textContent || 'null');
    if (consultaInicial) {
        padrao = padraoInicial;
        const voltar = document.getElementById('voltar-busca');
        if (voltar && document.referrer && new URL(document.referrer).pathname === new URL(voltar.href).pathname) {
            voltar.href = document.referrer;
            voltar.hidden = false;
        }
        const ancora = decodeURIComponent(window.location.hash.slice(1));
        if (ancora) setTimeout(() => irPara(ancora, null, false), 150);
        buscar(consultaInicial).then(() => {
            if (ancora) irPara(ancora, null, false);
        });
    }
});
