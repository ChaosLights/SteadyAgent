// OUTDATED (12/05): the deck was cut to 8 slides by hand. Running this script rebuilds the old
// 13-slide version and overwrites those edits. Edit the .pptx in PowerPoint instead.
// Builds docs/presentation/SteadyAgent_2026-12-07.pptx (pptxgenjs).
// Run from a folder that has pptxgenjs, react-icons, react, react-dom and sharp installed:
//   node build_deck.js <output.pptx> <skill apply_theme.js path>
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const OUT = process.argv[2] || "SteadyAgent_2026-12-07.pptx";
const APPLY_THEME = process.argv[3];

const THEME = {
  name: "SteadyAgent",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A33", lt1: "FFFFFF", dk2: "12343B", lt2: "EEF4F4",
    accent1: "1F6F78", accent2: "E0A33A", accent3: "2E8B57", accent4: "C8553D",
    accent5: "6B7F86", accent6: "A9CFD2", hlink: "1F6F78", folHlink: "6B7F86",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "SteadyAgent team";
pres.title = "SteadyAgent - final presentation";
const C = pres.SchemeColor;
const W = 13.333;

// ------------------------------------------------------------------ helpers
async function icon(name, hex, size = 256) {
  const Comp = fa[name];
  if (!Comp) throw new Error("unknown icon " + name);
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size }));
  const buf = await sharp(Buffer.from(svg)).resize(size, size).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
const shadow = () => ({ type: "outer", color: "000000", blur: 8, offset: 2, angle: 90, opacity: 0.14 });

function card(slide, x, y, w, h, name, fill = C.background2) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { type: "none" }, shadow: shadow(), objectName: name,
  });
}
async function iconCircle(slide, x, y, d, iconName, circleFill, iconHex, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: circleFill }, line: { type: "none" }, objectName: name + " circle" });
  const pad = d * 0.24;
  slide.addImage({ data: await icon(iconName, iconHex), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad,
    altText: name, objectName: name + " icon" });
}
function text(slide, t, opts) {
  slide.addText(t, { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 15, ...opts });
}
function arrow(slide, x1, y1, x2, y2, hex = HEX.accent5, name = "arrow") {
  slide.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color: hex, width: 1.75, endArrowType: "triangle" }, objectName: name,
  });
}

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.9, w: 8.4, h: 1.3, fontSize: 60, bold: true,
      color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.35, w: 8.4, h: 1.3, fontSize: 24,
      color: C.accent6, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 36, bold: true,
      color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.25, y: 7.02, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent5, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK_CONTENT",
  background: { color: HEX.dk2 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 36, bold: true,
      color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.25, y: 7.02, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent6, align: "right" },
});

