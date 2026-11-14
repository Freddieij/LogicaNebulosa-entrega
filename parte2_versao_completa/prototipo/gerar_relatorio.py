"""Gera o relatório em PDF a partir de resultados/resultados.json.

Uso:  python experimentos.py   (gera resultados e figuras)
      python gerar_relatorio.py (gera o PDF)
"""
import json
import subprocess
from datetime import date
from pathlib import Path

AQUI = Path(__file__).parent
RES = AQUI / "resultados"
PDF = AQUI.parent / "Relatorio_Prototipo_Fuzzy.pdf"
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

NOMES_TIPO = {"praia": "praia", "serra": "serra", "natureza": "natureza", "cidade": "cidade"}
NOMES_ATIV = {"trilha": "trilha", "mergulho": "mergulho", "barco": "passeio de barco",
              "radical": "esporte radical", "noturna": "vida noturna"}
NOMES_ESTILO = {"economico": "econômico", "moderado": "moderado", "luxo": "luxo"}
NOMES_PASSEIO = {"sozinho": "sozinho", "casal": "casal", "familia": "família", "amigos": "amigos"}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def reais(x):
    return "R$ " + f"{x:,.0f}".replace(",", ".")


CSS = """
@page { size: A4; margin: 14mm 15mm 14mm 15mm; }
:root { --navy:#0F1B2D; --azul:#38BDF8; --tinta:#1F2933; --suave:#52606D; --linha:#E4E7EB;
        --fundo:#F5F7FA; --m1:#E07A5F; --m2:#E9A23B; --m3:#7B8CDE; --m4:#2A9D8F; --alerta:#D62828; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", "Inter", Arial, sans-serif; color: var(--tinta); font-size: 10.5pt;
       line-height: 1.45; margin: 0; background: #fff; }
h1, h2, h3 { margin: 0; color: var(--navy); line-height: 1.15; }
h2 { font-size: 19pt; margin-bottom: 4px; }
h3 { font-size: 12pt; margin: 14px 0 6px; }
p { margin: 6px 0; }
.pagina { page-break-after: always; }
.pagina:last-child { page-break-after: auto; }
.tag { font-size: 8pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--azul); }
.lead { font-size: 11.5pt; color: var(--suave); margin: 4px 0 12px; }

/* capa */
.capa { background: var(--navy); color: #fff; border-radius: 14px; padding: 34px 32px 28px; }
.capa h1 { color: #fff; font-size: 28pt; margin: 8px 0 10px; }
.capa .sub { color: #CBD5E1; font-size: 12pt; }
.capa .barra { width: 56px; height: 4px; background: var(--azul); margin: 20px 0 14px; }
.capa .nomes { color: #E2E8F0; font-size: 10pt; }
.numeros { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 16px 0; }
.numero { background: var(--fundo); border-radius: 10px; padding: 12px 12px 10px; }
.numero b { display: block; font-size: 18pt; white-space: nowrap; color: var(--navy); line-height: 1.1; }
.numero span { font-size: 8.5pt; color: var(--suave); }
.frase { border-left: 4px solid var(--azul); padding: 6px 12px; background: var(--fundo); border-radius: 0 8px 8px 0; }

.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 10px 0; }
.card { border: 1px solid var(--linha); border-radius: 10px; padding: 12px; }
.card .letra { display: inline-block; background: var(--navy); color: #fff; border-radius: 6px; font-weight: 700;
               font-size: 9pt; padding: 1px 7px; margin-bottom: 6px; }
.card h4 { margin: 0 0 4px; font-size: 11pt; color: var(--navy); }
.card p { font-size: 9.5pt; margin: 0; color: var(--suave); }

figure { margin: 8px 0; }
figure img { width: 100%; display: block; }
figcaption { font-size: 8.5pt; color: var(--suave); margin-top: 3px; }
.duas { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }

ul.pontos { margin: 6px 0; padding-left: 18px; }
ul.pontos li { margin: 3px 0; }

table { width: 100%; border-collapse: collapse; font-size: 9pt; }
th { text-align: left; color: var(--suave); font-weight: 600; border-bottom: 1.5px solid var(--navy); padding: 4px 6px; }
td { border-bottom: 1px solid var(--linha); padding: 4px 6px; vertical-align: top; }
td.metodo { font-weight: 600; white-space: nowrap; }
.ponto { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; }
.chip { display: inline-block; font-size: 7.5pt; color: var(--alerta); border: 1px solid #F5B5B5; background: #FFF5F5;
        border-radius: 8px; padding: 0 5px; margin: 1px 0 0; }
.selo { display:inline-block; font-size:7.5pt; font-weight:700; border-radius:8px; padding:0 6px; }
.selo.art { background:#E6F6F4; color:#1F7A70; } .selo.inf { background:#FDEBD3; color:#9A5B00; } .selo.nos { background:#E8ECFB; color:#3D4DB0; }
.caixa { border:1px solid var(--linha); border-radius:10px; padding:8px 12px; }
.caixa h4 { margin:0 0 4px; font-size:10.5pt; color:var(--navy); }
.caixa ul { margin:0; padding-left:16px; font-size:9.3pt; } .caixa li { margin:2px 0; }

.membro { border: 1px solid var(--linha); border-radius: 10px; padding: 7px 11px; margin: 6px 0; break-inside: avoid; }
.membro table { font-size: 8.6pt; }
.membro td, .membro th { padding: 2.5px 5px; }
.membro h4 { margin: 0; font-size: 11.5pt; color: var(--navy); }
.membro .quer { font-size: 8.3pt; color: var(--suave); margin: 1px 0 3px; }
.membro .pe { font-size: 8.3pt; margin-top: 4px; color: var(--suave); line-height: 1.35; }
.aviso { font-size: 8.5pt; color: var(--suave); background: var(--fundo); border-radius: 8px; padding: 6px 10px; }
code { font-family: Consolas, monospace; font-size: 9pt; background: var(--fundo); padding: 1px 4px; border-radius: 4px; }
"""

