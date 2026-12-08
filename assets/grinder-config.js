/* 전동 그라인더 가이드 — 추천 설정 (기준일 2026-12-08) */
(function () {
  var COUPANG = { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵" };
  var COLORS = [
    { v: "ash", t: "애쉬 화이트", hex: "#e4e0d6" }, { v: "black", t: "매트 블랙", hex: "#232323" },
    { v: "grey", t: "메탈 그레이", hex: "#8d8a86" }, { v: "mustard", t: "머스터드 옐로우", hex: "#e3a94a" },
    { v: "green", t: "딥 그린", hex: "#3f6b55" }
  ];
  function colorNode(result, q) {
    return { q: q, color: true, note: "5가지 색상이 있어요. 두 개를 사면 색을 다르게 골라 소금·후추를 구분할 수 있어요.",
      options: COLORS.map(function (c) { return { v: c.v, t: c.t, hex: c.hex, result: result }; }).concat([{ v: "any", t: "색상 상관없어요", result: result }]) };
  }
  var PEPPER_CH = {
    cafe24: { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=133", note: "1개·2개 구성 선택" },
    naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/12106526174", note: "키텐실 브랜드스토어" },
    coupang: COUPANG
  };
  window.KT_TREE = {
    category: "grinder",
    startLabel: "내게 맞는 그라인더 찾기 시작",
    start: "what",
    channelOrder: ["coupang", "naver", "cafe24"],
    channelLabels: { coupang: "쿠팡에서 구매하기", naver: "네이버에서 구매하기", cafe24: "키텐실 공식몰에서 구매하기" },
    nodes: {
      what: { q: "무엇을 갈 건가요?", options: [
        { v: "pepper", t: "통후추·소금", d: "통후추, 히말라야 핑크솔트 같은 굵은 소금", next: "count" },
        { v: "sesame", t: "깨", d: "통깨를 바로 갈아 쓰고 싶어요", result: "sesame" },
        { v: "cheese", t: "치즈·견과류", d: "파르미지아노 같은 경성 치즈, 견과류", result: "cheese" }
      ] },
      count: { q: "몇 개가 필요하세요?", options: [
        { v: "one", t: "하나면 돼요", d: "후추 또는 소금 한 가지", next: "color1" },
        { v: "two", t: "두 개요", d: "소금과 후추를 따로 담고 싶어요", next: "color2" }
      ] },
      color1: colorNode("pepper1", "어떤 색이 좋으세요?"),
      color2: colorNode("pepper2", "어떤 색으로 맞출까요?")
    },
    results: {
      pepper1: { title: "키텐실 충전식 전동 소금·후추 그라인더", lines: ["1개", "USB-C 충전 · 5단계 입자 조절 · 용량 28ml"],
        reasons: ["버튼만 누르면 갈리는 원터치 전동 방식이라 요리 중 한 손으로 쓸 수 있습니다.", "USB-C로 충전해 건전지를 바꿀 필요가 없고, 상품 안내 기준 1회 완충으로 6개월 이상 쓸 수 있습니다(사용 횟수에 따라 다름).", "하단을 돌려 굵기를 5단계로 맞출 수 있습니다."],
        channels: PEPPER_CH },
      pepper2: { title: "키텐실 충전식 전동 소금·후추 그라인더 2개", lines: ["2개 (소금·후추 각각)", "USB-C 충전 · 5단계 입자 조절 · 용량 28ml"],
        reasons: ["소금과 후추를 따로 담으면 맛이 섞이지 않고, 굵기도 각각 맞출 수 있습니다.", "색을 다르게 고르면 소금과 후추를 한눈에 구분할 수 있습니다.", "2개를 나란히 세워 두려면 전용 2구 받침대를 함께 쓰면 가루가 떨어져도 깔끔합니다."],
        extra: { text: "두 개를 세워 둘 전용 받침대(2구)는 따로 판매합니다.", label: "받침대 보기", url: "https://kitensil.co.kr/product/detail.html?product_no=140" },
        channels: PEPPER_CH },
      sesame: { title: "키텐실 통후추 소금 깨 그라인더 (세라믹날)", lines: ["수동 그라인더", "색상 화이트·블랙"],
        reasons: ["깨는 조금씩 바로 갈아 쓰는 경우가 많아, 손으로 돌리는 수동 그라인더가 간편합니다.", "세라믹 날을 쓰고, 손으로 입자 굵기를 조절할 수 있습니다."],
        channels: {
          cafe24: { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=99", note: "화이트·블랙, 2개 구성" },
          naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/10181678285", note: "키텐실 브랜드스토어" },
          coupang: COUPANG } },
      cheese: { title: "키텐실 치즈&견과류 전동 그라인더", lines: ["전동 · 칼날 2종(갈기용·슬라이스용)"],
        reasons: ["버튼 하나로 자동 분쇄되어 눈꽃 치즈를 손쉽게 만들 수 있습니다.", "갈기용과 슬라이스용 칼날 두 가지로 경성 치즈와 단단한 견과류를 다룰 수 있습니다.", "칼날부를 분리해 씻을 수 있고, 전용 밀폐캡으로 남은 치즈를 그대로 냉장 보관할 수 있습니다."],
        channels: { naver: { status: "verified", url: "https://brand.naver.com/kitensil", note: "키텐실 브랜드스토어" }, coupang: COUPANG } }
    }
  };
})();
