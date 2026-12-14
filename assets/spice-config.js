/* 양념통 가이드 — 추천 설정 (기준일 2026-12-09) */
(function () {
  function cafe(n) { return { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=" + n, note: "키텐실 공식몰" }; }
  function naver(id) { return { status: "verified", url: "https://brand.naver.com/kitensil/products/" + id, note: "키텐실 브랜드스토어" }; }
  var COUPANG = { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵" };
  var R = {
    mini: { title: "시노글라스 미니 양념병", lines: ["50ml · 100ml", "실리콘 노즐 · 양념캡(별도) · 블랙/베이지"],
      reasons: ["참기름처럼 조금씩 쓰는 기름이나 도시락 소스를 소량으로 담기 좋습니다.", "양념캡으로 바꾸면 소금·설탕을 뿌려 쓰고, 5단으로 분리해 씻습니다."], channels: { naver: naver("10302117426"), cafe24: cafe(103) } },
    flip: { title: "키텐실 시노글라스 플립 양념통 350ml", lines: ["원터치 250도 플립 · 전용 스푼", "화이트 · 핑크 · 옐로우 · 그린"],
      reasons: ["손잡이를 터치하면 뚜껑이 열려, 요리하면서 한 손으로 바로 덜어 쓸 수 있습니다.", "유리병이라 냄새·색이 잘 배지 않고, 실리콘링까지 분리해 씻습니다."], channels: { cafe24: cafe(95), naver: naver("9904801898"), coupang: COUPANG } },
    cling: { title: "키텐실 클링팟 양념통 세트", lines: ["380ml 4개 + 2단 철제 선반", "5ml 계량 스푼 · 스크래퍼 겸 거치대"],
      reasons: ["4개를 2단 선반에 세워 조리대 한쪽에 양념 자리를 만들 수 있습니다.", "손잡이를 잡으면 뚜껑이 90도로 열리고, 실리콘 실링이 습기를 막습니다."], channels: { cafe24: cafe(141), naver: naver("12369470133"), coupang: COUPANG } },
    be: { title: "블랙엣지 내열유리 양념통 2p", lines: ["300ml 또는 450ml · 6.3cm 넓은 입구", "스테인리스 304 스푼 · 방수 이름 스티커"],
      reasons: ["붕규산 내열유리라 열탕 소독과 식기세척기를 쓸 수 있습니다(유리 용기 기준).", "입구가 넓어 큰 스푼으로 덜고 채우기 편합니다."], channels: { cafe24: cafe(134), naver: naver("11750961605") } },
    tri: { title: "키텐실 트라이탄·유리 양념통", lines: ["트라이탄 200·350·500ml · 유리 170·270ml", "블랙 또는 화이트 뚜껑"],
      reasons: ["양념마다 쓰는 양에 맞춰 용량을 골라 같은 디자인으로 맞출 수 있습니다.", "트라이탄은 가볍고 잘 깨지지 않습니다."], channels: { cafe24: cafe(20), naver: naver("7532871319") } },
    shake: { title: "시노글라스 원터치 양념병 2p", lines: ["유리 80ml 2개", "원터치 오픈 · 미끄럼 방지 바닥"],
      reasons: ["소금·후추를 톡톡 뿌려 쓰기 좋은 작은 크기입니다.", "유리 소재라 냄새·색 배임 걱정이 적습니다."], channels: { cafe24: cafe(17), naver: naver("7119088841") } },
    air: { title: "블랙엣지 에어아웃 글래스(원두)", lines: ["네이버 900ml · 공식몰 900·1300·2000ml", "진공캡으로 공기를 빼는 진공 밀폐"],
      reasons: ["에어홀을 열고 진공캡을 누르면 공기가 빠져, 공기와 습기에 예민한 원두를 보관하기 좋습니다.", "실리콘 패킹 2개로 이중 밀폐되는 붕규산 내열유리 용기입니다."], channels: { naver: naver("9687514739"), cafe24: cafe(111) } },
    rice: { title: "블랙엣지 내열유리 쌀통 1100ml", lines: ["쌀 약 1kg(상품 안내 기준) · 4.8cm 실리콘 노즐", "5단 분리 세척 · 1p / 3p / 5p"],
      reasons: ["노즐로 쌀·잡곡을 흘리지 않고 따르고, 투명 유리라 남은 양이 한눈에 보입니다.", "지름 90mm·높이 275mm로 냉장고 문 선반에 세워 두기 좋고, 유리병은 열탕 소독할 수 있습니다."], channels: { naver: naver("9737628468"), cafe24: cafe(100) } },
    tower: { title: "키텐실 사각 타워 보관용기 3P", lines: ["650 · 1300 · 2100ml", "내열유리 + 스테인리스 304 뚜껑"],
      reasons: ["사각이라 수납장 안에 빈틈없이 줄 세우기 좋고, 2100ml는 긴 파스타도 들어갑니다.", "뚜껑에 실리콘 패킹이 있어 밀폐됩니다."], channels: { cafe24: cafe(107) } },
    round: { title: "키텐실 원형 보관용기 4P", lines: ["450 · 700 · 1000 · 1650ml", "내열유리 + 스테인리스 304 뚜껑"],
      reasons: ["크기가 4가지라 견과·차·곡물·파스타를 나눠 담기 좋습니다.", "같은 디자인으로 맞춰 꺼내 두는 진열 수납에 어울립니다."], channels: { cafe24: cafe(106) } },
    camp: { title: "키텐실 캠핑 양념통 세트", lines: ["100ml 미니 양념병 8개 + 하드케이스 가방", "아이보리 · 블랙 · 224 × 145 × 145mm"],
      reasons: ["충격 흡수 폼이 병을 하나씩 잡아 주는 하드케이스라 이동 중에도 안심입니다.", "표면 방수, 행거 고리가 있고 폼을 빼면 파우치로 씁니다."], channels: { naver: naver("10956849539"), coupang: COUPANG } }
  };
  window.KT_TREE = {
    category: "spice",
    startLabel: "내게 맞는 양념통 찾기",
    start: "use",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      use: { q: "무엇을 담을 양념통을 찾으세요?", options: [
        { v: "daily", t: "매일 쓰는 소금·설탕·고춧가루", d: "불 옆에 두고 자주 덜어 쓰는 양념", next: "daily_style" },
        { v: "shake", t: "톡톡 뿌리는 소금·후추", d: "식탁에 두는 작은 양념병", result: "shake" },
        { v: "store", t: "쌀·원두·파스타 보관", d: "오래 두고 쓰는 식재료", next: "store_style" },
        { v: "mini", t: "조금씩 쓰는 50·100ml 미니병", d: "1인 가구·도시락 소스", result: "mini" },
        { v: "camp", t: "캠핑·차박에 가져갈 양념", d: "기름과 양념을 한 가방에", result: "camp" }
      ] },
      daily_style: { q: "어떤 점이 가장 중요하세요?", options: [
        { v: "onehand", t: "한 손으로 바로 열기", d: "요리하면서 스푼을 든 채로", result: "flip" },
        { v: "set", t: "선반까지 한 번에 정리", d: "조리대 한쪽에 양념 자리 만들기", result: "cling" },
        { v: "glass", t: "열탕 소독되는 튼튼한 유리", d: "식기세척기·이름 스티커", result: "be" },
        { v: "sizes", t: "양념마다 용량을 다르게", d: "같은 디자인으로 여러 개", result: "tri" }
      ] },
      store_style: { q: "어떻게 보관하고 싶으세요?", options: [
        { v: "rice", t: "쌀·잡곡을 따라 쓰는 유리 쌀통", d: "냉장고에 세워 두기", result: "rice" },
        { v: "air", t: "원두를 진공으로", d: "공기까지 빼는 진공 밀폐", result: "air" },
        { v: "square", t: "사각으로 빈틈없이", d: "수납장 안 줄 세우기", result: "tower" },
        { v: "round", t: "원형 4가지 크기로", d: "꺼내 두는 진열 수납", result: "round" }
      ] }
    },
    results: R
  };
})();