DIAGRAMA = """
<svg viewBox="0 0 720 250" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="12">
  <defs><marker id="s" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
    <path d="M0,0 L8,4 L0,8 z" fill="#9AA5B1"/></marker></defs>
  <g fill="#F5F7FA" stroke="#CBD2D9">
    <rect x="10" y="10"  width="150" height="30" rx="6"/><rect x="10" y="45"  width="150" height="30" rx="6"/>
    <rect x="10" y="90"  width="150" height="30" rx="6"/><rect x="10" y="125" width="150" height="30" rx="6"/>
    <rect x="10" y="170" width="150" height="30" rx="6"/><rect x="10" y="205" width="150" height="30" rx="6"/>
  </g>
  <g fill="#1F2933">
    <text x="22" y="30">Tipo de local</text><text x="22" y="65">Beleza</text>
    <text x="22" y="110">Orçamento (% de folga)</text><text x="22" y="145">Infraestrutura</text>
    <text x="22" y="190">Segurança</text><text x="22" y="225">Tipo de passeio</text>
  </g>
  <g stroke="#9AA5B1" stroke-width="1.5" marker-end="url(#s)" fill="none">
    <path d="M160,25 L250,40"/><path d="M160,60 L250,48"/>
    <path d="M160,105 L250,120"/><path d="M160,140 L250,128"/>
    <path d="M160,185 L250,200"/><path d="M160,220 L250,208"/>
    <path d="M430,44 L520,112"/><path d="M430,124 L520,124"/><path d="M430,204 L520,136"/>
    <path d="M680,124 L712,124"/>
  </g>
  <g fill="#2A9D8F"><rect x="252" y="16" width="178" height="56" rx="8"/>
    <rect x="252" y="96" width="178" height="56" rx="8"/><rect x="252" y="176" width="178" height="56" rx="8"/></g>
  <g fill="#fff"><text x="266" y="40" font-weight="700" font-size="13">Atratividade</text><text x="266" y="58" font-size="10.5">“é o que eu quero ver?” · 9 regras</text>
    <text x="266" y="120" font-weight="700" font-size="13">Viabilidade</text><text x="266" y="138" font-size="10.5">“dá pra pagar?” · 9 regras</text>
    <text x="266" y="200" font-weight="700" font-size="13">Bem-estar</text><text x="266" y="218" font-size="10.5">“é seguro? combina?” · 9 regras</text></g>
  <rect x="522" y="88" width="158" height="72" rx="10" fill="#0F1B2D"/>
  <text x="536" y="116" fill="#fff" font-weight="700" font-size="14">Score final</text>
  <text x="536" y="136" fill="#CBD5E1" font-size="10.5">27 regras · 0 a 10</text>
  <text x="536" y="151" fill="#CBD5E1" font-size="10.5">um ponto fraco não é “pago”</text>
</svg>
"""


