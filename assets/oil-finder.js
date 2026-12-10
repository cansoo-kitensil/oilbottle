/* 키텐실 오일병 추천 도구 — 설정은 oil-config.js */
(function () {
  "use strict";
  var C = window.KT_OIL;
  var app = document.querySelector("[data-finder]");
  if (!C || !app) return;

  var STEP_TITLES = {
    use: "어떻게 사용하시나요?",
    need: "어떤 병이 필요한가요?",
    bottle: "이 중에서 골라주세요",
    nozzle: "어떻게 따르고 싶나요?",
    color: "어떤 뚜껑 색을 원하나요?"
  };

  var state = {};
  var started = false;

  /* ---------- 분석 이벤트 ---------- */
  function track(name, params) {
    params = Object.assign({ category: "oil" }, params || {});
    try {
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push(Object.assign({ event: name }, params));
      if (typeof window.gtag === "function") window.gtag("event", name, params);
      (window.__ktEvents = window.__ktEvents || []).push({ name: name, params: params });
    } catch (e) { /* 분석 실패가 화면을 막지 않도록 */ }
  }

  /* ---------- 유틸 ---------- */
  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k];
      else if (k === "html") n.innerHTML = attrs[k];
      else if (k.slice(0, 2) === "on") n.addEventListener(k.slice(2), attrs[k]);
      else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }
  function bottleById(id) { return C.bottles.filter(function (b) { return b.id === id; })[0]; }
  function effNozzle() { return state.nozzle === "unsure" ? C.defaultNozzle : state.nozzle; }
  function colorList(nozzle) {
    var v = C.colorsByNozzle[nozzle];
    return v === "all" ? C.colors : v;
  }

  /* ---------- 단계 순서 계산 ---------- */
  function steps() {
    var s = ["use"];
    if (state.use === "spray") return s;
    s.push("need");
    if (!state.need) return s;
    s.push("bottle");
    var b = state.bottle && bottleById(state.bottle);
    if (!b) return s;
    if (b.isSet || b.fixedNozzle) return s;
    s.push("nozzle");
    if (!state.nozzle) return s;
    s.push("color");
    return s;
  }
  function isComplete() {
    if (state.use === "spray") return true;
    var b = state.bottle && bottleById(state.bottle);
    if (!b) return false;
    if (b.isSet || b.fixedNozzle) return true;
    return !!(state.nozzle && state.color);
  }
  function currentStep() {
    var s = steps();
    for (var i = 0; i < s.length; i++) if (!state[s[i]]) return s[i];
    return null;
  }

  /* 앞 단계를 바꾸면 뒤 선택 해제 */
  var ORDER = ["use", "need", "bottle", "nozzle", "color"];
  function choose(key, val) {
    state[key] = val;
    var idx = ORDER.indexOf(key);
    ORDER.slice(idx + 1).forEach(function (k) { delete state[k]; });
    render(true);
  }
  function back() {
    var s = steps();
    var cur = currentStep();
    var i = cur ? s.indexOf(cur) : s.length;
    if (i <= 0) return;
    var prev = s[i - 1];
    ORDER.slice(ORDER.indexOf(prev)).forEach(function (k) { delete state[k]; });
    render(true);
  }
  function restart() { state = {}; render(true); }

  /* ---------- 선택지 ---------- */
  function optionsFor(step) {
    if (step === "use") return [
      { v: "pour", t: "따라 쓸래요", d: "부어 쓰는 요리 · 무침, 드레싱, 볶음" },
      { v: "spray", t: "팬에 뿌릴래요", d: "팬 위에 기름을 얇게 뿌리고 싶어요" }
    ];
    if (step === "need") return Object.keys(C.needs).map(function (k) {
      return { v: k, t: C.needs[k].label, d: C.needs[k].hint };
    });
    if (step === "bottle") return C.bottles.filter(function (b) { return b.need.indexOf(state.need) > -1; })
      .map(function (b) { return { v: b.id, t: b.label, d: b.desc }; });
    if (step === "nozzle") {
      var b = bottleById(state.bottle);
      var list = b.nozzles.map(function (n) { return { v: n, t: C.nozzles[n].label, d: C.nozzles[n].desc }; });
      list.push({ v: "unsure", t: "잘 모르겠어요", d: "기본형으로 추천해 드릴게요" });
      return list;
    }
    if (step === "color") {
      var nz = effNozzle();
      var cols = colorList(nz).map(function (c) { return { v: c.name, t: c.name, hex: c.hex, pop: C.popularColors.indexOf(c.name) > -1 && nz !== "G" }; });
      cols.push({ v: "any", t: "색상 상관없어요", d: "" });
      return cols;
    }
    return [];
  }

  /* ---------- 결과 ---------- */
  function visibleChannels(product, color, nozzle) {
    var out = [], hiddenByColor = [];
    C.channelOrder.forEach(function (key) {
      var ch = product.channels[key];
      if (!ch || !ch.url) return;
      var ok = ch.status === "verified" || (ch.status === "provided" && C.mode === "review");
      if (!ok) return;
      if (color && color !== "any") {
        var list = nozzle === "G" ? ch.gcapColors : ch.colors;
        if (list && list.indexOf(color) === -1) { hiddenByColor.push(key); return; }
      }
      out.push({ key: key, ch: ch });
    });
    return { list: out, hiddenByColor: hiddenByColor };
  }

  function buildResult() {
    var r = { reasons: [], lines: [], product: null, id: "" };
    if (state.use === "spray") {
      r.product = C.products.spray;
      r.title = C.products.spray.name;
      r.lines = ["용량 100ml", "팬 위에서 아래로 뿌리는 수직분사 방식", "색상 " + C.products.spray.colors.join(" · ")];
      r.reasons = ["팬에 뿌려 쓰신다고 하셔서, 따르는 병 대신 위에서 바로 뿌리는 스프레이를 골랐습니다."];
      r.id = "spray";
      if (C.products.easyspray) r.also = { h: "넉넉한 용량이 필요하다면", p: C.products.easyspray };
      return r;
    }
    var b = bottleById(state.bottle);
    var p = C.products[b.product];
    r.product = p;
    r.reasons.push(C.needs[state.need].reason);
    if (b.isSet) {
      r.title = p.name;
      r.lines = [b.ml + "ml 병 " + p.setCount + "개", "구성 색상 " + p.setColors];
      r.reasons.push("같은 모양 병 " + p.setCount + "개를 한 번에 갖출 수 있어 여러 종류를 나눠 담기 좋습니다.");
      r.id = b.id.toLowerCase();
      return r;
    }
    if (b.fixedNozzle) {
      r.title = p.name;
      r.lines = ["용량 " + b.ml + "ml", "노즐 S캡(기본 실리콘)"];
      r.reasons.push("작은 병 하나만 필요할 때 부담 없이 고를 수 있는 단품입니다.");
      r.id = b.id.toLowerCase();
      return r;
    }
    var nz = effNozzle();
    r.nozzle = nz;
    r.title = p.short + " · " + b.label;
    r.lines = [
      "병 " + b.label + " (" + b.desc.split(" · ")[0] + ")",
      "노즐 " + C.nozzles[nz].label,
      "뚜껑 색 " + (state.color === "any" ? "원하는 색으로 선택" : state.color)
    ];
    r.reasons.push(state.nozzle === "unsure" ? "노즐은 고르기 어렵다고 하셔서 기본형을 추천합니다. " + C.nozzles[nz].reason : C.nozzles[nz].reason);
    if (state.color === "any") {
      r.reasons.push(nz === "G" ? "G캡은 화이트·블랙·옐로우 3색 중에서 고를 수 있습니다." : "전체 " + C.colorLineupTotal + "색 라인업에서 주방에 맞는 색을 고를 수 있습니다. 많이 찾는 색은 " + C.popularColors.join(", ") + "입니다.");
    } else {
      r.reasons.push("병을 여러 개 쓰신다면 뚜껑 색을 병마다 다르게 고르면 내용물을 구분하기 쉽습니다.");
    }
    if (p.compatVerified === false) r.caution = "병·노즐·색상의 정확한 주문 가능 조합은 구매처 상품 옵션에서 한 번 더 확인해 주세요.";
    var colors = colorList(nz);
    var ci = state.color === "any" ? "any" : colors.map(function (c) { return c.name; }).indexOf(state.color);
    r.id = [b.id, nz, "c" + ci].join("-").toLowerCase();
    if (nz === "G" && C.products.auto) r.also = { h: "G캡 병을 여러 개 맞추고 싶다면", p: C.products.auto };
    return r;
  }

  /* ---------- 렌더 ---------- */
  function expectedSteps() {
    if (state.use === "spray") return 1;
    var b = state.bottle && bottleById(state.bottle);
    if (b && (b.isSet || b.fixedNozzle)) return 3;
    return 5;
  }
  function progress(s, cur) {
    var total = expectedSteps() + 1;
    var i = cur ? s.indexOf(cur) + 1 : total;
    return el("div", { class: "kt-progress" }, [
      el("span", { class: "kt-progress-text", text: i + " / " + total + (cur ? "" : " · 추천 결과") }),
      el("span", { class: "kt-progress-bar", "aria-hidden": "true" }, [el("i", { style: "width:" + Math.round(i / total * 100) + "%" })])
    ]);
  }

  function nav(showBack) {
    return el("div", { class: "kt-nav" }, [
      showBack ? el("button", { type: "button", class: "kt-btn-ghost", onclick: back, text: "← 이전" }) : null,
      el("button", { type: "button", class: "kt-btn-ghost", onclick: restart, text: "처음부터" })
    ]);
  }

  function renderStep(step, s) {
    var opts = optionsFor(step);
    var wrap = el("div", { class: "kt-step", "data-step": step });
    wrap.appendChild(progress(s, step));
    wrap.appendChild(el("h3", { class: "kt-step-title", tabindex: "-1", text: STEP_TITLES[step] }));
    if (step === "nozzle" && C.products[bottleById(state.bottle).product].compatVerified === false) {
      wrap.appendChild(el("p", { class: "kt-step-note", text: "병마다 함께 쓸 수 있는 노즐은 구매처 옵션에서 다시 확인할 수 있어요." }));
    }
    if (step === "color") {
      wrap.appendChild(el("p", { class: "kt-step-note", text: effNozzle() === "G" ? "G캡은 화이트·블랙·옐로우 3색입니다." : "S캡·M캡은 18색 중에서 고를 수 있어요. ★ 표시는 SNS 공동구매에서 많이 고른 색입니다." }));
    }
    var grid = el("div", { class: "kt-options" + (step === "color" ? " kt-options-color" : ""), role: "list" });
    opts.forEach(function (o) {
      var btn = el("button", {
        type: "button", class: "kt-option", role: "listitem",
        "data-value": o.v, "aria-pressed": state[step] === o.v ? "true" : "false",
        onclick: function () { choose(step, o.v); }
      }, [
        o.hex ? el("span", { class: "kt-swatch", style: "--c:" + o.hex, "aria-hidden": "true" }) : null,
        el("span", { class: "kt-option-t", text: o.t + (o.pop ? " ★" : "") }),
        o.d ? el("span", { class: "kt-option-d", text: o.d }) : null
      ]);
      grid.appendChild(btn);
    });
    wrap.appendChild(grid);
    wrap.appendChild(nav(s.indexOf(step) > 0));
    return wrap;
  }

  function renderResult(s) {
    var r = buildResult();
    var vc = visibleChannels(r.product, state.color, r.nozzle);
    var wrap = el("div", { class: "kt-result", "data-result": r.id });
    wrap.appendChild(progress(s, null));
    wrap.appendChild(el("p", { class: "kt-eyebrow", text: "추천 결과" }));
    wrap.appendChild(el("h3", { class: "kt-step-title", tabindex: "-1", text: r.title }));
    var spec = el("ul", { class: "kt-spec" });
    r.lines.forEach(function (l) { spec.appendChild(el("li", { text: l })); });
    wrap.appendChild(spec);
    var why = el("div", { class: "kt-why" }, [el("strong", { text: "이렇게 추천한 이유" })]);
    var ul = el("ul");
    r.reasons.forEach(function (x) { ul.appendChild(el("li", { text: x })); });
    why.appendChild(ul);
    wrap.appendChild(why);
    if (r.caution) wrap.appendChild(el("p", { class: "kt-caution", text: r.caution }));

    var proof = el("ul", { class: "kt-proof" });
    C.proof.forEach(function (x) { proof.appendChild(el("li", { text: x })); });
    wrap.appendChild(proof);

    var buy = el("div", { class: "kt-buy" });
    if (vc.list.length) {
      buy.appendChild(el("p", { class: "kt-buy-h", text: "편한 곳에서 구매하세요" }));
      vc.list.forEach(function (x) {
        var a = el("a", {
          class: "kt-buy-btn kt-buy-" + x.key, href: x.ch.url, target: "_blank", rel: "noopener",
          "data-channel": x.key, "data-status": x.ch.status,
          onclick: function () { track(C.events.buy, { channel: x.key, product_id: r.product === C.products.spray ? "spray" : (bottleById(state.bottle) || {}).product, recommendation_id: r.id }); }
        }, [
          el("span", { text: C.channelLabels[x.key] }),
          x.ch.note ? el("small", { text: x.ch.note }) : null,
          x.ch.status === "provided" ? el("em", { class: "kt-badge", text: "검토용" }) : null
        ]);
        buy.appendChild(a);
      });
    } else {
      buy.appendChild(el("p", { class: "kt-empty", text: vc.hiddenByColor.length
        ? "선택하신 " + state.color + " 색을 판매하는 확인된 구매처가 아직 없어요. 다른 색을 고르시거나 ‘색상 상관없어요’를 선택해 주세요."
        : "이 구성을 판매하는 확인된 구매처를 준비하고 있어요. 다른 구성을 골라주세요." }));
      if (vc.hiddenByColor.length) buy.appendChild(el("button", { type: "button", class: "kt-btn", text: "다른 색 고르기", onclick: function () { delete state.color; render(true); } }));
    }
    wrap.appendChild(buy);
    if (r.also) {
      var ap = r.also.p, al = el("div", { class: "kt-also" }, [el("p", { class: "kt-buy-h", text: r.also.h }), el("strong", { text: ap.name })]);
      var als = el("ul", { class: "kt-spec" });
      (ap.lines || []).forEach(function (l) { als.appendChild(el("li", { text: l })); });
      al.appendChild(als);
      Object.keys(ap.channels).forEach(function (k) {
        var ch = ap.channels[k];
        al.appendChild(el("a", { class: "kt-buy-btn kt-buy-" + k, href: ch.url, target: "_blank", rel: "noopener", "data-channel": k, "data-status": ch.status, "data-also": "1",
          onclick: function () { track(C.events.buy, { channel: k, product_id: ap.short, recommendation_id: r.id + "-also" }); } },
          [el("span", { text: C.channelLabels[k] }), ch.note ? el("small", { text: ch.note }) : null]));
      });
      wrap.appendChild(al);
    }
    wrap.appendChild(nav(true));
    if (vc.list.length) track(C.events.complete, { recommendation_id: r.id, channels: vc.list.map(function (x) { return x.key; }).join(",") });
    return wrap;
  }

  function render(focus) {
    app.innerHTML = "";
    if (!started) {
      app.appendChild(el("button", { type: "button", class: "kt-btn kt-btn-lg", "data-start": "", onclick: function (e) { start(e); }, text: "내게 맞는 오일병 찾기 시작" }));
      return;
    }
    var s = steps();
    var cur = currentStep();
    var node = (cur || !isComplete()) ? renderStep(cur || s[s.length - 1], s) : renderResult(s);
    app.appendChild(node);
    if (focus) {
      var h = app.querySelector(".kt-step-title");
      if (h) h.focus({ preventScroll: true });
      var top = app.getBoundingClientRect().top + window.scrollY - 72;
      if (Math.abs(window.scrollY - top) > 120) window.scrollTo({ top: top, behavior: "smooth" });
    }
  }

  function start(e, preset) {
    if (e && e.preventDefault) e.preventDefault();
    if (!started) track(C.events.start, preset ? { preset: Object.keys(preset).map(function (k) { return preset[k]; }).join("-") } : {});
    started = true;
    state = preset ? Object.assign({}, preset) : {};
    var box = app.closest(".finder-panel") || app.parentNode;
    if (box) box.classList.add("kt-started");
    render(true);
  }

  document.querySelectorAll("[data-start-link]").forEach(function (a) { a.addEventListener("click", start); });
  document.querySelectorAll("[data-preset]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      var p = {};
      try { p = JSON.parse(b.getAttribute("data-preset")); } catch (x) { p = {}; }
      start(e, p);
    });
  });
  if (C.mode === "review") document.documentElement.classList.add("kt-review");
  render(false);
  window.KT_FINDER = { state: function () { return state; }, start: start };
})();
