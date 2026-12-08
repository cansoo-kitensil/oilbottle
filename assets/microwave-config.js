/* 전자레인지 조리 가이드 — 추천 설정 (기준일 2026-12-08) */
(function () {
  var COUPANG = { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵" };
  var MC = { cafe24: { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=167", note: "베이지" },
             naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/13763884540", note: "키텐실 브랜드스토어" }, coupang: COUPANG };
  var SW = { naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/12200574531", note: "키텐실 브랜드스토어" }, coupang: COUPANG };
  var MC_LINES = ["24 × 16 × 15cm · 베이지", "밥·라면·찌개·떡볶이·삶은 달걀·달걀찜", "전 부품 식기세척기 사용 가능"];
  var SW_LINES = ["16.2 × 10.9 × 5.3cm · 약 380g", "식빵 한 장으로 전자레인지 3분", "모든 부품 분리, 식기세척기 사용 가능"];
  function who(next) {
    return { q: "주로 누가, 어디서 쓰나요?", options: [
      { v: "solo", t: "혼자 사는 집·자취", d: "한 끼를 간단히 해결하고 싶어요", result: next + "-solo" },
      { v: "work", t: "바쁜 직장인", d: "준비와 설거지 시간을 줄이고 싶어요", result: next + "-work" },
      { v: "kids", t: "아이 간식·아침", d: "매일 다른 간식을 간편하게", result: next + "-kids" },
      { v: "camp", t: "캠핑·차박", d: "전자레인지가 있는 곳에서", result: next + "-camp" }
    ] };
  }
  var R = {};
  var mcBase = { title: "키텐실 전자레인지 멀티 쿠커", lines: MC_LINES, channels: MC };
  var swBase = { title: "키텐실 전자레인지 3분 미니 샌드위치 메이커", lines: SW_LINES, channels: SW };
  var mcWhy = "전자레인지에 넣고 시간만 맞추면 불 없이 밥을 짓고, 라면을 끓이고, 찌개와 달걀찜까지 만들 수 있습니다.";
  var swWhy = "식빵 한 장과 재료를 넣고 전자레인지에 3분이면 겉은 바삭하고 속은 촉촉한 샌드위치가 됩니다.";
  R["meal-solo"] = Object.assign({}, mcBase, { reasons: [mcWhy, "조리한 그대로 식탁에 올려 먹을 수 있어 그릇 설거지가 줄어듭니다."] });
  R["meal-work"] = Object.assign({}, mcBase, { reasons: [mcWhy, "앞에서 지켜볼 필요가 없고, 본체·뚜껑·손잡이를 모두 식기세척기에 넣을 수 있습니다."] });
  R["meal-kids"] = Object.assign({}, mcBase, { reasons: [mcWhy, "달걀찜·삶은 달걀처럼 아이 반찬도 만들 수 있습니다. 상품 안내상 성인용으로 설계되어 조리와 꺼내기는 어른이 해주세요."] });
  R["meal-camp"] = Object.assign({}, mcBase, { reasons: [mcWhy, "메인 손잡이와 보조 그립, 미끄럼 방지 실리콘 바닥이 있어 옮기기 편합니다. 최대 1200W 전자레인지에서 사용하세요."] });
  R["snack-solo"] = Object.assign({}, swBase, { reasons: [swWhy, "작고 가벼워(약 380g) 서랍에 넣어 두기 좋고, 불 앞에 설 필요가 없습니다."] });
  R["snack-work"] = Object.assign({}, swBase, { reasons: [swWhy, "출근 전 3분이면 아침이 해결되고, 분리해서 식기세척기에 넣으면 됩니다."] });
  R["snack-kids"] = Object.assign({}, swBase, { reasons: [swWhy, "핫케이크 믹스로 붕어빵, 가래떡 구이, 초코바나나처럼 매일 다른 간식을 만들 수 있습니다."] });
  R["snack-camp"] = Object.assign({}, swBase, { reasons: [swWhy, "작아서 전자레인지가 있는 캠핑장에 부담 없이 챙길 수 있습니다."] });
  ["solo", "work", "kids", "camp"].forEach(function (k) {
    R["both-" + k] = { title: "멀티 쿠커 + 미니 샌드위치 메이커", lines: ["한 끼는 멀티 쿠커, 간식·아침은 샌드위치 메이커", "둘 다 전자레인지 전용 · 식기세척기 사용 가능"],
      reasons: ["밥·라면·찌개는 멀티 쿠커로, 토스트·간식은 샌드위치 메이커로 나누면 전자레인지 하나로 하루 식사를 챙길 수 있습니다.", "둘 다 논스틱 코팅이라 음식물이 잘 눌어붙지 않습니다."],
      channels: { naver: { status: "verified", url: "https://brand.naver.com/kitensil", note: "키텐실 브랜드스토어" }, coupang: COUPANG, cafe24: { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=167", note: "멀티 쿠커" } } };
  });
  window.KT_TREE = {
    category: "microwave",
    startLabel: "내게 맞는 전자레인지 조리도구 찾기",
    start: "what",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      what: { q: "전자레인지로 무엇을 만들고 싶나요?", options: [
        { v: "meal", t: "밥·라면·찌개 같은 한 끼", d: "밥 짓기, 라면, 떡볶이, 달걀찜", next: "who_meal" },
        { v: "snack", t: "토스트·샌드위치·간식", d: "그릴드 샌드위치, 핫도그 식빵, 붕어빵", next: "who_snack" },
        { v: "both", t: "둘 다요", d: "한 끼도 간식도 전자레인지로", next: "who_both" }
      ] },
      who_meal: who("meal"), who_snack: who("snack"), who_both: who("both")
    },
    results: R
  };
})();
