"""Marca com <s> as frases ainda não marcadas dos <p>, <note> e <sense> do <text>.

O XML é tratado como texto: o script só insere <s> e </s>, sem reformatar nada,
e confere ao final que o texto visível do arquivo não mudou. Os <s> novos ficam
sem xml:id (atribuído depois, quando a marcação for conferida).

A segmentação é por regras, pensadas para a ortografia antiga:
- a frase termina em . ? ou ! (seguidos, se houver, de aspas ou parêntese de
  fechamento), quando a frase seguinte começa por maiúscula;
- não termina depois de abreviatura (lista ABREVIATURAS) nem de inicial (G. Bauh.);
- remissões soltas depois do ponto (Est. 4., V. 2., (3.), Gryllus.) ficam na frase anterior;
- um limite que cairia dentro de um elemento (<foreign>, <term>, <hi>...) é ignorado;
- números de parágrafo no início (5, 2º, II., N. B., Fig. 15.) ficam fora do <s>,
  como nas frases já marcadas;
- uma nota logo depois do fim da frase fica dentro dela; <pb/> e <lb/> entre
  duas frases ficam fora;
- as frases já marcadas não mudam; o que estiver fora delas é segmentado.

Uso, na raiz do projeto:
    python scripts/marcar_sentencas.py                # simula e mostra o resumo
    python scripts/marcar_sentencas.py --gravar       # grava os XML
    python scripts/marcar_sentencas.py --obra diciovandelli --amostra 20
"""
import argparse
import html
import re
import sys
from collections import Counter
from pathlib import Path

OBRAS = Path(__file__).resolve().parent.parent / 'corpus_digital' / 'obras'
TOKEN = re.compile(r'<!--.*?-->|<\?.*?\?>|<!\[CDATA\[.*?\]\]>|<[^>]+>|[^<]+', re.S)
NOME = re.compile(r'</?\s*([\w:.-]+)')
CARACTERE = re.compile(r'&[^;\s]+;|.', re.S)

BLOCOS = {'p', 'note', 'sense', 'quote'}
# Filhos que dividem o bloco em trechos segmentados à parte (como os <s> já existentes):
# o TEI não aceita <cit>, <xr> nem <usg> dentro de <s> (abonações, remissões "Vid. X" e
# rótulos "Termo de Medico" do Bluteau); as frases os contornam e eles ficam fora delas.
DIVISORES = {'cit', 'xr', 'usg'}
# Filhos que impedem a segmentação do próprio bloco (os blocos internos são tratados à parte).
ESTRUTURAIS = {'p', 'list', 'sense', 'table', 'lg', 'div', 'figure', 'floatingText', 'quote',
               'cit', 'sp', 'entry', 'form', 'def', 'ab', 'head'}
MARCOS = {'pb', 'lb', 'cb', 'milestone', 'anchor', 'fw'}
# Abreviaturas próprias de uma obra (não entram na lista geral).
ABREVIATURAS_OBRA = {
    'bluteau01': {'Vid', 'vid'},  # incluir os demais volumes do Bluteau
}

ABREVIATURAS = set('''
Sr Srs Snr Snrs Sra Dr Drs D Dª V VV Exc Exa Exm Excia Ill Illm Illmo Rev Revm S SS Sto Sta
Fig fig Figg figg Est est Estamp Tab tab Tom tom T Tit tit p pag pág pp P Pag cap Cap caps
art Art arts vej Vej v ver Ver ex Ex exc c cc Linn Lin Linneo Bauh Phil Bot Lond Par fol Gen
gen Sp sp spec Spec Pl pl Obs obs Ed ed edit vol Vol liv Liv Lib lib n N num Num nº Mr Mrs
M Mm Mme Mons Mr St etc Prov prov Cent cent Ord ord Class class Cl cl var Var Syn syn it id
Id ib ibid Ibid op cit Op Hist hist Nat nat Med med Anat anat Inst inst Mem mem Acad acad
Transact Trans Philos Diss diss Tourn Juss Hall Haller Boerh Vaill Mill Scop Jacq Willd
Lam Gaertn Murr Retz Thunb Pers Desf Lour Brot Vand Vandell Comm comm Not not Obs
Amst Amstel Anatom Dissert Exper Exot Famil Fragm Francof Goet Goett Holm Malp Malpig Petrop
Vindob Venet Bonon Oxon Sect sect Dec Botan Argent Basil Util Polyg Jap Lips Vien Amaen Ludov
Stirp Hift Dic Meth Genes Horat Tuscul Æneid Fr Exp Ib Ant Bat Sec aph col lin musc recept
trat vg xig AA DD Estamp quæst Nat
'''.split())
PREFIXO = re.compile(r'\s*(?:(?:N\.\s*B\.|Fig\.\s*\d+\.?|[IVXLC]+\.|\d+\s*[ºª°]?\.?|\d+\))\s+)+')
FECHO = '"\'”’»)]'
ABERTURA = '"\'“‘«(['


