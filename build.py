"""키텐실 가이드 정적 페이지 생성기

python3 build.py  → 각 폴더의 index.html, sitemap.xml을 다시 만듭니다.
새 상품 가이드(예: 전동그라인더)는 SECTIONS에 섹션을 추가하고 PAGES에 페이지를 넣으면 됩니다.
페이지 본문은 HTML 그대로 들어가며, JavaScript 없이도 읽힙니다.
"""
import json, os, html

SITE = "https://guide.kitensil.co.kr"
UPDATED = "2026-12-08"
UPDATED_KO = "2026년 12월 8일"
ASSET_V = "20261208-5"  # CSS·JS 수정 시 바꾸면 방문자 브라우저 캐시를 새로 받음
FONT = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"
IMG_COLOR = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/20241211/f3c4d5e5e51769a7d4135823095dfbff.jpg"
P122 = "https://kitensil.co.kr/product/detail.html?product_no=122"
P166 = "https://kitensil.co.kr/product/detail.html?product_no=166"
CATE = "https://kitensil.co.kr/product/list.html?cate_no=23"
NAVER_COLOR = "https://brand.naver.com/kitensil/products/11213809751"
COUPANG = "https://shop.coupang.com/A00502501?source=brandstore_sdp_atf_topbadge&pid=7445426978&viid=90823239532&platform=p&brandId=0&btcEnableForce=false"

SHOPS = [("키텐실 스마트스토어", "https://brand.naver.com/kitensil"),
         ("쿠팡 키텐실 브랜드샵", "https://shop.coupang.com/A00502501"),
         ("키텐실 공식몰", "https://kitensil.co.kr/")]
SOCIAL = [("유튜브", "https://www.youtube.com/@kitensil"), ("인스타그램", "https://www.instagram.com/kitensil/")]

VIDEOS = {
    "1hHanQlT7lE": ("섬세한 취향과 감성을 담은 키친 브랜드 - 키텐실", "18가지 컬러와 다양한 병 모양, 용량을 고르는 키텐실 오일병 브랜드 영상", "2026-10-07T01:56:23-07:00", 67),
    "6EEQFlmlDFQ": ("18가지 컬러로 골라보는 키텐실 시노글라스 오일병", "뚜껑 색 18가지를 조합하는 키텐실 시노글라스 오일병 쇼츠", "2025-03-30T21:53:14-07:00", 11),
    "4zlImlukL5w": ("[키텐실] 수직 하향분사 오일 스프레이 | 제품 사용 가이드", "노즐이 아래에 있는 하향분사 구조와 360° 원형분사 사용법", "2026-09-13T17:27:34-07:00", 46),
    "Ty18zoH-VZU": ("키텐실 by 시노글라스", "키텐실 by 시노글라스 오일병 소개 영상", "2024-03-11T20:05:37-07:00", 15),
}


def video(vid):
    name, desc, _, sec = VIDEOS[vid]
    return (f'<figure class="video"><a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener" data-yt="{vid}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{e(name)} 영상" loading="lazy" width="480" height="360">'
            f'<span class="play" aria-hidden="true">▶</span></a><figcaption>{e(name)} · {sec // 60}:{sec % 60:02d} · 키텐실TV</figcaption></figure>')


VIDEO_JS = """<script>{document.querySelectorAll('.video a[data-yt]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+a.dataset.yt+'?autoplay=1&rel=0';f.title=a.querySelector('img').alt;f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;a.replaceWith(f);}));}</script>"""


def video_ld(ids):
    out = []
    for vid in ids:
        name, desc, up, sec = VIDEOS[vid]
        out.append({"@type": "VideoObject", "name": name, "description": desc, "uploadDate": up, "duration": f"PT{sec // 60}M{sec % 60}S",
                    "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", "contentUrl": f"https://www.youtube.com/watch?v={vid}",
                    "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}", "publisher": {"@id": "https://kitensil.co.kr/#org"}})
    return out


# 검색 등록 후 받은 확인 코드를 여기에 넣으면 모든 페이지 <head>에 들어갑니다.
VERIFY = {"google-site-verification": "", "naver-site-verification": ""}

# ---------------------------------------------------------------- 가이드 목록 (확장용)
CATEGORIES = [
    {"name": "오일병", "desc": "병·노즐·18색 비교와 맞춤 추천", "href": "/oil-bottle-guide/", "live": True},
    {"name": "전동 그라인더", "desc": "소금·후추 충전식 그라인더 고르는 법과 맞춤 추천", "href": "/grinder-guide/", "live": True},
    {"name": "양념통", "desc": "원터치 양념통·선반 세트로 양념 정리", "href": None, "live": False},
    {"name": "쌀통", "desc": "밀폐 내열유리 쌀통과 보관용기 고르기", "href": None, "live": False},
    {"name": "캠핑 양념통 세트", "desc": "100ml 오일병 8개와 전용 가방", "href": None, "live": False},
    {"name": "전동 칼갈이", "desc": "프리미엄 전동 칼갈이 사용과 고르기", "href": None, "live": False},
    {"name": "전동 거품기", "desc": "충전식 우유 거품기로 홈카페 만들기", "href": None, "live": False},
    {"name": "치즈 그라인더", "desc": "치즈·견과류 전동 그라인더 사용법", "href": None, "live": False},
    {"name": "블랙엣지 라인업", "desc": "내열유리 오일병·보관병 블랙엣지 에디션", "href": None, "live": False},
]

OIL_TABS = [
    ("/oil-bottle-guide/", "추천받기"),
    ("/oil-bottle-guide/capacity/", "용량"),
    ("/oil-bottle-guide/nozzle/", "노즐"),
    ("/oil-bottle-guide/colors/", "병·색상"),
    ("/oil-bottle-guide/set-or-single/", "단품·세트"),
    ("/oil-bottle-guide/pour-or-spray/", "오일병·스프레이"),
    ("/oil-bottle-guide/care/", "세척·관리"),
    ("/oil-bottle-guide/why-kitensil/", "선택 이유"),
    ("/oil-bottle-guide/brand/", "키텐실·시노글라스"),
    ("/oil-bottle-guide/faq/", "자주 묻는 질문"),
]

COLORS = [("블랙", "#1f1f1f"), ("그레이", "#9b9b9b"), ("크림 화이트", "#f2eee4"), ("베이지", "#d9c8aa"), ("세이지", "#aab597"),
          ("다크 민트", "#6e9e92"), ("라벤더", "#c7b6dc"), ("스카이", "#b8d8e3"), ("버터 옐로우", "#f2e3a0"), ("피치", "#f5b291"),
          ("로즈 핑크", "#ecaaa6"), ("코랄", "#e8655e"), ("샌드", "#e6b98d"), ("우드", "#7a4a33"), ("버건디", "#8e2027"),
          ("옐로우", "#f2c230"), ("딥그린", "#24533f"), ("네이비", "#1f2a4d")]

SRC_DETAIL = "키텐실 공식몰 컬러 에디션 오일병(122번) 상품 상세와 제품 사양"
SRC_SPRAY = "키텐실 공식몰 버티컬 오일스프레이(166번) 상품 상세"
SRC_DECK = "키텐실(주식회사 캔수) 자체 집계 자료(2026년)"
SRC_AS = "키텐실 구매고객 혜택 안내(평생 무상 교환)"
SRC_QA = "키텐실 상품 상세 공식 Q&A"

e = html.escape


def table(caption, head, rows, row_head=False):
    t = f'<div class="table-wrap"><table><caption>{caption}</caption><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
    for r in rows:
        cells = "".join((f'<th scope="row">{c}</th>' if (row_head and i == 0) else f"<td>{c}</td>") for i, c in enumerate(r))
        t += f"<tr>{cells}</tr>"
    return t + "</tbody></table></div>"


def colors_list():
    return '<ul class="colors" aria-label="뚜껑 색 18가지">' + "".join(f'<li><span class="chip" style="--c:{h}"></span>{n}</li>' for n, h in COLORS) + "</ul>"


def qa_block(q, a, body=""):
    return f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p>{body}</article>'


