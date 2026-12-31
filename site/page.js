/* The questions, their maps, and the copy buttons. The questions come from ask.js, which tools/make_ask_maps.py writes. */
(() => {
  const $ = id => document.getElementById(id);
  const el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k); return e; };
  const keep = s => s.replace(/(\d) (%|ha|km|m)/g, "$1\u00a0$2");      // a number stays with its unit
  const legend = a => el("ul", { className: "legend" }, ...a.legend.map(([colour, name]) => el("li", {}, el("b", { style: `background:${colour}` }), name)));
  const maps = [...document.querySelectorAll("#isle img:not(.shore)")], park = ASKS.slice(0, 3), relief = ASKS.slice(3);

  // the park: three questions in a row, one map
  function pick(i) {
    document.querySelectorAll("#asks li.q").forEach((li, k) => {
      li.querySelector("button").setAttribute("aria-expanded", k === i);
      li.querySelector(".answer").hidden = k !== i;
    });
    maps.forEach((m, k) => { m.classList.toggle("on", k === i); m.alt = k === i ? `The map for: ${park[k].ask}` : ""; });
    const top = $("isle").getBoundingClientRect().top;         // on a phone the map is above the questions
    if (top < -160) $("isle").scrollIntoView({ block: "start" });
  }
  $("asks").replaceChildren(...park.map((a, i) => el("li", { className: "q" },
    el("button", { className: "ask", textContent: a.ask, onclick: () => pick(i) }),
    el("div", { className: "answer" }, el("p", { className: "name", textContent: keep(a.result) }), legend(a), el("div", { className: "small", textContent: a.where })))));
  pick(0);

  $("trio").replaceChildren(...relief.map(a => el("figure", {}, el("div", { className: "ask is", textContent: a.ask }),
    el("img", { src: `img/ask/${a.id}.webp`, width: 1080, height: 1260, loading: "lazy", alt: `The map for: ${a.ask}` }),
    el("p", { className: "name", textContent: keep(a.result) }), legend(a))));

  document.querySelectorAll("pre[data-copy]").forEach(pre => {
    const text = pre.textContent.trim();
    const b = el("button", { className: "copy", textContent: "Copy", onclick: async () => {
      try { await navigator.clipboard.writeText(text); b.textContent = "Copied"; }
      catch { getSelection().selectAllChildren(pre.querySelector("code")); b.textContent = "Selected"; }
      setTimeout(() => { b.textContent = "Copy"; }, 1600);
    } });
    pre.append(b);
  });
})();