class No:
    __slots__ = ('nome', 'ini', 'fim_abre', 'ini_fecha', 'fim', 'filhos', 'pai')

    def __init__(self, nome, ini, fim_abre, pai):
        self.nome, self.ini, self.fim_abre, self.pai = nome, ini, fim_abre, pai
        self.ini_fecha = self.fim = fim_abre
        self.filhos = []  # (texto, ini, fim) ou No


def arvore(xml):
    m = re.search(r'<text[\s>]', xml)
    raiz = No('#raiz', 0, 0, None)
    atual = raiz
    for t in TOKEN.finditer(xml, m.start()):
        s = t.group()
        if s.startswith(('<!--', '<?', '<![')):
            continue
        if not s.startswith('<'):
            atual.filhos.append((s, t.start(), t.end()))
            continue
        nome = NOME.match(s).group(1).split(':')[-1]
        if s.startswith('</'):
            atual.ini_fecha, atual.fim = t.start(), t.end()
            atual = atual.pai
            if nome == 'text':
                break
            continue
        no = No(nome, t.start(), t.end(), atual)
        atual.filhos.append(no)
        if not s.endswith('/>'):
            atual = no
    return raiz


def visivel(no):
    """Texto visível de um elemento em linha, sem as notas."""
    partes = []
    for f in no.filhos:
        if isinstance(f, No):
            if f.nome != 'note':
                partes.append(visivel(f))
        else:
            partes.append(html.unescape(f[0]))
    return ''.join(partes)


class Segmentador:
    def __init__(self, abreviaturas):
        self.abreviaturas = abreviaturas
        self.estatistica = Counter()
        self.amostras = []

    def eh_abreviatura(self, antes):
        m = re.search(r'(&?)([^\W\d_]+)$', antes)
        if not m:
            return False
        palavra = m.group(2)
        if m.group(1) and palavra == 'c':  # &c. pode encerrar a frase
            return False
        return (len(palavra) == 1 or palavra in self.abreviaturas
                or palavra.isupper() and palavra.capitalize() in self.abreviaturas)

    def limites(self, v):
        """Posições em v onde começa uma frase nova (depois do espaço)."""
        for m in re.finditer(r'[.?!][' + re.escape(FECHO) + r']*(\s+)(?=[' + re.escape(ABERTURA) + r']?[^\W\d_])', v):
            seguinte = v[m.end()]
            if seguinte in ABERTURA:
                seguinte = v[m.end() + 1] if m.end() + 1 < len(v) else ''
            if not seguinte.isupper():
                continue
            ponto = m.start()
            if v[ponto] == '.' and self.eh_abreviatura(v[:ponto]):
                continue
            yield m.start(1), m.end()

    def segmentar(self, itens, insercoes):
        """itens: filhos de um bloco entre frases já marcadas (texto ou No)."""
        # Texto visível com o dono de cada caractere: (i, pos_ini, pos_fim) do texto bruto
        # ou (i, None, None) quando vem de um elemento em linha.
        v, dono = [], []
        for i, item in enumerate(itens):
            if isinstance(item, No):
                if item.nome in MARCOS or item.nome == 'note':
                    continue
                for c in visivel(item):
                    v.append(c)
                    dono.append((i, None, None))
            else:
                texto, ini, _ = item
                for k in CARACTERE.finditer(texto):
                    g = k.group()
                    c = html.unescape(g) if g.startswith('&') else g
                    v.append(c[:1] if c else ' ')
                    dono.append((i, ini + k.start(), ini + k.end()))
        v = ''.join(c if not c.isspace() else ' ' for c in v)
        if not v.strip():
            return
        inicio = PREFIXO.match(v)
        inicio = inicio.end() if inicio and inicio.end() < len(v.rstrip()) else 0
        while inicio < len(v) and v[inicio] == ' ':
            inicio += 1
        # Prefixo dentro de elemento: não se separa.
        if inicio and dono[inicio - 1][1] is None:
            inicio = 0
            while v[inicio] == ' ':
                inicio += 1
        # Pontuação que fecha o que veio antes do divisor ("(<usg>…</usg>) He, quando…") fica fora.
        while inicio < len(v) and (v[inicio] in FECHO + '.,;:' or v[inicio] == ' '):
            inicio += 1
        if inicio >= len(v.rstrip()):
            return
        cortes = [inicio]
        for fim_frase, ini_prox in self.limites(v):
            if ini_prox <= inicio:
                continue
            ultimo = fim_frase - 1
            if dono[ultimo][1] is None and dono[ultimo][0] == dono[ini_prox][0]:
                self.estatistica['limites dentro de elemento (ignorados)'] += 1
                continue
            cortes.append(ini_prox)
        fim_total = len(v.rstrip())
        frases = []
        for a, b in zip(cortes, cortes[1:] + [None]):
            ult = (b if b is not None else fim_total) - 1
            while v[ult] == ' ':
                ult -= 1
            # Remissão solta (Est. 4., V. 2., (3.), Gryllus.) fica na frase anterior.
            # Também referência feita só de abreviaturas e números (Mart. lib. 9. cap. 15.).
            if frases and not re.search(r'[a-zà-ÿ]{3}', v[a:ult + 1].replace('Est', '').replace('Fig', '')) \
                    or frases and re.fullmatch(r'[A-Z][^\W\d_]+\.', v[a:ult + 1]) \
                    or frases and re.fullmatch(r'(?:[^\W\d_]{1,8}\.|\d+[.,]?)(?:\s+(?:[^\W\d_]{1,8}\.|\d+[.,]?))*',
                                               v[a:ult + 1]):
                frases[-1] = (frases[-1][0], ult)
                self.estatistica['remissões juntadas à frase anterior'] += 1
                continue
            frases.append((a, ult))
        frases = [(a, u) for a, u in frases if re.search(r'[^\W\d_]', v[a:u + 1])]
        for a, ult in frases:
            i_a, pa, _ = dono[a]
            pos_abre = pa if pa is not None else itens[i_a].ini
            i_u, _, pu = dono[ult]
            if pu is not None:
                pos_fecha = pu
                # Caractere de texto: só o próprio item pode ser seguido de nota imediata.
                prox = i_u + 1
            else:
                pos_fecha = itens[i_u].fim
                prox = i_u + 1
            # Notas logo depois do fim da frase (só espaço entre elas) ficam dentro.
            resto_texto = itens[i_u][0][pu - itens[i_u][1]:] if pu is not None else ''
            if not resto_texto.strip():
                j = prox
                while j < len(itens):
                    it = itens[j]
                    if isinstance(it, No) and it.nome == 'note':
                        pos_fecha = it.fim
                    elif isinstance(it, No) or it[0].strip():
                        break
                    j += 1
            insercoes.append((pos_abre, '<s>'))
            insercoes.append((pos_fecha, '</s>'))
            self.estatistica['frases'] += 1
            if len(self.amostras) < 100000:
                self.amostras.append(v[a:ult + 1])

    def bloco(self, no, insercoes):
        filhos_el = [f for f in no.filhos if isinstance(f, No)]
        if any(f.nome in ESTRUTURAIS and f.nome not in DIVISORES for f in filhos_el):
            self.estatistica[f'{no.nome} com filhos estruturais (só os internos)'] += 1
            return
        # Divide o conteúdo pelos <s> já existentes.
        trecho = []
        for f in no.filhos + [None]:
            if f is None or (isinstance(f, No) and (f.nome == 's' or f.nome in DIVISORES)):
                self.segmentar(trecho, insercoes)
                trecho = []
            else:
                trecho.append(f)