# ---------------------------------------------------------------- 오일병 가이드 페이지
FAQ_ALL = [
    ("오일병 용량은 몇 ml가 좋나요?", "참기름·들기름처럼 조금씩 쓰는 기름은 100~170ml, 매일 쓰는 식용유·올리브유는 300ml 안팎, 리필을 자주 하기 어렵다면 320~500ml가 알맞습니다.", "/oil-bottle-guide/capacity/"),
    ("S캡·M캡·G캡은 어떻게 다른가요?", "S캡(싱글캡)은 기본 실리콘 노즐, M캡(멀티캡)은 입구 두 개로 양을 조절하는 양방향 노즐, G캡(그래비티캡)은 기울이면 자동으로 열리고 닫히는 뚜껑 일체형 노즐입니다.", "/oil-bottle-guide/nozzle/"),
    ("자동개폐 오일병도 있나요?", "있습니다. 키텐실 by 시노글라스 컬러 에디션의 G캡(그래비티캡)은 병을 기울이면 열리고 세우면 닫힙니다. 뚜껑 색은 화이트·블랙·옐로우 3가지입니다.", "/oil-bottle-guide/nozzle/"),
    ("색상이 다양한 오일병이 있나요?", "키텐실 by 시노글라스 컬러 에디션은 S캡·M캡 기준 뚜껑 색 18가지 라인업이 있어 병마다 색을 다르게 조합할 수 있습니다.", "/oil-bottle-guide/colors/"),
    ("오일병 병 모양도 고를 수 있나요?", "I 보틀(100·170·300ml), A 보틀(160·320·500ml), O 보틀(300ml) 중에서 고를 수 있습니다.", "/oil-bottle-guide/colors/"),
    ("오일병은 한 병씩 살까요, 5개 세트를 살까요?", "기름 한두 종류만 담는다면 한 병씩, 여러 종류를 같은 모양 병에 정리하려면 5개 세트가 편합니다.", "/oil-bottle-guide/set-or-single/"),
    ("오일병과 오일스프레이는 언제 쓰나요?", "부어 쓰는 요리에는 노즐 오일병이, 팬 위에 기름을 얇게 뿌릴 때는 오일스프레이가 맞습니다. 키텐실 버티컬 오일스프레이 100ml는 팬 위에서 아래로 뿌리는 수직분사 방식입니다.", "/oil-bottle-guide/pour-or-spray/"),
    ("유리 오일병은 식기세척기에 넣어도 되나요?", "키텐실 상품 안내에 따르면 70도 이하에서 식기세척기 사용이 가능합니다. 냉동실 보관, 전자레인지·오븐 사용은 하지 않습니다.", "/oil-bottle-guide/care/"),
    ("오일병 소재는 안전한가요?", "병은 유리이며, 키텐실은 납·유해물질 미검출 시험성적서와 한국기능식품연구원 유해물질 시험 통과 내용을 안내합니다.", "/oil-bottle-guide/care/"),
    ("노즐이 낡거나 병이 깨지면 어떻게 하나요?", "키텐실은 실리콘 노즐 평생 무상 교환과 오일병 파손 시 평생 무상 교환을 안내합니다. 발송 택배비는 고객 부담이고 파손 사진을 고객센터에 접수하면 됩니다.", "/oil-bottle-guide/why-kitensil/"),
    ("키텐실 오일병과 시노글라스 오일병은 같은 제품인가요?", "네. 키텐실이 디자인·설계하고 시노글라스와 정식 계약해 제작하는 ‘키텐실 by 시노글라스’ 오일병입니다.", "/oil-bottle-guide/brand/"),
]


def faq_of(urls, src=None):
    return [(q, a) for q, a, u in (src or FAQ_ALL) if u in urls]


HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 by 시노글라스 오일병 가이드</p>
  <h1>오일병 고르는 법</h1>
  <p class="lead">따르는 방식부터 병 용량, 뚜껑 색까지. 질문에 답하면 내 주방에 맞는 조합을 골라드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_COLOR}" alt="키텐실 by 시노글라스 컬러 에디션 오일병과 여러 색 뚜껑" width="1000" height="1000" fetchpriority="high">
      <span class="tag">병 7종 · 노즐 3종 · 뚜껑 18색</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 오일병 찾기</h2>
      <p class="finder-intro">질문 몇 개에 답하면 병·노즐·뚜껑 색 조합과 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-preset='{{"use":"pour","need":"small"}}'>참기름 조금씩 덜어 쓰기</button></li>
          <li><button type="button" data-preset='{{"use":"pour","need":"daily"}}'>매일 쓰는 식용유</button></li>
          <li><button type="button" data-preset='{{"use":"pour","need":"multi"}}'>양념 한 번에 정리</button></li>
          <li><button type="button" data-preset='{{"use":"spray"}}'>팬에 뿌려 쓰기</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>세 가지만 정하면 됩니다</h2>
  <ol class="steps3">
    <li><b>따를지, 뿌릴지</b><span>부어 쓰는 요리는 오일병, 팬에 얇게 뿌릴 땐 오일스프레이</span></li>
    <li><b>병 모양과 용량</b><span>조금씩 100~170ml, 매일 300ml 안팎, 넉넉히 320~500ml</span></li>
    <li><b>노즐과 뚜껑 색</b><span>기본 S캡, 양 조절 M캡, 자동개폐 G캡 · 뚜껑 18색</span></li>
  </ol>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>영상으로 보기</h2>
  <div class="videos">{video("1hHanQlT7lE")}{video("6EEQFlmlDFQ")}</div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>주제별로 알아보기</h2>
  <ul class="topics">
    <li><a href="/oil-bottle-guide/capacity/"><b>용량 고르기</b><span>100ml와 300ml 중 무엇을 살까? 사용량 계산기 포함</span><em>자세히 보기 →</em></a></li>
    <li><a href="/oil-bottle-guide/nozzle/"><b>노즐 비교</b><span>S캡·M캡·G캡, 자동개폐 오일병의 차이</span><em>자세히 보기 →</em></a></li>
    <li><a href="/oil-bottle-guide/colors/"><b>병 모양과 18색</b><span>I·A·O 보틀 크기와 뚜껑 색 조합</span><em>자세히 보기 →</em></a></li>
    <li><a href="/oil-bottle-guide/set-or-single/"><b>단품과 5개 세트</b><span>몇 병이 필요한지에 따라 고르기</span><em>자세히 보기 →</em></a></li>
    <li><a href="/oil-bottle-guide/pour-or-spray/"><b>오일병과 오일스프레이</b><span>따르기와 수직분사, 언제 무엇을 쓸까</span><em>자세히 보기 →</em></a></li>
    <li><a href="/oil-bottle-guide/care/"><b>세척·관리·안전</b><span>식기세척기, 열탕 소독, 소재 안전성</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_ALL[:5])}
  </div>
  <a class="more" href="/oil-bottle-guide/faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많은 분이 키텐실 오일병을 고른 이유</h2>
  <ul class="trust-strip">
    <li><b>650만 병</b>누적 판매 · 2026년 5월 기준</li>
    <li><b>공동구매 22회</b>누적 4.6만 건 이상</li>
    <li><b>TV 요리 프로그램</b>편스토랑 등 · 협찬 아님</li>
    <li><b>평생 무상 교환</b>노즐·파손 시 · 택배비 고객 부담</li>
  </ul>
  <a class="more" href="/oil-bottle-guide/why-kitensil/">선택 이유 자세히 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  <ul class="cards">
    <li><a href="{P122}" target="_blank" rel="noopener"><strong>키텐실 by 시노글라스 컬러 에디션 오일병</strong><span>병 7종 · S·M·G캡 · 뚜껑 18색 라인업 · 키텐실 공식몰</span></a></li>
    <li><a href="{P166}" target="_blank" rel="noopener"><strong>키텐실 버티컬 오일스프레이 100ml</strong><span>팬 위로 바로 뿌리는 수직분사 · 키텐실 공식몰</span></a></li>
    <li><a href="{NAVER_COLOR}" target="_blank" rel="noopener"><strong>네이버 키텐실 브랜드스토어</strong><span>컬러 오일병 · 병·노즐·색 선택</span></a></li>
    <li><a href="{COUPANG}" target="_blank" rel="noopener"><strong>쿠팡 키텐실 브랜드샵</strong><span>오일병·세트·오일스프레이</span></a></li>
  </ul>
