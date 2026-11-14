// Gera a apresentação da Parte 2 (.pptx) no estilo da apresentação da Parte 1.
// Uso:  python experimentos.py   (gera resultados/resultados.json)
//       node gerar_slides.js      (gera ../Apresentacao_Parte2.pptx)
// Para levar ao Google Slides: Arquivo > Importar slides > enviar o .pptx.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");

const R = JSON.parse(fs.readFileSync(path.join(__dirname, "resultados", "resultados.json"), "utf8"));
const SAIDA = path.join(__dirname, "..", "Apresentacao_Parte2.pptx");

// ---- Tema: mesmo visual da Parte 1 (azul-marinho, ciano, Space Grotesk + Inter) ----
const THEME = {
  name: "Recomendacao Fuzzy",
  headFontFace: "Space Grotesk",
  bodyFontFace: "Inter",
  colors: {
    dk1: "0F1729", lt1: "FFFFFF", dk2: "475569", lt2: "E2E8F0",
    accent1: "38BDF8", accent2: "2A9D8F", accent3: "E07A5F", accent4: "E9A23B",
    accent5: "7B8CDE", accent6: "EF4444", hlink: "38BDF8", folHlink: "7B8CDE",
  },
};
const HEX = THEME.colors;
const MCOR = { M1: HEX.accent3, M2: HEX.accent4, M3: HEX.accent5, M4: HEX.accent2 };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Recomendação turística fuzzy — Parte 2";
pres.author = "Frederico José Poli Antunes; Guilherme Pacheco Mendonça; Luiz Henrique Gomes de Oliveira; Maurício Pollis Davis";
const C = pres.SchemeColor;
const HEAD = THEME.headFontFace;

// ---- formatação pt-BR ----
const num = (x, d = 1) => x.toFixed(d).replace(".", ",");
const pc = (x) => Math.round(x * 100) + "%";
const reais = (x) => "R$ " + Math.round(x).toLocaleString("pt-BR");

// ---- Layouts ----
pres.defineSlideMaster({
  title: "CONTEUDO",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "secao", type: "body", x: 0.5, y: 0.3, w: 9, h: 0.3, fontFace: HEAD, fontSize: 11,
      bold: true, color: C.text1, charSpacing: 1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.58, w: 9, h: 0.72, fontFace: HEAD, fontSize: 28,
      bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.22, w: 0.4, h: 0.25, fontSize: 9, color: C.text2, align: "right" },
});
pres.defineSlideMaster({
  title: "ESCURO",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.0, w: 8.6, h: 1.9, fontFace: HEAD, fontSize: 40,
      bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.55, w: 8.6, h: 1.45, fontSize: 14,
      color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});

pres.defineSlideMaster({
  title: "ENCERRAMENTO",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.6, w: 8.8, h: 1.3, fontFace: HEAD, fontSize: 48,
      bold: true, color: C.background1, valign: "bottom", align: "center", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.45, w: 8.8, h: 0.6, fontSize: 18,
      color: C.background2, valign: "top", align: "center", margin: 0 }, text: "" } },
  ],
});

// ---- helpers visuais ----
let nObj = 0;
const nome = (p) => `${p}-${++nObj}`;

function conteudo(secao, titulo, notas, sectionTitle) {
  const s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle });
  s.addText(secao, { placeholder: "secao" });
  s.addText(titulo, { placeholder: "title" });
  if (notas) s.addNotes(notas);
  return s;
}

function card(s, x, y, w, h, fill = C.background2) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12,
    objectName: nome("card") });
}

function texto(s, t, x, y, w, h, o = {}) {
  s.addText(t, { x, y, w, h, isTextBox: true, margin: 0, valign: "top", fontSize: 14, color: C.text1,
    objectName: nome("texto"), ...o });
}

function pilula(s, t, x, y, w, cor) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.3, fill: { color: cor }, line: { color: cor }, rectRadius: 0.15,
    objectName: nome("pilula") });
  texto(s, t, x, y, w, 0.3, { fontSize: 11, bold: true, color: C.background1, align: "center", valign: "middle" });
}

function barraCiano(s, x, y) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.6, h: 0.06, fill: { color: C.accent1 }, line: { color: C.accent1 },
    objectName: nome("marca") });
}

function grafico(s, tipo, dados, x, y, w, h, extra = {}) {
  s.addChart(tipo, dados, {
    x, y, w, h, objectName: nome("grafico"),
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.dk2, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
    valGridLine: { color: HEX.lt2, size: 0.75 }, catGridLine: { style: "none" },
    catAxisLineShow: true, catAxisLineColor: "CBD5E1", valAxisLineShow: false,
    showLegend: true, legendPos: "t", legendFontSize: 10, legendColor: HEX.dk1,
    dataLabelColor: HEX.dk1, dataLabelFontSize: 9,
    ...extra,
  });
}

// ---- dados ----
const rep = R.replicacao, h = rep.hipoteses[0], inc = rep.inconsistencia_bandarban;
const rt = R.regras_tempo, exc = R.excedente, orc = R.orcamento, sim = R.simulados;
const tr = sim.transicoes, mo = sim.modelos, membros = R.membros;
const semFiltro = membros.filter((m) => m.filtro_sobreviventes.length === 0).length;
const pior = membros.reduce((a, b) => (b.empate_M1 > a.empate_M1 ? b : a));

