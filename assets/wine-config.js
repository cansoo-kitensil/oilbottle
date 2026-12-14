/* 와인 가이드 — 추천 설정 (기준일 2026-12-09) */
(function () {
  function cafe(n, note) { return { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=" + n, note: note || "키텐실 공식몰" }; }
  function naver(id) { return { status: "verified", url: "https://brand.naver.com/kitensil/products/" + id, note: "키텐실 브랜드스토어" }; }
  function cp(id, v) { return { status: "verified", url: "https://www.coupang.com/vp/products/" + id + "?vendorItemId=" + v, note: "쿠팡" }; }
  var OPENER = { cafe24: cafe(22), naver: naver("6156282067") };
  var OPENER_BK = { coupang: cp("8883318543", "94012079697"), cafe24: cafe(22), naver: naver("6156282067") };
  var R = {
    "opener-basic": { title: "키텐실 전동 와인 오프너 · 일반형(블랙)", lines: ["지름 48mm · 높이 228mm", "호일 커터 내장 · AA 건전지 4개(미포함)"],
      reasons: ["버튼 하나로 와인 한 병을 약 6초에 엽니다(상품 안내 기준). 손목에 힘을 줄 필요가 없습니다.", "깔끔한 블랙이라 주방이나 홈바 어디에 두어도 잘 어울립니다."], channels: OPENER_BK },
    "opener-premium": { title: "키텐실 전동 와인 오프너 · 고급형(스테인리스)", lines: ["지름 46.5mm · 높이 224mm", "LED 블루 조명 · 호일 커터 내장"],
      reasons: ["버튼 하나로 약 6초에 코르크를 빼고, 작동할 때 투명 커버 안쪽이 LED로 빛나 어두운 곳에서도 쓰기 편합니다.", "스테인리스 마감이라 선물용으로도 좋습니다."], channels: OPENER },
    "stopper-round": { title: "키텐실 원형 와인 스토퍼", lines: ["블랙 48g · 실버 80g", "길이 70mm · 지름 47mm · 날짜 다이얼"],
      reasons: ["병에 꽂고 윗부분을 여러 번 누르면 공기가 빠집니다. 펌프를 따로 챙길 필요가 없습니다.", "다이얼을 돌려 연 날짜를 표시해 둘 수 있습니다."], channels: { coupang: cp("9775361491", "96180083613"), cafe24: cafe(23), naver: naver("6506111627") } },
    "stopper-set": { title: "키텐실 진공 와인 스토퍼 세트", lines: ["진공 펌프 1개 + 스토퍼 4개", "스토퍼마다 날짜 표시 링"],
      reasons: ["스토퍼가 4개라 레드·화이트처럼 여러 병을 함께 열어 두어도 각각 막아 둘 수 있습니다.", "펌프로 10~15회 공기를 빼고, 상품 안내 기준 최대 7일 보관을 권장합니다. 스파클링 와인에는 맞지 않습니다."], channels: { coupang: cp("9618173370", "91586783505"), cafe24: cafe(24), naver: naver("6506223555") } },
    "gift-basic": { title: "키텐실 비기너 와인 선물세트 · 베이직", lines: ["전동 와인 오프너(블랙) + 원형 스토퍼", "와인잔 460ml 2개"],
      reasons: ["두 사람이 와인을 처음 즐기기에 필요한 오프너·마개·잔이 한 상자에 들어 있습니다.", "남은 와인은 원형 스토퍼로 막아 두면 됩니다."], channels: { cafe24: cafe(88) } },
    "gift-standard": { title: "키텐실 비기너 와인 선물세트 · 스탠다드", lines: ["전동 와인 오프너(블랙) + 일자형 스토퍼", "와인잔 460ml 4개"],
      reasons: ["와인잔이 4개라 집들이·홈파티 선물로 여럿이 함께 쓰기 좋습니다.", "오프너와 스토퍼까지 들어 있어 받는 날 바로 쓸 수 있습니다."], channels: { cafe24: cafe(89) } },
    "glass": { title: "키텐실 클레어 와인잔 2P", lines: ["350ml · 밑면 지름 7.5cm · 높이 21.5cm", "무연(Lead free) 유리"],
      reasons: ["입에 닿는 부분이 얇고 손잡이가 길어 와인의 색과 향을 즐기기 좋습니다.", "2개입이라 둘이 쓰거나 선물하기 알맞습니다."], channels: { coupang: cp("9181347449", "94045210982"), cafe24: cafe(86), naver: naver("9564805912") } },
    "rack": { title: "키텐실 와인렉", lines: ["2구 21 × 20 × 10cm · 3구 21 × 28.5 × 10cm", "투명 · 여러 개 쌓아서 사용"],
      reasons: ["와인병을 눕혀 칸칸이 넣을 수 있어 냉장고와 수납장이 정리됩니다.", "텀블러·물병·캔 정리에도 쓸 수 있습니다."], channels: { cafe24: cafe(28), naver: naver("8288821244") } }
  };
  window.KT_TREE = {
    category: "wine",
    startLabel: "내게 맞는 와인용품 찾기",
    start: "need",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      need: { q: "지금 무엇이 필요하세요?", options: [
        { v: "open", t: "와인을 쉽게 따고 싶어요", d: "코르크 따기가 어렵거나 귀찮을 때", next: "open_style" },
        { v: "keep", t: "남은 와인을 보관하고 싶어요", d: "한 번에 다 마시지 못할 때", next: "keep_count" },
        { v: "gift", t: "와인 선물을 찾아요", d: "입문자·집들이 선물", next: "gift_who" },
        { v: "glass", t: "와인잔이 필요해요", d: "집에서 쓸 기본 와인잔", result: "glass" },
        { v: "rack", t: "와인병을 정리하고 싶어요", d: "냉장고·수납장에 눕혀 보관", result: "rack" }
      ] },
      open_style: { q: "어떤 오프너가 좋으세요?", options: [
        { v: "basic", t: "깔끔한 블랙 일반형", d: "기본에 충실한 전동 오프너", result: "opener-basic" },
        { v: "premium", t: "스테인리스 고급형", d: "LED 조명, 선물용으로도", result: "opener-premium" }
      ] },
      keep_count: { q: "보관할 와인은 보통 몇 병인가요?", options: [
        { v: "one", t: "한 병씩", d: "마시던 와인 한 병을 막아 둘 때", result: "stopper-round" },
        { v: "many", t: "여러 병", d: "레드·화이트를 함께 열어 둘 때", result: "stopper-set" }
      ] },
      gift_who: { q: "어떤 선물인가요?", options: [
        { v: "two", t: "둘이 마시는 입문 선물", d: "커플·신혼부부", result: "gift-basic" },
        { v: "party", t: "집들이·홈파티 선물", d: "여럿이 함께 마실 때", result: "gift-standard" }
      ] }
    },
    results: R
  };
})();