</div></section>
'''

CALC = '''
<section class="block" id="calculator"><div class="wrap">
  <h2>내 사용량으로 용량 계산하기</h2>
  <p>한 번 채운 기름을 얼마 동안 쓰고 싶은지로 알맞은 병 크기를 계산합니다. 참고용 계산이며, 실제 사용량에 맞춰 조정하세요.</p>
  <form class="calc" data-calc onsubmit="return false">
    <div>
      <label for="c-times">이 기름을 일주일에 몇 번 쓰나요?</label>
      <select id="c-times"><option value="2">1~2번</option><option value="4" selected>3~5번</option><option value="7">거의 매일</option><option value="14">하루 2번 이상</option></select>
      <label for="c-amount">한 번에 얼마나 쓰나요?</label>
      <select id="c-amount"><option value="5">1작은술(약 5ml)</option><option value="15" selected>1큰술(약 15ml)</option><option value="30">2큰술(약 30ml)</option></select>
      <label for="c-weeks">몇 주마다 채우고 싶나요?</label>
      <select id="c-weeks"><option value="1">1주</option><option value="2" selected>2주</option><option value="4">4주</option></select>
    </div>
    <div class="calc-out" aria-live="polite"><span>필요한 양</span><b data-calc-ml>120ml</b><span data-calc-pick>추천: 170ml 병</span></div>
  </form>
