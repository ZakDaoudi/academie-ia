"use strict";
/* Académie IA — interface (JavaScript sans dépendance).
   Sécurité : tout texte venant du modèle ou de l'utilisateur est inséré avec textContent ;
   seul le HTML des modules (contenu rédigé et versionné dans le dépôt) passe par innerHTML. */

const $main = document.getElementById("main");
const $tip = document.getElementById("tooltip");
const SVGNS = "http://www.w3.org/2000/svg";
const LS_KEY = "academie.apprenant";
const cache = {};

// --- utilitaires ---------------------------------------------------------------------------
function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat(Infinity)) {
    if (c === null || c === undefined || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}
function s(tag, attrs = {}, ...children) {
  const el = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  for (const c of children) el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  return el;
}
async function api(path, options = {}) {
  const opts = { headers: { "Content-Type": "application/json" }, ...options };
  if (opts.body && typeof opts.body !== "string") opts.body = JSON.stringify(opts.body);
  const res = await fetch(path, opts);
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = typeof data.detail === "string" ? data.detail : "Une erreur est survenue.";
    throw new Error(detail);
  }
  return data;
}
async function cached(path) {
  if (!cache[path]) cache[path] = api(path);
  return cache[path];
}
function render(...nodes) {
  $main.replaceChildren(...nodes);
  $main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
function showTip(evt, text) {
  $tip.textContent = text;
  $tip.hidden = false;
  const x = Math.min(evt.clientX + 14, window.innerWidth - $tip.offsetWidth - 8);
  $tip.style.left = `${x}px`;
  $tip.style.top = `${evt.clientY + 14}px`;
}
function hideTip() { $tip.hidden = true; }
function tipOn(el, text) {
  el.addEventListener("pointermove", (e) => showTip(e, text));
  el.addEventListener("pointerleave", hideTip);
  el.setAttribute("tabindex", "0");
  el.setAttribute("aria-label", text);
  el.addEventListener("focus", () => {
    const r = el.getBoundingClientRect();
    showTip({ clientX: r.left + r.width / 2, clientY: r.top }, text);
  });
  el.addEventListener("blur", hideTip);
}

// --- apprenant (pseudonyme, local) ---------------------------------------------------------
function learner() {
  try { return JSON.parse(localStorage.getItem(LS_KEY)); } catch { return null; }
}
async function setLearner(team) {
  const current = learner();
  const id = current?.id || crypto.randomUUID();
  await api("/api/learners", { method: "POST", body: { learner_id: id, team } });
  localStorage.setItem(LS_KEY, JSON.stringify({ id, team }));
}
async function progress() {
  const l = learner();
  if (!l) return null;
  try { return await api(`/api/progress/${l.id}`); } catch { return null; }
}

// --- thème -------------------------------------------------------------------------------
(function theme() {
  const saved = localStorage.getItem("academie.theme");
  if (saved) document.documentElement.dataset.theme = saved;
  document.getElementById("theme").addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme
      ? document.documentElement.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("academie.theme", next);
  });
})();

// --- pages -------------------------------------------------------------------------------
function teamPicker(onDone) {
  const select = h("select", { id: "team" });
  cached("/api/teams").then((teams) => {
    select.append(h("option", { value: "" }, "Choisissez votre métier…"));
    teams.forEach((t) => select.append(h("option", { value: t }, t)));
    const l = learner();
    if (l) select.value = l.team;
  });
  const msg = h("p", { class: "small muted", role: "status" });
  const btn = h("button", { class: "btn", type: "button", onclick: async () => {
    if (!select.value) { msg.textContent = "Choisissez un métier."; return; }
    btn.disabled = true;
    try { await setLearner(select.value); msg.textContent = "Enregistré."; onDone?.(); }
    catch (e) { msg.textContent = e.message; }
    finally { btn.disabled = false; }
  } }, learner() ? "Mettre à jour" : "Commencer");
  return h("div", {},
    h("label", { for: "team" }, "Votre métier"),
    h("div", { class: "row" }, select, btn),
    msg,
    h("p", { class: "small muted" },
      "Aucun nom ni e-mail : un identifiant aléatoire est conservé dans votre navigateur pour suivre votre progression. Votre métier alimente les statistiques agrégées."));
}

