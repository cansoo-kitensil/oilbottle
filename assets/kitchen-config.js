/* 주방 필수템 가이드 — 추천 설정 (기준일 2026-12-09) */
(function () {
  function cafe(n) { return { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=" + n, note: "키텐실 공식몰" }; }
  function naver(id) { return { status: "verified", url: "https://brand.naver.com/kitensil/products/" + id, note: "키텐실 브랜드스토어" }; }
  var COUPANG = { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵" };
  var R = {
    sharpener: { title: "키텐실 프리미엄 전동 칼갈이", lines: ["다이아몬드 + 세라믹 3단계 연마", "모든 단계 15도 · C타입 충전식"],
      reasons: ["슬롯이 15도 각도를 잡아 줘, 숫돌이 어려운 분도 일정하게 날을 세울 수 있습니다.", "충전식이라 선 없이 조리대 어디서나 쓰고, KC 인증을 받았습니다."], channels: { naver: naver("13093827547"), coupang: COUPANG } },
    slicer: { title: "키텐실 만능채칼 7종 세트", lines: ["큐브 12·6mm · 채칼 2종 · 2mm 슬라이서", "웨이브 커터 · 슈레더 · 안전홀더"],
      reasons: ["칼날만 바꿔 채썰기·슬라이스·깍둑썰기·강판까지 한 도구로 합니다.", "큐브 썰기는 누름판으로 눌러 내려 손이 칼날에 닿지 않습니다."], channels: { cafe24: cafe(163), naver: naver("13664998045") } },
    frother: { title: "키텐실 커버형 전동 거품기", lines: ["2단 속도 · C타입 충전", "일체형 커버 · 블랙 / 라이트 베이지"],
      reasons: ["고속으로 라테용 쫀쫀한 밀크폼을 내고, 저속으로 튐 없이 섞습니다.", "쓰고 나서 커버를 씌워 헤드를 위생적으로 보관합니다."], channels: { cafe24: cafe(149), naver: naver("13626285684") } }
  };
  window.KT_TREE = {
    category: "kitchen",
    startLabel: "내게 맞는 주방 도구 찾기",
    start: "pain",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      pain: { q: "주방에서 가장 번거로운 일은 무엇인가요?", options: [
        { v: "knife", t: "칼이 잘 안 들어요", d: "토마토가 미끄러지고 힘이 들어가요", result: "sharpener" },
        { v: "slice", t: "채썰기·다지기가 오래 걸려요", d: "무채, 양배추, 깍둑썰기", result: "slicer" },
        { v: "latte", t: "집에서 라테를 만들어요", d: "우유 거품을 내고 싶어요", result: "frother" }
      ] }
    },
    results: R
  };
})();