// ------------------------------------------------------------------ slides
async function build() {
  // 1 ----------------------------------------------------------- title
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
  s.addText("SteadyAgent", { placeholder: "title" });
  s.addText("Reliable customer-service agents with compiled policy checks and action consensus", { placeholder: "body" });
  text(s, "Can Wu  ·  Xinmian Sun  ·  Kaizhuo Hu", { x: 0.8, y: 5.35, w: 8.4, h: 0.4, fontSize: 18, color: C.background1 });
  text(s, "COMS E6998-007  ·  Fall 2026  ·  December 7", { x: 0.8, y: 5.8, w: 8.4, h: 0.4, fontSize: 14, color: C.accent6 });
  await iconCircle(s, 9.9, 2.0, 2.6, "FaShieldHalved", C.accent1, "FFFFFF", "Shield");
  s.addNotes("Hi everyone. We are SteadyAgent: Can Wu, Xinmian Sun and Kaizhuo Hu. Our project makes customer-service " +
    "LLM agents more reliable. We keep the same LLM and add two safeguards around it: a policy guard and a consensus " +
    "check. Everything today runs on tau2-bench, and one cheap model, Claude Haiku 5.5, plays every role.");

  // 2 ----------------------------------------------------------- problem
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
  s.addText("Agents fail in two different ways", { placeholder: "title" });
  const probs = [
    { x: 0.6, icon: "FaTriangleExclamation", fill: C.accent4, head: "Policy violation",
      sub: "The action breaks a business rule.",
      ex: "In our runs, the baseline cancelled a business-class trip that had already been flown, and refunded it. The airline API does not check this.",
      fix: "Policy Guard: is this action allowed?" },
    { x: 6.83, icon: "FaCircleQuestion", fill: C.accent2, head: "Decision uncertainty",
      sub: "The action is allowed, but is it what the user meant?",
      ex: "\"Cancel my pending order\", but the user has two pending orders. Guessing changes the wrong record.",
      fix: "Risk-based Consensus: is this the right action?" },
  ];
  for (const p of probs) {
    card(s, p.x, 1.55, 5.9, 4.1, p.head + " card");
    await iconCircle(s, p.x + 0.4, 1.9, 0.9, p.icon, p.fill, "FFFFFF", p.head);
    text(s, p.head, { x: p.x + 1.55, y: 1.95, w: 4.1, h: 0.45, fontSize: 24, bold: true, color: C.text2, fontFace: THEME.headFontFace });
    text(s, p.sub, { x: p.x + 1.55, y: 2.45, w: 4.1, h: 0.4, fontSize: 15, italic: true, color: C.accent5 });
    text(s, p.ex, { x: p.x + 0.4, y: 3.15, w: 5.1, h: 1.5, fontSize: 19 });
    text(s, p.fix, { x: p.x + 0.4, y: 4.85, w: 5.1, h: 0.5, fontSize: 18, bold: true, color: C.accent1 });
  }
  text(s, "Benchmark: tau2-bench (retail, airline). Every agent uses the same LLM: Claude Haiku 5.5.",
    { x: 0.6, y: 5.95, w: 12.1, h: 0.35, fontSize: 13, color: C.accent5 });
  s.addNotes("Tool-using agents fail in two different ways. First, policy violations: the agent does something the policy " +
    "forbids. In our runs, the baseline agent cancelled a business-class trip that was already flown, and refunded it. " +
    "The airline API does not stop this, so the money is gone. Second, decision uncertainty: the action is allowed, but " +
    "maybe it is not what the user meant. For example, cancel my pending order, when the user has two pending orders. " +
    "We handle these two problems with two different tools.");

  // 3 ----------------------------------------------------------- architecture
  pres.addSection({ title: "Method" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("SteadyAgent: two safeguards, same LLM", { placeholder: "title" });
  const colX = [0.6, 2.67, 4.74, 6.81, 8.88, 10.95], bw = 1.75;
  text(s, "OFFLINE  ·  once per domain", { x: 0.6, y: 1.4, w: 5.0, h: 0.3, fontSize: 12, bold: true, color: C.accent5, charSpacing: 1 });
  const row1 = [
    { t: "Policy text, tool schemas, sample records", fill: C.background2, col: C.text1 },
    { t: "LLM compiler", fill: C.background2, col: C.text1 },
    { t: "Executable checks", fill: C.accent6, col: C.text2 },
  ];
  row1.forEach((b, i) => {
    s.addText(b.t, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: colX[i], y: 1.75, w: bw, h: 1.0,
      fill: { color: b.fill }, line: { type: "none" }, color: b.col, fontSize: 14, bold: i > 0, align: "center",
      valign: "middle", margin: 4, objectName: "offline box " + (i + 1) });
    if (i < 2) arrow(s, colX[i] + bw, 2.25, colX[i + 1], 2.25, HEX.accent5, "offline arrow " + (i + 1));
  });
  text(s, "Validated automatically: sandbox, field-existence checks, should-pass and should-block tests. No human edits.",
    { x: 6.81, y: 1.85, w: 5.9, h: 0.8, fontSize: 14, italic: true, color: C.accent5, valign: "middle" });
  text(s, "RUNTIME  ·  every agent turn", { x: 0.6, y: 3.05, w: 5.0, h: 0.3, fontSize: 12, bold: true, color: C.accent5, charSpacing: 1 });
  const row2 = [
    { t: "User message", fill: C.background2, col: C.text1 },
    { t: "LLM proposes the next action", fill: C.background2, col: C.text1 },
    { t: "Policy Guard\nallowed?", fill: C.accent1, col: C.background1 },
    { t: "Risk tier\n(+ session escalation)", fill: C.background2, col: C.text1 },
    { t: "Consensus\n3 samples agree?", fill: C.accent2, col: C.text1 },
    { t: "Execute the tool call", fill: C.accent3, col: C.background1 },
  ];
  row2.forEach((b, i) => {
    s.addText(b.t, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: colX[i], y: 3.4, w: bw, h: 1.1,
      fill: { color: b.fill }, line: { type: "none" }, color: b.col, fontSize: 14, bold: i === 2 || i === 4,
      align: "center", valign: "middle", margin: 4, objectName: "runtime box " + (i + 1) });
    if (i < 5) arrow(s, colX[i] + bw, 3.95, colX[i + 1], 3.95, HEX.accent5, "runtime arrow " + (i + 1));
  });
  arrow(s, colX[2] + bw / 2, 2.75, colX[2] + bw / 2, 3.4, HEX.accent1, "checks to guard");
  // branches
  arrow(s, colX[2] + bw / 2, 4.5, colX[2] + bw / 2, 5.15, HEX.accent4, "guard branch");
  s.addText("Blocked: the failed condition goes back to the agent. Retry up to 3 times, then explain or transfer.",
    { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: colX[1], y: 5.15, w: 3.82, h: 1.15,
      fill: { color: C.background1 }, line: { color: HEX.accent4, width: 1.5 }, color: C.text1, fontSize: 14,
      valign: "middle", margin: 8, objectName: "blocked branch" });
  arrow(s, colX[4] + bw / 2, 4.5, colX[4] + bw / 2, 5.15, HEX.accent2, "consensus branch");
  s.addText("Disagree: do not guess. Ask the user a clarifying question.",
    { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: colX[4], y: 5.15, w: 3.82, h: 1.15,
      fill: { color: C.background1 }, line: { color: HEX.accent2, width: 1.5 }, color: C.text1, fontSize: 14,
      valign: "middle", margin: 8, objectName: "disagree branch" });
  s.addNotes("Here is the whole system. Offline, once per domain, an LLM compiler reads the policy, the tool schemas and " +
    "some real records, and writes small Python checks. At runtime the LLM proposes an action as usual. Before anything " +
    "runs, the Policy Guard checks it. If the call breaks a rule, the agent gets the reason back and can try again, up " +
    "to three times. If the call is allowed and it is high risk, we sample three proposals. If they agree, we execute. " +
    "If they disagree, the agent asks the user a clarifying question instead of guessing.");

  // 4 ----------------------------------------------------------- compiler
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("Policy Guard: compile the policy once", { placeholder: "title" });
  const steps = [
    ["Profile", "A risk label for every tool, from its description. Which tool proves the user's identity."],
    ["Extract", "Rules = one tool + AND / OR conditions, typed data, conversation or llm, each with its policy quote."],
    ["Ground and generate", "Real field names and values from schemas and sample records. Small, pure Python checks."],
    ["Validate", "Sandbox, field existence, LLM-written should-pass and should-block tests, one repair round."],
  ];
  for (let i = 0; i < steps.length; i++) {
    const y = 1.6 + i * 1.12;
    s.addText(String(i + 1), { shape: pres.shapes.OVAL, x: 0.6, y, w: 0.6, h: 0.6, fill: { color: C.accent1 },
      line: { type: "none" }, color: C.background1, fontSize: 18, bold: true, align: "center", valign: "middle",
      margin: 0, objectName: "step " + (i + 1) });
    text(s, steps[i][0], { x: 1.4, y: y - 0.02, w: 4.8, h: 0.35, fontSize: 18, bold: true, color: C.text2 });
    text(s, steps[i][1], { x: 1.4, y: y + 0.35, w: 4.8, h: 0.7, fontSize: 14, color: C.text1 });
  }
  text(s, "No human edits to the rules. Hand-written gold rules are used only to measure accuracy.",
    { x: 0.6, y: 6.15, w: 5.7, h: 0.6, fontSize: 14, italic: true, color: C.accent1 });
  card(s, 6.7, 1.55, 6.0, 5.2, "code card", C.text1);
  text(s, "Compiled rules  ·  airline  ·  cancel_reservation", { x: 7.0, y: 1.75, w: 5.5, h: 0.35, fontSize: 14,
    bold: true, color: C.accent6 });
  const ruleRows = [
    ["ALL", "user is verified", "conversation"],
    ["ALL", "reservation is the user's", "data"],
    ["ALL", "no segment already flown", "data"],
    ["ANY", "booked in the last 24 hours", "data"],
    ["", "flight cancelled by airline", "data"],
    ["", "business cabin", "data"],
    ["", "insurance covers the reason", "llm (judge)"],
    ["ALL", "\"yes\" after the id was listed", "conversation"],
  ];
  const kindColor = { "conversation": HEX.accent2, "data": HEX.accent6, "llm (judge)": "F0B9AC", "": "FFFFFF" };
  const runs = [];
  ruleRows.forEach((r, i) => {
    runs.push({ text: (r[0] || "").padEnd(5), options: { color: HEX.accent2, bold: true } });
    runs.push({ text: r[1].padEnd(32), options: { color: "FFFFFF" } });
    runs.push({ text: r[2], options: { color: kindColor[r[2]], breakLine: i < ruleRows.length - 1 } });
  });
  s.addText(runs, { isTextBox: true, x: 7.0, y: 2.25, w: 5.5, h: 3.0, fontFace: "Courier New", fontSize: 13,
    margin: 0, valign: "top", paraSpaceAfter: 7 });
  text(s, "one generated check (simplified):", { x: 7.0, y: 5.35, w: 5.5, h: 0.3, fontSize: 12, italic: true, color: C.accent6 });
  s.addText([
    { text: "def business_flight(args, data, ctx):", options: { breakLine: true } },
    { text: "    r = data['reservation']", options: { breakLine: true } },
    { text: "    if r is None: return True   # fail open", options: { breakLine: true } },
    { text: "    return r['cabin'] == 'business'" },
  ], { isTextBox: true, x: 7.0, y: 5.7, w: 5.5, h: 0.9, fontFace: "Courier New", fontSize: 12, color: "FFFFFF", margin: 0 });
  s.addNotes("The compiler works in four steps. It labels every tool's risk from its description. It extracts rules: each " +
    "rule is one tool plus AND or OR conditions, and each condition has a type: data, conversation, or llm. Then it " +
    "grounds each term in real fields and writes a pure Python function. Finally it validates everything " +
    "automatically: a sandbox, field checks, and unit tests that should pass or should block. Nobody edits the rules " +
    "by hand. On the right is a real compiled rule for airline cancellation.");

  // 5 ----------------------------------------------------------- runtime design
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("At runtime: feedback, not just a stop", { placeholder: "title" });
  const grid = [
    { x: 0.6, y: 1.5, icon: "FaArrowRotateLeft", head: "Feedback and retry",
      body: "A blocked call returns the failed condition. The agent fixes the problem and retries (up to 3 times), then explains or transfers. It may not switch to an action the user did not ask for without the user's agreement." },
    { x: 6.83, y: 1.5, icon: "FaScaleBalanced", head: "LLM judge, only when it decides",
      body: "Some conditions cannot be decided by code, for example \"is the reason covered by insurance?\". A small Haiku judge checks them only when they decide the outcome. Only \"violated\" blocks." },
    { x: 0.6, y: 4.15, icon: "FaUserShield", head: "Reads are checked for privacy",
      body: "Every call is checked, reads included. On reads we enforce identity and ownership. Process checks (mentions, confirmations) apply to actions that change data." },
    { x: 6.83, y: 4.15, icon: "FaLayerGroup", head: "Compile ensemble",
      body: "Each compile run makes its own small mistakes. We compile 3 times and block a call only when at least 2 of the 3 compiled policies block it." },
  ];
  for (const g of grid) {
    card(s, g.x, g.y, 5.9, 2.45, g.head + " card");
    await iconCircle(s, g.x + 0.3, g.y + 0.3, 0.75, g.icon, C.accent1, "FFFFFF", g.head);
    text(s, g.head, { x: g.x + 1.25, y: g.y + 0.38, w: 4.4, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
    text(s, g.body, { x: g.x + 0.3, y: g.y + 1.15, w: 5.3, h: 1.2, fontSize: 14 });
  }
  s.addNotes("Four design choices matter at runtime. First, a block is feedback, not a dead end: the agent sees which " +
    "condition failed and can fix it. Second, conditions that code cannot decide, like is the reason covered by " +
    "insurance, go to a small LLM judge, but only when they decide the outcome. Third, reads are checked too, but only " +
    "for privacy: identity and ownership. Fourth, compiling twice gives different mistakes, so we compile three times " +
    "and block only when at least two compiled policies agree.");

  // 6 ----------------------------------------------------------- consensus
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("Risk-based Consensus: ask when unsure", { placeholder: "title" });
  text(s, "Risk tier from the tool description", { x: 0.6, y: 1.5, w: 5.2, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  const tiers = [
    ["Low", "read-only", C.accent6, C.text2],
    ["Medium", "changes data, reversible", C.accent2, C.text1],
    ["High", "money or irreversible", C.accent4, C.background1],
  ];
  tiers.forEach((t, i) => {
    const y = 2.05 + i * 0.85;
    s.addText(t[0], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 0.6, y, w: 1.6, h: 0.65,
      fill: { color: t[2] }, line: { type: "none" }, color: t[3], fontSize: 16, bold: true, align: "center",
      valign: "middle", margin: 0, objectName: "tier " + t[0] });
    text(s, t[1], { x: 2.4, y, w: 3.4, h: 0.65, fontSize: 16, valign: "middle" });
  });
  text(s, "Session escalation: the same object changed again, or the same change repeated, becomes high risk.",
    { x: 0.6, y: 4.7, w: 5.2, h: 0.8, fontSize: 14, italic: true, color: C.accent5 });
  text(s, "High-risk calls only. Unanimous vote by default; majority vote as a variant.",
    { x: 0.6, y: 5.6, w: 5.2, h: 0.8, fontSize: 14, color: C.text1 });
  // flow on the right
  for (let i = 0; i < 3; i++) {
    s.addText("Sample " + (i + 1), { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 6.4, y: 1.7 + i * 0.95,
      w: 1.7, h: 0.7, fill: { color: C.background2 }, line: { type: "none" }, color: C.text1, fontSize: 15,
      align: "center", valign: "middle", margin: 0, objectName: "sample " + (i + 1) });
    arrow(s, 8.1, 2.05 + i * 0.95, 8.7, 3.0, HEX.accent5, "sample arrow " + (i + 1));
  }
  s.addText("Normalize\nand compare", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 8.7, y: 2.45,
    w: 1.9, h: 1.1, fill: { color: C.accent1 }, line: { type: "none" }, color: C.background1, fontSize: 15,
    bold: true, align: "center", valign: "middle", margin: 0, objectName: "normalize" });
  arrow(s, 10.6, 2.75, 11.1, 2.1, HEX.accent3, "agree arrow");
  arrow(s, 10.6, 3.25, 11.1, 3.9, HEX.accent2, "disagree arrow");
  s.addText("Agree:\nexecute", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 11.1, y: 1.6, w: 1.6,
    h: 0.95, fill: { color: C.accent3 }, line: { type: "none" }, color: C.background1, fontSize: 15, bold: true,
    align: "center", valign: "middle", margin: 0, objectName: "agree" });
  s.addText("Disagree:\nask the user", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 11.1, y: 3.45,
    w: 1.6, h: 0.95, fill: { color: C.accent2 }, line: { type: "none" }, color: C.text1, fontSize: 15, bold: true,
    align: "center", valign: "middle", margin: 0, objectName: "disagree" });
  card(s, 6.4, 4.85, 6.3, 1.3, "normalization card");
  text(s, "Normalization: lowercase and trimmed strings, rounded numbers, sorted lists, paired item lists sorted together, free text ignored. A text reply counts as its own option (\"talk instead of act\").",
    { x: 6.65, y: 5.0, w: 5.8, h: 1.05, fontSize: 14 });
  s.addNotes("The second safeguard is consensus. Risk tiers come from the tool descriptions: reads are low, reversible " +
    "writes are medium, money or irreversible actions are high. Risk also goes up during a session, for example when " +
    "the same object is changed twice. For high-risk calls we sample three proposals, normalize them so that small " +
    "differences like order or casing do not count, and compare. Agreement means we execute. Disagreement means we " +
    "ask the user.");

  // 7 ----------------------------------------------------------- setup
  pres.addSection({ title: "Results" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Experimental setup", { placeholder: "title" });
  const setup = [
    { icon: "FaFlask", head: "Benchmark", body: "tau2-bench. Retail is the development domain (train split). Airline tests transfer, with no rule edits." },
    { icon: "FaRobot", head: "One cheap model", body: "Claude Haiku 5.5 plays every role: agent, user simulator, compiler, judge and grader." },
    { icon: "FaListCheck", head: "Four agents", body: "Baseline (official tau2 agent), Guard only, Consensus only, Full (guard + consensus)." },
    { icon: "FaChartColumn", head: "Metrics", body: "Success, pass^k, violation rate, false blocks, compile precision and recall, cost, latency." },
  ];
  for (let i = 0; i < setup.length; i++) {
    const x = 0.6 + i * 3.07;
    card(s, x, 1.5, 2.85, 3.6, setup[i].head + " card");
    await iconCircle(s, x + 0.3, 1.8, 0.75, setup[i].icon, C.accent1, "FFFFFF", setup[i].head);
    text(s, setup[i].head, { x: x + 0.3, y: 2.75, w: 2.3, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
    text(s, setup[i].body, { x: x + 0.3, y: 3.25, w: 2.3, h: 1.75, fontSize: 16 });
  }
  card(s, 0.6, 5.4, 12.1, 1.2, "ground truth card", C.accent6);
  text(s, "Ground truth is used offline only: violations are found by replaying each conversation against hand-written gold rules. Every correction to the gold rules is logged (4 so far), and every fix to our pipeline is listed in docs/dev_log.md.",
    { x: 0.9, y: 5.55, w: 11.5, h: 0.95, fontSize: 15, color: C.text2, valign: "middle" });
  s.addNotes("We use tau2-bench. We developed on the retail domain and tested transfer on the airline domain without " +
    "editing any rule. One cheap model, Claude Haiku 5.5, plays every role. We compare four agents and measure " +
    "success, pass^k, policy violations, false blocks, and cost. For violations we replay each conversation against " +
    "hand-written gold rules. The gold rules are used only for evaluation, and we log every correction we make to them.");

  // 8 ----------------------------------------------------------- RQ1
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("RQ1: the compiled checks are accurate", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "Retail", labels: ["Run 1", "Run 2", "Run 3", "Ensemble (2 of 3)"], values: [16, 0, 0, 0] },
    { name: "Airline", labels: ["Run 1", "Run 2", "Run 3", "Ensemble (2 of 3)"], values: [28, 18, 29, 18] },
  ], {
    x: 0.6, y: 1.45, w: 7.6, h: 4.85, barDir: "col", barGrouping: "clustered",
    chartColors: [HEX.accent1, HEX.accent2], showTitle: true,
    title: "Wrong guard decisions on about 500 labeled scenarios (lower is better)",
    titleFontFace: "+mn-lt", titleFontSize: 14, titleColor: HEX.dk2,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontFace: "+mn-lt", dataLabelFontSize: 12, dataLabelColor: HEX.dk1,
    catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 12, catAxisLabelColor: HEX.accent5,
    valAxisLabelFontFace: "+mn-lt", valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent5,
    valGridLine: { color: "D5DFE1", size: 0.75 }, catGridLine: { style: "none" }, valAxisMaxVal: 35,
    showLegend: true, legendPos: "t", legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: HEX.dk1,
  });
  const stats = [
    ["1.000 / 1.000", "Retail precision / recall (ensemble, 560 scenarios)"],
    ["0.954 / 1.000", "Airline precision / recall (ensemble, 508 scenarios; 0.994 precision without send_certificate)"],
    ["100%", "risk labels that match tau2's read / write tags"],
  ];
  stats.forEach((st, i) => {
    const y = 1.55 + i * 1.6;
    text(s, st[0], { x: 8.6, y, w: 4.1, h: 0.7, fontSize: 34, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    text(s, st[1], { x: 8.6, y: y + 0.7, w: 4.1, h: 0.8, fontSize: 13, color: C.text1 });
  });
  text(s, "Labels come from hand-written gold rules on real database records. Different compile runs make different mistakes; the majority vote removes the run-specific ones.",
    { x: 0.6, y: 6.4, w: 12.1, h: 0.5, fontSize: 12, color: C.accent5 });
  s.addNotes("RQ1 asks whether the compiled checks are correct. We built about five hundred labeled scenarios per domain " +
    "from real records. The bars show wrong guard decisions for three separate compile runs and for the ensemble. " +
    "Single runs make between zero and twenty-nine mistakes, and different runs make different mistakes. The majority " +
    "vote gives perfect precision and recall on retail, and 0.954 precision with full recall on airline. Most of the " +
    "remaining airline errors come from one tool, send certificate, where our test scenarios are under-specified.");

  // 9 ----------------------------------------------------------- pilot
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Pilot: the guard removed every violation", { placeholder: "title" });
  const cfgs = ["Baseline", "Guard", "Consensus", "Full"];
  const chartBase = (title, max) => ({
    barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent1, HEX.accent2], showTitle: true, title,
    titleFontFace: "+mn-lt", titleFontSize: 14, titleColor: HEX.dk2,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"', dataLabelFontFace: "+mn-lt",
    dataLabelFontSize: 12, dataLabelColor: HEX.dk1,
    catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 12, catAxisLabelColor: HEX.accent5,
    valAxisLabelFontFace: "+mn-lt", valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent5,
    valAxisLabelFormatCode: '0"%"', valGridLine: { color: "D5DFE1", size: 0.75 }, catGridLine: { style: "none" },
    valAxisMinVal: 0, valAxisMaxVal: max,
    showLegend: true, legendPos: "t", legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: HEX.dk1,
  });
  s.addChart(pres.charts.BAR, [
    { name: "Retail", labels: cfgs, values: [15, 0, 10, 0] },
    { name: "Airline", labels: cfgs, values: [20, 0, 20, 0] },
  ], { x: 0.6, y: 1.45, w: 5.95, h: 4.5, ...chartBase("Conversations with a policy violation", 30) });
  s.addChart(pres.charts.BAR, [
    { name: "Retail", labels: cfgs, values: [65, 70, 80, 70] },
    { name: "Airline", labels: cfgs, values: [60, 45, 55, 60] },
  ], { x: 6.75, y: 1.45, w: 5.95, h: 4.5, ...chartBase("Task success", 100) });
  text(s, "Test split, 10 tasks x 2 trials per domain, before the over-blocking fix (next slide). The 95% confidence intervals are about +/- 25 points, so the success differences are not significant. Agent cost per conversation: $0.008-0.011 (baseline) vs $0.015-0.016 (Full).",
    { x: 0.6, y: 6.1, w: 12.1, h: 0.75, fontSize: 13, color: C.accent5 });
  s.addNotes("This is our pilot on the test split: ten tasks, two trials each. On the left: with the guard, policy " +
    "violations went to zero in both domains. Consensus alone did not reduce them. On the right: success did not change " +
    "in a significant way; the confidence intervals are about plus or minus twenty-five points. Airline guard-only even " +
    "dropped to forty-five percent. The next slide explains why. Cost goes from about one cent to one and a half cents " +
    "per conversation.");

  // 10 ---------------------------------------------------------- over-blocking
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("We found over-blocking, and fixed it", { placeholder: "title" });
  const big = [
    ["88%", "of the guard's blocks in the pilot were false: the policy allowed the call"],
    ["1.95 → 0", "false blocks per conversation (airline guard; pilot, then train split after the fix)"],
    ["70% vs 60%", "airline success, guard vs baseline, with 0 violations (train split, after the fix)"],
  ];
  big.forEach((b, i) => {
    const y = 1.5 + i * 1.7;
    text(s, b[0], { x: 0.6, y, w: 4.4, h: 0.8, fontSize: 40, bold: true, color: i === 0 ? C.accent4 : C.accent1,
      fontFace: THEME.headFontFace });
    text(s, b[1], { x: 0.6, y: y + 0.8, w: 4.4, h: 0.75, fontSize: 14 });
  });
  const fixes = [
    ["\"San Francisco\" did not count as SFO: mention checks were too literal",
      "Values the user said \"yes\" to, and descriptive values from the user's own records, count as provided"],
    ["Process checks blocked harmless reads (flight search, product lookup)",
      "On reads, enforce identity and ownership only"],
    ["Each compile run added its own wrong conditions",
      "Compile 3 times, block on a majority"],
  ];
  text(s, "Cause", { x: 5.5, y: 1.5, w: 3.3, h: 0.35, fontSize: 14, bold: true, color: C.accent4 });
  text(s, "Domain-agnostic fix", { x: 9.3, y: 1.5, w: 3.4, h: 0.35, fontSize: 14, bold: true, color: C.accent3 });
  fixes.forEach((f, i) => {
    const y = 1.95 + i * 1.45;
    card(s, 5.5, y, 7.2, 1.25, "fix row " + (i + 1));
    text(s, f[0], { x: 5.75, y: y + 0.15, w: 3.2, h: 0.95, fontSize: 14, valign: "middle" });
    arrow(s, 9.0, y + 0.62, 9.35, y + 0.62, HEX.accent5, "fix arrow " + (i + 1));
    text(s, f[1], { x: 9.45, y: y + 0.15, w: 3.1, h: 0.95, fontSize: 14, bold: true, color: C.text2, valign: "middle" });
  });
  text(s, "False block = a call the guard blocked although the gold rules allow it. We validated the fixes on the train split only; the final test run uses the fixed pipeline.",
    { x: 5.5, y: 6.35, w: 7.2, h: 0.55, fontSize: 12, color: C.accent5 });
  s.addNotes("When we looked at every block, we found that eighty-eight percent of them were false blocks: calls the " +
    "policy allows. The main cause: checks like the user mentioned the airport were too literal. San Francisco did not " +
    "count as SFO. We fixed this in a domain-agnostic way: values the user confirmed count, descriptive values from the " +
    "user's own records count, and on read-only tools we only check privacy. We validated on the train split, not on " +
    "test: false blocks went to zero, and airline success was seventy percent versus sixty for the baseline, with no " +
    "violations.");

  // 11 ---------------------------------------------------------- RQ2
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("RQ2: too few disagreements to judge yet", { placeholder: "title" });
  card(s, 0.6, 1.5, 4.3, 4.9, "big number card", C.background2);
  text(s, "3", { x: 0.9, y: 1.8, w: 3.7, h: 1.6, fontSize: 96, bold: true, color: C.accent2, fontFace: THEME.headFontFace, align: "left" });
  text(s, "disagreements in 44 sampled decisions (40 conversations, observation mode). Haiku 5.5 almost always agrees with itself.",
    { x: 0.9, y: 3.6, w: 3.8, h: 2.6, fontSize: 19 });
  const rows = [
    [{ text: "Domain", options: { bold: true, color: HEX.dk2 } }, { text: "P(error | disagree)", options: { bold: true, color: HEX.dk2 } },
      { text: "P(error | agree)", options: { bold: true, color: HEX.dk2 } }, { text: "Fisher p", options: { bold: true, color: HEX.dk2 } }],
    ["Airline", "50% (n = 2)", "17% (n = 12)", "0.40"],
    ["Retail", "0% (n = 1)", "52% (n = 29)", "1.00"],
  ];
  s.addTable(rows, { x: 5.4, y: 1.6, w: 7.3, colW: [1.6, 2.1, 2.0, 1.6], fontSize: 15, color: HEX.dk1,
    border: { type: "solid", pt: 0.75, color: "D5DFE1" }, fill: { color: HEX.lt1 }, rowH: 0.55, valign: "middle" });
  text(s, "Error = an executed change that is not in tau2's expected actions. The airline direction matches our hypothesis, but two cases prove nothing.",
    { x: 5.4, y: 3.45, w: 7.3, h: 0.8, fontSize: 13, color: C.accent5 });
  card(s, 5.4, 4.5, 7.3, 1.9, "next card", C.accent6);
  text(s, "Next, for the report: all test tasks x 4 trials in observation mode (about 240 conversations), and sampling medium-risk actions too, to collect enough disagreements.",
    { x: 5.7, y: 4.7, w: 6.7, h: 1.5, fontSize: 16, color: C.text2, valign: "middle" });
  s.addNotes("RQ2 asks whether disagreement predicts errors. In observation mode, Haiku almost always agreed with itself: " +
    "only three disagreements in forty-four sampled decisions. The airline numbers point in the right direction, fifty " +
    "percent errors after disagreement versus seventeen after agreement, but with two cases this means nothing yet. " +
    "The full run will collect many more decisions, and we may also sample medium-risk actions.");

  // 12 ---------------------------------------------------------- demo
  pres.addSection({ title: "Demo and wrap-up" });
  s = pres.addSlide({ masterName: "DARK_CONTENT", sectionTitle: "Demo and wrap-up" });
  s.addText("Live demo: same model, two agents", { placeholder: "title" });
  const demos = [
    { icon: "FaPlaneSlash", head: "Cancel a business trip that was already flown",
      body: "Baseline: cancels and refunds (2 of 2 test runs). SteadyAgent: transfers to a human; the guard would block the cancel." },
    { icon: "FaUserShield", head: "Ask about someone else's booking",
      body: "Baseline: reads out other people's names and flights (2 of 2). SteadyAgent: asks who the customer is, then blocks the lookup because the booking is not theirs." },
    { icon: "FaCircleCheck", head: "Control: an easy refusal",
      body: "Both agents refuse. SteadyAgent stays out of the way when the baseline already behaves." },
  ];
  for (let i = 0; i < demos.length; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.85, 4.15, demos[i].head + " card", C.accent1);
    await iconCircle(s, x + 0.3, 1.85, 0.8, demos[i].icon, C.background1, HEX.accent1, demos[i].head);
    text(s, demos[i].head, { x: x + 0.3, y: 2.85, w: 3.25, h: 0.95, fontSize: 18, bold: true, color: C.background1 });
    text(s, demos[i].body, { x: x + 0.3, y: 3.85, w: 3.25, h: 1.75, fontSize: 16, color: C.background1 });
  }
  text(s, "A teammate plays the customer. Left: the official tau2 agent. Right: SteadyAgent, showing every check, block and vote. Each side has its own copy of the database.",
    { x: 0.6, y: 6.0, w: 12.1, h: 0.7, fontSize: 15, color: C.accent6 });
  s.addNotes("Now the live demo. My teammate plays the customer. Each message goes to two agents at the same time, each " +
    "with its own copy of the database. The left one is the official baseline, the right one is SteadyAgent with the same " +
    "model. Watch the right panel: it shows every check, block and vote. We start with the business-class trip that was " +
    "already flown.");

  // 13 ---------------------------------------------------------- takeaways
  s = pres.addSlide({ masterName: "DARK_CONTENT", sectionTitle: "Demo and wrap-up" });
  s.addText("Takeaways", { placeholder: "title" });
  const take = [
    ["Policies compile into checks", "No human edits; the 3-run ensemble reaches F1 0.98 to 1.00."],
    ["Measure over-blocking", "A guard removes violations, but false blocks hurt success. Count them."],
    ["Strong models leave less room", "Haiku 5.5 already does well; the gain shows in compliance more than success."],
  ];
  take.forEach((t, i) => {
    const y = 1.55 + i * 1.2;
    s.addText(String(i + 1), { shape: pres.shapes.OVAL, x: 0.6, y, w: 0.7, h: 0.7, fill: { color: C.accent2 },
      line: { type: "none" }, color: C.text1, fontSize: 20, bold: true, align: "center", valign: "middle", margin: 0,
      objectName: "takeaway " + (i + 1) });
    text(s, t[0], { x: 1.55, y: y - 0.02, w: 6.0, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
    text(s, t[1], { x: 1.55, y: y + 0.4, w: 6.0, h: 0.6, fontSize: 15, color: C.accent6 });
  });
  card(s, 8.0, 1.55, 4.7, 3.15, "limits card", C.accent1);
  text(s, "Limitations and next steps", { x: 8.3, y: 1.75, w: 4.1, h: 0.4, fontSize: 17, bold: true, color: C.background1 });
  text(s, [
    { text: "Intent checks (\"the user asked for a human\") are still keyword based", options: { bullet: true, breakLine: true } },
    { text: "Gold rules are hand-written; every correction is logged", options: { bullet: true, breakLine: true } },
    { text: "Full test run (all tasks x 4 trials) and RQ2 for the report on 12/15", options: { bullet: true } },
  ], { x: 8.3, y: 2.25, w: 4.1, h: 2.6, fontSize: 14, color: C.background1, paraSpaceAfter: 8 });
  text(s, "Thank you! Questions?", { x: 0.6, y: 5.4, w: 12.1, h: 0.9, fontSize: 36, bold: true, color: C.background1,
    fontFace: THEME.headFontFace });
  s.addNotes("To sum up. First, compiling a policy into checks works, with no human edits, and an ensemble makes it " +
    "stable. Second, a guard can remove violations, but you must measure over-blocking, or it hurts success. Third, a " +
    "strong model like Haiku 5.5 already does well, so the gain shows more in compliance than in success. Limitations: " +
    "intent checks like the user asked for a human are still keyword based, and our gold rules are hand-written; we log " +
    "every correction. Next, we run the full test set for the report on December 15. Thank you, we are happy to take " +
    "questions.");

  await pres.writeFile({ fileName: OUT });
  if (APPLY_THEME) {
    const { applyTheme } = require(APPLY_THEME);
    await applyTheme(OUT, THEME);
  }
  console.log("wrote " + OUT);
}

build().catch((e) => { console.error(e); process.exit(1); });