MODELOS = [("M1", "M1 · Artigo", "var(--m1)"),
           ("M2", "M2 · Entradas corrigidas", "var(--m2)"),
           ("M3", "M3 · Plano", "var(--m3)"),
           ("M4", "M4 · Hierárquico", "var(--m4)")]


def chips(problemas):
    return "".join(f' <span class="chip">{p}</span>' for p in problemas)


def bloco_membro(m):
    p = m["membro"]
    tipos = " + ".join(NOMES_TIPO[t] for t in p["tipos"])
    ativ = ", ".join(NOMES_ATIV[a] for a in p["atividades"])
    quer = (f"Quer: <b>{tipos}</b> · beleza ≥ {num(p['beleza'], 0)} · segurança ≥ {num(p['seguranca'], 0)} · "
            f"{ativ} · {reais(p['orcamento'])} para {p['pessoas']} pessoa(s), {p['dias']} dias em "
            f"{MESES[p['mes'] - 1]} · {NOMES_ESTILO[p['estilo']]} · {NOMES_PASSEIO[p['tipo_passeio']]}")
    linhas = ""
    for k, nome, cor in MODELOS:
        if k == "M3":
            continue
        cel = "".join(f"<td>{t['destino']}{chips(t['problemas'])}</td>" for t in m[k])
        emp = m[f"empate_{k}"]
        if emp > 1:
            ruins = m[f"empate_problemas_{k}"]
            extra = f"<b>{emp}</b>" + (f' <span class="chip">{ruins} com problema</span>' if ruins else "")
        else:
            extra = "—"
        linhas += (f'<tr><td class="metodo"><span class="ponto" style="background:{cor}"></span>{nome}</td>'
                   f"{cel}<td>{extra}</td></tr>")
    filtro = ", ".join(m["filtro_sobreviventes"]) if m["filtro_sobreviventes"] else \
        '<span class="chip">nenhum destino</span>'
    e = m["explicacao"]
    folga = f"{num(abs(e['folga_pct']), 0)}% de folga" if e["folga_pct"] >= 0 else \
        f"estoura {num(abs(e['folga_pct']), 0)}%"
    return f"""
<div class="membro">
  <h4>{p['nome']}</h4>
  <div class="quer">{quer}</div>
  <table><tr><th></th><th>1º</th><th>2º</th><th>3º</th><th>Empatados em 1º</th></tr>{linhas}</table>
  <div class="pe">Filtro sim/não (sem tolerância): {filtro}<br>
  Por que <b>{e['destino']}</b> no M4? Atratividade {num(e['atratividade'])} · Viabilidade {num(e['viabilidade'])} ·
  Bem-estar {num(e['bemestar'])} (0 a 10) · custa {reais(e['custo'])} ({folga}).</div>
</div>"""