// ===================================================================================
// 1. Capa
pres.addSection({ title: "Abertura" });
{
  const s = pres.addSlide({ masterName: "ESCURO", sectionTitle: "Abertura" });
  s.addText("Recomendação Turística via Lógica Fuzzy: replicar, corrigir e simplificar", { placeholder: "title", fontSize: 34 });
  barraCiano(s, 0.6, 3.15);
  s.addText([
    { text: "Parte 2 — Protótipo", options: { bold: true, breakLine: true, color: C.accent1 } },
    { text: "Frederico José Poli Antunes", options: { breakLine: true } },
    { text: "Guilherme Pacheco Mendonça", options: { breakLine: true } },
    { text: "Luiz Henrique Gomes de Oliveira", options: { breakLine: true } },
    { text: "Maurício Pollis Davis" },
  ], { placeholder: "body" });
  s.addNotes("Abertura. Na Parte 1 apresentamos o artigo de Khan et al. (2017). Nesta Parte 2 mostramos o protótipo: " +
    "tentamos replicar o sistema, corrigimos falhas nas equações de entrada e propusemos uma versão hierárquica com menos regras.");
}

// 2. Recapitulação
pres.addSection({ title: "Contexto" });
{
  const s = conteudo("01. RECAPITULAÇÃO", "Onde paramos na Parte 1",
    "Relembrar rapidamente o sistema do artigo e as limitações que nós mesmos apontamos na Parte 1, " +
    "porque a Parte 2 parte exatamente delas.", "Contexto");
  card(s, 0.5, 1.55, 4.35, 3.45);
  texto(s, "Khan et al. (2017)", 0.8, 1.8, 3.8, 0.4, { fontFace: HEAD, fontSize: 16, bold: true });
  texto(s, [
    { text: "6 variáveis: tipo, beleza, segurança, orçamento, infraestrutura e tipo de passeio", options: { bullet: true, breakLine: true } },
    { text: "Inferência de Mamdani, Score de 0 a 20", options: { bullet: true, breakLine: true } },
    { text: "MATLAB + MySQL, 20 destinos do Sul da Ásia", options: { bullet: true } },
  ], 0.8, 2.3, 3.8, 2.5, { paraSpaceAfter: 8 });
  card(s, 5.15, 1.55, 4.35, 3.45, C.text1);
  texto(s, "Limitações que apontamos", 5.45, 1.8, 3.8, 0.4, { fontFace: HEAD, fontSize: 16, bold: true, color: C.background1 });
  texto(s, "1215", 5.45, 2.3, 3.8, 0.8, { fontFace: HEAD, fontSize: 48, bold: true, color: C.accent1 });
  texto(s, "regras (3×3×5×3×3×3): explosão combinatória", 5.45, 3.1, 3.8, 0.6, { color: C.background1 });
  texto(s, "Regras e pertinências fixadas à mão, sem calibração", 5.45, 3.95, 3.8, 0.7, { color: C.background1 });
}

// 3. Proposta
{
  const s = conteudo("02. PROPOSTA", "O que fizemos na Parte 2",
    "Quatro frentes. A1: refazer o artigo. A2: corrigir equações de entrada. A3: reduzir regras com uma hierarquia. " +
    "Ablação: medir o efeito de cada mudança separadamente. Tudo em Python, com um motor fuzzy escrito por nós.", "Contexto");
  const itens = [
    ["A1", "Replicar", "Reimplementar o artigo e comparar com os números publicados"],
    ["A2", "Corrigir", "Consertar 4 equações de entrada com resultados sem sentido"],
    ["A3", "Simplificar", "Trocar um sistema único por 4 pequenos, encadeados"],
    ["+", "Ablação", `Medir o efeito de cada mudança em ${sim.n} usuários simulados`],
  ];
  itens.forEach(([tag, t, d], i) => {
    const x = 0.5 + i * 2.3;
    card(s, x, 1.55, 2.1, 2.9);
    pilula(s, tag, x + 0.25, 1.8, 0.55, C.text1);
    texto(s, t, x + 0.25, 2.3, 1.7, 0.4, { fontFace: HEAD, fontSize: 18, bold: true });
    texto(s, d, x + 0.25, 2.8, 1.7, 1.5, { fontSize: 13, color: C.text2 });
  });
  texto(s, "Python + numpy · motor Mamdani escrito do zero · 20 destinos brasileiros ilustrativos",
    0.5, 4.7, 9, 0.35, { fontSize: 12, color: C.text2 });
}

