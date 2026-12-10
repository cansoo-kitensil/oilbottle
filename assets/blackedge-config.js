/* 블랙엣지 라인업 — 추천 설정 (기준일 2026-12-10) */
(function () {
  function cafe(n) { return { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=" + n, note: "키텐실 공식몰" }; }
  function naver(id) { return { status: "verified", url: "https://brand.naver.com/kitensil/products/" + id, note: "키텐실 브랜드스토어" }; }
  var COUPANG = { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵" };
  var R = {
    curved: { title: "블랙엣지 커브드 오일병", lines: ["250ml · 400ml", "실리콘 노즐 · 눈금 · 입구 50mm"],
      reasons: ["둥근 어깨선과 스테인리스 테두리로 조리대 위에 두어도 고급스럽습니다.", "보로실리케이트 내열유리에 실리콘 노즐 캡으로 깔끔하게 따릅니다."], channels: { cafe24: cafe(148), coupang: COUPANG } },
    straight: { title: "블랙엣지 프리미엄 오일병(일자형)", lines: ["250ml · 1p / 2p", "넓은 주입구 · 눈금"],
      reasons: ["곧은 일자형이라 간장·식초·소스병까지 줄 맞춰 두기 좋습니다.", "안지름 5cm 주입구로 옮겨 담기 편합니다."], channels: { naver: naver("10302763365"), cafe24: cafe(105) } },
    rice: { title: "블랙엣지 내열유리 쌀통 1100ml", lines: ["쌀 1kg 이상 · 4.8cm 실리콘 노즐", "지름 90mm · 높이 275mm"],
      reasons: ["노즐로 쌀·잡곡을 흘리지 않고 따르고, 냉장고 문 선반에 세워 둡니다.", "5단 분리 세척, 유리병은 열탕 소독할 수 있습니다."], channels: { naver: naver("9737628468"), cafe24: cafe(100) } },
    air: { title: "블랙엣지 에어아웃 글래스(원두)", lines: ["네이버 900ml · 공식몰 900·1300·2000ml", "진공캡으로 공기를 빼는 진공 밀폐"],
      reasons: ["에어홀을 열고 진공캡을 누르면 공기가 빠져 원두 보관에 좋습니다.", "실리콘 패킹 2개로 이중 밀폐됩니다."], channels: { naver: naver("9687514739"), cafe24: cafe(111) } },
    spice: { title: "블랙엣지 내열유리 양념통", lines: ["300 · 450ml 2p", "원터치 뚜껑 · 스텐 304 스푼 · 이름 스티커"],
      reasons: ["붕규산 내열유리라 식기세척기·열탕 소독을 할 수 있습니다.", "6.3cm 넓은 입구에 전용 스푼이 들어 있습니다."], channels: { naver: naver("11750961605"), cafe24: cafe(134) } },
    gift: { title: "블랙엣지 프리미엄 세트", lines: ["커브드 250ml 3 + 400ml 2 + 쌀통 1100ml 2", "같은 디자인으로 주방을 한 번에"],
      reasons: ["오일병과 쌀통을 같은 디자인으로 맞춰 주는 집들이·신혼 선물입니다.", "뚜껑이 깨지면 무상 교환을 안내받을 수 있습니다."], channels: { cafe24: cafe(148), naver: naver("11779147887") } }
  };
  window.KT_TREE = {
    category: "blackedge",
    startLabel: "내게 맞는 블랙엣지 찾기",
    start: "what",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      what: { q: "무엇을 담으실 건가요?", options: [
        { v: "oil", t: "기름·소스", d: "참기름, 올리브유, 간장", next: "oil_style" },
        { v: "rice", t: "쌀·잡곡·사료", d: "냉장고에 세워 두기", result: "rice" },
        { v: "coffee", t: "원두", d: "진공으로 공기 빼기", result: "air" },
        { v: "spice", t: "소금·설탕", d: "스푼으로 덜어 쓰기", result: "spice" },
        { v: "gift", t: "선물할 거예요", d: "집들이·신혼 선물", result: "gift" }
      ] },
      oil_style: { q: "어떤 모양이 좋으세요?", options: [
        { v: "curved", t: "둥근 커브드", d: "250 · 400ml", result: "curved" },
        { v: "straight", t: "곧은 일자형", d: "250ml", result: "straight" }
      ] }
    },
    results: R
  };
})();
