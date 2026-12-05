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
      relationships: model.relationships.length, overall: assess.overall_level.toFixed(1),
    };
    document.querySelectorAll("[data-counter]").forEach((n) => { if (counts[n.dataset.counter] !== undefined) n.textContent = counts[n.dataset.counter]; });

    // levels
    const lv = $("#levels");
    model.levels.forEach((l) => lv.append(el("li", { class: "level" },
      el("div", { class: "id", text: l.id }), el("h3", { text: l.name }),
      el("div", { class: "role", text: "Human: " + l.human_role }), el("p", { text: l.summary }))));

    // assessment
    $("#overall-num").textContent = assess.overall_level.toFixed(1);
    $("#overall-label").textContent = assess.overall_label;
    const bars = $("#bars");
    assess.per_group.forEach((g) => {
      const pct = (v) => ((v / 5) * 100).toFixed(1) + "%";
      const track = el("div", { class: "track", role: "img", "aria-label": `${gname[g.group] || g.group}: level ${g.level}, target ${g.target}` },
        el("div", { class: "fill", style: `width:${pct(g.level)}` }), el("div", { class: "tick", style: `left:${pct(g.target)}` }));
      bars.append(el("li", { class: "bar-row" }, el("span", { class: "lbl", text: gname[g.group] || g.group }), track,
        el("span", { text: g.level.toFixed(1) })));
    });

    // explorer
    const list = $("#comps"), q = $("#q"), pills = $("#pills"), count = $("#count");
    let group = "all"; let opened = null;
    const byId = Object.fromEntries(model.components.map((c) => [c.id, c]));
    const outR = (id) => model.relationships.filter((r) => r.from === id);
    const inR = (id) => model.relationships.filter((r) => r.to === id);
    const mkPill = (id, label) => {
      const b = el("button", { class: "pill", type: "button", "aria-pressed": String(id === group), text: label });
      b.addEventListener("click", () => { group = id; pills.querySelectorAll(".pill").forEach((p) => p.setAttribute("aria-pressed", String(p === b))); render(); });
      pills.append(b);
    };
    mkPill("all", "All"); model.groups.forEach((g) => mkPill(g.id, g.name));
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
      group = "all"; q.value = ""; pills.querySelectorAll(".pill").forEach((p, i) => p.setAttribute("aria-pressed", String(i === 0)));
      opened = id; render();
      const node = document.getElementById("comp-" + id);
      if (node) node.scrollIntoView({ block: "center", behavior: reduced ? "auto" : "smooth" });
    };
    function render() {
      const term = q.value.trim().toLowerCase();
      const items = model.components.filter((c) => (group === "all" || c.group === group) &&
        (!term || (c.name + " " + c.description + " " + c.id + " " + gname[c.group]).toLowerCase().includes(term)));
      list.replaceChildren();
      items.forEach((c) => {
        const d = el("details", { class: "comp", id: "comp-" + c.id },
          el("summary", {}, el("span", { class: "nm", text: c.name }), el("span", { class: "grp", text: gname[c.group] || c.group }),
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