// 4. O que o artigo publica
pres.addSection({ title: "Replicação" });
{
  const s = conteudo("03. REPLICAÇÃO", "O artigo não publica as regras",
    "Separar o que é do artigo do que é hipótese nossa. As 1215 regras não foram publicadas; o texto só diz que cada termo " +
    "tem um peso e que a soma vai até 20. Então inferimos: soma dos pesos em 5 faixas iguais. Chamamos esse modelo de M1.",
    "Replicação");
  const linhas = [
    ["Variáveis e equações de entrada", "do artigo", C.accent2],
    ["Funções de pertinência", "do artigo", C.accent2],
    ["Pesos dos termos e saída de 0 a 20", "do artigo", C.accent2],
    ["Resultado de cada uma das 1215 regras", "inferido por nós", C.accent4],
  ];
  linhas.forEach(([t, tag, cor], i) => {
    const y = 1.6 + i * 0.7;
    card(s, 0.5, y, 9, 0.55);
    texto(s, t, 0.8, y, 5.8, 0.55, { valign: "middle", bold: i === 3 });
    pilula(s, tag, 7.2, y + 0.12, 2.0, cor);
  });
  texto(s, [
    { text: "Hipótese do M1: ", options: { bold: true } },
    { text: "regra → soma dos pesos (6 a 20) → Muito Baixo … Muito Alto, em faixas iguais" },
  ], 0.5, 4.55, 9, 0.5, { fontSize: 13, color: C.text2 });
}

// 5. Gráfico de replicação
{
  const s = conteudo("03. REPLICAÇÃO", "Mesmas entradas, resultados diferentes",
    `Mesmas entradas das Tabelas VIII e X do artigo. O M1 reproduz a ordem do experimento 1, mas não os números. ` +
    `Destaque: Bandarban tem a mesma entrada nos dois experimentos e recebeu ${num(inc.score_exp1, 2)} e ${num(inc.score_exp2, 2)} — ` +
    `um sistema fuzzy fixo não faz isso.`, "Replicação");
  const rot = rep.casos.map((c) => `${c.local} (${c.experimento})`);
  grafico(s, pres.charts.BAR, [
    { name: "Publicado no artigo", labels: rot, values: rep.casos.map((c) => c.score_artigo) },
    { name: "Nossa versão (M1)", labels: rot, values: h.previsto.map((v) => Math.round(v * 100) / 100) },
  ], 0.4, 1.45, 6.3, 3.75, { barDir: "col", barGapWidthPct: 60, chartColors: ["9AA5B1", HEX.accent3],
    valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, catAxisLabelFontSize: 8, showValue: false });
  card(s, 6.95, 1.55, 2.55, 3.45, C.text1);
  texto(s, "Bandarban", 7.2, 1.8, 2.1, 0.35, { fontFace: HEAD, fontSize: 15, bold: true, color: C.background1 });
  texto(s, `${num(inc.score_exp1, 2)}\n≠ ${num(inc.score_exp2, 2)}`, 7.2, 2.2, 2.1, 1.2,
    { fontFace: HEAD, fontSize: 32, bold: true, color: C.accent6 });
  texto(s, "mesma entrada nos dois experimentos, duas notas diferentes no artigo", 7.2, 3.55, 2.1, 1.3,
    { fontSize: 13, color: C.background1 });
}

// 6. O que a replicação revelou
{
  const s = conteudo("03. REPLICAÇÃO", "O artigo não é reproduzível",
    "Testamos as 3876 formas de transformar a soma dos pesos em nota; nenhuma ficou mais perto do artigo que as faixas iguais. " +
    "Conclusão metodológica: sem a base de regras ninguém refaz os números. Por isso, daqui em diante, críticas ao comportamento " +
    "das regras valem para o M1 (nossa leitura), não necessariamente para o artigo.", "Replicação");
  const stats = [
    ["3876", "variações da hipótese testadas: nenhuma supera as faixas iguais"],
    [num(h.rmse_7_consistentes), "pontos de erro médio, numa escala de 0 a 20"],
    ["0", "regras publicadas no artigo, das 1215 usadas"],
  ];
  stats.forEach(([n, d], i) => {
    const x = 0.5 + i * 3.07;
    texto(s, n, x, 1.65, 2.85, 1.0, { fontFace: HEAD, fontSize: 54, bold: true, color: C.text1 });
    texto(s, d, x, 2.75, 2.6, 0.9, { fontSize: 14, color: C.text2 });
  });
  card(s, 0.5, 3.95, 9, 1.05);
  texto(s, [
    { text: "Daqui em diante: ", options: { bold: true } },
    { text: "críticas às equações de entrada valem para o artigo. Críticas ao comportamento das regras valem para o M1, " +
      "a nossa leitura, e não necessariamente para o artigo." },
  ], 0.8, 4.05, 8.4, 0.85, { valign: "middle" });
}

// 7. Quatro falhas
pres.addSection({ title: "Correções" });
{
  const s = conteudo("04. CORREÇÕES", "Quatro falhas nas equações de entrada",
    "Essas falhas estão nas equações publicadas, antes das regras. Por isso são críticas ao artigo em si, " +
    "independentemente de como as regras foram feitas.", "Correções");
  const f = [
    ["Beleza, segurança, infraestrutura", "|pedido − nota|: lugar melhor que o pedido perde pontos", "“Pelo menos”: só conta o que falta"],
    ["Orçamento", "Diferença em US$: faltar 300 pesa igual em qualquer viagem", "Diferença em % do orçamento"],
    ["Tipo composto", "Soma até 20 numa escala de 0 a 10", "Média das notas dos tipos"],
    ["Temporada", "Alta ou baixa: sim/não", "Grau de alta temporada (vizinho = 0,5)"],
  ];
  f.forEach(([t, art, cor], i) => {
    const x = 0.5 + (i % 2) * 4.6, y = 1.5 + Math.floor(i / 2) * 1.82;
    card(s, x, y, 4.4, 1.65);
    texto(s, t, x + 0.25, y + 0.15, 3.9, 0.35, { fontFace: HEAD, fontSize: 15, bold: true });
    texto(s, [{ text: "Artigo: ", options: { bold: true, color: C.accent6 } }, { text: art }],
      x + 0.25, y + 0.55, 3.9, 0.5, { fontSize: 12 });
    texto(s, [{ text: "Corrigido: ", options: { bold: true, color: C.accent2 } }, { text: cor }],
      x + 0.25, y + 1.07, 3.9, 0.5, { fontSize: 12 });
  });
}