async function pageHome() {
  const [mods, prog] = await Promise.all([cached("/api/modules"), progress()]);
  const done = new Set(prog?.modules_done || []);
  const next = mods.find((m) => !done.has(m.id));
  render(
    h("section", { class: "hero" },
      h("h1", {}, "Former vos équipes à utiliser l'IA générative, utilement et en sécurité"),
      h("p", { class: "muted" },
        "Un parcours court en 5 modules, un tuteur IA qui répond uniquement à partir du cours en citant ses sources, un atelier pour s'entraîner à formuler ses demandes, et un tableau de bord pour piloter l'adoption."),
      h("div", { class: "row" },
        h("a", { class: "btn", href: next ? `#/module/${next.id}` : "#/parcours" },
          prog && done.size ? (next ? `Reprendre : ${next.title}` : "Revoir le parcours") : "Découvrir le parcours"),
        h("a", { class: "btn secondary", href: "#/atelier" }, "Essayer l'atelier"))),
    h("div", { class: "grid grid-2" },
      h("div", { class: "card" },
        h("h2", { class: "mt0" }, learner() ? "Votre profil" : "Pour commencer"),
        teamPicker(() => pageHome())),
      h("div", { class: "card" },
        h("h2", { class: "mt0" }, "Votre progression"),
        prog
          ? h("div", {},
              h("p", {}, `${done.size} module(s) terminé(s) sur ${mods.length}.`),
              h("p", { class: "muted small" },
                prog.promptlab_best !== null
                  ? `Meilleur score à l'atelier : ${Math.round(prog.promptlab_best)}/100 (${prog.promptlab_attempts} essai(s)).`
                  : "Pas encore d'essai à l'atelier."))
          : h("p", { class: "muted" }, "Choisissez votre métier pour enregistrer votre progression (facultatif)."))),
    h("h2", {}, "Ce que vous allez trouver"),
    h("div", { class: "grid grid-4" },
      feature("Parcours", "5 modules de 15-20 min : comprendre, formuler, sécurité et AI Act, cas d'usage, déploiement.", "#/parcours"),
      feature("Tuteur sourcé", "Posez vos questions : réponses tirées du cours uniquement, avec les sections citées.", "#/module/m1"),
      feature("Atelier", "Rédigez une demande pour un cas concret et recevez une évaluation sur 5 critères.", "#/atelier"),
      feature("Pilotage", "Tableau de bord d'adoption par équipe, sur une organisation fictive.", "#/tableau-de-bord")),
    h("p", { class: "notice small" },
      "Pourquoi maintenant ? Depuis le 2 février 2025, l'article 4 du règlement européen sur l'IA demande aux organisations qui utilisent des systèmes d'IA de garantir un niveau suffisant de maîtrise de l'IA à leur personnel."),
  );
}
function feature(title, text, href) {
  return h("a", { class: "card", href, style: null }, h("h3", { class: "mt0" }, title), h("p", { class: "muted small" }, text));
}

async function pageParcours() {
  const [mods, prog] = await Promise.all([cached("/api/modules"), progress()]);
  const done = new Set(prog?.modules_done || []);
  render(
    h("h1", {}, "Le parcours"),
    h("p", { class: "muted" }, "Les modules 1 à 3 forment le socle commun recommandé pour tous. Chaque module se termine par un quiz de 5 questions."),
    h("div", { class: "grid grid-2" }, mods.map((m, i) =>
      h("article", { class: "card module-card" },
        h("div", { class: "row" },
          h("span", { class: "pill" }, `Module ${i + 1} · ${m.duration}`),
          i < 3 ? h("span", { class: "pill" }, "Socle commun") : null,
          done.has(m.id) ? h("span", { class: "pill done" }, "✓ Terminé") : null),
        h("h3", {}, m.title),
        h("ol", {}, m.objectives.map((o) => h("li", {}, o))),
        h("a", { class: "btn", href: `#/module/${m.id}` }, done.has(m.id) ? "Revoir" : "Commencer")))),
  );
}

