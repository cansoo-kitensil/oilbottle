/* 키텐실 가이드 — 질문 트리형 추천 도구 (그라인더 등 상품군 공용)
 * 설정: window.KT_TREE = { category, start, nodes:{id:{q, note, options:[{v,t,d,hex,next,result}]}}, results:{id:{...}}, channels }
 * 결과 id 는 "결과키" 또는 "결과키:색상" 형태로 이어집니다. */
(function () {
  "use strict";
  var C = window.KT_TREE;
  var app = document.querySelector("[data-tree-finder]");
  if (!C || !app) return;

  var path = [];   // [{node, value, label}]
  var started = false;

  function track(name, params) {
    try {
      params = Object.assign({ category: C.category }, params || {});
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push(Object.assign({ event: name }, params));
      if (typeof window.gtag === "function") window.gtag("event", name, params);
      (window.__ktEvents = window.__ktEvents || []).push({ name: name, params: params });
    } catch (e) { /* 측정 실패가 화면을 막지 않도록 */ }
  }
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k];
      else if (k.slice(0, 2) === "on") n.addEventListener(k.slice(2), attrs[k]);
      else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }

  function current() {
    if (!path.length) return { node: C.start };
    var last = path[path.length - 1];
    var opt = C.nodes[last.node].options.filter(function (o) { return o.v === last.value; })[0];
    if (opt.next) return { node: opt.next };
    return { result: opt.result, pick: last };
  }
  function depth() {
    // 남은 질문 수를 대략 계산해 진행 표시 (가장 긴 경로 기준)
    function longest(id) {
      var n = C.nodes[id]; var best = 0;
      n.options.forEach(function (o) { if (o.next) best = Math.max(best, longest(o.next)); });
      return 1 + best;
    }
    return longest(C.start) + 1;
  }

  function choose(nodeId, opt) {
    var idx = path.map(function (p) { return p.node; }).indexOf(nodeId);
    if (idx > -1) path = path.slice(0, idx);
    path.push({ node: nodeId, value: opt.v, label: opt.t });
    render(true);
  }
  function back() { path.pop(); render(true); }
  function restart() { path = []; render(true); }

  function nav(showBack) {
    return el("div", { class: "kt-nav" }, [
      showBack ? el("button", { type: "button", class: "kt-btn-ghost", onclick: back, text: "← 이전" }) : null,
      el("button", { type: "button", class: "kt-btn-ghost", onclick: restart, text: "처음부터" })
    ]);
  }
  function progress(i, total, done) {
    return el("div", { class: "kt-progress" }, [
      el("span", { class: "kt-progress-text", text: i + " / " + total + (done ? " · 추천 결과" : "") }),
      el("span", { class: "kt-progress-bar", "aria-hidden": "true" }, [el("i", { style: "width:" + Math.round(i / total * 100) + "%" })])
    ]);
  }

  function renderNode(id) {
    var n = C.nodes[id];
    var total = depth();
    var wrap = el("div", { class: "kt-step", "data-step": id }, [progress(path.length + 1, total, false),
      el("h3", { class: "kt-step-title", tabindex: "-1", text: n.q }),
      n.note ? el("p", { class: "kt-step-note", text: n.note }) : null]);
    var grid = el("div", { class: "kt-options" + (n.color ? " kt-options-color" : ""), role: "list" });
    n.options.forEach(function (o) {
      grid.appendChild(el("button", { type: "button", class: "kt-option", role: "listitem", "data-value": o.v, "aria-pressed": "false", onclick: function () { choose(id, o); } }, [
        o.hex ? el("span", { class: "kt-swatch", style: "--c:" + o.hex, "aria-hidden": "true" }) : null,
        el("span", { class: "kt-option-t", text: o.t }),
        o.d ? el("span", { class: "kt-option-d", text: o.d }) : null
      ]));
    });
    wrap.appendChild(grid);
    wrap.appendChild(nav(path.length > 0));
    return wrap;
  }

  function renderResult(cur) {
    var r = C.results[cur.result];
    var color = cur.pick && C.nodes[cur.pick.node].color && cur.pick.value !== "any" ? cur.pick.label : null;
    var rid = C.category + "-" + cur.result + (color ? "-" + C.nodes[cur.pick.node].options.map(function (o) { return o.t; }).indexOf(color) : "");
    var total = depth();
    var wrap = el("div", { class: "kt-result", "data-result": rid }, [progress(total, total, true),
      el("p", { class: "kt-eyebrow", text: "추천 결과" }),
      el("h3", { class: "kt-step-title", tabindex: "-1", text: r.title })]);
    var spec = el("ul", { class: "kt-spec" });
    r.lines.concat(color ? ["색상 " + color] : []).forEach(function (l) { spec.appendChild(el("li", { text: l })); });
    wrap.appendChild(spec);
    var why = el("div", { class: "kt-why" }, [el("strong", { text: "이렇게 추천한 이유" })]);
    var ul = el("ul");
    r.reasons.forEach(function (x) { ul.appendChild(el("li", { text: x })); });
    why.appendChild(ul);
    wrap.appendChild(why);
    if (r.extra) wrap.appendChild(el("p", { class: "kt-caution" }, [r.extra.text + " ", el("a", { href: r.extra.url, target: "_blank", rel: "noopener", text: r.extra.label })]));
    var buy = el("div", { class: "kt-buy" }, [el("p", { class: "kt-buy-h", text: "편한 곳에서 구매하세요" })]);
    (C.channelOrder || ["coupang", "naver", "cafe24"]).forEach(function (k) {
      var ch = r.channels[k];
      if (!ch || !ch.url || ch.status !== "verified") return;
      buy.appendChild(el("a", { class: "kt-buy-btn kt-buy-" + k, href: ch.url, target: "_blank", rel: "noopener", "data-channel": k,
        onclick: function () { track("oil_buy_click", { channel: k, product_id: cur.result, recommendation_id: rid }); } },
        [el("span", { text: C.channelLabels[k] }), ch.note ? el("small", { text: ch.note }) : null]));
    });
    wrap.appendChild(buy);
    wrap.appendChild(nav(true));
    track("oil_guide_complete", { recommendation_id: rid });
    return wrap;
  }

  function render(focus) {
    app.innerHTML = "";
    if (!started) {
      app.appendChild(el("button", { type: "button", class: "kt-btn kt-btn-lg", "data-start": "", onclick: function () { start(); }, text: C.startLabel || "추천 시작하기" }));
      return;
    }
    var cur = current();
    app.appendChild(cur.node ? renderNode(cur.node) : renderResult(cur));
    if (focus) {
      var h = app.querySelector(".kt-step-title"); if (h) h.focus({ preventScroll: true });
      var top = app.getBoundingClientRect().top + window.scrollY - 120;
      if (Math.abs(window.scrollY - top) > 160) window.scrollTo({ top: top, behavior: "smooth" });
    }
  }
  function start(presetPath) {
    if (!started) track("oil_guide_start", presetPath ? { preset: presetPath.map(function (p) { return p.value; }).join("-") } : {});
    started = true;
    path = presetPath || [];
    var box = app.closest(".finder-panel"); if (box) box.classList.add("kt-started");
    render(true);
  }
  document.querySelectorAll("[data-tree-preset]").forEach(function (b) {
    b.addEventListener("click", function () {
      var vals = b.getAttribute("data-tree-preset").split(",");
      var p = [], node = C.start;
      vals.forEach(function (v) {
        var opt = C.nodes[node].options.filter(function (o) { return o.v === v; })[0];
        if (!opt) return;
        p.push({ node: node, value: v, label: opt.t });
        node = opt.next;
      });
      start(p);
    });
  });
  render(false);
  window.KT_TREE_FINDER = { path: function () { return path; } };
})();
