/*
 * 키텐실 오일병 가이드 — 상품·옵션·구매처 설정
 * ------------------------------------------------------------------
 * 추천 규칙과 구매 링크는 이 파일 하나로 관리합니다.
 *
 * [구매처 상태 channels.*.status]
 *   "verified" : 키텐실 확인 + 도착 페이지(판매자·구성) 대조 완료 → 항상 표시
 *   "provided" : 키텐실이 준 주소지만 도착 페이지 대조 전 → mode가 "review"일 때만 '검토용' 표시
 *   "none"     : 주소 없음 → 숨김
 * [mode]
 *   "review" : 검토용 배포. 상단에 검토 배너, provided 링크도 표시
 *   "live"   : 공개용. verified 링크만 표시
 *
 * [조합 규칙]
 *   옵션을 곱해서 조합을 만들지 않습니다. 병별 노즐(nozzles), 노즐별 색(colorsByNozzle),
 *   구매처별 판매 색(channels.*.colors)에 적힌 것만 추천합니다.
 *   compatVerified:false 인 항목은 결과에 "정확한 조합은 구매처 옵션에서 확인" 문구가 붙습니다.
 *
 * 기준일: 2026-12-08
 */
window.KT_OIL = {
  version: "2026-12-08-live",
  mode: "live",

  channelOrder: ["coupang", "naver", "cafe24"],
  channelLabels: {
    coupang: "쿠팡에서 구매하기",
    naver: "네이버에서 구매하기",
    cafe24: "키텐실 공식몰에서 구매하기"
  },

  /* ---------------- 상품 ---------------- */
  products: {
    color: {
      name: "키텐실 시노글라스 컬러 에디션 오일병",
      short: "컬러 에디션",
      img: "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/20241211/f3c4d5e5e51769a7d4135823095dfbff.jpg",
      compatVerified: false,
      channels: {
        cafe24: {
          status: "verified",
          url: "https://kitensil.co.kr/product/detail.html?product_no=122",
          note: "병·노즐·뚜껑 색 각각 선택",
          /* 공식몰 옵션에 현재 등록된 색 (2026-12-08). 18색 중 스카이·샌드·우드·네이비 미등록 */
          colors: ["피치","버터 옐로우","옐로우","베이지","로즈 핑크","코랄","버건디","라벤더","세이지","다크 민트","딥그린","크림 화이트","그레이","블랙"],
          gcapColors: ["화이트","블랙","옐로우"],
          checkedAt: "2026-12-08"
        },
        naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/11213809751", note: "키텐실 브랜드스토어 · 병·노즐·색 선택", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    },
    scap100: {
      name: "키텐실 시노글라스 S-CAP 오일병 100ml",
      short: "S-CAP 100ml",
      channels: {
        naver: {
          status: "verified",
          url: "https://brand.naver.com/kitensil/products/11213809751",
          note: "100ml · S캡",
          checkedAt: "2026-12-08"
        },
        cafe24: { status: "verified", url: "https://kitensil.co.kr/product/list.html?cate_no=23&page=2", note: "공식몰 주방용품", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    },
    set170: {
      name: "키텐실 시노글라스 오일병 170ml 5개 세트",
      short: "170ml 5개 세트",
      setCount: 5,
      setColors: "블랙·그레이·베이지·세이지·화이트",
      channels: {
        naver: { status: "provided", url: "https://brand.naver.com/kitensil/products/6395665272", note: "170ml × 5개", checkedAt: "2026-12-08" },
        cafe24: { status: "verified", url: "https://kitensil.co.kr/product/list.html?cate_no=23&page=2", note: "공식몰 주방용품", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    },
    set300: {
      name: "키텐실 시노글라스 오일병 300ml 5개 세트",
      short: "300ml 5개 세트",
      setCount: 5,
      setColors: "블랙·그레이·베이지·세이지·화이트",
      channels: {
        naver: { status: "provided", url: "https://brand.naver.com/kitensil/products/6395649778", note: "300ml × 5개", checkedAt: "2026-12-08" },
        cafe24: { status: "verified", url: "https://kitensil.co.kr/product/list.html?cate_no=23&page=2", note: "공식몰 주방용품", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    },
    set500: {
      name: "키텐실 시노글라스 오일병 500ml 5개 세트",
      short: "500ml 5개 세트",
      setCount: 5,
      setColors: "블랙·그레이·베이지·세이지·화이트",
      channels: {
        naver: { status: "provided", url: "https://brand.naver.com/kitensil/products/6563109123", note: "500ml × 5개", checkedAt: "2026-12-08" },
        cafe24: { status: "verified", url: "https://kitensil.co.kr/product/list.html?cate_no=23&page=2", note: "공식몰 주방용품", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    },
    auto: {
      name: "키텐실 그래비티 오토캡 오일병 5개 세트",
      short: "오토캡 오일병 5개 세트",
      lines: ["G캡(그래비티캡) 160 · 320 · 500ml 중 선택, 같은 용량 5개", "뚜껑 색 화이트 · 블랙 · 옐로우"],
      channels: {
        naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/9769574785", note: "160·320·500ml × 5개", checkedAt: "2026-12-10" }
      }
    },
    easyspray: {
      name: "키텐실 이지 오일스프레이 260ml",
      short: "이지 오일스프레이 260ml",
      lines: ["넉넉한 260ml 기본형", "가볍게 눌러 쓰는 레버 · 오일이 흐르지 않는 돌출형 노즐"],
      channels: {
        naver: { status: "verified", url: "https://brand.naver.com/kitensil/products/12369758883", note: "260ml", checkedAt: "2026-12-10" }
      }
    },
    spray: {
      name: "키텐실 버티컬 오일스프레이 100ml",
      short: "버티컬 오일스프레이 100ml",
      img: "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/20261014/e4f81aae3065dc1b8e10a6614af446c0.jpg",
      colors: ["스노우화이트", "샌드베이지"],
      channels: {
        cafe24: { status: "verified", url: "https://kitensil.co.kr/product/detail.html?product_no=166", note: "100ml · 스노우화이트/샌드베이지", checkedAt: "2026-12-08" },
        naver: { status: "provided", url: "https://brand.naver.com/kitensil/products/13746451289", note: "100ml", checkedAt: "2026-12-08" },
        coupang: { status: "verified", url: "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false", note: "키텐실 쿠팡 브랜드샵", checkedAt: "2026-12-08" }
      }
    }
  },

  /* ---------------- 2단계: 용도별 병 후보 ---------------- */
  needs: {
    small: {
      label: "소량씩 덜어 쓰기",
      hint: "참기름·들기름처럼 조금씩 쓰는 기름",
      reason: "조금씩 쓰는 기름은 작은 병에 덜어 쓰면 다 쓰기 전에 오래 두는 일이 줄어듭니다."
    },
    daily: {
      label: "자주 쓰는 기름 담기",
      hint: "식용유·올리브유처럼 매일 쓰는 기름",
      reason: "매일 쓰는 기름은 300ml 안팎이면 손에 들기 편하고, 리필이 번거롭다면 320~500ml가 맞습니다."
    },
    multi: {
      label: "여러 종류 나눠 담기",
      hint: "기름·간장·식초 등을 한 번에 정리",
      reason: "여러 종류를 같은 모양 병에 담으면 주방이 정돈되고, 뚜껑 색으로 내용물을 구분할 수 있습니다."
    }
  },

  bottles: [
    /* 컬러 에디션 (상품 122) — 치수: 상세페이지 제품 사양 */
    { id: "I100", product: "color", need: ["small"], label: "I 보틀 100ml", ml: 100, shape: "I 보틀", desc: "일자형 · 지름 50 × 높이 87mm", nozzles: ["S","M","G"] },
    { id: "A160", product: "color", need: ["small"], label: "A 보틀 160ml", ml: 160, shape: "A 보틀", desc: "곡선 그립 · 지름 65 × 높이 90mm", nozzles: ["S","M","G"] },
    { id: "I170", product: "color", need: ["small"], label: "I 보틀 170ml", ml: 170, shape: "I 보틀", desc: "일자형 · 지름 55 × 높이 112mm", nozzles: ["S","M","G"] },
    { id: "SCAP100", product: "scap100", need: ["small"], label: "S-CAP 오일병 100ml", ml: 100, shape: "S-CAP", desc: "100ml 단품 · S캡 고정", fixedNozzle: "S" },
    { id: "I300", product: "color", need: ["daily","multi"], label: "I 보틀 300ml", ml: 300, shape: "I 보틀", desc: "일자형 · 지름 55 × 높이 168mm", nozzles: ["S","M","G"] },
    { id: "O300", product: "color", need: ["daily","multi"], label: "O 보틀 300ml", ml: 300, shape: "O 보틀", desc: "라운드 바디 · 지름 59 × 높이 150mm", nozzles: ["S","M","G"] },
    { id: "A320", product: "color", need: ["daily"], label: "A 보틀 320ml", ml: 320, shape: "A 보틀", desc: "곡선 그립 · 폭 70 × 높이 156mm", nozzles: ["S","M","G"] },
    { id: "A500", product: "color", need: ["daily"], label: "A 보틀 500ml", ml: 500, shape: "A 보틀", desc: "곡선 그립 · 폭 73 × 높이 206mm", nozzles: ["S","M","G"] },
    { id: "SET170", product: "set170", need: ["multi"], label: "170ml 5개 세트", ml: 170, shape: "세트", desc: "같은 병 5개 · 블랙·그레이·베이지·세이지·화이트", isSet: true },
    { id: "SET300", product: "set300", need: ["multi"], label: "300ml 5개 세트", ml: 300, shape: "세트", desc: "같은 병 5개 · 블랙·그레이·베이지·세이지·화이트", isSet: true },
    { id: "SET500", product: "set500", need: ["multi"], label: "500ml 5개 세트", ml: 500, shape: "세트", desc: "같은 병 5개 · 블랙·그레이·베이지·세이지·화이트", isSet: true }
  ],

  /* ---------------- 3단계: 노즐 ---------------- */
  nozzles: {
    S: { label: "S캡 · 싱글캡", desc: "따르기 편하고 묻어남이 적은 기본 노즐", reason: "가장 기본형이라 처음 쓰는 분도 고민 없이 쓸 수 있습니다. 실리콘을 빼면 소금·설탕 같은 가루나 알갱이도 담을 수 있습니다." },
    M: { label: "M캡 · 멀티캡", desc: "입구 두 개로 양을 조절하는 양방향 노즐", reason: "입구가 두 개라 조금 따를 때와 많이 따를 때를 나눠 쓸 수 있습니다." },
    G: { label: "G캡 · 그래비티캡", desc: "기울이면 자동으로 열리고 닫히는 뚜껑 일체형", reason: "병을 기울이면 열리고 세우면 닫혀서, 요리 중 한 손으로 쓰기 편합니다." }
  },
  defaultNozzle: "S",

  /* ---------------- 4단계: 뚜껑 색 ---------------- */
  colorLineupTotal: 18,
  colors: [
    { name: "블랙", hex: "#1f1f1f" }, { name: "그레이", hex: "#9b9b9b" }, { name: "크림 화이트", hex: "#f2eee4" },
    { name: "베이지", hex: "#d9c8aa" }, { name: "세이지", hex: "#aab597" }, { name: "다크 민트", hex: "#6e9e92" },
    { name: "라벤더", hex: "#c7b6dc" }, { name: "스카이", hex: "#b8d8e3" }, { name: "버터 옐로우", hex: "#f2e3a0" },
    { name: "피치", hex: "#f5b291" }, { name: "로즈 핑크", hex: "#ecaaa6" }, { name: "코랄", hex: "#e8655e" },
    { name: "샌드", hex: "#e6b98d" }, { name: "우드", hex: "#7a4a33" }, { name: "버건디", hex: "#8e2027" },
    { name: "옐로우", hex: "#f2c230" }, { name: "딥그린", hex: "#24533f" }, { name: "네이비", hex: "#1f2a4d" }
  ],
  colorsByNozzle: {
    S: "all", M: "all",
    G: [{ name: "화이트", hex: "#f4f2ee" }, { name: "블랙", hex: "#1f1f1f" }, { name: "옐로우", hex: "#f2c230" }]
  },
  /* 고르기 어려운 분께 먼저 보여줄 색 (SNS 공동구매 구성) */
  popularColors: ["크림 화이트", "버터 옐로우", "라벤더", "로즈 핑크", "코랄"],

  /* ---------------- 신뢰 정보 ---------------- */
  proof: [
    "누적 650만 병 판매 · 2026년 5월 기준, 캔수 집계",
    "SNS 공동구매 22회 · 누적 4.6만 건 이상",
    "TV 요리 프로그램 노출 · 편스토랑, 냉장고를 부탁해, 현무카세 (협찬 아님)",
    "현대백화점·신세계백화점 입점",
    "실리콘 노즐 평생 무상 교환 · 오일병 파손 시 평생 무상 교환 (발송 택배비 고객 부담)"
  ],

  events: { start: "guide_start", complete: "guide_complete", buy: "buy_click" }
};