async function pageModule(id) {
  let mod;
  try { mod = await cached(`/api/modules/${id}`); }
  catch { return render(h("p", {}, "Module introuvable. "), h("a", { href: "#/parcours" }, "Retour au parcours")); }
  const mods = await cached("/api/modules");
  const idx = mods.findIndex((m) => m.id === id);
  const lesson = h("div", { class: "lesson" });
  for (const sec of mod.sections) {
    const body = h("div", {});
    body.innerHTML = sec.html; // contenu rédigé et versionné dans le dépôt
    lesson.append(h("section", { id: sec.id }, h("h2", {}, sec.title), body));
  }
  const quizBox = h("div", { class: "card", id: "quiz" });
  render(
    h("p", { class: "small" }, h("a", { href: "#/parcours" }, "← Parcours"), ` · Module ${idx + 1} sur ${mods.length}`),
    h("h1", {}, mod.title),
    h("p", { class: "muted" }, `Durée : ${mod.duration}. Objectifs : ${mod.objectives.join(" ; ")}.`),
    h("div", { class: "reader" },
      h("div", {}, h("div", { class: "card" }, lesson), h("h2", {}, "Quiz de fin de module"), quizBox,
        idx < mods.length - 1
          ? h("p", {}, h("a", { class: "btn secondary", href: `#/module/${mods[idx + 1].id}` }, `Module suivant : ${mods[idx + 1].title} →`))
          : h("p", {}, h("a", { class: "btn secondary", href: "#/atelier" }, "Mettre en pratique dans l'atelier →"))),
      h("aside", { class: "side" },
        h("div", { class: "card toc" }, h("h3", { class: "mt0" }, "Sommaire"),
          mod.sections.map((sec) => h("a", { href: `#/module/${id}`, onclick: (e) => {
            e.preventDefault(); document.getElementById(sec.id)?.scrollIntoView({ behavior: "smooth" });
          } }, sec.title))),
        tutorBox(id))),
  );
  renderQuiz(id, quizBox);
}

function tutorBox(moduleId) {
  const log = h("div", { class: "chat", "aria-live": "polite" },
    h("div", { class: "msg bot" }, "Bonjour, je suis le tuteur du parcours. Je réponds uniquement à partir des modules, en citant les sections utilisées. Je suis une IA : vérifiez mes réponses."));
  const input = h("textarea", { id: "q", rows: "3", maxlength: "500", placeholder: "Ex. : Puis-je coller un tableau de salaires dans ChatGPT ?" });
  input.style.minHeight = "76px";
  const btn = h("button", { class: "btn", type: "submit" }, "Demander");
  const form = h("form", { onsubmit: async (e) => {
    e.preventDefault();
    const question = input.value.trim();
    if (question.length < 3) return;
    log.append(h("div", { class: "msg user" }, question));
    input.value = "";
    btn.disabled = true;
    const pending = h("div", { class: "msg bot muted" }, "Recherche dans le cours…");
    log.append(pending);
    log.scrollTop = log.scrollHeight;
    try {
      const r = await api("/api/tutor", { method: "POST", body: { question, module_id: moduleId } });
      const msg = h("div", { class: `msg bot${r.status === "donnees_personnelles" ? " notice warn" : ""}` }, r.answer);
      if (r.sources.length) {
        msg.append(h("span", { class: "src" }, "Sources : ",
          r.sources.map((src, i) => [i ? " · " : "",
            h("a", { href: `#/module/${src.module_id}`, onclick: (ev) => {
              if (src.module_id === moduleId) { ev.preventDefault(); document.getElementById(src.section_id)?.scrollIntoView({ behavior: "smooth" }); }
              else { sessionStorage.setItem("academie.scroll", src.section_id); }
            } }, `${src.module_title} › ${src.title}`)])));
      }
      pending.replaceWith(msg);
    } catch (err) {
      pending.replaceWith(h("div", { class: "msg bot notice err" }, err.message));
    } finally {
      btn.disabled = false;
      log.scrollTop = log.scrollHeight;
    }
  } },
    h("label", { for: "q", class: "small" }, "Votre question"), input, h("div", { class: "row" }, btn,
      h("span", { class: "small muted" }, "Ne saisissez pas de données personnelles.")));
  return h("div", { class: "card" }, h("h3", { class: "mt0" }, "Tuteur IA"), log, form);
}