// 8. Excedente
{
  const s = conteudo("04. CORREÇÕES", "Mais seguro não pode valer menos",
    `Usuário pede segurança 6. No M1, um destino nota 10 cai para ${num(exc.m1_seg10_pct, 0)}%, a mesma nota de um destino nota 0. ` +
    `Corrigindo só a entrada (M2), a curva deixa de cair (${num(exc.m2_seg10_pct, 0)}%), mas um destino nota 0 ainda fica com ` +
    `${num(exc.m2_seg0_pct, 0)}%. Com as nossas regras (M4), fica com ${num(exc.m4_seg0_pct, 0)}%.`, "Correções");
  const lab = exc.serie.nota.map((v) => (Number.isInteger(v) ? String(v) : ""));
  grafico(s, pres.charts.LINE, [
    { name: "M1 · entrada do artigo", labels: lab, values: exc.serie.M1.map((v) => Math.round(v * 10) / 10) },
    { name: "M2 · entrada corrigida", labels: lab, values: exc.serie.M2.map((v) => Math.round(v * 10) / 10) },
    { name: "M4 · nossas regras", labels: lab, values: exc.serie.M4.map((v) => Math.round(v * 10) / 10) },
  ], 0.4, 1.45, 5.9, 3.75, { chartColors: [MCOR.M1, MCOR.M2, MCOR.M4], lineSize: 3, lineDataSymbol: "none",
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 20, catAxisLabelFrequency: 2,
    showCatAxisTitle: true, catAxisTitle: "Segurança real do destino (pedido = 6)", catAxisTitleFontSize: 10,
    catAxisTitleColor: HEX.dk2, showValAxisTitle: true, valAxisTitle: "% do score máximo", valAxisTitleFontSize: 10,
    valAxisTitleColor: HEX.dk2 });
  const pts = [
    [`${num(exc.m1_seg10_pct, 0)}%`, "M1: destino nota 10, igual a um nota 0", MCOR.M1],
    [`${num(exc.m2_seg10_pct, 0)}%`, "M2: nota 10 deixa de perder pontos", MCOR.M2],
    [`${num(exc.m4_seg0_pct, 0)}%`, "M4: nota 0 finalmente é punida", MCOR.M4],
  ];
  pts.forEach(([n, d, cor], i) => {
    const y = 1.55 + i * 1.18;
    texto(s, n, 6.6, y, 2.9, 0.55, { fontFace: HEAD, fontSize: 28, bold: true, color: cor });
    texto(s, d, 6.6, y + 0.55, 2.9, 0.55, { fontSize: 13, color: C.text2 });
  });
}

// 9. Orçamento
{
  const s = conteudo("04. CORREÇÕES", "O tamanho do estouro precisa importar",
    "Mesmo estouro de US$ 300 em viagens de tamanhos diferentes. No M1 a entrada é idêntica nos quatro casos, então a nota é " +
    "igual com qualquer regra. Em %, o tamanho do estouro passa a contar; a força da punição vem das regras.", "Correções");
  // rótulos começando por texto: o Google Slides lia "US$ 600" como número e trocava por 1, 2, 3, 4
  const lab = orc.orcamentos.map((o, i) => `Orçamento ${o.toLocaleString("pt-BR")} · estoura ${Math.round(-orc.estouro_pct[i])}%`);
  const r = (v) => v.map(Math.round); // valores inteiros: o Google Slides ignora o formato dos rótulos
  grafico(s, pres.charts.BAR, [
    { name: "M1 · diferença em US$", labels: lab, values: r(orc.m1) },
    { name: "M2 · diferença em %", labels: lab, values: r(orc.m2) },
    { name: "M4 · nossas regras", labels: lab, values: r(orc.m4) },
  ], 0.4, 1.45, 6.3, 3.75, { barDir: "col", barGapWidthPct: 50, chartColors: [MCOR.M1, MCOR.M2, MCOR.M4],
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 20, showValue: true, dataLabelFormatCode: "0",
    dataLabelPosition: "outEnd" });
  card(s, 6.95, 1.55, 2.55, 3.45, C.text1);
  texto(s, "Lição", 7.2, 1.8, 2.1, 0.35, { fontFace: HEAD, fontSize: 15, bold: true, color: C.accent1 });
  texto(s, "A entrada corrigida conserta a direção.", 7.2, 2.25, 2.1, 1.0, { fontSize: 15, bold: true, color: C.background1 });
  texto(s, "Quanto se pune depende das regras.", 7.2, 3.35, 2.1, 1.0, { fontSize: 15, color: C.background1 });
}