</div></section>
<script>
{const f=document.querySelector('[data-calc]');const sizes=[[100,"I 보틀 100ml"],[160,"A 보틀 160ml"],[170,"I 보틀 170ml"],[300,"I·O 보틀 300ml"],[320,"A 보틀 320ml"],[500,"A 보틀 500ml"]];
function calc(){const v=id=>+f.querySelector(id).value;const ml=v('#c-times')*v('#c-amount')*v('#c-weeks');const s=sizes.find(x=>x[0]>=ml);
f.querySelector('[data-calc-ml]').textContent=ml+'ml';
f.querySelector('[data-calc-pick]').textContent=s?('추천: '+s[1]+' 이상'):('500ml를 넘어요. 500ml 병 2개 또는 5개 세트를 권합니다.');}
if(f){f.addEventListener('change',calc);calc();}}
</script>'''

PAGES = []


def add(path, title, desc, h1, answer, body, related, sources, faq_urls=None, label=None, section="oil", faq_src=None):
    PAGES.append(dict(path=path, title=title, desc=desc, h1=h1, answer=answer, body=body, related=related, section=section,
                      sources=sources, faq=faq_of(faq_urls or [path], faq_src), label=label or h1))


add("/oil-bottle-guide/capacity/",
    "오일병 용량 몇 ml가 좋을까? 100ml·300ml·500ml 비교 | 키텐실",
    "참기름은 100~170ml, 식용유는 300ml 안팎, 리필이 번거롭다면 320~500ml. 상황별 오일병 용량과 병 크기, 사용량 계산기.",
    "오일병 용량 고르는 법", "조금씩 쓰는 기름은 100~170ml, 매일 쓰는 기름은 300ml 안팎, 리필이 번거롭다면 320~500ml를 고르세요.",
    table("사용 상황별 추천 용량 (컬러 에디션 기준)", ["이럴 때", "추천 용량", "병 타입과 크기(지름×높이)"], [
        ["참기름·들기름처럼 소량을 덜어 쓸 때", "100~170ml", "I 보틀 100ml(50×87mm), A 보틀 160ml(65×90mm), I 보틀 170ml(55×112mm)"],
        ["식용유·올리브유처럼 매일 쓸 때", "300ml 안팎", "I 보틀 300ml(55×168mm), O 보틀 300ml(59×150mm), A 보틀 320ml(70×156mm)"],
        ["자주 리필하기 어려울 때", "320~500ml", "A 보틀 320ml, A 보틀 500ml(73×206mm)"],
        ["여러 종류를 나눠 담을 때", "같은 용량 여러 병", "170·300·500ml 5개 세트 또는 컬러 에디션 여러 병"]])
    + '<p class="note">크기는 유리병 기준이며 지름은 가장 넓은 면 기준입니다. 공동구매 구성 기준으로 뚜껑을 포함한 높이는 170ml 140mm, 300ml 195mm, 500ml 230mm이고 입구 안지름은 38mm입니다.</p>'
    + '<h2>작은 병이 좋은 경우</h2><ul class="checks"><li>참기름·들기름처럼 향이 중요한 기름을 조금씩 쓸 때</li><li>조리대나 양념 선반 공간이 좁을 때</li><li>캠핑·도시락처럼 들고 다닐 때</li></ul>'
    + '<h2>큰 병이 좋은 경우</h2><ul class="checks"><li>볶음·튀김을 자주 해서 기름을 많이 쓸 때</li><li>대용량 기름을 사서 옮겨 담을 때</li><li>리필 횟수를 줄이고 싶을 때</li></ul>' + "{CALC}",
    [("/oil-bottle-guide/colors/", "병 모양별 크기와 특징"), ("/oil-bottle-guide/set-or-single/", "여러 병이 필요하다면: 단품과 5개 세트"), ("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DETAIL, "키텐실 공동구매용 상세(2026년 10월) 제품 사양"])

add("/oil-bottle-guide/nozzle/",
    "오일병 노즐 비교: S캡·M캡·자동개폐 G캡 | 키텐실",
    "S캡은 기본 실리콘 노즐, M캡은 입구 두 개 양방향 노즐, G캡은 기울이면 자동으로 열리는 자동개폐 노즐. 노즐별 특징과 뚜껑 색.",
    "S캡·M캡·G캡 노즐 비교", "S캡은 기본 실리콘 노즐, M캡은 입구 두 개로 양을 조절하는 양방향 노즐, G캡은 병을 기울이면 자동으로 열리고 닫히는 자동개폐 노즐입니다.",
    table("실리콘 노즐 비교", ["노즐", "방식", "이런 분께", "뚜껑 색", "크기"], [
        ["S캡 · 싱글캡", "따르기 편하고 묻어남이 적은 기본 노즐. 실리콘을 빼면 소금·설탕 같은 가루나 큰 알갱이도 담을 수 있음", "처음 오일병을 쓰거나 단순한 구조를 원하는 분", "18색", "높이 40 × 지름 56mm"],
        ["M캡 · 멀티캡", "입구 두 개로 양을 조절하는 양방향 노즐(특허 등록)", "조금 따를 때와 많이 따를 때를 나눠 쓰고 싶은 분", "18색", "높이 42 × 지름 56mm"],
        ["G캡 · 그래비티캡", "기울이면 열리고 세우면 닫히는 뚜껑 일체형 노즐", "요리 중 한 손으로 여닫는 동작을 줄이고 싶은 분", "화이트·블랙·옐로우", "지름 55 × 57mm"]], row_head=True)
    + '<h2>자동개폐 오일병을 찾는다면</h2><p>뚜껑을 열고 닫는 일이 번거롭다면 G캡을 고르세요. 병을 기울이면 노즐이 열리고, 세우면 다시 닫힙니다. 뚜껑 색은 화이트·블랙·옐로우 세 가지입니다.</p>'
    + '<h2>노즐 고르기가 어렵다면</h2><p>기본형인 S캡을 먼저 쓰고, 양 조절이 아쉬우면 M캡, 한 손 사용이 중요하면 G캡으로 바꾸면 됩니다. 노즐과 뚜껑은 따로 구매할 수 있는 상품도 있습니다.</p>'
    + '<p class="note">병마다 함께 쓸 수 있는 노즐은 구매처 상품 옵션에서 확인해 주세요. 노즐 재질은 PP·PS와 실리콘입니다.</p>',
    [("/oil-bottle-guide/colors/", "노즐별 뚜껑 색 18가지"), ("/oil-bottle-guide/care/", "노즐 세척과 관리"), ("/oil-bottle-guide/", "내게 맞는 노즐 추천받기")],
    [SRC_DETAIL, SRC_DECK + " · 멀티캡(양방향 노즐) 특허 등록"])

add("/oil-bottle-guide/colors/",
    "색상 다양한 오일병: 병 모양 3종과 뚜껑 18색 | 키텐실",
    "키텐실 by 시노글라스 컬러 에디션은 I·A·O 보틀 7종과 뚜껑 18색을 각각 골라 조합합니다. 병 모양별 특징과 색 조합 예시.",
    "병 모양과 뚜껑 색 고르기", "컬러 에디션은 I·A·O 세 가지 모양의 병 7종과 노즐 3종, 뚜껑 18색을 각각 골라 조합할 수 있습니다.",
    table("병 모양별 특징", ["병", "용량", "특징"], [
        ["I 보틀", "100 · 170 · 300ml", "일자형 바디라 좁은 공간에 나란히 두기 좋음"],
        ["A 보틀", "160 · 320 · 500ml", "몸체의 곡선 홈으로 손에 잡기 편함"],
        ["O 보틀", "300ml", "라운드 바디, 미끄럼 방지 바닥면"]], row_head=True)
    + '<h2>뚜껑 색 18가지 (S캡·M캡)</h2>' + colors_list() + '<h2>영상으로 보기</h2>' + video("6EEQFlmlDFQ")
    + '<h2>색 조합 예시</h2><ul class="checks"><li>차분한 톤: 버건디·우드·딥그린·네이비·블랙</li><li>파스텔 톤: 세이지·버터 옐로우·로즈 핑크</li><li>공동구매 인기 5색: 크림 화이트·버터 옐로우·라벤더·로즈 핑크·코랄</li><li>내용물 구분: 기름마다 뚜껑 색을 다르게 정하면 한눈에 구분돼요</li></ul>'
    + '<p class="note">컬러칩은 화면 표시용이라 실제 색과 다를 수 있습니다. 구매처마다 판매 중인 색과 조합이 다를 수 있으니 상품 옵션에서 확인해 주세요. G캡은 화이트·블랙·옐로우 3색입니다.</p>',
    [("/oil-bottle-guide/nozzle/", "노즐 3종 비교"), ("/oil-bottle-guide/capacity/", "병 용량 고르기"), ("/oil-bottle-guide/", "색까지 골라 추천받기")],
    [SRC_DETAIL, "키텐실 공동구매용 상세(2026년 10월)"])

add("/oil-bottle-guide/set-or-single/",
    "오일병 단품 vs 5개 세트, 무엇을 살까 | 키텐실",
    "기름 한두 종류면 단품, 여러 종류를 같은 병에 정리하려면 5개 세트. 170·300·500ml 세트와 컬러 에디션 비교.",
    "단품과 5개 세트 고르기", "기름 한두 종류만 담는다면 한 병씩, 여러 종류를 같은 모양 병에 정리하려면 5개 세트가 편합니다.",
    table("구성별 비교", ["구성", "이런 분께", "특징"], [
        ["100ml 단품(S-CAP)", "참기름처럼 한 가지만 소량 담는 분", "작은 병 하나로 부담 없이 시작"],
        ["컬러 에디션 여러 병", "병마다 뚜껑 색·노즐을 다르게 하고 싶은 분", "병 7종 × 노즐 3종 × 18색에서 하나씩 선택"],
        ["170·300·500ml 5개 세트", "기름·간장·식초 등을 한 번에 정리하려는 분", "같은 병 5개 · 블랙·그레이·베이지·세이지·화이트 구성"]], row_head=True)
    + '<h2>몇 병이 필요할까요?</h2><ul class="checks"><li>기본: 식용유 + 참기름 = 2병</li><li>요리를 자주 한다면: 식용유·올리브유·참기름·들기름·간장 = 5병</li><li>소스까지 정리: 5개 세트에 소스통을 더하기</li></ul>',
    [("/oil-bottle-guide/capacity/", "세트 용량 고르기"), ("/oil-bottle-guide/colors/", "병마다 다른 색 조합하기"), ("/oil-bottle-guide/", "필요한 병 수로 추천받기")],
    ["캔수 상품리스트(2026년 12월)", SRC_DETAIL])

add("/oil-bottle-guide/pour-or-spray/",
    "오일병 vs 오일스프레이, 언제 무엇을 쓸까 | 키텐실",
    "부어 쓰는 요리는 노즐 오일병, 팬에 얇게 뿌릴 땐 수직분사 오일스프레이. 키텐실 버티컬 오일스프레이 100ml 안내.",
    "오일병과 오일스프레이 고르기", "기름을 원하는 만큼 부어 쓰는 요리에는 노즐 오일병이, 팬 위에 기름을 얇게 뿌리고 싶을 때는 오일스프레이가 맞습니다.",
    table("따르기와 뿌리기 비교", ["", "노즐 오일병", "오일스프레이"], [
        ["잘 맞는 요리", "무침, 드레싱, 볶음, 튀김", "팬 코팅, 구이, 계란 프라이"],
        ["양 조절", "노즐로 붓는 양 조절", "얇고 넓게 분사"],
        ["키텐실 제품", "컬러 에디션, 5개 세트", "버티컬 오일스프레이 100ml"]], row_head=True)
    + f'<h2>키텐실 버티컬 오일스프레이 100ml</h2><p>팬 위에서 아래로 바로 뿌리는 수직분사 방식입니다. 용량은 100ml이고, 색상은 스노우화이트와 샌드베이지 두 가지입니다. 노즐이 아래쪽에 있는 하향분사 구조라 세워둔 그대로 쓸 수 있고, 360° 원형으로 분사됩니다. <a href="{P166}" target="_blank" rel="noopener">공식몰에서 보기</a></p>' + video("4zlImlukL5w"),
    [("/oil-bottle-guide/nozzle/", "따르는 오일병의 노즐 고르기"), ("/oil-bottle-guide/", "사용 방식으로 추천받기")],
    [SRC_SPRAY])

add("/oil-bottle-guide/care/",
    "유리 오일병 세척·식기세척기·소재 안전 | 키텐실",
    "유리 오일병은 스펀지와 중성세제로 세척하고 식기세척기는 70도 이하에서 사용. 열탕 소독 방법과 소재 안전성.",
    "세척·관리와 소재 안전", "스펀지와 중성세제로 세척하고, 식기세척기는 70도 이하에서 사용할 수 있습니다.",
    '<h2>세척 방법</h2><ul class="checks"><li>노즐·뚜껑·병을 분리해서 씻습니다(5단 분리).</li><li>물기를 닦아 바람이 통하는 곳에서 말립니다.</li><li>철 수세미나 연마제가 든 거친 클렌저는 흠집과 파손의 원인이 될 수 있어 피합니다.</li></ul>'
    + '<h2>열탕 소독 방법</h2><ol><li>냄비에 유리병 입구가 잠길 만큼 물을 넣습니다.</li><li>찬물부터 약불로 서서히 끓이고, 유리병에 이슬이 맺히면 불을 끕니다.</li><li>소독한 유리병은 실온에서 식힙니다.</li></ol><p class="note">열탕 소독 중 깨진 경우 무상 교환을 안내하고 있습니다.</p>'
    + '<h2>하지 말아야 할 것</h2><ul class="checks"><li>냉동실 보관</li><li>전자레인지·오븐 사용, 가열 조리</li><li>노즐·뚜껑을 화기 가까이에 두기</li></ul>'
    + '<h2>소재는 안전한가요?</h2><p>병은 유리, 노즐 캡은 PP·PS와 실리콘입니다. 키텐실은 납·유해물질 미검출 시험성적서와 한국기능식품연구원 유해물질 시험 통과, 식품의약품안전처 관련 안전성 확인 내용을 상품 안내에 싣고 있습니다.</p>',
    [("/oil-bottle-guide/why-kitensil/", "평생 무상 교환 안내"), ("/oil-bottle-guide/faq/", "자주 묻는 질문")],
    [SRC_DETAIL, SRC_QA])

add("/oil-bottle-guide/why-kitensil/",
    "많은 분이 키텐실 오일병을 고른 이유 | 650만 병 판매",
    "키텐실 by 시노글라스 오일병 누적 650만 병 판매(2026년 5월), SNS 공동구매 22회, TV 요리 프로그램 노출, 백화점 입점, 평생 무상 교환.",
    "많은 분이 키텐실 오일병을 고른 이유", "키텐실 by 시노글라스 오일병은 2026년 5월 기준 누적 650만 병이 판매됐습니다.",
    '<ul class="proof">'
    '<li><b>누적 650만 병 판매</b>키텐실 by 시노글라스 오일병 · 2026년 5월 기준, 캔수 집계</li>'
    '<li><b>SNS 공동구매 22회 · 누적 4.6만 건 이상</b>인스타그램 공동구매 진행 실적</li>'
    '<li><b>TV 요리 프로그램 노출</b>편스토랑, 냉장고를 부탁해, 현무카세 등 · 협찬 아님</li>'
    '<li><b>백화점 입점</b>현대백화점, 신세계백화점</li>'
    '<li><b>디자인리빙페어 참가</b>2025년, 2026년 연속</li></ul>'
    + '<h2>평생 무상 교환</h2><p>키텐실은 구매 고객에게 <strong>실리콘 노즐 평생 무상 교환</strong>과 <strong>오일병 파손 시 평생 무상 교환</strong>을 안내합니다. 발송 택배비는 고객 부담이며, 고객센터에 파손 사진을 접수하면 됩니다.</p>'
    + '<p>고객센터 0507-1338-0615 · 평일 상담</p>',
    [("/oil-bottle-guide/brand/", "키텐실과 시노글라스"), ("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DECK, SRC_AS, SRC_DETAIL], faq_urls=["/oil-bottle-guide/why-kitensil/"])

add("/oil-bottle-guide/brand/",
    "키텐실 오일병과 시노글라스 오일병 | 키텐실 by 시노글라스",
    "키텐실 오일병과 시노글라스 오일병은 같은 ‘키텐실 by 시노글라스’ 제품입니다. 브랜드 관계와 판매처 안내.",
    "키텐실 오일병과 시노글라스 오일병", "키텐실 by 시노글라스 오일병은 주방 브랜드 키텐실이 디자인·설계하고 시노글라스와 정식 계약해 제작하는 유리 오일병입니다.",
    '<p>‘키텐실 오일병’, ‘시노글라스 오일병’ 어느 이름으로 찾으셔도 같은 제품 라인입니다. 판매처 상품명에는 키텐실과 시노글라스가 함께 표기됩니다.</p>' + video("Ty18zoH-VZU") + video("1hHanQlT7lE")
    + '<h2>키텐실은 어떤 브랜드인가요?</h2><p>키텐실(Kitensil)은 주식회사 캔수가 운영하는 주방용품 브랜드입니다. 오일병 외에도 전동 그라인더, 채칼, 전동 칼갈이, 양념통, 도시락 등을 판매합니다.</p>'
    + f'<h2>어디서 살 수 있나요?</h2><ul class="checks"><li><a href="{P122}" target="_blank" rel="noopener">키텐실 공식몰</a></li><li><a href="{NAVER_COLOR}" target="_blank" rel="noopener">네이버 키텐실 브랜드스토어</a></li><li><a href="{COUPANG}" target="_blank" rel="noopener">쿠팡 키텐실 브랜드샵</a></li></ul>',
    [("/oil-bottle-guide/why-kitensil/", "많은 분이 고른 이유"), ("/", "키텐실 주방 가이드 전체")],
    ["키텐실 공식몰 상품 상세(시노글라스 정식 계약 안내)"])

add("/oil-bottle-guide/faq/",
    "오일병 자주 묻는 질문 | 키텐실 오일병 가이드",
    "오일병 용량, 노즐, 자동개폐, 색상, 세트, 스프레이, 식기세척기, A/S까지 자주 묻는 질문과 답.",
    "오일병 자주 묻는 질문", "오일병을 고를 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_ALL),
    [("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DETAIL, SRC_QA, SRC_DECK, SRC_AS], faq_urls=[u for _, _, u in FAQ_ALL])



# ---------------------------------------------------------------- 전동 그라인더 가이드
IMG_GRINDER = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/20250716/e255957c81481d60644d8256fe9f7db6.jpg"
P133 = "https://kitensil.co.kr/product/detail.html?product_no=133"
P140 = "https://kitensil.co.kr/product/detail.html?product_no=140"
P99 = "https://kitensil.co.kr/product/detail.html?product_no=99"
NAVER_GRINDER = "https://brand.naver.com/kitensil/products/12106526174"
SRC_G = "키텐실 공식몰 충전식 전동 후추 그라인더(133번) 상품 상세"
SRC_G99 = "키텐실 공식몰 통후추 소금 깨 그라인더(99번) 상품 정보"
SRC_GTV = "키텐실TV 공식 영상 설명"

VIDEOS.update({
    "lVhilawCXH8": ("키텐실 소금·후추 전동그라인더", "5가지 컬러, USB-C 충전, 1회 충전으로 6개월 이상 사용, 5단계 입자 조절", "2026-09-16T01:04:04-07:00", 24),
    "_eAZKKxicK0": ("키텐실 프리미엄 전동 그라인더 미니 5가지 컬러 조합", "우리 집 주방에 어울리는 전동 그라인더 컬러 조합 샘플", "2025-07-07T01:43:41-07:00", 27),
    "gv9Uucp_1Ys": ("키텐실 세라믹 깨갈이 그라인더(블랙, 화이트)", "수동으로 입자 굵기 조절이 가능한 깨갈이 그라인더", "2026-04-09T22:20:15-07:00", 23),
    "dvOt2cJCo78": ("키텐실 치즈&견과류 전동 그라인더 사용법", "버튼 하나로 자동 분쇄, 갈기용·슬라이스용 칼날 2종, 칼날부 분리 세척", "2026-06-18T16:33:00-07:00", 15),
})

GRINDER_TABS = [
    ("/grinder-guide/", "추천받기"),
    ("/grinder-guide/electric-vs-manual/", "전동·수동"),
    ("/grinder-guide/charging/", "충전·배터리"),
    ("/grinder-guide/grind-size/", "굵기 조절"),
    ("/grinder-guide/what-to-grind/", "무엇을 갈까"),
    ("/grinder-guide/colors/", "색상"),
    ("/grinder-guide/care/", "사용·관리"),
    ("/grinder-guide/faq/", "자주 묻는 질문"),
]

G_COLORS = [("애쉬 화이트", "#e4e0d6"), ("매트 블랙", "#232323"), ("메탈 그레이", "#8d8a86"), ("머스터드 옐로우", "#e3a94a"), ("딥 그린", "#3f6b55")]

FAQ_G = [
    ("전동 후추 그라인더와 수동 그라인더는 무엇이 다른가요?", "전동 그라인더는 버튼만 누르면 갈려 한 손으로 쓸 수 있고, 수동 그라인더는 손으로 돌려 조금씩 갈 때 간편합니다. 통후추·소금을 자주 쓰면 전동, 깨처럼 가끔 조금씩 쓰면 수동이 맞습니다.", "/grinder-guide/electric-vs-manual/"),
    ("전동 그라인더는 충전식이 좋나요, 건전지식이 좋나요?", "충전식은 건전지를 바꿀 필요가 없고 본체가 가볍습니다. 키텐실 전동 그라인더는 USB-C 충전식이며, 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상 쓸 수 있습니다(사용 횟수에 따라 다름).", "/grinder-guide/charging/"),
    ("후추 굵기를 조절할 수 있나요?", "키텐실 전동 그라인더는 본체 하단을 돌려 5단계로 입자 굵기를 맞춥니다. 내용물을 넣기 전에 굵기를 먼저 정하는 것이 좋습니다.", "/grinder-guide/grind-size/"),
    ("전동 그라인더에 무엇을 넣을 수 있나요?", "통후추와 히말라야 핑크솔트 같은 굵은 소금을 갈 수 있습니다. 깨는 세라믹날 수동 그라인더, 경성 치즈와 견과류는 치즈&견과류 전동 그라인더가 맞습니다.", "/grinder-guide/what-to-grind/"),
    ("키텐실 전동 그라인더 색상은 몇 가지인가요?", "애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린 5가지입니다.", "/grinder-guide/colors/"),
    ("그라인더를 세척하거나 보관할 때 주의할 점은?", "충전 중에는 작동하지 않고, 충전할 때 외에는 충전 포트 마개를 끼워 먼지를 막습니다. 하단 전용 커버를 씌우면 가루 날림과 습기를 줄일 수 있습니다.", "/grinder-guide/care/"),
    ("전동 그라인더 크기와 무게는 어떻게 되나요?", "지름 3.8cm, 높이 15.4cm, 무게 164g이며 용기 용량은 28ml입니다.", "/grinder-guide/electric-vs-manual/"),
]

G_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 전동 그라인더 가이드</p>
  <h1>후추 그라인더 고르는 법</h1>
  <p class="lead">무엇을 갈지, 몇 개가 필요한지, 어떤 색이 어울리는지. 질문에 답하면 맞는 그라인더를 골라드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_GRINDER}" alt="키텐실 충전식 전동 소금·후추 그라인더" width="1000" height="1000" fetchpriority="high">
      <span class="tag">USB-C 충전 · 5단계 굵기 · 5가지 색</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 그라인더 찾기</h2>
      <p class="finder-intro">질문 두세 개에 답하면 맞는 그라인더와 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="pepper,two">소금·후추 따로 2개</button></li>
          <li><button type="button" data-tree-preset="pepper,one">통후추용 1개</button></li>
          <li><button type="button" data-tree-preset="sesame">깨 갈기</button></li>
          <li><button type="button" data-tree-preset="cheese">치즈·견과류</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>세 가지만 정하면 됩니다</h2>
  <ol class="steps3">
    <li><b>무엇을 갈지</b><span>통후추·소금은 전동, 깨는 수동, 치즈·견과류는 전용 그라인더</span></li>
    <li><b>몇 개가 필요한지</b><span>후추 하나면 1개, 소금·후추 따로 쓰면 2개와 받침대</span></li>
    <li><b>어떤 색이 어울리는지</b><span>애쉬 화이트·매트 블랙·메탈 그레이·머스터드 옐로우·딥 그린</span></li>
  </ol>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>영상으로 보기</h2>
  <div class="videos">{video("lVhilawCXH8")}{video("_eAZKKxicK0")}</div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>주제별로 알아보기</h2>
  <ul class="topics">
    <li><a href="/grinder-guide/electric-vs-manual/"><b>전동 vs 수동</b><span>버튼식과 손으로 돌리는 방식, 무엇이 맞을까</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/charging/"><b>충전식 vs 건전지</b><span>USB-C 충전, 한 번 충전으로 얼마나 쓸까</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/grind-size/"><b>굵기 조절</b><span>5단계 입자 조절과 요리별 굵기</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/what-to-grind/"><b>무엇을 갈 수 있나</b><span>통후추·소금·깨·치즈·견과류</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/colors/"><b>색상 5가지</b><span>주방에 맞는 색과 2개 조합</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/care/"><b>사용·관리</b><span>사용 순서, 충전, 커버와 받침대</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_G[:5])}
  </div>
  <a class="more" href="/grinder-guide/faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  <ul class="cards">
    <li><a href="{P133}" target="_blank" rel="noopener"><strong>키텐실 충전식 전동 소금·후추 그라인더</strong><span>USB-C 충전 · 5단계 굵기 · 5가지 색 · 키텐실 공식몰</span></a></li>
    <li><a href="{P140}" target="_blank" rel="noopener"><strong>전동 그라인더 전용 받침대</strong><span>2개를 나란히 세우는 2구 받침대 · 키텐실 공식몰</span></a></li>
    <li><a href="{P99}" target="_blank" rel="noopener"><strong>통후추 소금 깨 그라인더</strong><span>세라믹날 수동 그라인더 · 화이트·블랙 · 키텐실 공식몰</span></a></li>
    <li><a href="{NAVER_GRINDER}" target="_blank" rel="noopener"><strong>네이버 키텐실 브랜드스토어</strong><span>충전식 전동 그라인더</span></a></li>
  </ul>
</div></section>
'''