async function renderQuiz(id, box) {
  const questions = await cached(`/api/quiz/${id}`);
  const form = h("form", {});
  questions.forEach((q, i) => {
    form.append(h("fieldset", { class: "q" }, h("legend", {}, `${i + 1}. ${q.q}`),
      q.choices.map((c, j) => h("label", {}, h("input", { type: "radio", name: `q${i}`, value: String(j), required: true }), " ", c)),
      h("p", { class: "fb", id: `fb${i}` })));
  });
  const result = h("p", { role: "status" });
  const btn = h("button", { class: "btn", type: "submit" }, "Valider mes réponses");
  form.append(h("div", { class: "row" }, btn), result);
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const answers = questions.map((_, i) => Number(form.querySelector(`input[name="q${i}"]:checked`)?.value ?? -1));
    if (answers.includes(-1)) { result.textContent = "Répondez à toutes les questions."; return; }
    btn.disabled = true;
    try {
      const l = learner();
      const r = await api(`/api/quiz/${id}`, { method: "POST", body: { answers, learner_id: l?.id || null } });
      r.corrections.forEach((c, i) => {
        const fb = form.querySelector(`#fb${i}`);
        fb.className = `fb ${c.correct ? "ok" : "ko"}`;
        fb.replaceChildren(
          c.correct ? "✓ Correct. " : `✗ Réponse attendue : « ${questions[i].choices[c.answer]} ». `,
          c.explanation, " ",
          c.section_id ? h("a", { href: `#/module/${id}`, onclick: (ev) => { ev.preventDefault(); document.getElementById(c.section_id)?.scrollIntoView({ behavior: "smooth" }); } }, "Revoir la section") : "");
      });
      result.textContent = `Score : ${r.good}/${r.total} (${r.score} %).`;
      if (l && r.score >= 60) {
        await api("/api/progress/module-done", { method: "POST", body: { learner_id: l.id, module_id: id } });
        result.textContent += " Module validé ✓";
      } else if (l) {
        result.textContent += " Il faut 60 % pour valider le module : relisez les sections indiquées et réessayez.";
      } else {
        result.textContent += " Choisissez votre métier sur la page d'accueil pour enregistrer votre progression.";
      }
    } catch (err) { result.textContent = err.message; }
    finally { btn.disabled = false; }
  });
  box.replaceChildren(form);
}