// 10. Diagrama da hierarquia
pres.addSection({ title: "Hierarquia" });
{
  const s = conteudo("05. HIERARQUIA", `De ${rt.regras.M3} para ${rt.regras.M4} regras`,
    "Agrupamos as 6 entradas em 3 perguntas. Cada subsistema tem 9 regras e o final tem 27: total 54. " +
    "Por que 729 e não 1215? O artigo usa 5 termos para segurança; com 3 termos em todas as entradas, o sistema único " +
    "equivalente teria 3 elevado a 6 = 729 regras. Essa é a comparação justa.", "Hierarquia");
  const entradas = ["Tipo de local", "Beleza", "Orçamento (% folga)", "Infraestrutura", "Segurança", "Tipo de passeio"];
  const subs = [["Atratividade", "é o que eu quero ver?"], ["Viabilidade", "dá pra pagar?"], ["Bem-estar", "é seguro? combina?"]];
  entradas.forEach((e, i) => {
    const y = 1.45 + Math.floor(i / 2) * 1.12 + (i % 2) * 0.5;
    card(s, 0.5, y, 2.2, 0.42);
    texto(s, e, 0.65, y, 2.0, 0.42, { fontSize: 12, valign: "middle" });
    s.addShape(pres.shapes.LINE, { x: 2.7, y: y + 0.21, w: 0.75, h: (i % 2 ? -0.25 : 0.25),
      line: { color: "94A3B8", width: 1.25, endArrowType: "triangle" }, objectName: nome("seta"), flipV: i % 2 === 1 });
  });
  subs.forEach(([t, d], i) => {
    const y = 1.5 + i * 1.12;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.45, y, w: 2.85, h: 0.82, fill: { color: C.accent2 }, line: { color: C.accent2 },
      rectRadius: 0.1, objectName: nome("subsistema") });
    texto(s, t, 3.68, y + 0.08, 2.4, 0.35, { fontFace: HEAD, fontSize: 15, bold: true, color: C.background1 });
    texto(s, `“${d}” · 9 regras`, 3.63, y + 0.45, 2.6, 0.3, { fontSize: 10, color: C.background1 });
    const dy = 2.97 - (y + 0.41);
    s.addShape(pres.shapes.LINE, { x: 6.3, y: Math.min(y + 0.41, 2.97), w: 0.7, h: Math.abs(dy) || 0.001,
      line: { color: "94A3B8", width: 1.25, endArrowType: "triangle" }, flipV: dy < 0, objectName: nome("seta") });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.05, y: 2.45, w: 2.45, h: 1.05, fill: { color: C.text1 }, line: { color: C.text1 },
    rectRadius: 0.1, objectName: nome("final") });
  texto(s, "Score final", 7.25, 2.55, 2.1, 0.35, { fontFace: HEAD, fontSize: 16, bold: true, color: C.background1 });
  texto(s, "27 regras · um ponto fraco não é “pago”", 7.25, 2.92, 2.1, 0.5, { fontSize: 11, color: C.background1 });
  texto(s, [
    { text: "Por que 729 e não 1215? ", options: { bold: true } },
    { text: "o artigo usa 5 termos para segurança. Com 3 termos em todas as entradas, o sistema único equivalente tem 3⁶ = 729 regras." },
  ], 0.5, 4.78, 8.6, 0.4, { fontSize: 11, color: C.text2 });
}

// 11. Regras legíveis
{
  const s = conteudo("05. HIERARQUIA", "Regras que dá para ler",
    "Cada subsistema é uma tabela 3x3 que dá para conferir à mão. Exemplo: Viabilidade. Se o orçamento estoura, a viabilidade " +
    "é baixa, não importa a infraestrutura. A regra final é não compensatória: um ponto fraco limita a nota.", "Hierarquia");
  card(s, 0.5, 1.5, 5.3, 3.5, C.text1);
  texto(s, "Viabilidade (orçamento × infraestrutura)", 0.8, 1.7, 4.8, 0.35, { fontFace: HEAD, fontSize: 14, bold: true, color: C.background1 });
  const cab = { bold: true, color: C.accent1, fontSize: 13 };
  const cel = (t) => ({ text: t, options: { color: t === "Alta" ? C.accent2 : t === "Baixa" ? C.accent6 : C.background1, fontSize: 13, bold: true } });
  s.addTable([
    [{ text: "", options: cab }, { text: "Infra baixa", options: cab }, { text: "Infra média", options: cab }, { text: "Infra alta", options: cab }],
    [{ text: "Estoura", options: cab }, cel("Baixa"), cel("Baixa"), cel("Baixa")],
    [{ text: "Justo", options: cab }, cel("Baixa"), cel("Média"), cel("Alta")],
    [{ text: "Folgado", options: cab }, cel("Média"), cel("Alta"), cel("Alta")],
  ], { x: 0.8, y: 2.25, w: 4.7, colW: [1.25, 1.15, 1.15, 1.15], rowH: 0.55, fontFace: "Inter",
    border: { type: "solid", pt: 0.5, color: "334155" }, fill: { color: HEX.dk1 }, valign: "middle", objectName: nome("tabela") });
  texto(s, "Regra final", 6.15, 1.55, 3.3, 0.4, { fontFace: HEAD, fontSize: 17, bold: true });
  texto(s, [
    { text: "Duas ou mais respostas Baixas → Muito Baixo", options: { bullet: true, breakLine: true } },
    { text: "Uma Baixa → no máximo Médio", options: { bullet: true, breakLine: true } },
    { text: "Nenhuma Baixa → Médio, Alto ou Muito Alto, conforme o número de Altas", options: { bullet: true } },
  ], 6.15, 2.05, 3.35, 2.9, { fontSize: 14, paraSpaceAfter: 10 });
}