def montar_html(r):
    rep = r["replicacao"]
    h = rep["hipoteses"][0]
    inc = rep["inconsistencia_bandarban"]
    rt = r["regras_tempo"]
    exc = r["excedente"]
    orc = r["orcamento"]
    sup = r["superficie"]
    sim = r["simulados"]
    tr = sim["transicoes"]
    mo = sim["modelos"]
    membros = r["membros"]
    n = len(membros)
    sem_filtro = sum(1 for m in membros if not m["filtro_sobreviventes"])
    m3_igual = sum(1 for m in membros if [t["destino"] for t in m["M3"]] == [t["destino"] for t in m["M4"]])
    pior = max(membros, key=lambda m: m["empate_M1"])
    pc = lambda x: num(x * 100, 0) + "%"
    nomes_grupo = ("Frederico José Poli Antunes · Guilherme Pacheco Mendonça · "
                   "Luiz Henrique Gomes de Oliveira · Maurício Pollis Davis")

    capa = f"""
<section class="pagina">
  <div class="capa">
    <div class="tag">Lógica Nebulosa · Parte 2 · Protótipo</div>
    <h1>Recomendação turística fuzzy:<br>replicar, corrigir e simplificar</h1>
    <div class="sub">Reimplementamos em Python o sistema de Khan et al. (2017), corrigimos as equações de entrada
    e testamos uma versão hierárquica. Ao longo do relatório, separamos o que vem do artigo do que é hipótese nossa.</div>
    <div class="barra"></div>
    <div class="nomes">{nomes_grupo}</div>
  </div>

  <div class="numeros">
    <div class="numero"><b>{num(inc['score_exp1'], 2)} ≠ {num(inc['score_exp2'], 2)}</b><span>mesma entrada, duas notas no artigo.
    E as regras não foram publicadas: os resultados não são reproduzíveis</span></div>
    <div class="numero"><b>4</b><span>falhas nas equações de entrada do artigo (valem com qualquer base de regras)</span></div>
    <div class="numero"><b>729 → 54</b><span>regras com a hierarquia; o 1º lugar não muda em {pc(tr['M3->M4']['top1'])} de {sim['n']} usuários simulados</span></div>
    <div class="numero"><b>{sem_filtro} de {n}</b><span>membros ficariam sem nenhuma sugestão num filtro sim/não</span></div>
  </div>

  <p class="frase"><b>Em uma frase:</b> as equações de entrada do artigo têm falhas, e elas valem com qualquer
  regra. Como as regras não foram publicadas, o "modelo do artigo" usado aqui é a nossa leitura dele.
  A hierarquia reduz as regras a um custo baixo, mas não zero.</p>

  <h3>O que fizemos</h3>
  <div class="cards">
    <div class="card"><span class="letra">A1</span><h4>Replicar</h4>
      <p>Reimplementamos o artigo, inferimos as regras que faltam e comparamos com os números publicados.</p></div>
    <div class="card"><span class="letra">A2</span><h4>Corrigir</h4>
      <p>Mudamos 4 equações de entrada que davam resultados sem sentido.</p></div>
    <div class="card"><span class="letra">A3</span><h4>Simplificar</h4>
      <p>Trocamos um sistema único por 4 pequenos, encadeados.</p></div>
    <div class="card"><span class="letra">+</span><h4>Ablação</h4>
      <p>Medimos o efeito de cada mudança separadamente, com {sim['n']} usuários simulados.</p></div>
  </div>
  <p>Também testamos tudo com <b>20 destinos brasileiros</b> e com as preferências dos 4 membros do grupo.
  Os destinos e as preferências são <b>inventados</b>, só para teste, e podem ser trocados pelos reais sem mexer no código.</p>
  <p class="aviso">Ferramentas: Python + numpy + matplotlib. O motor fuzzy (Mamdani: E = mínimo, agregação = máximo,
  defuzzificação = centróide) foi escrito do zero, sem MATLAB, para que cada passo fique visível.</p>
</section>"""

    a1 = f"""
<section class="pagina">
  <div class="tag">A1 · Replicação</div>
  <h2>Dá para refazer o artigo? Não exatamente.</h2>
  <p class="lead">O artigo publica quase tudo, menos as regras. Por isso, o que chamamos de "modelo do artigo"
  (<b>M1</b>) é a nossa leitura dele.</p>
  <table>
    <tr><th style="width:62%">Parte do sistema</th><th>Origem</th></tr>
    <tr><td>As 6 variáveis e as equações de entrada</td><td><span class="selo art">do artigo</span></td></tr>
    <tr><td>Funções de pertinência</td><td><span class="selo art">do artigo</span> (completamos detalhes, ex.: largura das gaussianas)</td></tr>
    <tr><td>Peso de cada termo (1 a 3; segurança 1 a 5) e saída de 0 a 20</td><td><span class="selo art">do artigo</span></td></tr>
    <tr><td><b>O resultado de cada uma das 1215 regras</b></td><td><span class="selo inf">inferido por nós</span>: soma dos pesos → Muito Baixo…Muito Alto</td></tr>
  </table>
  <figure><img src="figuras/replicacao.png">
  <figcaption>Mesmas entradas das Tabelas VIII e X do artigo, passadas pelo M1.</figcaption></figure>
  <h3>O que descobrimos</h3>
  <ul class="pontos">
    <li><b>O artigo não é reproduzível.</b> Sem a base de regras, ninguém consegue refazer os números publicados.
    Isso é uma crítica metodológica, e não um detalhe.</li>
    <li><b>O artigo se contradiz.</b> Bandarban tem exatamente a mesma entrada nos dois experimentos e recebeu
    {num(inc['score_exp1'], 2)} num e {num(inc['score_exp2'], 2)} no outro. Um sistema fuzzy fixo sempre dá a mesma saída para a mesma entrada.</li>
    <li><b>Nossa hipótese é a leitura mais direta do texto, mas não explica tudo.</b> Testamos as 3876 formas de
    transformar a soma dos pesos em nota, e nenhuma superou a divisão em faixas iguais (erro médio de {num(h['rmse_7_consistentes'])}
    numa escala de 0 a 20). Além disso, Goa e Bandarban disparam regras com a mesma soma de pesos e receberam 14,38 e 11,54:
    as regras reais têm algo que o texto não conta.</li>
  </ul>
  <p class="aviso"><b>O que isso muda no resto do relatório:</b> as críticas às <b>equações de entrada</b> valem para o artigo.
  As críticas ao <b>comportamento das regras</b> (ex.: empates) valem para o M1, que é a nossa leitura, e não
  necessariamente para o artigo original.</p>
</section>"""

    a2 = f"""
<section class="pagina">
  <div class="tag">A2 · Correções de entrada</div>
  <h2>Quatro falhas que valem com qualquer regra</h2>
  <p class="lead">Estão nas equações publicadas, antes das regras. Por isso são críticas ao artigo em si.</p>
  <table>
    <tr><th style="width:22%">Entrada</th><th style="width:40%">No artigo</th><th>Corrigido</th></tr>
    <tr><td><b>Beleza, segurança, infraestrutura</b></td><td>|pedido − nota|: um lugar <i>melhor</i> que o pedido perde pontos.</td>
        <td><b>"Pelo menos"</b>: só conta o que <i>falta</i>.</td></tr>
    <tr><td><b>Orçamento</b></td><td>Diferença em dólares: faltar US$ 300 é igual numa viagem de US$ 600 ou de US$ 10.000.</td>
        <td><b>Diferença em %</b> do orçamento, com tolerância.</td></tr>
    <tr><td><b>Tipo composto</b> (ex.: praia + serra)</td><td>Soma das diferenças, que vai até 20 numa escala de 0 a 10.</td>
        <td><b>Média</b> das notas dos tipos pedidos.</td></tr>
    <tr><td><b>Temporada</b></td><td>Alta ou baixa (sim/não), num sistema que critica a lógica sim/não.</td>
        <td><b>Grau de alta temporada</b> (mês vizinho = 0,5).</td></tr>
  </table>
  <div class="duas" style="margin-top:10px">
    <figure><img src="figuras/excedente.png">
    <figcaption>Pedido: segurança 6. Corrigir a entrada (M1→M2) conserta a <b>direção</b>: um destino nota 10 deixa de cair
    ({num(exc['m1_seg10_pct'], 0)}% → {num(exc['m2_seg10_pct'], 0)}%). Mas, com as regras de soma de pesos, um destino nota 0 ainda
    fica com {num(exc['m2_seg0_pct'], 0)}%: <b>quanto</b> se pune depende das regras (M4: {num(exc['m4_seg0_pct'], 0)}%).</figcaption></figure>
    <figure><img src="figuras/orcamento.png">
    <figcaption>No M1, o estouro de US$ 300 vira exatamente a mesma entrada nos 4 casos, então a nota é a mesma com qualquer regra.
    Em %, o tamanho do estouro passa a contar. De novo, a força da punição vem das regras:
    M2 vai de {num(orc['m2'][0], 0)}% a {num(orc['m2'][-1], 0)}%, e o M4 de {num(orc['m4'][0], 0)}% a {num(orc['m4'][-1], 0)}%.</figcaption></figure>
  </div>
  <figure style="width:58%"><img src="figuras/temporada.png">
  <figcaption>Temporada fuzzy: viajar em maio ou agosto para Gramado já custa um pouco mais.</figcaption></figure>
</section>"""

    a3 = f"""
<section class="pagina">
  <div class="tag">A3 · Sistema hierárquico</div>
  <h2>Hierarquia: 729 → 54 regras, com um custo</h2>
  <p class="lead">Por que 729 e não 1215? O 1215 do artigo é 3×3×<b>5</b>×3×3×3 (segurança tem 5 termos). Nosso modelo usa 3 termos em
  todas as entradas, então a comparação justa é com um sistema único de 3⁶ = <b>729</b> regras que contém o mesmo conhecimento (o M3).</p>
  {DIAGRAMA}
  <div class="duas" style="margin-top:6px">
    <div class="caixa"><h4>O que se ganha</h4><ul>
      <li>Regras legíveis: cada etapa é uma tabela 3×3 que dá para conferir à mão.</li>
      <li>Menos regras para escrever e manter.</li>
      <li>Mais rápido: {num(rt['ms']['M3'], 1)} ms → {num(rt['ms']['M4'], 1)} ms por destino (M3 → M4).</li></ul></div>
    <div class="caixa"><h4>O que se perde</h4><ul>
      <li>Só há interação dentro de cada par. Não dá para escrever, por exemplo, "se a segurança é baixa E o orçamento é folgado…".</li>
      <li>O agrupamento das entradas foi escolha nossa; outro agrupamento daria outros resultados.</li>
      <li>Cada etapa defuzzifica antes de passar adiante, e perde detalhe.</li>
      <li>As 54 regras também foram escritas por nós, e não validadas com especialistas.</li></ul></div>
  </div>
  <figure><img src="figuras/superficie.png">
  <figcaption>A etapa final na prática (Bem-estar alto fixo): um lugar lindo (atratividade 9) que você não pode pagar
  (viabilidade 1) fica com {num(sup['fuzzy_lindo_impagavel'])} nas nossas regras. Numa média simples, ficaria com {num(sup['media_lindo_impagavel'])},
  a mesma nota de um lugar apenas mediano. Esse efeito vem da <b>lógica das regras</b>, não da hierarquia em si.</figcaption></figure>
</section>"""

    abl = f"""
<section class="pagina">
  <div class="tag">Ablação</div>
  <h2>Qual mudança faz diferença?</h2>
  <p class="lead">Trocamos uma coisa de cada vez e medimos quanto o ranking dos 20 destinos muda em {sim['n']} perfis de usuário
  sorteados (além dos 4 do grupo).</p>
  <table>
    <tr><th>Modelo</th><th>Entradas</th><th>Lógica das regras</th><th>Regras</th></tr>
    <tr><td class="metodo"><span class="ponto" style="background:var(--m1)"></span>M1 · Artigo</td><td>do artigo</td><td>soma de pesos <span class="selo inf">inferida</span></td><td>1215</td></tr>
    <tr><td class="metodo"><span class="ponto" style="background:var(--m2)"></span>M2</td><td>corrigidas</td><td>soma de pesos <span class="selo inf">inferida</span></td><td>1215</td></tr>
    <tr><td class="metodo"><span class="ponto" style="background:var(--m3)"></span>M3 · Plano</td><td>corrigidas</td><td>nossas regras, sistema único <span class="selo nos">nossa</span></td><td>729</td></tr>
    <tr><td class="metodo"><span class="ponto" style="background:var(--m4)"></span>M4 · Hierárquico</td><td>corrigidas</td><td>nossas regras, em 4 etapas <span class="selo nos">nossa</span></td><td>54</td></tr>
  </table>
  <figure><img src="figuras/ablacao.png">
  <figcaption>Esquerda: em quantos usuários o 1º lugar e o top-3 continuam iguais após cada mudança. Direita: "problema evitável" =
  o 1º lugar estoura o orçamento, é de outro tipo ou é menos seguro que o pedido, mesmo havendo um destino sem nenhum desses problemas.</figcaption></figure>
  <ul class="pontos">
    <li><b>A hierarquia quase não muda o resultado:</b> o mesmo 1º lugar em {pc(tr['M3->M4']['top1'])} dos casos e o mesmo top-3 em
    {pc(tr['M3->M4']['top3'])}. A redução de 729 para 54 regras sai barata, mas não de graça.</li>
    <li><b>O que muda as recomendações são as correções de entrada</b> (só {pc(tr['M1->M2']['top1'])} mantêm o 1º lugar) e
    <b>a troca da lógica das regras</b> ({pc(tr['M2->M3']['top1'])}).</li>
    <li><b>Os empates vêm da lógica de soma de pesos:</b> há empate no 1º lugar em {num(mo['M1']['pct_empate_topo'], 0)}% dos usuários com o M1
    e em {num(mo['M4']['pct_empate_topo'], 0)}% com o M4. Como essa lógica foi inferida, isso é um defeito da nossa leitura, e não podemos
    afirmar que o artigo empata.</li>
    <li><b>Sugestões ruins evitáveis caem</b> de {num(mo['M1']['pct_top1_evitavel'], 0)}% (M1) para {num(mo['M4']['pct_top1_evitavel'], 0)}% (M4).
    Os perfis são aleatórios e não representam turistas reais: os números valem como comparação entre modelos, não como medida absoluta.</li>
  </ul>
</section>"""

    grupo = f"""
<section class="pagina">
  <div class="tag">Teste com o grupo</div>
  <h2>O que cada um de nós receberia</h2>
  <p class="lead">Cada membro "pediu" uma viagem diferente (preferências inventadas).</p>
  <p style="font-size:9pt">Em vermelho, problemas reais da sugestão. Empates são desfeitos por uma média ponderada das entradas.
  O M3 foi omitido: deu o mesmo top-3 que o M4 para {m3_igual} dos {n} membros.</p>
  {''.join(bloco_membro(m) for m in membros)}
</section>"""

    fim = f"""
<section class="pagina">
  <div class="tag">Visão geral</div>
  <h2>Notas do M4 para todos e conclusões</h2>
  <div class="duas" style="grid-template-columns: 1.05fr 1fr">
    <figure><img src="figuras/heatmap_membros.png">
    <figcaption>Score (0 a 10) de cada destino para cada membro no M4. "$" = a viagem custa mais que o orçamento.</figcaption></figure>
    <div>
      <h3 style="margin-top:0"><span class="selo art">vale para o artigo</span></h3>
      <ul class="pontos">
        <li>As 4 falhas nas equações de entrada.</li>
        <li>Resultados não reproduzíveis: as regras não foram publicadas e Bandarban tem duas notas para a mesma entrada.</li>
      </ul>
      <h3><span class="selo inf">vale para a nossa leitura (M1)</span></h3>
      <ul class="pontos">
        <li>Empates frequentes no 1º lugar (até {pior['empate_M1']} destinos empatados, no caso do {pior['membro']['nome']}).</li>
        <li>Mais sugestões ruins evitáveis ({num(mo['M1']['pct_top1_evitavel'], 0)}% contra {num(mo['M4']['pct_top1_evitavel'], 0)}%).</li>
      </ul>
      <h3><span class="selo nos">vale para o nosso modelo</span></h3>
      <ul class="pontos">
        <li>A hierarquia custa pouco: o 1º lugar muda em só {num(100 - tr['M3->M4']['top1'] * 100, 0)}% dos casos.</li>
        <li>O filtro sim/não deixa {sem_filtro} de {n} membros sem sugestão; a lógica fuzzy sempre devolve um ranking.</li>
      </ul>
      <h3>Limitações</h3>
      <ul class="pontos" style="font-size:9.3pt">
        <li>Destinos e preferências inventados; perfis simulados aleatórios.</li>
        <li>As regras do M1 são inferidas, e as do M3/M4 foram escritas por nós, sem validação com especialistas ou usuários.</li>
        <li>Quando dois destinos atendem tudo, o M4 também empata (desempate pela média ponderada).</li>
      </ul>
      <h3>Próximo passo</h3>
      <p style="font-size:9.3pt">Coletar as preferências reais, editar <code>dados/preferencias.json</code> e rodar
      <code>python experimentos.py</code> e <code>python gerar_relatorio.py</code>. Este PDF é refeito automaticamente.</p>
    </div>
  </div>
  <p class="aviso" style="margin-top:8px">Referência: KHAN, H. et al. <i>Tourist Spot Recommendation System Using Fuzzy Inference
  System</i>. 13th ICNC-FSKD, 2017. Gerado em {date.today().strftime('%d/%m/%Y')}.</p>
</section>"""

    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Recomendação Turística Fuzzy</title><style>{CSS}</style></head>
<body>{capa}{a1}{a2}{a3}{abl}{grupo}{fim}</body></html>"""


def main():
    r = json.loads((RES / "resultados.json").read_text(encoding="utf-8"))
    html = RES / "relatorio.html"
    html.write_text(montar_html(r), encoding="utf-8")
    nav = next((n for n in NAVEGADORES if Path(n).exists()), None)
    if nav is None:
        print("Navegador não encontrado; abra", html, "e imprima em PDF.")
        return
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", html.resolve().as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("PDF gerado:", PDF)


if __name__ == "__main__":
    main()