async function pageAtelier() {
  const scenarios = await cached("/api/scenarios");
  const select = h("select", { id: "scen" }, scenarios.map((sc) => h("option", { value: sc.id }, sc.title)));
  const situation = h("p", { class: "notice" });
  const showSituation = () => { situation.textContent = scenarios.find((x) => x.id === select.value).situation; };
  select.addEventListener("change", showSituation);
  showSituation();
  const prompt = h("textarea", { id: "prompt", maxlength: "2000", placeholder: "Écrivez ici la demande que vous enverriez à l'assistant IA…" });
  const out = h("div", { "aria-live": "polite" });
  const btn = h("button", { class: "btn", type: "submit" }, "Évaluer ma demande");
  const form = h("form", { onsubmit: async (e) => {
    e.preventDefault();
    btn.disabled = true;
    out.replaceChildren(h("p", { class: "muted" }, "Évaluation en cours…"));
    try {
      const r = await api("/api/promptlab", { method: "POST", body: { scenario_id: select.value, prompt: prompt.value, learner_id: learner()?.id || null } });
      out.replaceChildren(labResult(r, prompt));
    } catch (err) { out.replaceChildren(h("p", { class: "notice err" }, err.message)); }
    finally { btn.disabled = false; }
  } },
    h("label", { for: "scen" }, "Scénario"), h("div", {}, select), situation,
    h("label", { for: "prompt" }, "Votre demande"), prompt,
    h("div", { class: "row" }, btn, h("span", { class: "small muted" }, "Évaluée par une IA sur 5 critères. Ne saisissez pas de données personnelles : elles seraient bloquées.")));
  render(
    h("h1", {}, "Atelier : bien formuler ses demandes"),
    h("p", { class: "muted" }, "Choisissez un scénario, rédigez la demande que vous feriez à un assistant IA, puis améliorez-la à partir de l'évaluation. Les critères sont ceux du module 2 : rôle, contexte, tâche, contraintes, format."),
    h("div", { class: "grid grid-2" }, h("div", { class: "card" }, form), h("div", {}, out)),
  );
}

function labResult(r, promptEl) {
  if (r.status === "donnees_personnelles" || r.status === "invalide") {
    return h("div", { class: "notice warn" }, r.message);
  }
  const crit = Object.values(r.criteres);
  return h("div", { class: "card" },
    h("div", { class: "row" }, h("span", { class: "big" }, String(r.score)), h("span", { class: "muted" }, "/ 100")),
    r.message ? h("p", { class: "small muted" }, r.message) : null,
    h("div", { class: "scores" }, crit.map((c) => {
      const bar = h("span", {});
      bar.style.width = `${(c.note / 4) * 100}%`;
      return h("div", {},
        h("div", { class: "score-row" }, h("span", {}, c.label), h("div", { class: "meter", role: "img", "aria-label": `${c.label} : ${c.note} sur 4` }, bar), h("span", { class: "small" }, `${c.note}/4`)),
        c.commentaire ? h("p", { class: "small muted" }, c.commentaire) : null);
    })),
    r.points_forts?.length ? [h("h3", {}, "Points forts"), h("ul", {}, r.points_forts.map((x) => h("li", {}, x)))] : null,
    r.conseils?.length ? [h("h3", {}, "Pour progresser"), h("ul", {}, r.conseils.map((x) => h("li", {}, x)))] : null,
    r.demande_amelioree ? [h("h3", {}, "Exemple de demande améliorée"), h("pre", { class: "improved" }, r.demande_amelioree),
      h("button", { class: "btn secondary", type: "button", onclick: () => { promptEl.value = r.demande_amelioree; promptEl.focus(); } }, "Repartir de cette version")] : null,
  );
}

