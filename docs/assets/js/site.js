/* Site behaviour: counters, levels, gallery lightbox, component explorer, assessment bars, copy buttons. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") n.className = v; else if (k === "text") n.textContent = v; else n.setAttribute(k, v);
    }
    kids.forEach((c) => n.append(c));
    return n;
  };
  const getJSON = async (p) => { const r = await fetch(p); if (!r.ok) throw new Error(p + " " + r.status); return r.json(); };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // viewer visibility -> body class
  const viewer = $("#md-viewer");
  if (viewer) {
    const sync = () => document.body.classList.toggle("viewing", !viewer.hidden);
    new MutationObserver(sync).observe(viewer, { attributes: true, attributeFilter: ["hidden"] });
    sync();
  }

  // copy buttons
  document.querySelectorAll(".cmd button").forEach((b) =>
    b.addEventListener("click", async () => {
      const text = b.parentElement.querySelector("pre").textContent.trim();
      try { await navigator.clipboard.writeText(text); b.textContent = "Copied"; }
      catch { b.textContent = "Select + Ctrl+C"; }
      setTimeout(() => (b.textContent = "Copy"), 1400);
    }));

  // lightbox
  const lb = $("#lightbox");
  const lbImg = $("img", lb);
  const open = (btn) => {
    lbImg.src = btn.dataset.full; lbImg.alt = btn.dataset.title;
    $("#lb-title").textContent = btn.dataset.title;
    $("#lb-svg").href = btn.dataset.full; $("#lb-png").href = btn.dataset.png;
    lb.classList.remove("zoomed"); lb.hidden = false; lb._from = btn; $("#lb-close").focus();
  };
  const close = () => { lb.hidden = true; lb._from && lb._from.focus(); };
  document.querySelectorAll(".fig button").forEach((b) => b.addEventListener("click", () => open(b)));
  $("#lb-close").addEventListener("click", close);
  lbImg.addEventListener("click", () => lb.classList.toggle("zoomed"));
  $("#lb-zoom").addEventListener("click", () => lb.classList.toggle("zoomed"));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && !lb.hidden) close(); });
  lb.addEventListener("click", (e) => { if (e.target === lb || e.target.classList.contains("stage")) close(); });

  Promise.all([getJSON("model/components.json"), getJSON("model/assessment.json")]).then(([model, assess]) => {
    const gname = Object.fromEntries(model.groups.map((g) => [g.id, g.name]));
    const cname = Object.fromEntries(model.components.map((c) => [c.id, c.name]));

    // counters
    const counts = {
      levels: model.levels.length, groups: model.groups.length, components: model.components.length,
      relationships: model.relationships.length,
      autonomy: "L" + assess.operational_autonomy.level, maturity: assess.maturity_mean.value.toFixed(1),
    };
    document.querySelectorAll("[data-counter]").forEach((n) => { if (counts[n.dataset.counter] !== undefined) n.textContent = counts[n.dataset.counter]; });

    // levels
    const lv = $("#levels");
    model.levels.forEach((l) => lv.append(el("li", { class: "level" },
      el("div", { class: "id", text: l.id }), el("h3", { text: l.name }),
      el("div", { class: "role", text: "Human: " + l.human_role }), el("p", { text: l.summary }))));

    // assessment (schema v2): two numbers, never merged
    const oa = assess.operational_autonomy, stages = assess.stages;
    const slabel = Object.fromEntries(stages.map((x) => [x.stage, x.label]));
    $("#auto-num").textContent = "L" + oa.level;
    $("#auto-label").textContent = `${oa.rule}. Limiting stages: ${oa.limiting_stages.map((x) => slabel[x] || x).join(", ")}.`;
    $("#mean-num").textContent = assess.maturity_mean.value.toFixed(2);
    $("#mean-label").textContent = `Mean of the group medians: ${assess.maturity_mean.note}. It does not lift the operational level.`;
    const ag = assess.method.agreement, conf = {};
    [...stages, ...assess.maturity_profile].forEach((x) => { conf[x.confidence] = (conf[x.confidence] || 0) + 1; });
    const pending = assess.adjudication.filter((x) => x.status === "pending").length;
    const facts = $("#facts");
    [`Evidence confidence: ${Object.entries(conf).map(([k, v]) => `${v} ${k}`).join(", ")} (stages and groups).`,
     `Rater agreement, ${assess.method.raters.length} blind raters: Krippendorff alpha ${ag.stages.krippendorff_alpha_interval.toFixed(2)} on stages (${(ag.stages.all_agree_share * 100).toFixed(0)}% unanimous), ${ag.groups.krippendorff_alpha_interval.toFixed(2)} on groups. Low agreement is reported, not hidden.`,
     `Adjudication: ${assess.adjudication.length - pending} of ${assess.adjudication.length} flagged items decided, ${pending} pending; ${assess.method.human_adjudication}.`,
    ].forEach((t) => facts.append(el("li", { text: t })));
    const pct = (v) => ((v / 5) * 100).toFixed(1) + "%";
    const sb = $("#stage-bars");
    stages.forEach((st) => {
      const lim = oa.limiting_stages.includes(st.stage);
      const track = el("div", { class: "track", role: "img", "aria-label": `${st.label}: level ${st.level}${lim ? ", limiting" : ""}` },
        el("div", { class: "fill" + (lim ? " lim" : ""), style: `width:${pct(st.level)}` }));
      sb.append(el("li", { class: "bar-row" }, el("span", { class: "lbl", text: st.label + (lim ? " (limiting)" : "") }), track,
        el("span", { text: "L" + st.level })));
    });
    const bars = $("#bars");
    assess.maturity_profile.forEach((g) => {
      const tgt = assess.targets.per_group[g.group];
      const track = el("div", { class: "track", role: "img", "aria-label": `${gname[g.group] || g.group}: median ${g.score}, raters ${g.min} to ${g.max}, target ${tgt}` },
        el("div", { class: "fill", style: `width:${pct(g.score)}` }),
        el("div", { class: "range", style: `left:${pct(g.min)};width:${(((g.max - g.min) / 5) * 100).toFixed(1)}%` }),
        el("div", { class: "tick", style: `left:${pct(tgt)}` }));
      bars.append(el("li", { class: "bar-row" }, el("span", { class: "lbl", text: gname[g.group] || g.group }), track,
        el("span", { text: g.score.toFixed(1) })));
    });

    // explorer
    const list = $("#comps"), q = $("#q"), pills = $("#pills"), count = $("#count");
    let group = "all", nature = "all"; let opened = null;
    const npills = $("#nature-pills");
    const byId = Object.fromEntries(model.components.map((c) => [c.id, c]));
    const outR = (id) => model.relationships.filter((r) => r.from === id);
    const inR = (id) => model.relationships.filter((r) => r.to === id);
    const mkPill = (id, label) => {
      const b = el("button", { class: "pill", type: "button", "aria-pressed": String(id === group), text: label });
      b.addEventListener("click", () => { group = id; pills.querySelectorAll(".pill").forEach((p) => p.setAttribute("aria-pressed", String(p === b))); render(); });
      pills.append(b);
    };
    mkPill("all", "All"); model.groups.forEach((g) => mkPill(g.id, g.name));
    const mkNature = (id, label, title) => {
      const b = el("button", { class: "pill", type: "button", "aria-pressed": String(id === nature), text: label });
      if (title) b.title = title;
      b.addEventListener("click", () => { nature = id; npills.querySelectorAll(".pill").forEach((p) => p.setAttribute("aria-pressed", String(p === b))); render(); });
      npills.append(b);
    };
    mkNature("all", "Any nature");
    Object.entries(model.natures || {}).forEach(([k, d]) => mkNature(k, k, d));
    const relList = (title, rels, side) => {
      const ul = el("ul");
      if (!rels.length) ul.append(el("li", { class: "empty", text: "none" }));
      rels.forEach((r) => {
        const other = r[side];
        const go = el("button", { class: "link", type: "button", text: cname[other] || other });
        go.addEventListener("click", (e) => { e.preventDefault(); e.stopPropagation(); focusComp(other); });
        const t = el("span", { class: "t", text: r.type });
        ul.append(el("li", {}, ...(side === "to" ? [t, go] : [go, t])));
      });
      return el("div", {}, el("h4", { text: title }), ul);
    };
    const focusComp = (id) => {
      const c = byId[id]; if (!c) return;
      group = "all"; nature = "all"; npills.querySelectorAll(".pill").forEach((p, i) => p.setAttribute("aria-pressed", String(i === 0))); q.value = ""; pills.querySelectorAll(".pill").forEach((p, i) => p.setAttribute("aria-pressed", String(i === 0)));
      opened = id; render();
      const node = document.getElementById("comp-" + id);
      if (node) node.scrollIntoView({ block: "center", behavior: reduced ? "auto" : "smooth" });
    };
    function render() {
      const term = q.value.trim().toLowerCase();
      const items = model.components.filter((c) => (group === "all" || c.group === group) && (nature === "all" || c.nature === nature) &&
        (!term || (c.name + " " + c.description + " " + c.id + " " + gname[c.group] + " " + c.nature).toLowerCase().includes(term)));
      list.replaceChildren();
      items.forEach((c) => {
        const d = el("details", { class: "comp", id: "comp-" + c.id },
          el("summary", {}, el("span", { class: "nm", text: c.name }), el("span", { class: "grp", text: gname[c.group] || c.group }), el("span", { class: "badge n-" + c.nature, text: c.nature, title: (model.natures || {})[c.nature] || "" }),
            el("p", { class: "desc", text: c.description })));
        d.append(el("div", { class: "rels" }, relList("Outgoing (this component acts on)", outR(c.id), "to"), relList("Incoming (acts on this component)", inR(c.id), "from")));
        if (c.id === opened) d.open = true;
        d.addEventListener("toggle", () => { if (d.open) opened = c.id; });
        list.append(d);
      });
      count.textContent = `${items.length} of ${model.components.length} components`;
      if (!items.length) list.append(el("p", { class: "empty", text: "No component matches." }));
    }
    q.addEventListener("input", render);
    render();
  }).catch((err) => {
    document.querySelectorAll("[data-needs-model]").forEach((n) => n.append(el("p", { class: "empty", text: "Could not load model data: " + err.message })));
  });
})();