// 12. Ganha x perde
{
  const s = conteudo("05. HIERARQUIA", "O que se ganha e o que se perde",
    "A hierarquia não é de graça. Ganha: regras legíveis, menos regras, mais rápido. Perde: só há interação dentro de cada par; " +
    "o agrupamento foi escolha nossa; cada etapa defuzzifica e perde detalhe; e as regras foram escritas por nós, sem validação.",
    "Hierarquia");
  const col = (x, titulo, cor, sinal, itens) => {
    card(s, x, 1.5, 4.4, 3.5);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.75, w: 0.5, h: 0.5, fill: { color: cor }, line: { color: cor }, objectName: nome("icone") });
    texto(s, sinal, x + 0.3, 1.75, 0.5, 0.5, { fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" });
    texto(s, titulo, x + 0.95, 1.8, 3.2, 0.4, { fontFace: HEAD, fontSize: 18, bold: true });
    texto(s, itens.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < itens.length - 1 } })),
      x + 0.3, 2.45, 3.85, 2.45, { fontSize: 13, paraSpaceAfter: 6 });
  };
  col(0.5, "O que se ganha", C.accent2, "+", [
    "Regras legíveis: cada etapa é uma tabela 3×3",
    `${rt.regras.M3} → ${rt.regras.M4} regras para escrever e conferir`,
    `Mais rápido: ${num(rt.ms.M3)} ms → ${num(rt.ms.M4)} ms por destino`,
  ]);
  col(5.1, "O que se perde", C.accent6, "−", [
    "Só há interação dentro de cada par",
    "O agrupamento foi escolha nossa",
    "Cada etapa defuzzifica e perde detalhe",
    "Regras escritas por nós, sem validação",
  ]);
}

// 13. Ablação: desenho
pres.addSection({ title: "Ablação" });
{
  const s = conteudo("06. ABLAÇÃO", "Uma mudança de cada vez",
    `Para separar os efeitos, criamos dois modelos intermediários. M2: entradas corrigidas com as regras do M1. ` +
    `M3: o mesmo conhecimento do M4 num sistema único de 729 regras. Rodamos os 4 modelos em ${sim.n} perfis sorteados.`, "Ablação");
  const mods = [
    ["M1", "Artigo", "regras inferidas", rt.regras.M1],
    ["M2", "Entradas", "corrigidas, com as regras do M1", rt.regras.M2],
    ["M3", "Plano", "nossas regras, sistema único", rt.regras.M3],
    ["M4", "Hierárquico", "nossas regras, 4 etapas", rt.regras.M4],
  ];
  const trans = ["corrigir entradas", "trocar a lógica", "hierarquia"];
  mods.forEach(([k, t, d, n], i) => {
    const x = 0.5 + i * 2.35;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.75, w: 1.95, h: 2.1, fill: { color: MCOR[k] }, line: { color: MCOR[k] },
      rectRadius: 0.12, objectName: nome("modelo") });
    texto(s, k, x + 0.2, 1.9, 1.6, 0.5, { fontFace: HEAD, fontSize: 24, bold: true, color: C.background1 });
    texto(s, t, x + 0.2, 2.45, 1.6, 0.35, { fontSize: 14, bold: true, color: C.background1 });
    texto(s, d, x + 0.2, 2.8, 1.6, 0.5, { fontSize: 11, color: C.background1 });
    texto(s, `${n} regras`, x + 0.2, 3.4, 1.6, 0.3, { fontSize: 11, bold: true, color: C.background1 });
    if (i < 3) {
      s.addShape(pres.shapes.LINE, { x: x + 1.98, y: 2.8, w: 0.34, h: 0, line: { color: "94A3B8", width: 1.5, endArrowType: "triangle" },
        objectName: nome("seta") });
      texto(s, trans[i], x + 1.2, 4.0, 1.9, 0.5, { fontSize: 11, color: C.text2, align: "center" });
    }
  });
  texto(s, `${sim.n} perfis de usuário sorteados · 20 destinos · mesmo ranking comparado entre modelos vizinhos`,
    0.5, 4.7, 9, 0.35, { fontSize: 12, color: C.text2 });
}