// --- tableau de bord -------------------------------------------------------------------------
async function pageDashboard(source = "demo") {
  const [d, mods] = await Promise.all([api(`/api/dashboard?source=${source}`), cached("/api/modules")]);
  const seg = h("div", { class: "seg", role: "group", "aria-label": "Source des données" },
    h("button", { type: "button", "aria-pressed": String(source === "demo"), onclick: () => pageDashboard("demo") }, "Organisation fictive"),
    h("button", { type: "button", "aria-pressed": String(source === "reel"), onclick: () => pageDashboard("reel") }, "Visiteurs du site"));
  const head = [
    h("h1", {}, "Tableau de bord d'adoption"),
    h("div", { class: "row" }, seg),
    h("p", { class: "notice small" }, source === "demo"
      ? "Données simulées : organisation fictive générée par un programme (aucune personne réelle), pour illustrer le pilotage d'un déploiement."
      : "Usage réel de ce site par ses visiteurs : données pseudonymes et agrégées par métier (aucun nom, aucune adresse IP)."),
  ];
  if (!d.learners) {
    return render(...head, h("p", { class: "muted" }, "Pas encore de données pour cette source."));
  }
  const teams = d.teams;
  const socle = Math.round(teams.reduce((a, t) => a + t.socle_pct * t.learners, 0) / d.learners);
  const quizTeams = teams.filter((t) => t.quiz_avg !== null);
  const quizAvg = quizTeams.length ? Math.round(quizTeams.reduce((a, t) => a + t.quiz_avg * t.learners, 0) / quizTeams.reduce((a, t) => a + t.learners, 0)) : null;
  render(
    ...head,
    h("div", { class: "grid grid-4" },
      stat("Apprenants", d.learners), stat("Actifs sur 7 jours", d.active_7d),
      stat("Socle commun terminé", `${socle} %`), stat("Score moyen aux quiz", quizAvg === null ? "—" : `${quizAvg} %`)),
    h("div", { class: "grid grid-2" },
      h("div", { class: "card" }, h("h2", { class: "mt0" }, "Socle commun terminé, par équipe"),
        h("p", { class: "small muted" }, "Part des apprenants ayant validé les modules 1 à 3."), barChart(teams)),
      h("div", { class: "card" }, h("h2", { class: "mt0" }, "Atelier : premier essai et meilleur score"),
        h("p", { class: "small muted" }, "Score moyen /100 des demandes rédigées, par équipe."),
        h("div", { class: "legend" }, h("span", {}, h("i", { class: "k1" }), "Premier essai"), h("span", {}, h("i", { class: "k2" }), "Meilleur score")),
        dumbbell(teams))),
    h("div", { class: "card" }, h("h2", { class: "mt0" }, "Apprenants actifs par semaine"),
      h("p", { class: "small muted" }, "Nombre d'apprenants ayant eu au moins une activité dans la semaine (8 dernières semaines)."), weekly(d.weekly)),
    h("div", { class: "card" }, h("h2", { class: "mt0" }, "Modules terminés par équipe (%)"),
      h("div", { class: "table-wrap" }, heatTable(teams, mods))),
  );
}
function stat(label, value) {
  return h("div", { class: "card stat" }, h("div", { class: "label" }, label), h("div", { class: "value" }, String(value)));
}
function barChart(teams) {
  const W = 480, rowH = 30, left = 150, right = 44, H = teams.length * rowH + 24;
  const x = (v) => left + (v / 100) * (W - left - right);
  const svg = s("svg", { class: "chart", viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Socle commun terminé par équipe" });
  [0, 50, 100].forEach((v) => {
    svg.append(s("line", { class: "gridline", x1: x(v), x2: x(v), y1: 0, y2: H - 18 }),
      s("text", { x: x(v), y: H - 4, "text-anchor": "middle" }, `${v} %`));
  });
  teams.forEach((t, i) => {
    const y = i * rowH + 6, w = Math.max(x(t.socle_pct) - left, 0), bh = 16;
    svg.append(s("text", { x: left - 8, y: y + 12, "text-anchor": "end", class: "lbl" }, t.team));
    if (w > 0) {
      const r = Math.min(4, w);
      svg.append(s("path", { class: "bar", d: `M${left},${y} h${w - r} a${r},${r} 0 0 1 ${r},${r} v${bh - 2 * r} a${r},${r} 0 0 1 -${r},${r} h-${w - r} z` }));
    }
    svg.append(s("text", { x: x(t.socle_pct) + 6, y: y + 12 }, `${t.socle_pct} %`));
    const hit = s("rect", { class: "hit", x: 0, y: y - 6, width: W, height: rowH });
    tipOn(hit, `${t.team} : ${t.socle_pct} % (${t.learners} apprenants)`);
    svg.append(hit);
  });
  return svg;
}
function dumbbell(teams) {
  const rows = teams.filter((t) => t.lab_first_avg !== null);
  if (!rows.length) return h("p", { class: "muted" }, "Pas encore d'essai à l'atelier.");
  const W = 480, rowH = 30, left = 150, right = 70, H = rows.length * rowH + 24;
  const x = (v) => left + (v / 100) * (W - left - right);
  const svg = s("svg", { class: "chart", viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Scores de l'atelier par équipe" });
  [0, 50, 100].forEach((v) => svg.append(s("line", { class: "gridline", x1: x(v), x2: x(v), y1: 0, y2: H - 18 }),
    s("text", { x: x(v), y: H - 4, "text-anchor": "middle" }, String(v))));
  rows.forEach((t, i) => {
    const y = i * rowH + 14;
    svg.append(s("text", { x: left - 8, y: y + 4, "text-anchor": "end", class: "lbl" }, t.team),
      s("line", { class: "link", x1: x(t.lab_first_avg), x2: x(t.lab_best_avg), y1: y, y2: y }),
      s("circle", { class: "s1", cx: x(t.lab_first_avg), cy: y, r: 5 }),
      s("circle", { class: "s2", cx: x(t.lab_best_avg), cy: y, r: 5 }),
      s("text", { x: x(t.lab_best_avg) + 10, y: y + 4 }, `${t.lab_first_avg} → ${t.lab_best_avg}`));
    const hit = s("rect", { class: "hit", x: 0, y: y - 14, width: W, height: rowH });
    tipOn(hit, `${t.team} : premier essai ${t.lab_first_avg}, meilleur score ${t.lab_best_avg} (+${t.lab_best_avg - t.lab_first_avg})`);
    svg.append(hit);
  });
  return svg;
}
function weekly(weeks) {
  const W = Math.round(Math.max(420, Math.min(960, $main.clientWidth - 40))), H = 200, left = 34, bottom = 26, top = 10;
  const max = Math.max(1, ...weeks.map((w) => w.active_learners));
  const step = Math.ceil(max / 4 / 5) * 5 || 1;
  const yMax = step * 4;
  const y = (v) => top + (1 - v / yMax) * (H - top - bottom);
  const bw = (W - left) / weeks.length;
  const svg = s("svg", { class: "chart", viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Apprenants actifs par semaine" });
  for (let v = 0; v <= yMax; v += step) {
    svg.append(s("line", { class: "gridline", x1: left, x2: W, y1: y(v), y2: y(v) }),
      s("text", { x: left - 6, y: y(v) + 4, "text-anchor": "end" }, String(v)));
  }
  weeks.forEach((w, i) => {
    const x0 = left + i * bw + bw * 0.22, width = bw * 0.56, h0 = y(0) - y(w.active_learners);
    const date = new Date(w.week_start).toLocaleDateString("fr-FR", { day: "numeric", month: "short" });
    if (h0 > 0) {
      const r = Math.min(4, h0);
      svg.append(s("path", { class: "bar", d: `M${x0},${y(0)} v-${h0 - r} a${r},${r} 0 0 1 ${r},-${r} h${width - 2 * r} a${r},${r} 0 0 1 ${r},${r} v${h0 - r} z` }));
    }
    svg.append(s("text", { x: x0 + width / 2, y: H - 8, "text-anchor": "middle" }, date));
    const hit = s("rect", { class: "hit", x: left + i * bw, y: 0, width: bw, height: H });
    tipOn(hit, `Semaine du ${date} : ${w.active_learners} apprenant(s) actif(s)`);
    svg.append(hit);
  });
  return svg;
}
function heatTable(teams, mods) {
  const level = (v) => `h${Math.min(5, Math.floor(v / 20))}`;
  return h("table", {},
    h("thead", {}, h("tr", {}, h("th", {}, "Équipe"), h("th", { class: "num" }, "Apprenants"),
      mods.map((m, i) => h("th", { class: "num", title: m.title }, `M${i + 1}`)), h("th", { class: "num" }, "Quiz moyen"))),
    h("tbody", {}, teams.map((t) => h("tr", {},
      h("td", {}, t.team), h("td", { class: "num" }, String(t.learners)),
      mods.map((m) => h("td", { class: `heat ${level(t.completion[m.id])}` }, `${t.completion[m.id]} %`)),
      h("td", { class: "num" }, t.quiz_avg === null ? "—" : `${t.quiz_avg} %`)))));
}

function pageAbout() {
  render(
    h("h1", {}, "À propos, données et transparence"),
    h("div", { class: "grid grid-2" },
      h("div", { class: "card" }, h("h2", { class: "mt0" }, "Vous interagissez avec une IA"),
        h("p", {}, "Le tuteur et l'évaluation de l'atelier utilisent un modèle de langage (Azure OpenAI, déploiement gpt-5.4-mini). Leurs réponses peuvent contenir des erreurs : vérifiez-les."),
        h("ul", {},
          h("li", {}, "Le tuteur ne répond qu'à partir des modules du cours, cite ses sources et refuse les questions hors sujet. Les citations sont vérifiées par le code."),
          h("li", {}, "L'évaluation de l'atelier suit une grille fixe de 5 critères ; le score est calculé par le code à partir des notes du modèle."),
          h("li", {}, "Les quiz sont corrigés sans IA, à partir d'une banque de questions rédigée à la main."))),
      h("div", { class: "card" }, h("h2", { class: "mt0" }, "Vos données"),
        h("ul", {},
          h("li", {}, "Aucun compte, aucun nom, aucune adresse e-mail. Un identifiant aléatoire est stocké dans votre navigateur."),
          h("li", {}, "Sont conservés : votre métier (liste fermée) et vos résultats (modules terminés, scores). Pas vos questions ni vos demandes."),
          h("li", {}, "Les textes contenant une donnée personnelle détectée (e-mail, téléphone, IBAN, numéro de sécurité sociale, carte bancaire) ne sont pas envoyés au modèle."),
          h("li", {}, "Les données d'usage sont supprimées après 180 jours. Le tableau de bord « Organisation fictive » est entièrement simulé.")),
        h("button", { class: "btn secondary", type: "button", onclick: () => { localStorage.removeItem(LS_KEY); pageAbout(); } }, "Oublier mon identifiant sur ce navigateur"))),
    h("div", { class: "card" }, h("h2", { class: "mt0" }, "Comment c'est construit"),
      h("ul", {},
        h("li", {}, "API Python FastAPI, interface web sans dépendance, base SQLite."),
        h("li", {}, "Tuteur : recherche hybride (BM25 + embeddings text-embedding-3-small, fusion RRF), réponse JSON stricte avec citations vérifiées, mode dégradé sans modèle."),
        h("li", {}, "Évaluation continue : jeu de questions de référence rejoué avant chaque mise en production (barrière de qualité)."),
        h("li", {}, "Garde-fous : limitation de débit par IP et plafond quotidien, détection de données personnelles, en-têtes de sécurité (CSP)."),
        h("li", {}, "Gouvernance : fiche système et registre AI Act dans le dépôt (système à risque limité : obligation de transparence).")),
      h("p", {}, h("a", { href: "https://github.com/ZakDaoudi/academie-ia", rel: "noopener" }, "Code source et documentation sur GitHub"))),
  );
}

// --- routeur ---------------------------------------------------------------------------------
async function route() {
  const hash = location.hash.replace(/^#\/?/, "");
  const [page, arg] = hash.split("/");
  document.querySelectorAll("nav a").forEach((a) => {
    if (a.dataset.nav === (page === "module" ? "parcours" : page)) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  hideTip();
  try {
    if (page === "parcours") await pageParcours();
    else if (page === "module" && arg) {
      await pageModule(arg);
      const target = sessionStorage.getItem("academie.scroll");
      if (target) { sessionStorage.removeItem("academie.scroll"); document.getElementById(target)?.scrollIntoView(); }
    } else if (page === "atelier") await pageAtelier();
    else if (page === "tableau-de-bord") await pageDashboard();
    else if (page === "a-propos") pageAbout();
    else await pageHome();
  } catch (err) {
    render(h("p", { class: "notice err" }, `Impossible de charger la page : ${err.message}`));
  }
}
window.addEventListener("hashchange", route);
route();