def percorrer(no, seg, insercoes, dentro_de_bloco=False):
    for f in no.filhos:
        if not isinstance(f, No):
            continue
        if f.nome in BLOCOS:
            seg.estatistica[f.nome] += 1
            seg.bloco(f, insercoes)
        percorrer(f, seg, insercoes)


def texto_visivel(xml):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', xml)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gravar', action='store_true')
    ap.add_argument('--obra', action='append')
    ap.add_argument('--amostra', type=int, default=0)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    arquivos = sorted(OBRAS.glob('*.xml'))
    textos = {a.stem: a.read_text(encoding='utf-8') for a in arquivos}
    abrev = ABREVIATURAS
    for stem, xml in textos.items():
        if args.obra and stem not in args.obra:
            continue
        seg = Segmentador(abrev | ABREVIATURAS_OBRA.get(stem, set()))
        insercoes = []
        percorrer(arvore(xml), seg, insercoes)
        # Monta o resultado de uma vez (inserir uma a uma é lento em arquivos grandes).
        partes, cursor = [], 0
        for pos, tag in sorted(insercoes, key=lambda x: (x[0], x[1] == '<s>')):
            partes += [xml[cursor:pos], tag]
            cursor = pos
        novo = ''.join(partes) + xml[cursor:]
        assert texto_visivel(novo) == texto_visivel(xml), stem
        e = seg.estatistica
        print(f"{stem}: {e['frases']} frases novas | p {e['p']}, note {e['note']}, sense {e['sense']} | "
              + ', '.join(f'{k}: {n}' for k, n in e.items() if k not in ('frases', 'p', 'note', 'sense')))
        if args.amostra:
            import random
            random.seed(0)
            for a in random.sample(seg.amostras, min(args.amostra, len(seg.amostras))):
                print('   ⟨', ' '.join(a.split())[:220], '⟩')
        if args.gravar and insercoes:
            (OBRAS / f'{stem}.xml').write_text(novo, encoding='utf-8')


if __name__ == '__main__':
    main()