// 14. Ablação: quanto muda
{
  const s = conteudo("06. ABLAÇÃO", "A hierarquia quase não muda o resultado",
    `Mesmo 1º lugar: ${pc(tr["M1->M2"].top1)} após corrigir as entradas, ${pc(tr["M2->M3"].top1)} após trocar a lógica das regras ` +
    `e ${pc(tr["M3->M4"].top1)} após a hierarquia. O que muda as recomendações são as correções e as regras; a redução de 729 para ` +
    `54 regras sai barata, mas não de graça.`, "Ablação");
  const lab = ["Corrigir entradas", "Trocar a lógica", "Hierarquia"];
  const ch = ["M1->M2", "M2->M3", "M3->M4"];
  grafico(s, pres.charts.BAR, [
    { name: "Mesmo 1º lugar", labels: lab, values: ch.map((c) => Math.round(tr[c].top1 * 100)) },
    { name: "Top-3 em comum", labels: lab, values: ch.map((c) => Math.round(tr[c].top3 * 100)) },
  ], 0.4, 1.45, 6.0, 3.75, { barDir: "col", barGapWidthPct: 60, chartColors: [HEX.dk1, HEX.accent1],
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, showValue: true, dataLabelFormatCode: '0"%"',
    dataLabelPosition: "outEnd", catAxisLabelFontSize: 11 });
  texto(s, pc(tr["M3->M4"].top1), 6.7, 1.75, 2.8, 1.1, { fontFace: HEAD, fontSize: 60, bold: true, color: C.accent2 });
  texto(s, `dos ${sim.n} usuários mantêm o mesmo 1º lugar com a hierarquia (729 → 54 regras)`, 6.7, 2.9, 2.8, 1.2,
    { fontSize: 14, color: C.text2 });
}

// 15. Ablação: empates
{
  const s = conteudo("06. ABLAÇÃO", "Empates vêm da lógica de soma de pesos",
    `Empate no 1º lugar: ${num(mo.M1.pct_empate_topo, 0)}% dos usuários no M1 e ${num(mo.M4.pct_empate_topo, 0)}% no M4. ` +
    `Como a soma de pesos foi inferida por nós, esse é um defeito da nossa leitura, e não dá para afirmar que o artigo empata. ` +
    `Problema evitável = o 1º lugar estoura o orçamento, é de outro tipo ou é menos seguro, havendo opção sem problema.`, "Ablação");
  const lab = ["M1", "M2", "M3", "M4"];
  grafico(s, pres.charts.BAR, [
    { name: "Empate no 1º lugar", labels: lab, values: lab.map((k) => Math.round(mo[k].pct_empate_topo)) },
    { name: "1º com problema evitável", labels: lab, values: lab.map((k) => Math.round(mo[k].pct_top1_evitavel)) },
  ], 0.4, 1.45, 6.0, 3.75, { barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent3, HEX.dk2],
    valAxisMinVal: 0, valAxisMaxVal: 70, valAxisMajorUnit: 10, showValue: true, dataLabelFormatCode: '0"%"',
    dataLabelPosition: "outEnd", catAxisLabelFontSize: 12 });
  card(s, 6.7, 1.55, 2.8, 3.45);
  texto(s, "Cuidado", 6.95, 1.75, 2.4, 0.35, { fontFace: HEAD, fontSize: 15, bold: true, color: C.accent6 });
  texto(s, "M1 e M2 usam a soma de pesos que nós inferimos. O empate é da nossa leitura, não necessariamente do artigo.",
    6.95, 2.2, 2.35, 2.6, { fontSize: 13 });
}

// 16. Estudo de caso: tabela
pres.addSection({ title: "Estudo de caso" });
{
  const s = conteudo("07. ESTUDO DE CASO", "O que cada um de nós receberia",
    "Cada membro definiu um perfil fictício. Mostramos o 1º lugar no modelo do artigo (M1), no nosso (M4) e o que sobra " +
    "num filtro sim/não sem tolerância.", "Estudo de caso");
  const cab = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: HEX.dk1 } } });
  const linhas = [[cab("Membro"), cab("Pediu"), cab("Artigo (M1)"), cab("Nosso (M4)"), cab("Filtro sim/não")]];
  membros.forEach((m) => {
    const p = m.membro;
    const t1 = m.M1[0].destino + (m.empate_M1 > 1 ? ` (+${m.empate_M1 - 1} empatados)` : "");
    linhas.push([
      { text: p.nome, options: { bold: true } },
      { text: `${p.tipos.join(" + ")} · ${reais(p.orcamento)} · ${p.pessoas} ${p.pessoas > 1 ? "pessoas" : "pessoa"} · ${["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"][p.mes - 1]}` },
      { text: t1, options: { color: m.empate_M1 > 1 ? C.accent6 : C.text1 } },
      { text: m.M4[0].destino, options: { bold: true, color: C.accent2 } },
      { text: m.filtro_sobreviventes.join(", ") || "nenhum destino", options: { color: m.filtro_sobreviventes.length ? C.text1 : C.accent6 } },
    ]);
  });
  s.addTable(linhas, { x: 0.5, y: 1.55, w: 9, colW: [1.45, 2.45, 2.0, 1.55, 1.55], rowH: 0.62, fontSize: 12, fontFace: "Inter",
    color: HEX.dk1, valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.lt2 }, fill: { color: "FFFFFF" },
    objectName: nome("tabela") });
  texto(s, "Perfis e destinos fictícios, criados para testar o protótipo.", 0.5, 4.85, 9, 0.3, { fontSize: 11, color: C.text2 });
}