add("/grinder-guide/electric-vs-manual/",
    "전동 vs 수동 후추 그라인더, 무엇을 살까 | 키텐실",
    "버튼 한 번으로 갈리는 전동 그라인더와 손으로 돌리는 수동 그라인더 비교. 통후추·소금은 전동, 깨는 수동이 편한 이유.",
    "전동 그라인더와 수동 그라인더 비교", "통후추·소금을 자주 쓴다면 버튼식 전동 그라인더, 깨처럼 가끔 조금씩 쓴다면 손으로 돌리는 수동 그라인더가 편합니다.",
    table("전동과 수동 비교", ["", "충전식 전동 소금·후추 그라인더", "통후추 소금 깨 그라인더(수동)"], [
        ["작동", "버튼을 누르면 자동 분쇄, 한 손 사용", "손으로 돌려서 분쇄"],
        ["굵기 조절", "본체 하단을 돌려 5단계", "손으로 입자 굵기 조절"],
        ["날", "세라믹 원추형 버", "세라믹날"],
        ["전원", "USB-C 충전", "필요 없음"],
        ["크기·무게", "지름 3.8 × 높이 15.4cm · 164g · 용량 28ml", "상품 상세 참조"],
        ["색상", "5가지", "화이트·블랙"]], row_head=True)
    + '<h2>전동이 편한 경우</h2><ul class="checks"><li>요리하면서 한 손으로 후추를 갈아야 할 때</li><li>손목에 힘을 주기 불편할 때</li><li>통후추와 소금을 매일 쓸 때</li></ul>'
    + '<h2>수동이 편한 경우</h2><ul class="checks"><li>깨를 바로 갈아 나물·무침에 뿌릴 때</li><li>충전 없이 가끔만 쓸 때</li></ul>',
    [("/grinder-guide/charging/", "충전식 그라인더 배터리"), ("/grinder-guide/what-to-grind/", "무엇을 갈 수 있나"), ("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G, SRC_G99], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/charging/",
    "충전식 전동 그라인더 배터리, 한 번 충전으로 얼마나? | 키텐실",
    "키텐실 전동 그라인더는 USB-C 충전식. 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상, 1년에 2~3회 충전. 건전지식과 비교.",
    "충전식 그라인더 고르기", "키텐실 전동 그라인더는 USB-C 충전식이며, 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상 쓸 수 있습니다.",
    table("충전식과 건전지식 비교", ["", "USB-C 충전식", "건전지식"], [
        ["전원 교체", "케이블로 충전", "건전지를 사서 교체"],
        ["무게", "164g으로 가벼움", "건전지 무게가 더해짐"],
        ["충전 주기", "1년에 2~3회 정도 (사용 환경·횟수에 따라 다름)", "건전지 수명에 따라 다름"]], row_head=True)
    + '<h2>충전하는 방법</h2><ol><li>USB-C 충전 케이블을 연결하고 LED가 꺼질 때까지 충전합니다(약 1시간).</li><li>충전 중에는 그라인더가 작동하지 않습니다.</li><li>충전할 때 외에는 포트 마개를 끼워 두면 먼지로 인한 고장을 막을 수 있습니다.</li></ol>'
    + '<p class="note">구성품: 그라인더, USB 충전 케이블, 설명서. 충전 어댑터는 포함되지 않습니다.</p>',
    [("/grinder-guide/care/", "사용 순서와 관리"), ("/grinder-guide/electric-vs-manual/", "전동과 수동 비교")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/grind-size/",
    "후추 그라인더 굵기 조절 5단계 | 키텐실",
    "키텐실 전동 그라인더는 본체 하단을 돌려 5단계로 입자 굵기를 조절합니다. 표시점 크기와 굵기, 조절할 때 주의할 점.",
    "후추 굵기 조절하는 법", "본체 하단을 돌려 원하는 굵기 표시점을 용기의 표시선에 맞추면 5단계로 입자 굵기가 바뀝니다.",
    '<h2>조절 방법</h2><ol><li>내용물을 넣기 전에 원하는 굵기를 먼저 정합니다.</li><li>하단부를 좌우로 돌려 표시점을 용기 표시선에 맞춥니다. 큰 점일수록 굵게, 작은 점일수록 곱게 갈립니다.</li><li>컨테이너를 닫고 잠금 표시에 맞춘 뒤 버튼을 누릅니다.</li></ol>'
    + '<p class="note">내용물이 든 상태에서 굵기를 바꾸면 기기가 파손될 수 있다고 상품 안내에 적혀 있습니다.</p>'
    + '<h2>요리별 굵기 예시</h2><ul class="checks"><li>스테이크·구이: 굵게 갈아 식감을 살리기</li><li>파스타·샐러드: 중간 굵기</li><li>수프·소스: 곱게 갈아 고르게 섞기</li></ul>'
    + '<p>키텐실 전동 그라인더는 조절 레버가 토출구 안쪽이 아니라 본체 바깥에 있어서, 굵기를 바꿀 때 손이 갈리는 부분에 닿지 않습니다.</p>',
    [("/grinder-guide/what-to-grind/", "무엇을 갈 수 있나"), ("/grinder-guide/care/", "사용 순서와 관리")],
    [SRC_G], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/what-to-grind/",
    "그라인더로 무엇을 갈 수 있나요? 통후추·소금·깨·치즈 | 키텐실",
    "통후추와 굵은 소금은 전동 그라인더, 깨는 세라믹날 수동 그라인더, 경성 치즈·견과류는 치즈&견과류 전동 그라인더. 재료별 키텐실 그라인더.",
    "재료별 그라인더 고르기", "통후추와 굵은 소금은 충전식 전동 그라인더, 깨는 세라믹날 수동 그라인더, 경성 치즈와 견과류는 치즈&견과류 전동 그라인더가 맞습니다.",
    table("재료별 추천", ["재료", "추천 그라인더", "특징"], [
        ["통후추", "충전식 전동 소금·후추 그라인더", "5단계 굵기 조절, 세라믹 버"],
        ["히말라야 핑크솔트 등 굵은 소금", "충전식 전동 소금·후추 그라인더", "세라믹 버라 녹이 슬지 않음(상품 안내 기준)"],
        ["통깨", "통후추 소금 깨 그라인더(수동)", "세라믹날, 손으로 굵기 조절"],
        ["파르미지아노 같은 경성 치즈, 견과류", "치즈&견과류 전동 그라인더", "갈기용·슬라이스용 칼날 2종"]], row_head=True)
    + '<h2>소금과 후추를 따로 쓰려면</h2><p>전동 그라인더 2개에 각각 담고 색을 다르게 고르면 구분이 쉽습니다. 2개를 나란히 세워 둘 전용 받침대(2구)는 따로 판매합니다.</p>'
    + '<h2>영상으로 보기</h2>' + video("gv9Uucp_1Ys") + video("dvOt2cJCo78"),
    [("/grinder-guide/colors/", "2개 색 조합하기"), ("/grinder-guide/", "재료로 추천받기")],
    [SRC_G, SRC_G99, SRC_GTV], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/colors/",
    "전동 그라인더 색상 5가지와 조합 | 키텐실",
    "애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린. 주방에 맞는 전동 그라인더 색과 2개 조합 예시.",
    "전동 그라인더 색상 고르기", "키텐실 전동 그라인더는 애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린 5가지 색입니다.",
    '<ul class="colors" aria-label="그라인더 색상 5가지">' + "".join(f'<li><span class="chip" style="--c:{h}"></span>{n}</li>' for n, h in G_COLORS) + "</ul>"
    + '<h2>2개 조합 예시</h2><ul class="checks"><li>같은 색 2개: 애쉬 화이트+애쉬 화이트, 메탈 그레이+메탈 그레이처럼 깔끔하게</li><li>흑백 대비: 매트 블랙+애쉬 화이트로 소금·후추 구분</li><li>포인트 컬러: 딥 그린+머스터드 옐로우</li></ul>'
    + '<p class="note">매트 톤 마감이며, 화면 색은 실제와 다를 수 있습니다.</p>'
    + '<h2>영상으로 보기</h2>' + video("_eAZKKxicK0"),
    [("/grinder-guide/what-to-grind/", "소금·후추 따로 쓰기"), ("/grinder-guide/", "색까지 골라 추천받기")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/care/",
    "전동 그라인더 사용법과 관리 | 키텐실",
    "충전 → 재료 넣기 → 잠그기 → 버튼 누르기. 전동 그라인더 사용 순서와 충전, 전용 커버·받침대로 위생적으로 보관하는 방법.",
    "전동 그라인더 사용법과 관리", "USB-C로 충전하고, 용기에 재료를 넣어 잠근 뒤, 한 손으로 버튼을 누르면 됩니다.",
    '<h2>사용 순서</h2><ol><li>USB 충전 케이블로 LED가 꺼질 때까지(약 1시간) 충전합니다. 충전 중에는 작동하지 않습니다.</li><li>컨테이너를 열고 원하는 재료를 넣습니다.</li><li>컨테이너를 닫고 잠금 표시에 맞춰 본체를 잠급니다.</li><li>그라인더를 한 손에 쥐고 버튼을 누릅니다.</li></ol>'
    + '<h2>보관과 관리</h2><ul class="checks"><li>하단 전용 커버를 씌우면 습기·먼지를 막고 가루 날림을 줄일 수 있습니다.</li><li>충전할 때 외에는 포트 마개를 끼워 둡니다.</li><li>2개를 쓴다면 전용 2구 받침대(11.3 × 5.6 × 3cm)에 세워 두면 조리대가 깔끔합니다.</li><li>가볍고 작아 캠핑에 가져가기도 좋습니다.</li></ul>'
    + '<p>용기는 투명한 트라이탄 소재이며, 상품 안내에는 BPA Free로 표기되어 있습니다.</p>' + video("lVhilawCXH8"),
    [("/grinder-guide/charging/", "충전과 배터리"), ("/grinder-guide/faq/", "자주 묻는 질문")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G)

add("/grinder-guide/faq/",
    "전동 그라인더 자주 묻는 질문 | 키텐실 그라인더 가이드",
    "전동 vs 수동, 충전식 배터리, 굵기 조절, 넣을 수 있는 재료, 색상, 크기와 무게까지 전동 그라인더 자주 묻는 질문.",
    "전동 그라인더 자주 묻는 질문", "전동 그라인더를 고를 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_G),
    [("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G, SRC_G99, SRC_GTV], faq_urls=[u for _, _, u in FAQ_G], section="grinder", faq_src=FAQ_G)

# ---------------------------------------------------------------- 템플릿
def head(title, desc, path, ld, og_img=IMG_COLOR, robots="index,follow,max-image-preview:large"):
    v = "".join(f'<meta name="{k}" content="{c}">\n' for k, c in VERIFY.items() if c)
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta name="robots" content="{robots}">
{v}<meta property="og:type" content="article">
<meta property="og:site_name" content="키텐실 가이드">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{og_img}">
<meta property="article:modified_time" content="{UPDATED}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="{FONT}">
<link rel="stylesheet" href="/assets/guide.css?v={ASSET_V}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>'''


SECTIONS = {
    "oil": {"base": "/oil-bottle-guide/", "name": "오일병", "title": "오일병 고르는 법", "tabs": OIL_TABS,
            "cta": "오일병 추천받기", "cta_text": "내 주방에 맞는 조합이 궁금하다면",
            "scripts": f'<script src="/assets/oil-config.js?v={ASSET_V}"></script>\n<script src="/assets/oil-finder.js?v={ASSET_V}" defer></script>'},
    "grinder": {"base": "/grinder-guide/", "name": "그라인더", "title": "후추 그라인더 고르는 법", "tabs": GRINDER_TABS,
                "cta": "그라인더 추천받기", "cta_text": "나에게 맞는 그라인더가 궁금하다면",
                "scripts": f'<script src="/assets/grinder-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
}


def header(active):
    return f'''<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-head">
  <div class="wrap-wide" style="display:flex;align-items:center;justify-content:space-between;height:56px">
    <a class="logo" href="/">Kitensil<span>주방 가이드</span></a>
    <nav class="gnav" aria-label="전체 메뉴">
      {"".join(f'<a href="{v["base"]}"{" aria-current=" + chr(34) + "page" + chr(34) if active == k else ""}>{v["name"]}</a>' for k, v in SECTIONS.items())}
      <a class="hide-m" href="/"{' aria-current="page"' if active == "home" else ''}>전체 가이드</a>
      <details class="shopmenu"><summary>구매처</summary><ul>{"".join(f'<li><a href="{h}" target="_blank" rel="noopener">{n}</a></li>' for n, h in SHOPS)}</ul></details>
    </nav>
  </div>
</header>'''


def subnav(path, sec="oil"):
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == path else ""}>{n}</a></li>' for h, n in SECTIONS[sec]["tabs"])
    return f'<nav class="subnav" aria-label="{SECTIONS[sec]["name"]} 가이드 메뉴"><ul>{items}</ul></nav>'


def footer():
    oil = "".join(f'<li><a href="{h}">{n if h != "/oil-bottle-guide/" else "오일병 추천받기"}</a></li>' for h, n in OIL_TABS)
    gr = "".join(f'<li><a href="{h}">{n if h != "/grinder-guide/" else "그라인더 추천받기"}</a></li>' for h, n in GRINDER_TABS)
    cats = "".join(f'<li>{"<a href=" + chr(34) + c["href"] + chr(34) + ">" + c["name"] + "</a>" if c["live"] else c["name"] + " (준비 중)"}</li>' for c in CATEGORIES)
    return f'''<footer class="site-foot"><div class="wrap-wide">
  <div class="foot-grid">
    <div><h2>오일병 가이드</h2><ul>{oil}</ul></div>
    <div><h2>그라인더 가이드</h2><ul>{gr}</ul></div>
    <div><h2>주방 가이드</h2><ul>{cats}</ul></div>
    <div><h2>공식 판매처</h2><ul>{"".join(f'<li><a href="{h}" target="_blank" rel="noopener">{n}</a></li>' for n, h in SHOPS)}</ul>
      <h2 style="margin-top:16px">키텐실 채널</h2><ul class="social">{"".join(f'<li><a href="{h}" target="_blank" rel="me noopener">키텐실 {n}</a></li>' for n, h in SOCIAL)}</ul></div>
  </div>
  <p>이 가이드는 키텐실 상품을 바탕으로 작성했습니다. 정보 최종 확인 {UPDATED_KO}.</p>
  <p>키텐실 · 주식회사 캔수 · 고객센터 0507-1338-0615</p>
</div></footer>'''


SCRIPTS = f'<script src="/assets/oil-config.js?v={ASSET_V}"></script>\n<script src="/assets/oil-finder.js?v={ASSET_V}" defer></script>'


def ld_for(path, name, faq, crumbs, vids=()):
    graph = [
        {"@type": "Organization", "@id": "https://kitensil.co.kr/#org", "name": "키텐실", "alternateName": ["Kitensil", "키텐실 by 시노글라스"],
         "url": "https://kitensil.co.kr/", "parentOrganization": {"@type": "Organization", "name": "주식회사 캔수"},
         "sameAs": [h for _, h in SOCIAL] + [h for _, h in SHOPS[:2]]},
        {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": name, "dateModified": UPDATED, "inLanguage": "ko",
         "publisher": {"@id": "https://kitensil.co.kr/#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (h, n) in enumerate(crumbs)]},
    ]
    graph += video_ld(vids)
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    return {"@context": "https://schema.org", "@graph": graph}


def crumbs_html(crumbs):
    parts = [f'<a href="{h}">{n}</a>' for h, n in crumbs[:-1]] + [f'<span aria-current="page">{crumbs[-1][1]}</span>']
    return '<p class="crumbs">' + '<span>›</span>'.join(parts) + '</p>'


def write(path, html_text):
    out = os.path.join(os.path.dirname(__file__), path.strip("/"), "index.html") if path != "/" else os.path.join(os.path.dirname(__file__), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html_text)


def build():
    hubs = {
        "oil": dict(body=HUB_BODY, faq=FAQ_ALL, vids=["1hHanQlT7lE", "6EEQFlmlDFQ"],
                    title="오일병 고르는 법 | 병·노즐·18색 비교와 맞춤 추천 | 키텐실",
                    desc="오일병 용량은 몇 ml가 좋을까? 키텐실 by 시노글라스 오일병의 병 7종·노즐 3종(S캡·M캡·자동개폐 G캡)·뚜껑 18색을 비교하고, 질문 몇 개로 내 주방에 맞는 조합을 추천받으세요.",
                    src=f"{SRC_DETAIL}, {SRC_DECK}", img=IMG_COLOR, again="아직 고민되시나요? 질문 몇 개면 충분해요."),
        "grinder": dict(body=G_HUB_BODY, faq=FAQ_G, vids=["lVhilawCXH8", "_eAZKKxicK0"],
                        title="후추 그라인더 고르는 법 | 전동 그라인더 추천·비교 | 키텐실",
                        desc="전동 후추 그라인더 추천. 충전식 vs 건전지, 전동 vs 수동, 5단계 굵기 조절, 소금·깨·치즈까지. 질문 몇 개로 맞는 키텐실 그라인더를 골라보세요.",
                        src=f"{SRC_G}, {SRC_GTV}", img=IMG_GRINDER, again="아직 고민되시나요? 질문 두세 개면 충분해요."),
    }
    urls = ["/"]
    for key, sec in SECTIONS.items():
        h = hubs[key]
        base = [("/", "키텐실 주방 가이드"), (sec["base"], sec["title"])]
        hub_faq = [(q, a) for q, a, _ in h["faq"][:5]]
        write(sec["base"],
              head(h["title"], h["desc"], sec["base"], ld_for(sec["base"], sec["title"], hub_faq, base, h["vids"]), og_img=h["img"])
              + header(key) + subnav(sec["base"], key) + '<main id="main">'
              + f'<div class="wrap-wide">{crumbs_html(base)}</div>' + h["body"]
              + f'<section class="block"><div class="wrap-wide"><div class="cta-band"><p>{h["again"]}</p><a href="#finder">추천 다시 받기</a></div><p class="sources" style="margin-top:20px">정보 최종 확인 {UPDATED_KO} · 근거: {h["src"]}</p></div></section>'
              + "</main>" + footer() + sec["scripts"] + VIDEO_JS + "</body></html>")
        urls.append(sec["base"])
        for p in [x for x in PAGES if x["section"] == key]:
            crumbs = base + [(p["path"], p["label"])]
            body = p["body"].replace("{CALC}", "")
            calc = CALC if "{CALC}" in p["body"] else ""
            rel = "".join(f'<li><a href="{hh}">{n}</a></li>' for hh, n in p["related"])
            src = "".join(f"<li>{x}</li>" for x in p["sources"])
            write(p["path"],
                  head(p["title"], p["desc"], p["path"], ld_for(p["path"], p["h1"], p["faq"], crumbs, [v for v in VIDEOS if f'data-yt="{v}"' in body]), og_img=h["img"])
                  + header(key) + subnav(p["path"], key) + '<main id="main">'
                  + f'<div class="wrap">{crumbs_html(crumbs)}<div class="page-head"><h1>{p["h1"]}</h1><span class="verified">정보 최종 확인 {UPDATED_KO}</span><p class="answer">{p["answer"]}</p></div>'
                  + f'<div class="page-body">{body}</div></div>' + calc
                  + f'<section class="block"><div class="wrap"><div class="cta-band"><p>{sec["cta_text"]}</p><a href="{sec["base"]}#finder">{sec["cta"]}</a></div></div></section>'
                  + f'<section class="block related"><div class="wrap"><h2>함께 보면 좋은 글</h2><ul>{rel}</ul><div class="sources" style="margin-top:20px"><strong>근거</strong><ul>{src}</ul></div></div></section>'
                  + "</main>" + footer() + (VIDEO_JS if 'data-yt=' in body else "") + "</body></html>")
            urls.append(p["path"])
    # 전체 가이드 홈
    cats = "".join((f'<li><a href="{c["href"]}"><b>{c["name"]}</b><span>{c["desc"]}</span></a></li>' if c["live"]
                    else f'<li><div class="soon"><b>{c["name"]}</b><span>{c["desc"]} · 준비 중</span></div></li>') for c in CATEGORIES)
    write("/", head("키텐실 주방 가이드 | 오일병·그라인더 등 주방용품 고르는 법", "키텐실이 만든 주방용품 구매 가이드. 오일병, 전동 그라인더 등 상품군별로 고르는 기준과 맞춤 추천을 안내합니다.", "/",
                    ld_for("/", "키텐실 주방 가이드", [], [("/", "키텐실 주방 가이드")]))
          + header("home") + '<main id="main"><section class="hub-hero"><div class="wrap-wide"><p class="eyebrow">키텐실 주방 가이드</p><h1>주방용품, 고르는 기준부터</h1>'
          + '<p class="lead">키텐실이 판매하는 주방용품을 어떤 기준으로 고르면 되는지, 질문에 답하면 무엇이 맞는지 알려드립니다.</p></div></section>'
          + f'<section class="block"><div class="wrap-wide"><h2>가이드</h2><ul class="cats">{cats}</ul></div></section></main>' + footer() + "</body></html>")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(os.path.dirname(__file__), "sitemap.xml"), "w", encoding="utf-8").write(sm)
    lines = ["# 키텐실 주방 가이드", "> 키텐실(Kitensil)이 판매하는 주방용품 구매 가이드. 운영: 주식회사 캔수.", ""]
    for key, sec in SECTIONS.items():
        lines += [f"## {sec['name']} 가이드", f"- [{sec['title']}]({SITE}{sec['base']}): {hubs[key]['desc']}"]
        lines += [f"- [{p['h1']}]({SITE}{p['path']}): {p['answer']}" for p in PAGES if p["section"] == key]
        lines.append("")
    lines += ["## 공식 판매처", "- [키텐실 공식몰](https://kitensil.co.kr/)", "- [네이버 키텐실 브랜드스토어](https://brand.naver.com/kitensil)", "- [쿠팡 키텐실 브랜드샵](https://shop.coupang.com/A00502501)", "", "## 키텐실 채널", "- [유튜브](https://www.youtube.com/@kitensil)", "- [인스타그램](https://www.instagram.com/kitensil/)"]
    open(os.path.join(os.path.dirname(__file__), "llms.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"pages: {len(urls)}")


if __name__ == "__main__":
    build()