// 17. Estudo de caso: números
{
  const s = conteudo("07. ESTUDO DE CASO", "Fuzzy sempre devolve uma resposta",
    `O filtro sim/não deixou ${semFiltro} de ${membros.length} membros sem nenhuma sugestão. No perfil do ${pior.membro.nome}, ` +
    `o M1 empatou ${pior.empate_M1} destinos em 1º lugar, ${pior.empate_problemas_M1} deles com problema.`, "Estudo de caso");
  const stats = [
    [`${semFiltro} de ${membros.length}`, "membros sem nenhuma sugestão no filtro sim/não"],
    [`${pior.empate_M1}`, `destinos empatados em 1º no M1 (perfil do ${pior.membro.nome})`],
    [`${pior.empate_problemas_M1}`, "desses empatados têm algum problema"],
  ];
  stats.forEach(([n, d], i) => {
    const x = 0.5 + i * 3.07;
    card(s, x, 1.6, 2.85, 3.3, i === 0 ? C.text1 : C.background2);
    texto(s, n, x + 0.3, 1.9, 2.4, 1.2, { fontFace: HEAD, fontSize: i === 0 ? 40 : 54, bold: true, color: i === 0 ? C.accent1 : C.text1 });
    texto(s, d, x + 0.3, 3.2, 2.3, 1.4, { fontSize: 14, color: i === 0 ? C.background1 : C.text2 });
  });
}

// 18. Conclusão: o que vale para quem
pres.addSection({ title: "Conclusão" });
{
  const s = conteudo("08. CONCLUSÃO", "O que vale para quem",
    "Separar as conclusões pela origem: o que é crítica ao artigo, o que é sobre a nossa leitura dele, e o que é propriedade " +
    "do nosso modelo.", "Conclusão");
  const cols = [
    ["O artigo", C.accent2, ["4 falhas nas equações de entrada", "Resultados não reproduzíveis"]],
    ["Nossa leitura (M1)", C.accent4, [`Empates frequentes no 1º lugar`,
      `Mais sugestões ruins evitáveis (${num(mo.M1.pct_top1_evitavel, 0)}% × ${num(mo.M4.pct_top1_evitavel, 0)}%)`]],
    ["Nosso modelo", C.accent5, [`Hierarquia barata: 1º lugar igual em ${pc(tr["M3->M4"].top1)}`,
      "Sempre devolve um ranking"]],
  ];
  cols.forEach(([t, cor, itens], i) => {
    const x = 0.5 + i * 3.07;
    card(s, x, 1.55, 2.85, 3.45);
    pilula(s, t, x + 0.2, 1.8, 2.45, cor);
    texto(s, itens.map((it, j) => ({ text: it, options: { bullet: true, breakLine: j < itens.length - 1 } })),
      x + 0.25, 2.35, 2.4, 2.5, { fontSize: 14, paraSpaceAfter: 10 });
  });
}

// 19. Limitações e próximos passos
{
  const s = conteudo("08. CONCLUSÃO", "Limitações e próximos passos",
    "Ser transparente: dados e perfis inventados, regras do M1 inferidas e as do M4 escritas por nós. Próximos passos: " +
    "coletar preferências reais, avaliar com usuários, calibrar com ANFIS, recomendar para grupos e pedir as regras aos autores.",
    "Conclusão");
  card(s, 0.5, 1.5, 4.4, 3.5);
  texto(s, "Limitações", 0.8, 1.7, 3.8, 0.4, { fontFace: HEAD, fontSize: 18, bold: true });
  texto(s, [
    { text: "Destinos e perfis fictícios", options: { bullet: true, breakLine: true } },
    { text: "Regras do M1 inferidas; as do M4 são nossas, sem validação", options: { bullet: true, breakLine: true } },
    { text: "Perfis simulados não representam turistas reais", options: { bullet: true } },
  ], 0.8, 2.2, 3.85, 2.7, { fontSize: 14, paraSpaceAfter: 8 });
  card(s, 5.1, 1.5, 4.4, 3.5, C.text1);
  texto(s, "Próximos passos", 5.4, 1.7, 3.8, 0.4, { fontFace: HEAD, fontSize: 18, bold: true, color: C.accent1 });
  texto(s, [
    { text: "Rodar com preferências reais", options: { bullet: true, breakLine: true } },
    { text: "Avaliar as recomendações com usuários", options: { bullet: true, breakLine: true } },
    { text: "Calibrar pertinências (ANFIS)", options: { bullet: true, breakLine: true } },
    { text: "Recomendar para grupos", options: { bullet: true, breakLine: true } },
    { text: "Pedir a base de regras aos autores", options: { bullet: true } },
  ], 5.4, 2.2, 3.85, 2.7, { fontSize: 14, color: C.background1, paraSpaceAfter: 6 });
}

// 20. Encerramento
{
  const s = pres.addSlide({ masterName: "ENCERRAMENTO", sectionTitle: "Conclusão" });
  s.addText("Obrigado", { placeholder: "title" });
  barraCiano(s, 4.7, 3.12);
  s.addText("Perguntas?", { placeholder: "body" });
  s.addNotes("Encerramento e perguntas.");
}

(async () => {
  await pres.writeFile({ fileName: SAIDA });
  await applyTheme(SAIDA, THEME);
  console.log("Apresentação gerada:", SAIDA);
})();
