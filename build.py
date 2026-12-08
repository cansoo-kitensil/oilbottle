"""키텐실 가이드 정적 페이지 생성기

python3 build.py  → 각 폴더의 index.html, sitemap.xml을 다시 만듭니다.
새 상품 가이드(예: 전동그라인더)는 SECTIONS에 섹션을 추가하고 PAGES에 페이지를 넣으면 됩니다.
페이지 본문은 HTML 그대로 들어가며, JavaScript 없이도 읽힙니다.
"""
import json, os, html

SITE = "https://guide.kitensil.co.kr"
UPDATED = "2026-12-08"
UPDATED_KO = "2026년 12월 8일"
ASSET_V = "20261208-11"  # CSS·JS 수정 시 바꾸면 방문자 브라우저 캐시를 새로 받음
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
    "Ty18zoH-VZU": ("키텐실 시노글라스", "키텐실 시노글라스 오일병 소개 영상", "2024-03-11T20:05:37-07:00", 15),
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
    {"name": "그라인더", "desc": "전동·수동 소금후추, 깨, 치즈 그라인더 고르는 법과 맞춤 추천", "href": "/grinder-guide/", "live": True},
    {"name": "전자레인지 조리", "desc": "멀티 쿠커·미니 샌드위치 메이커 고르는 법과 맞춤 추천", "href": "/microwave-cooking-guide/", "live": True},
    {"name": "양념통", "desc": "원터치 양념통·선반 세트로 양념 정리", "href": None, "live": False},
    {"name": "쌀통", "desc": "밀폐 내열유리 쌀통과 보관용기 고르기", "href": None, "live": False},
    {"name": "캠핑 양념통 세트", "desc": "100ml 오일병 8개와 전용 가방", "href": None, "live": False},
    {"name": "전동 칼갈이", "desc": "프리미엄 전동 칼갈이 사용과 고르기", "href": None, "live": False},
    {"name": "전동 거품기", "desc": "충전식 우유 거품기로 홈카페 만들기", "href": None, "live": False},
    {"name": "블랙엣지 라인업", "desc": "내열유리 오일병·보관병 블랙엣지 에디션", "href": None, "live": False},
]

IMGB = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/"
CH_LABEL = {"coupang": "쿠팡", "naver": "네이버 스마트스토어", "cafe24": "공식몰"}
def prods(items):
    """items: (img, pos, name, desc, [(ch, url)])"""
    li = []
    for img, pos, name, desc, links in items:
        main = links[0][1]
        chips = "".join(f'<a class="ch ch-{c}" href="{u}" target="_blank" rel="noopener" data-buy="{c}" data-prod="{name}">{CH_LABEL[c]}</a>' for c, u in links)
        li.append(f'<li class="prod"><a class="prod-main" href="{main}" target="_blank" rel="noopener" data-buy="{links[0][0]}" data-prod="{name}">'
                  f'<img src="{IMGB}{img}" alt="{name}" width="96" height="96" loading="lazy" style="object-position:{pos}">'
                  f'<span><strong>{name}</strong><small>{desc}</small></span></a><div class="chs">{chips}</div></li>')
    return ('<ul class="prods">' + "".join(li) + '</ul>'
            + '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("[data-buy]");if(!a)return;'
            + 'var p={channel:a.dataset.buy,product_id:a.dataset.prod,location:"product_list"};window.dataLayer=window.dataLayer||[];window.dataLayer.push(Object.assign({event:"oil_buy_click"},p));if(window.gtag)gtag("event","oil_buy_click",p);});</script>')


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

SRC_DETAIL = "키텐실 공식몰 컬러 에디션 오일병 상품 상세와 제품 사양"
SRC_SPRAY = "키텐실 공식몰 버티컬 오일스프레이 상품 상세"
SRC_DECK = "키텐실(주식회사 캔수) 발표 기준, 2026년 5월"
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
    ("자동개폐 오일병도 있나요?", "있습니다. 키텐실 시노글라스 컬러 에디션의 G캡(그래비티캡)은 병을 기울이면 열리고 세우면 닫힙니다. 뚜껑 색은 화이트·블랙·옐로우 3가지입니다.", "/oil-bottle-guide/nozzle/"),
    ("색상이 다양한 오일병이 있나요?", "키텐실 시노글라스 컬러 에디션은 S캡·M캡 기준 뚜껑 색 18가지 라인업이 있어 병마다 색을 다르게 조합할 수 있습니다.", "/oil-bottle-guide/colors/"),
    ("오일병 병 모양도 고를 수 있나요?", "I 보틀(100·170·300ml), A 보틀(160·320·500ml), O 보틀(300ml) 중에서 고를 수 있습니다.", "/oil-bottle-guide/colors/"),
    ("오일병은 한 병씩 살까요, 5개 세트를 살까요?", "기름 한두 종류만 담는다면 한 병씩, 여러 종류를 같은 모양 병에 정리하려면 5개 세트가 편합니다.", "/oil-bottle-guide/set-or-single/"),
    ("오일병과 오일스프레이는 언제 쓰나요?", "부어 쓰는 요리에는 노즐 오일병이, 팬 위에 기름을 얇게 뿌릴 때는 오일스프레이가 맞습니다. 키텐실 버티컬 오일스프레이 100ml는 팬 위에서 아래로 뿌리는 수직분사 방식입니다.", "/oil-bottle-guide/pour-or-spray/"),
    ("유리 오일병은 식기세척기에 넣어도 되나요?", "키텐실 상품 안내에 따르면 70도 이하에서 식기세척기 사용이 가능합니다. 냉동실 보관, 전자레인지·오븐 사용은 하지 않습니다.", "/oil-bottle-guide/care/"),
    ("오일병 소재는 안전한가요?", "병은 유리이며, 키텐실은 납·유해물질 미검출 시험성적서와 한국기능식품연구원 유해물질 시험 통과 내용을 안내합니다.", "/oil-bottle-guide/care/"),
    ("노즐이 낡거나 병이 깨지면 어떻게 하나요?", "키텐실은 실리콘 노즐 평생 무상 교환과 오일병 파손 시 평생 무상 교환을 안내합니다. 발송 택배비는 고객 부담이고 파손 사진을 고객센터에 접수하면 됩니다.", "/oil-bottle-guide/why-kitensil/"),
    ("키텐실 오일병과 시노글라스 오일병은 같은 제품인가요?", "네. 키텐실이 디자인·설계하고 시노글라스와 정식 계약해 제작하는 ‘키텐실 시노글라스’ 오일병입니다.", "/oil-bottle-guide/brand/"),
    ('오일병은 무엇을 보고 골라야 하나요?', '자주 쓰는 기름 양에 맞는 용량, 따르는 방식(노즐), 세척이 쉬운지, 뒤집어도 새지 않는 밀폐력, 소재 안전성 다섯 가지를 보면 됩니다.', '/oil-bottle-guide/'),
    ('오일병에서 기름이 새거나 병에 묻어 흐르지 않나요?', '키텐실 시노글라스 오일병은 실리콘 노즐이 뚜껑과 밀착되어 뒤집고 흔들어도 새지 않고, 따른 뒤 입구에 기름이 묻어 흐르지 않도록 만들었다고 안내합니다.', '/oil-bottle-guide/nozzle/'),
    ('오일병에 눈금이 있나요?', '네. 병에 25ml 단위 도트 눈금이 있어 남은 양과 쓰는 양을 확인할 수 있습니다.', '/oil-bottle-guide/capacity/'),
    ('오일병에 소금·설탕 같은 가루도 담을 수 있나요?', 'S캡은 안쪽 실리콘을 빼면 소금·설탕 같은 가루나 큰 알갱이도 담아 쓸 수 있습니다. 입구가 넓어 옮겨 담기도 편합니다.', '/oil-bottle-guide/nozzle/'),
    ('오일병 입구는 얼마나 넓나요?', '170·300·500ml 오일병의 입구 안지름은 38mm로, 기름이나 곡류·조미료를 옮겨 담기 편합니다.', '/oil-bottle-guide/capacity/'),
    ('오일병 높이는 얼마나 되나요?', '뚜껑 포함 높이는 170ml 약 14cm, 300ml 약 19.5cm, 500ml 약 23cm입니다. 조리대 위 선반 높이와 비교해 고르세요.', '/oil-bottle-guide/capacity/'),
    ('오일병은 어떻게 세척하나요?', '5단으로 분리해 스펀지와 중성세제로 씻습니다. 거친 수세미나 연마제는 쓰지 않습니다. 식기세척기는 70도 이하에서 쓸 수 있습니다.', '/oil-bottle-guide/care/'),
    ('유리 오일병을 열탕 소독해도 되나요?', '네. 열탕 소독할 수 있으며, 키텐실은 소독 중 깨질 경우 무상 교환해 준다고 안내합니다.', '/oil-bottle-guide/care/'),
    ('오일병을 냉동실이나 전자레인지에 넣어도 되나요?', '아니요. 냉동실 보관과 전자레인지·오븐 등 가열 조리에는 쓸 수 없습니다.', '/oil-bottle-guide/care/'),
]


def faq_of(urls, src=None):
    return [(q, a) for q, a, u in (src or FAQ_ALL) if u in urls]


HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 시노글라스 오일병 가이드</p>
  <h1>오일병 고르는 법</h1>
  <p class="lead">따르는 방식부터 병 용량, 뚜껑 색까지. 질문에 답하면 내 주방에 맞는 조합을 골라드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_COLOR}" alt="키텐실 시노글라스 컬러 에디션 오일병과 여러 색 뚜껑" width="1000" height="1000" fetchpriority="high">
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
  {prods([
    ("product/big/20241211/f3c4d5e5e51769a7d4135823095dfbff.jpg", "50% 50%", "키텐실 시노글라스 컬러 에디션 오일병", "병 7종 · S·M·G캡 · 뚜껑 18색", [("cafe24", P122), ("naver", NAVER_COLOR), ("coupang", COUPANG)]),
    ("product/big/20261014/e4f81aae3065dc1b8e10a6614af446c0.jpg", "50% 50%", "키텐실 버티컬 오일스프레이 100ml", "팬 위로 바로 뿌리는 수직분사", [("cafe24", P166), ("coupang", COUPANG)]),
  ])}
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


def add(path, title, desc, h1, answer, body, related, sources, faq_urls=None, label=None, section="oil", faq_src=None, sub=None, parent=None):
    PAGES.append(dict(path=path, title=title, desc=desc, h1=h1, answer=answer, body=body, related=related, section=section, sub=sub, parent=parent,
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
    "키텐실 시노글라스 컬러 에디션은 I·A·O 보틀 7종과 뚜껑 18색을 각각 골라 조합합니다. 병 모양별 특징과 색 조합 예시.",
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
    "키텐실 시노글라스 오일병 누적 650만 병 판매(2026년 5월), SNS 공동구매 22회, TV 요리 프로그램 노출, 백화점 입점, 평생 무상 교환.",
    "많은 분이 키텐실 오일병을 고른 이유", "키텐실 시노글라스 오일병은 2026년 5월 기준 누적 650만 병이 판매됐습니다.",
    '<ul class="proof">'
    '<li><b>누적 650만 병 판매</b>키텐실 시노글라스 오일병 · 2026년 5월 기준, 캔수 집계</li>'
    '<li><b>SNS 공동구매 22회 · 누적 4.6만 건 이상</b>인스타그램 공동구매 진행 실적</li>'
    '<li><b>TV 요리 프로그램 노출</b>편스토랑, 냉장고를 부탁해, 현무카세 등 · 협찬 아님</li>'
    '<li><b>백화점 입점</b>현대백화점, 신세계백화점</li>'
    '<li><b>디자인리빙페어 참가</b>2025년, 2026년 연속</li></ul>'
    + '<h2>평생 무상 교환</h2><p>키텐실은 구매 고객에게 <strong>실리콘 노즐 평생 무상 교환</strong>과 <strong>오일병 파손 시 평생 무상 교환</strong>을 안내합니다. 발송 택배비는 고객 부담이며, 고객센터에 파손 사진을 접수하면 됩니다.</p>'
    + '<p>고객센터 0507-1338-0615 · 평일 상담</p>',
    [("/oil-bottle-guide/brand/", "키텐실과 시노글라스"), ("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DECK, SRC_AS, SRC_DETAIL], faq_urls=["/oil-bottle-guide/why-kitensil/"])

add("/oil-bottle-guide/brand/",
    "키텐실 오일병과 시노글라스 오일병 | 키텐실 시노글라스",
    "키텐실 오일병과 시노글라스 오일병은 같은 ‘키텐실 시노글라스’ 제품입니다. 브랜드 관계와 판매처 안내.",
    "키텐실 오일병과 시노글라스 오일병", "키텐실 시노글라스 오일병은 주방 브랜드 키텐실이 디자인·설계하고 시노글라스와 정식 계약해 제작하는 유리 오일병입니다.",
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
NAVER_CERAMIC = "https://brand.naver.com/kitensil/products/10181678285"
SRC_G = "키텐실 공식몰 충전식 전동 후추 그라인더 상품 상세"
SRC_G99 = "키텐실 공식몰 세라믹 그라인더(통후추 소금 깨 그라인더) 상품 정보"
SRC_GTV = "키텐실TV 공식 영상 설명"

VIDEOS.update({
    "lVhilawCXH8": ("키텐실 소금·후추 전동그라인더", "5가지 컬러, USB-C 충전, 1회 충전으로 6개월 이상 사용, 5단계 입자 조절", "2026-09-16T01:04:04-07:00", 24),
    "_eAZKKxicK0": ("키텐실 프리미엄 전동 그라인더 미니 5가지 컬러 조합", "우리 집 주방에 어울리는 전동 그라인더 컬러 조합 샘플", "2025-07-07T01:43:41-07:00", 27),
    "gv9Uucp_1Ys": ("키텐실 세라믹 깨갈이 그라인더(블랙, 화이트)", "수동으로 입자 굵기 조절이 가능한 깨갈이 그라인더", "2026-04-09T22:20:15-07:00", 23),
    "dvOt2cJCo78": ("키텐실 치즈&견과류 전동 그라인더 사용법", "버튼 하나로 자동 분쇄, 갈기용·슬라이스용 칼날 2종, 칼날부 분리 세척", "2026-06-18T16:33:00-07:00", 15),
})

GRINDER_TABS = [
    ("/grinder-guide/", "추천받기"),
    ("/grinder-guide/electric/", "전동 소금·후추"),
    ("/grinder-guide/manual/", "수동 소금·후추"),
    ("/grinder-guide/sesame/", "깨 그라인더"),
    ("/grinder-guide/cheese/", "치즈 그라인더"),
    (None, "커피 그라인더 · 출시 예정"),
    ("/grinder-guide/faq/", "자주 묻는 질문"),
]
ELECTRIC_SUB = [
    ("/grinder-guide/electric/", "한눈에 보기"),
    ("/grinder-guide/electric/charging/", "충전·배터리"),
    ("/grinder-guide/electric/grind-size/", "굵기 조절"),
    ("/grinder-guide/electric/colors/", "색상 고르기"),
    ("/grinder-guide/electric/care/", "사용·관리"),
]
P18 = "https://kitensil.co.kr/product/detail.html?product_no=18"
SRC_G18 = "키텐실 공식몰 시노글라스 소금 후추 그라인더 상품 상세"

G_COLORS = [("애쉬 화이트", "#e4e0d6"), ("매트 블랙", "#232323"), ("메탈 그레이", "#8d8a86"), ("머스터드 옐로우", "#e3a94a"), ("딥 그린", "#3f6b55")]

FAQ_G = [
    ("전동 후추 그라인더와 수동 그라인더는 무엇이 다른가요?", "전동 그라인더는 버튼만 누르면 갈려 한 손으로 쓸 수 있고, 수동 그라인더는 손으로 돌려 조금씩 갈 때 간편합니다. 통후추·소금을 자주 쓰면 전동, 깨처럼 가끔 조금씩 쓰면 수동이 맞습니다.", "/grinder-guide/manual/"),
    ("전동 그라인더는 충전식이 좋나요, 건전지식이 좋나요?", "충전식은 건전지를 바꿀 필요가 없고 본체가 가볍습니다. 키텐실 전동 그라인더는 USB-C 충전식이며, 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상 쓸 수 있습니다(사용 횟수에 따라 다름).", "/grinder-guide/electric/charging/"),
    ("후추 굵기를 조절할 수 있나요?", "키텐실 전동 그라인더는 본체 하단을 돌려 5단계로 입자 굵기를 맞춥니다. 내용물을 넣기 전에 굵기를 먼저 정하는 것이 좋습니다.", "/grinder-guide/electric/grind-size/"),
    ("전동 그라인더에 무엇을 넣을 수 있나요?", "통후추와 히말라야 핑크솔트 같은 굵은 소금을 갈 수 있습니다. 깨는 키텐실 세라믹 그라인더, 경성 치즈와 견과류는 치즈&견과류 전동 그라인더가 맞습니다.", "/grinder-guide/"),
    ("키텐실 전동 그라인더 색상은 몇 가지인가요?", "애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린 5가지입니다.", "/grinder-guide/electric/colors/"),
    ("그라인더를 세척하거나 보관할 때 주의할 점은?", "충전 중에는 작동하지 않고, 충전할 때 외에는 충전 포트 마개를 끼워 먼지를 막습니다. 하단 전용 커버를 씌우면 가루 날림과 습기를 줄일 수 있습니다.", "/grinder-guide/electric/care/"),
    ("깨는 어떤 그라인더로 가나요?", "통깨는 손으로 돌리는 키텐실 세라믹 그라인더로 조금씩 바로 갈아 쓰면 편합니다. 전동 깨 그라인더 90ml·40ml는 출시 예정입니다.", "/grinder-guide/sesame/"),
    ("치즈 그라인더로 무엇을 갈 수 있나요?", "키텐실 치즈&견과류 전동 그라인더는 파르미지아노 레지아노, 그라나파다노 같은 경성 치즈와 둥글고 단단한 견과류를 갈 수 있습니다.", "/grinder-guide/cheese/"),
    ("전동 그라인더 크기와 무게는 어떻게 되나요?", "지름 3.8cm, 높이 15.4cm, 무게 164g이며 용기 용량은 28ml입니다.", "/grinder-guide/electric/"),
    ('전동 그라인더가 작동하지 않아요.', '충전 중에는 작동하지 않습니다. 충전 케이블을 뺐는지, 컨테이너를 잠금 표시에 맞춰 닫았는지 확인하세요.', '/grinder-guide/electric/care/'),
    ('전동 그라인더에 충전 어댑터가 들어 있나요?', '아니요. 구성품은 그라인더, USB 충전 케이블, 설명서이며 어댑터는 포함되지 않습니다.', '/grinder-guide/electric/charging/'),
    ('통후추를 넣은 채로 굵기를 바꿔도 되나요?', '권하지 않습니다. 내용물이 든 상태에서 굵기를 바꾸면 기기가 파손될 수 있어, 넣기 전에 굵기를 먼저 정합니다.', '/grinder-guide/electric/grind-size/'),
    ('전동 그라인더 용기는 어떤 소재인가요?', '투명한 트라이탄 소재이며 상품 안내에 BPA Free로 표기되어 있습니다.', '/grinder-guide/electric/care/'),
    ('그라인더 2개를 세워 둘 받침대가 있나요?', '네. 전용 2구 받침대(11.3 × 5.6 × 3cm)를 따로 판매합니다.', '/grinder-guide/electric/care/'),
    ('수동 그라인더 굵기는 어떻게 조절하나요?', '시노글라스 소금 후추 그라인더는 레버를 왼쪽으로 돌리면 굵게, 오른쪽으로 돌리면 곱게 갈립니다.', '/grinder-guide/manual/'),
    ('수동 그라인더도 식기세척기에 넣을 수 있나요?', '시노글라스 소금 후추 그라인더는 연마헤드까지 분리해 씻을 수 있고, 70도 이하라면 식기세척기와 열탕 소독이 가능합니다.', '/grinder-guide/manual/'),
    ('참깨를 그라인더에 그대로 넣어도 되나요?', '참깨와 산초는 잘 볶아 말린 뒤 넣고, 팔각은 잘게 부숴 넣는 것이 좋습니다.', '/grinder-guide/sesame/'),
    ('전동 깨 그라인더도 있나요?', '키텐실 전동 깨 그라인더 90ml·40ml가 출시 예정입니다. 지금은 손으로 돌리는 세라믹 그라인더로 깨를 갈 수 있습니다.', '/grinder-guide/sesame/'),
    ('커피 그라인더도 있나요?', '키텐실 커피 그라인더는 출시 예정입니다.', '/grinder-guide/'),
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
    <li><b>무엇을 갈지</b><span>통후추·소금은 전동 또는 수동, 깨는 깨 그라인더, 치즈·견과류는 치즈 그라인더</span></li>
    <li><b>몇 개가 필요한지</b><span>후추 하나면 1개, 소금·후추 따로 쓰면 2개와 받침대</span></li>
    <li><b>어떤 색이 어울리는지</b><span>애쉬 화이트·매트 블랙·메탈 그레이·머스터드 옐로우·딥 그린</span></li>
  </ol>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>영상으로 보기</h2>
  <div class="videos">{video("lVhilawCXH8")}{video("_eAZKKxicK0")}</div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>종류별로 알아보기</h2>
  <ul class="topics">
    <li><a href="/grinder-guide/electric/"><b>전동 소금·후추 그라인더</b><span>버튼 한 번, USB-C 충전, 5가지 색</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/manual/"><b>수동 소금·후추 그라인더</b><span>시노글라스 스테인리스 그라인더, 손으로 돌려 굵기 조절</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/sesame/"><b>깨 그라인더</b><span>수동 세라믹 그라인더 · 전동 90ml·40ml 출시 예정</span><em>자세히 보기 →</em></a></li>
    <li><a href="/grinder-guide/cheese/"><b>치즈 그라인더</b><span>경성 치즈·견과류, 칼날 2종</span><em>자세히 보기 →</em></a></li>
    <li><div class="soon" style="display:block;height:100%;border-radius:16px;padding:18px"><b>커피 그라인더</b><span style="display:block;font-size:14px;color:var(--ink-2)">출시 예정</span></div></li>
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
  {prods([
    ("product/big/20250716/e255957c81481d60644d8256fe9f7db6.jpg", "50% 50%", "키텐실 충전식 전동 소금·후추 그라인더", "USB-C 충전 · 5단계 굵기 · 5가지 색", [("cafe24", P133), ("naver", NAVER_GRINDER), ("coupang", COUPANG)]),
    ("product/big/20250918/dfa8e40ea090d51eda7922970caa40b7.jpg", "50% 50%", "전동 그라인더 전용 받침대", "2개를 나란히 세우는 2구 받침대", [("cafe24", P140)]),
    ("product/big/20240206/730e4f45a7c769ce7c7b19ab3f1ab63b.jpg", "50% 50%", "시노글라스 소금 후추 그라인더", "수동 · 304 스테인리스·세라믹 연마심", [("cafe24", P18)]),
    ("product/big/20240412/47a393d9af196714d431ece5d50833e8.jpg", "50% 50%", "키텐실 세라믹 그라인더(깨갈이)", "세라믹날 수동 · 화이트·블랙 · 깨·통후추·소금", [("cafe24", P99), ("naver", NAVER_CERAMIC), ("coupang", COUPANG)]),
  ])}
</div></section>
'''

EL_SPEC = table("전동 소금·후추 그라인더 사양", ["항목", "내용"], [
    ["작동", "원터치 버튼, 자동 분쇄"], ["전원", "USB-C 충전식(약 1시간 완충, 6개월 이상 사용 · 사용량에 따라 다름)"],
    ["굵기", "하단을 돌려 5단계"], ["날", "세라믹 원추형 버"], ["용기", "트라이탄, 28ml"],
    ["크기·무게", "지름 3.8 × 높이 15.4cm · 164g"], ["색상", "애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린"],
    ["구성", "그라인더, USB 충전 케이블, 설명서 · 2구 받침대는 별도"]], row_head=True)

add("/grinder-guide/electric/",
    "전동 소금 후추 그라인더 | 충전식·5단계 굵기·5가지 색 | 키텐실",
    "버튼만 누르면 갈리는 키텐실 충전식 전동 소금·후추 그라인더. USB-C 충전, 5단계 입자 조절, 세라믹 버, 164g, 5가지 색.",
    "전동 소금·후추 그라인더", "버튼만 누르면 통후추와 소금이 갈리는 USB-C 충전식 전동 그라인더입니다. 굵기는 5단계, 색상은 5가지입니다.",
    EL_SPEC
    + '<h2>이런 분께 맞아요</h2><ul class="checks"><li>요리하면서 한 손으로 후추를 갈아야 할 때</li><li>손목에 힘을 주기 불편할 때</li><li>소금과 후추를 매일 쓰고, 2개를 나란히 두고 싶을 때</li><li>가볍게 캠핑에 챙기고 싶을 때</li></ul>'
    + '<h2>자세히 보기</h2><ul class="checks"><li><a href="/grinder-guide/electric/charging/">충전·배터리</a>: 한 번 충전으로 얼마나 쓰나</li><li><a href="/grinder-guide/electric/grind-size/">굵기 조절</a>: 5단계 조절과 주의점</li><li><a href="/grinder-guide/electric/colors/">색상 고르기</a>: 5가지 색과 2개 조합</li><li><a href="/grinder-guide/electric/care/">사용·관리</a>: 사용 순서, 커버와 받침대</li></ul>'
    + video("lVhilawCXH8"),
    [("/grinder-guide/manual/", "수동 그라인더와 비교"), ("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G, sub=ELECTRIC_SUB, label="전동 소금·후추 그라인더")

add("/grinder-guide/electric/charging/",
    "충전식 전동 그라인더 배터리, 한 번 충전으로 얼마나? | 키텐실",
    "키텐실 전동 그라인더는 USB-C 충전식. 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상, 1년에 2~3회 충전. 건전지식과 비교.",
    "충전·배터리", "키텐실 전동 그라인더는 USB-C 충전식이며, 상품 안내 기준 1회 완충(약 1시간)으로 6개월 이상 쓸 수 있습니다.",
    table("충전식과 건전지식 비교", ["", "USB-C 충전식", "건전지식"], [
        ["전원 교체", "케이블로 충전", "건전지를 사서 교체"],
        ["무게", "164g으로 가벼움", "건전지 무게가 더해짐"],
        ["충전 주기", "1년에 2~3회 정도 (사용 환경·횟수에 따라 다름)", "건전지 수명에 따라 다름"]], row_head=True)
    + '<h2>충전하는 방법</h2><ol><li>USB-C 충전 케이블을 연결하고 LED가 꺼질 때까지 충전합니다(약 1시간).</li><li>충전 중에는 그라인더가 작동하지 않습니다.</li><li>충전할 때 외에는 포트 마개를 끼워 두면 먼지로 인한 고장을 막을 수 있습니다.</li></ol>'
    + '<p class="note">구성품: 그라인더, USB 충전 케이블, 설명서. 충전 어댑터는 포함되지 않습니다.</p>',
    [("/grinder-guide/electric/care/", "사용 순서와 관리"), ("/grinder-guide/electric/", "전동 그라인더 한눈에 보기")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G, sub=ELECTRIC_SUB, parent=("/grinder-guide/electric/", "전동 소금·후추 그라인더"))

add("/grinder-guide/electric/grind-size/",
    "후추 그라인더 굵기 조절 5단계 | 키텐실 전동 그라인더",
    "키텐실 전동 그라인더는 본체 하단을 돌려 5단계로 입자 굵기를 조절합니다. 표시점 크기와 굵기, 조절할 때 주의할 점.",
    "굵기 조절", "본체 하단을 돌려 원하는 굵기 표시점을 용기의 표시선에 맞추면 5단계로 입자 굵기가 바뀝니다.",
    '<h2>조절 방법</h2><ol><li>내용물을 넣기 전에 원하는 굵기를 먼저 정합니다.</li><li>하단부를 좌우로 돌려 표시점을 용기 표시선에 맞춥니다. 큰 점일수록 굵게, 작은 점일수록 곱게 갈립니다.</li><li>컨테이너를 닫고 잠금 표시에 맞춘 뒤 버튼을 누릅니다.</li></ol>'
    + '<p class="note">내용물이 든 상태에서 굵기를 바꾸면 기기가 파손될 수 있다고 상품 안내에 적혀 있습니다.</p>'
    + '<h2>요리별 굵기 예시</h2><ul class="checks"><li>스테이크·구이: 굵게 갈아 식감을 살리기</li><li>파스타·샐러드: 중간 굵기</li><li>수프·소스: 곱게 갈아 고르게 섞기</li></ul>'
    + '<p>조절 부분이 토출구 안쪽이 아니라 본체 바깥에 있어서, 굵기를 바꿀 때 손이 갈리는 부분에 닿지 않습니다.</p>',
    [("/grinder-guide/electric/care/", "사용 순서와 관리"), ("/grinder-guide/electric/", "전동 그라인더 한눈에 보기")],
    [SRC_G], section="grinder", faq_src=FAQ_G, sub=ELECTRIC_SUB, parent=("/grinder-guide/electric/", "전동 소금·후추 그라인더"))

add("/grinder-guide/electric/colors/",
    "전동 그라인더 색상 5가지와 조합 | 키텐실",
    "키텐실 전동 소금·후추 그라인더 색상: 애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린. 주방에 맞는 색과 2개 조합 예시.",
    "색상 고르기", "키텐실 전동 소금·후추 그라인더는 애쉬 화이트, 매트 블랙, 메탈 그레이, 머스터드 옐로우, 딥 그린 5가지 색입니다.",
    '<ul class="colors" aria-label="전동 그라인더 색상 5가지">' + "".join(f'<li><span class="chip" style="--c:{h}"></span>{n}</li>' for n, h in G_COLORS) + "</ul>"
    + '<h2>2개 조합 예시</h2><ul class="checks"><li>같은 색 2개: 애쉬 화이트+애쉬 화이트, 메탈 그레이+메탈 그레이처럼 깔끔하게</li><li>흑백 대비: 매트 블랙+애쉬 화이트로 소금·후추 구분</li><li>포인트 컬러: 딥 그린+머스터드 옐로우</li></ul>'
    + '<p class="note">매트 톤 마감이며, 화면 색은 실제와 다를 수 있습니다.</p>' + video("_eAZKKxicK0"),
    [("/grinder-guide/electric/", "전동 그라인더 한눈에 보기"), ("/grinder-guide/", "색까지 골라 추천받기")],
    [SRC_G, SRC_GTV], section="grinder", faq_src=FAQ_G, sub=ELECTRIC_SUB, parent=("/grinder-guide/electric/", "전동 소금·후추 그라인더"))

add("/grinder-guide/electric/care/",
    "전동 그라인더 사용법과 관리 | 키텐실",
    "충전 → 재료 넣기 → 잠그기 → 버튼 누르기. 전동 그라인더 사용 순서와 충전, 전용 커버·받침대로 위생적으로 보관하는 방법.",
    "사용·관리", "USB-C로 충전하고, 용기에 재료를 넣어 잠근 뒤, 한 손으로 버튼을 누르면 됩니다.",
    '<h2>사용 순서</h2><ol><li>USB 충전 케이블로 LED가 꺼질 때까지(약 1시간) 충전합니다. 충전 중에는 작동하지 않습니다.</li><li>컨테이너를 열고 원하는 재료를 넣습니다.</li><li>컨테이너를 닫고 잠금 표시에 맞춰 본체를 잠급니다.</li><li>그라인더를 한 손에 쥐고 버튼을 누릅니다.</li></ol>'
    + '<h2>보관과 관리</h2><ul class="checks"><li>하단 전용 커버를 씌우면 습기·먼지를 막고 가루 날림을 줄일 수 있습니다.</li><li>충전할 때 외에는 포트 마개를 끼워 둡니다.</li><li>2개를 쓴다면 전용 2구 받침대(11.3 × 5.6 × 3cm)에 세워 두면 조리대가 깔끔합니다.</li></ul>'
    + '<p>용기는 투명한 트라이탄 소재이며, 상품 안내에는 BPA Free로 표기되어 있습니다.</p>',
    [("/grinder-guide/electric/charging/", "충전과 배터리"), ("/grinder-guide/faq/", "자주 묻는 질문")],
    [SRC_G], section="grinder", faq_src=FAQ_G, sub=ELECTRIC_SUB, parent=("/grinder-guide/electric/", "전동 소금·후추 그라인더"))

add("/grinder-guide/manual/",
    "수동 소금 후추 그라인더 | 시노글라스 스테인리스 그라인더 | 키텐실",
    "손으로 돌리는 시노글라스 소금 후추 그라인더: 304 스테인리스, 세라믹 연마심, 레버로 굵기 조절, 분리 세척. 전동 그라인더와 비교.",
    "수동 소금·후추 그라인더", "충전 없이 손으로 돌려 쓰는 그라인더입니다. 키텐실 시노글라스 소금 후추 그라인더는 세라믹 연마심과 304 스테인리스로 만들어졌고, 레버로 굵기를 조절합니다.",
    table("시노글라스 소금 후추 그라인더", ["항목", "내용"], [
        ["재질", "유리(소다석회유리), 304 스테인리스, 세라믹, ABS·PE·PP"],
        ["크기", "지름 6.5 × 높이 13.5cm"],
        ["굵기 조절", "레버를 왼쪽으로 돌리면 굵게, 오른쪽으로 돌리면 곱게"],
        ["세척", "연마헤드와 뚜껑까지 분리 세척, 식기세척기는 70도 이하"],
        ["갈 수 있는 재료", "통후추, 핑크솔트, 참깨, 팔각, 허브 가루, 산초"]], row_head=True)
    + '<p class="note">참깨·산초는 잘 볶은 뒤 말려서, 팔각은 잘게 부숴서 넣으라고 상품 안내에 적혀 있습니다. 개별 포장이라 선물용으로도 쓸 수 있습니다.</p>'
    + table("수동과 전동 비교", ["", "수동(시노글라스)", "전동(충전식)"], [
        ["작동", "손으로 돌려 분쇄", "버튼을 누르면 자동 분쇄"],
        ["전원", "필요 없음", "USB-C 충전"],
        ["굵기", "레버로 조절", "하단을 돌려 5단계"],
        ["이런 분께", "가끔 쓰거나 충전이 번거로운 분", "매일 쓰거나 한 손 사용이 필요한 분"]], row_head=True),
    [("/grinder-guide/electric/", "전동 소금·후추 그라인더"), ("/grinder-guide/sesame/", "깨 그라인더"), ("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G18, SRC_G], section="grinder", faq_src=FAQ_G, label="수동 소금·후추 그라인더")

add("/grinder-guide/sesame/",
    "깨 그라인더 | 수동 세라믹 그라인더·전동 깨 그라인더 출시 예정 | 키텐실",
    "통깨를 바로 갈아 쓰는 키텐실 세라믹날 수동 그라인더. 손으로 굵기 조절, 화이트·블랙. 깨 외에 통후추·소금도.",
    "깨 그라인더", "통깨를 조금씩 바로 갈아 나물·무침에 뿌리려면 손으로 돌리는 키텐실 세라믹 그라인더가 간편합니다. 전동 깨 그라인더 90ml·40ml는 출시 예정입니다.",
    table("키텐실 세라믹 그라인더(수동 깨갈이)", ["항목", "내용"], [
        ["방식", "수동, 고급 세라믹날"], ["굵기", "손으로 조절"], ["색상", "화이트, 블랙 (1개 또는 2개 구성)"], ["재료", "통깨, 통후추, 소금"]], row_head=True)
    + '<h2>전동 깨 그라인더 · 출시 예정</h2><p>버튼으로 가는 전동 깨 그라인더가 <b>90ml</b>, <b>40ml</b> 두 가지 용량으로 출시될 예정입니다. 출시되면 이 페이지에 사양과 구매처를 추가합니다.</p>'
    + '<h2>깨를 바로 갈아 쓰면</h2><ul class="checks"><li>먹기 직전에 갈아 고소한 향을 살릴 수 있습니다.</li><li>필요한 만큼만 갈아 쓰면 남는 깨가 줄어듭니다.</li></ul>'
    + video("gv9Uucp_1Ys"),
    [("/grinder-guide/manual/", "수동 소금·후추 그라인더"), ("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G99, SRC_GTV], section="grinder", faq_src=FAQ_G, label="깨 그라인더")

add("/grinder-guide/cheese/",
    "치즈 그라인더 | 치즈·견과류 전동 그라인더 | 키텐실",
    "버튼 하나로 눈꽃 치즈. 갈기용·슬라이스용 칼날 2종, 칼날부 분리 세척, 밀폐캡으로 남은 치즈 냉장 보관. 파르미지아노·그라나파다노·견과류.",
    "치즈 그라인더", "키텐실 치즈&견과류 전동 그라인더는 버튼 하나로 경성 치즈와 견과류를 갈아 주는 전동 그라인더입니다.",
    table("치즈&견과류 전동 그라인더", ["항목", "내용"], [
        ["작동", "버튼 하나로 자동 분쇄"], ["칼날", "갈기용, 슬라이스용 2종"],
        ["재료", "파르미지아노 레지아노·그라나파다노 같은 경성 치즈, 둥글고 단단한 견과류"],
        ["관리", "칼날부 분리 세척, 전용 밀폐캡 제공"], ["보관", "남은 치즈는 본체 그대로 냉장고에"]], row_head=True)
    + video("dvOt2cJCo78"),
    [("/grinder-guide/electric/", "전동 소금·후추 그라인더"), ("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_GTV], section="grinder", faq_src=FAQ_G, label="치즈 그라인더")

add("/grinder-guide/faq/",
    "그라인더 자주 묻는 질문 | 키텐실 그라인더 가이드",
    "전동 vs 수동, 충전식 배터리, 굵기 조절, 깨·치즈 그라인더, 색상, 크기와 무게까지 그라인더 자주 묻는 질문.",
    "그라인더 자주 묻는 질문", "그라인더를 고를 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_G),
    [("/grinder-guide/", "내게 맞는 그라인더 추천받기")],
    [SRC_G, SRC_G18, SRC_G99, SRC_GTV], faq_urls=[u for _, _, u in FAQ_G], section="grinder", faq_src=FAQ_G)

# ---------------------------------------------------------------- 전자레인지 조리 가이드
IMG_MC = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/20261014/db303379ad72cc98a941830b1e7f2013.jpg"
P167 = "https://kitensil.co.kr/product/detail.html?product_no=167"
NAVER_MC = "https://brand.naver.com/kitensil/products/13763884540"
NAVER_SW = "https://brand.naver.com/kitensil/products/12200574531"
RECIPE = "https://buly.kr/DwGxUpq"
SRC_MC = "키텐실 공식몰 전자레인지 멀티 쿠커 상품 상세와 경고·주의사항"
SRC_SW = "키텐실 전자레인지 3분 미니 샌드위치 메이커 상품 상세"

VIDEOS.update({
    "BZa2QZ6e7zY": ("[키텐실] 전자레인지 멀티 쿠커 | 제품 사용 가이드", "불 없이 전자레인지 하나로 밥, 찌개, 라면, 계란찜까지. 실리콘 밀착 링과 스팀홀, 내열 손잡이", "2026-09-13T23:46:43-07:00", 51),
    "bMcIvcDgpec": ("키텐실 전자레인지 멀티 쿠커", "전자레인지 멀티 쿠커 소개 영상", "2026-08-26T01:10:29-07:00", 12),
    "SQUFKPFmIFc": ("키텐실 미니 샌드위치 메이커(핑크)", "전자레인지 미니 샌드위치 메이커 소개 영상", "2026-01-13T21:02:04-08:00", 20),
})

MW_TABS = [
    ("/microwave-cooking-guide/", "추천받기"),
    ("/microwave-cooking-guide/multi-cooker/", "멀티 쿠커"),
    ("/microwave-cooking-guide/sandwich-maker/", "샌드위치 메이커"),
    ("/microwave-cooking-guide/menu/", "메뉴·레시피"),
    ("/microwave-cooking-guide/single-household/", "1인 가구·자취"),
    ("/microwave-cooking-guide/safety/", "사용 주의사항"),
    ("/microwave-cooking-guide/care/", "세척·안전 인증"),
    ("/microwave-cooking-guide/faq/", "자주 묻는 질문"),
]

FAQ_MW = [
    ("전자레인지로 밥을 지을 수 있나요?", "키텐실 전자레인지 멀티 쿠커는 전자레인지의 열을 품어 솥처럼 익히는 구조라 밥을 지을 수 있고, 라면·찌개·떡볶이·삶은 달걀·달걀찜도 만들 수 있습니다.", "/microwave-cooking-guide/multi-cooker/"),
    ("전자레인지 샌드위치 메이커는 몇 분이면 되나요?", "키텐실 미니 샌드위치 메이커는 식빵 한 장과 재료를 넣고 잠근 뒤 전자레인지에서 3분이면 됩니다.", "/microwave-cooking-guide/sandwich-maker/"),
    ("멀티 쿠커와 샌드위치 메이커 중 무엇을 살까요?", "밥·라면·찌개 같은 한 끼를 만들려면 멀티 쿠커, 토스트·샌드위치·간식을 만들려면 샌드위치 메이커가 맞습니다. 둘 다 전자레인지 전용입니다.", "/microwave-cooking-guide/"),
    ("전자레인지 조리도구도 식기세척기에 넣을 수 있나요?", "네. 멀티 쿠커는 본체·뚜껑·손잡이까지, 샌드위치 메이커는 실리콘 외피와 팬을 분리해 모두 식기세척기에 넣을 수 있습니다. 충분히 식힌 뒤 세척하세요.", "/microwave-cooking-guide/care/"),
    ("몇 W 전자레인지에서 쓸 수 있나요?", "멀티 쿠커는 최대 1200W 출력 전자레인지에서 쓰도록 설계되었습니다. 1200W를 넘는 전자레인지는 출력을 낮춰 쓰고, 한 번에 15분 넘게 연속 사용하지 않습니다.", "/microwave-cooking-guide/safety/"),
    ("자취생에게 필요한 전자레인지 조리도구는?", "불 없이 밥과 라면을 해결하려면 멀티 쿠커, 아침 토스트를 간단히 하려면 샌드위치 메이커가 맞습니다. 둘 다 조리한 그대로 먹거나 분리 세척할 수 있어 설거지가 줄어듭니다.", "/microwave-cooking-guide/single-household/"),
    ("전자레인지로 어떤 요리를 할 수 있나요?", "멀티 쿠커로는 쌀밥, 라면, 떡볶이, 순두부찌개, 삶은 달걀, 달걀찜을, 샌드위치 메이커로는 그릴드 샌드위치, 핫도그 식빵, 가래떡 구이, 붕어빵 같은 간식을 만들 수 있습니다.", "/microwave-cooking-guide/menu/"),
    ("전자레인지 조리도구 소재는 안전한가요?", "키텐실은 멀티 쿠커에 식약처 안전성 확인, LFGB 식품 접촉 안전기준 통과, BPA·PFOS·PFOA 불검출을, 샌드위치 메이커에 FDA·LFGB 인증서와 유해물질 미검출 시험 결과를 안내합니다.", "/microwave-cooking-guide/care/"),
    ('전자레인지에 금속 조리도구를 넣어도 되나요?', '일반 금속 그릇은 안 되지만, 키텐실 멀티 쿠커와 샌드위치 메이커는 마이크로파를 열로 바꾸도록 전자레인지 전용으로 설계되었습니다. 전자레인지 모드에서만 쓰고 빈 상태로 돌리지 않습니다.', '/microwave-cooking-guide/safety/'),
    ('멀티 쿠커를 빈 상태로 돌려도 되나요?', '아니요. 내용물 없이 작동하지 않고, 한 번에 15분 넘게 연속 사용하지 않습니다.', '/microwave-cooking-guide/safety/'),
    ('전자레인지 멀티 쿠커 크기는 어떻게 되나요?', '24 × 16 × 15cm, 베이지 색상입니다.', '/microwave-cooking-guide/multi-cooker/'),
    ('전자레인지 멀티 쿠커로 감자·고구마도 찔 수 있나요?', '네. 전분이 많은 재료는 바닥에 찬물을 아주 조금 넣고 조리합니다.', '/microwave-cooking-guide/menu/'),
    ('냉동 음식을 바로 멀티 쿠커에 돌려도 되나요?', '냉장·냉동 음식은 꺼낸 직후 바로 돌리지 말고, 상온에서 온도가 조금 올라간 뒤 조리합니다.', '/microwave-cooking-guide/menu/'),
    ('전자레인지 샌드위치 메이커 크기와 무게는?', '16.2 × 10.9 × 5.3cm, 약 380g으로 서랍에 넣어 보관할 수 있습니다.', '/microwave-cooking-guide/sandwich-maker/'),
    ('샌드위치 메이커에는 식빵이 몇 장 들어가나요?', '식빵 한 장에 재료를 올려 접어 넣는 크기입니다.', '/microwave-cooking-guide/sandwich-maker/'),
    ('샌드위치 메이커로 붕어빵도 만들 수 있나요?', '네. 핫케이크 믹스로 네모난 붕어빵을 만들 수 있습니다. 핫도그 식빵, 가래떡 구이, 초코바나나도 가능합니다.', '/microwave-cooking-guide/menu/'),
    ('조리 후 바로 꺼내도 되나요?', '본체가 매우 뜨거우니 반드시 주방장갑을 끼고 꺼내고, 충분히 식힌 뒤 세척합니다.', '/microwave-cooking-guide/safety/'),
]

MW_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 전자레인지 조리 가이드</p>
  <h1>전자레인지 조리도구 고르는 법</h1>
  <p class="lead">불 없이 전자레인지 하나로 밥부터 간식까지. 무엇을 만들지 고르면 맞는 조리도구를 알려드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_MC}" alt="키텐실 전자레인지 멀티 쿠커" width="1000" height="1000" fetchpriority="high">
      <span class="tag">멀티 쿠커 · 미니 샌드위치 메이커</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 전자레인지 조리도구 찾기</h2>
      <p class="finder-intro">질문 두 개에 답하면 맞는 조리도구와 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="meal,solo">자취 한 끼 해결</button></li>
          <li><button type="button" data-tree-preset="snack,work">출근 전 3분 아침</button></li>
          <li><button type="button" data-tree-preset="snack,kids">아이 간식</button></li>
          <li><button type="button" data-tree-preset="both,camp">캠핑·차박</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>두 가지로 나눠 생각하세요</h2>
  <div class="table-wrap"><table><caption>멀티 쿠커와 샌드위치 메이커 비교</caption>
    <thead><tr><th scope="col"></th><th scope="col">전자레인지 멀티 쿠커</th><th scope="col">미니 샌드위치 메이커</th></tr></thead>
    <tbody>
      <tr><th scope="row">만드는 것</th><td>밥, 라면, 찌개, 떡볶이, 삶은 달걀, 달걀찜</td><td>그릴드 샌드위치, 핫도그 식빵, 가래떡 구이, 붕어빵</td></tr>
      <tr><th scope="row">조리 방식</th><td>재료를 담고 뚜껑을 닫아 전자레인지에</td><td>재료를 넣고 잠가서 전자레인지 3분</td></tr>
      <tr><th scope="row">크기·무게</th><td>24 × 16 × 15cm</td><td>16.2 × 10.9 × 5.3cm, 약 380g</td></tr>
      <tr><th scope="row">세척</th><td>전 부품 식기세척기 가능</td><td>모든 부품 분리, 식기세척기 가능</td></tr>
      <tr><th scope="row">코팅</th><td>PTFE 논스틱 코팅</td><td>논스틱 테프론 코팅</td></tr>
    </tbody></table></div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>영상으로 보기</h2>
  <div class="videos">{video("BZa2QZ6e7zY")}{video("SQUFKPFmIFc")}</div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>주제별로 알아보기</h2>
  <ul class="topics">
    <li><a href="/microwave-cooking-guide/multi-cooker/"><b>전자레인지 멀티 쿠커</b><span>밥·라면·찌개를 전자레인지로 만드는 원리와 특징</span><em>자세히 보기 →</em></a></li>
    <li><a href="/microwave-cooking-guide/sandwich-maker/"><b>미니 샌드위치 메이커</b><span>3분 그릴드 샌드위치, 겉바속촉의 이유</span><em>자세히 보기 →</em></a></li>
    <li><a href="/microwave-cooking-guide/menu/"><b>메뉴·레시피</b><span>무엇을 만들 수 있나, 공식 레시피 모음</span><em>자세히 보기 →</em></a></li>
    <li><a href="/microwave-cooking-guide/single-household/"><b>1인 가구·자취</b><span>불 없이 한 끼, 설거지 줄이기</span><em>자세히 보기 →</em></a></li>
    <li><a href="/microwave-cooking-guide/safety/"><b>사용 주의사항</b><span>출력(W), 조리 시간, 꺼낼 때 주의</span><em>자세히 보기 →</em></a></li>
    <li><a href="/microwave-cooking-guide/care/"><b>세척·안전 인증</b><span>식기세척기, 코팅, 시험·인증</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_MW[:5])}
  </div>
  <a class="more" href="/microwave-cooking-guide/faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  {prods([
    ("product/big/20261014/db303379ad72cc98a941830b1e7f2013.jpg", "50% 50%", "키텐실 전자레인지 멀티 쿠커", "밥·라면·찌개·달걀찜", [("cafe24", P167), ("naver", NAVER_MC), ("coupang", COUPANG)]),
    ("upload/test/sandmaker/img/02.jpg", "50% 29%", "키텐실 미니 샌드위치 메이커", "전자레인지 3분 그릴드 샌드위치", [("naver", NAVER_SW), ("coupang", COUPANG)]),
  ])}
</div></section>
'''

add("/microwave-cooking-guide/multi-cooker/",
    "전자레인지 밥솥·멀티 쿠커: 밥, 라면, 찌개까지 | 키텐실",
    "키텐실 전자레인지 멀티 쿠커는 알루미늄 도금 강판이 마이크로파를 열로 바꿔 솥처럼 익히는 구조. 밥 짓기, 라면, 찌개, 달걀찜을 불 없이.",
    "전자레인지 멀티 쿠커", "전자레인지에 재료를 담아 돌리기만 하면 밥, 라면, 찌개, 떡볶이, 삶은 달걀, 달걀찜까지 만들 수 있는 조리용기입니다.",
    '<h2>어떻게 전자레인지로 밥이 될까요?</h2><p>본체와 뚜껑에 쓰인 알루미늄 도금 강판이 마이크로파를 열에너지로 바꿔, 냄비처럼 음식 전체를 골고루 익힙니다(HEATWAVE 발열 구조). 단순히 데우는 것을 넘어 밥을 짓고 국물을 끓이고 찌고 삶을 수 있습니다.</p>'
    + table("멀티 쿠커 구조", ["부분", "역할"], [
        ["실리콘 밀착 링", "뚜껑과 본체를 밀착해 내부 열과 수분 손실을 막음"],
        ["스팀홀 3개", "과도한 증기를 빼서 끓어 넘치지 않도록 도움"],
        ["PTFE 논스틱 코팅", "음식물이 잘 눌어붙지 않아 세척이 쉬움"],
        ["내열 손잡이·보조 그립", "조리 후 뜨거운 본체를 안정적으로 옮김"],
        ["실리콘 바닥", "미끄러짐 없이 안정적으로 놓임"]], row_head=True)
    + table("제품 사양", ["항목", "내용"], [["크기", "24 × 16 × 15cm"], ["색상", "베이지"], ["재질", "금속제(불소수지도장·도자기도장), 고무제"], ["전자레인지", "최대 1200W 출력용"], ["원산지", "중국 · 수입판매 (주)캔수"]], row_head=True)
    + '<h2>조리한 그대로 식탁에</h2><p>조리가 끝나면 그릇에 옮기지 않고 멀티 쿠커 그대로 먹을 수 있어, 조리용기와 식기를 따로 쓸 필요가 없습니다.</p>' + video("BZa2QZ6e7zY"),
    [("/microwave-cooking-guide/menu/", "멀티 쿠커 메뉴와 레시피"), ("/microwave-cooking-guide/safety/", "사용 주의사항"), ("/microwave-cooking-guide/", "내게 맞는 조리도구 추천받기")],
    [SRC_MC, "키텐실TV 공식 영상 설명"], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/sandwich-maker/",
    "전자레인지 샌드위치 메이커: 3분 그릴드 샌드위치 | 키텐실",
    "식빵 한 장으로 전자레인지 3분. 양쪽에서 익혀 겉은 바삭, 속은 촉촉한 키텐실 미니 샌드위치 메이커. 크기 16.2×10.9×5.3cm, 약 380g.",
    "전자레인지 미니 샌드위치 메이커", "식빵 한 장과 재료를 넣고 잠근 뒤 전자레인지에 3분이면 그릴드 샌드위치가 완성됩니다.",
    '<h2>전자레인지인데 왜 눅눅하지 않을까요?</h2><p>일반 전자레인지 조리는 음식 속 수분이 날아가 마르고 퍽퍽해지기 쉽습니다. 샌드위치 메이커는 양쪽 팬이 마이크로파를 열로 바꿔 빵 겉면을 굽고 속의 수분은 지켜, 겉은 바삭하고 속은 촉촉하게 익힙니다(HEATWAVE 더블 히팅).</p>'
    + table("프라이팬·전기 샌드위치 메이커와 비교", ["", "프라이팬·수동 메이커", "전기 샌드위치 메이커", "키텐실 미니 샌드위치 메이커"], [
        ["조리", "불 앞에서 앞뒤로 뒤집기", "전원 연결", "전자레인지 3분"],
        ["세척", "팬 세척", "분리가 어려운 경우가 많음", "실리콘 외피와 팬 분리, 식기세척기 가능"],
        ["보관", "부피가 큼", "선 포함 부피", "16.2 × 10.9 × 5.3cm, 서랍 보관"]], row_head=True)
    + table("제품 사양", ["항목", "내용"], [["크기", "162 × 109 × 53mm"], ["무게", "약 380g"], ["재질", "실리콘, 알루미늄 합금, 불소수지 코팅"], ["구성", "본품, 설명서"], ["원산지", "중국 · 수입판매 (주)캔수"]], row_head=True)
    + '<h2>사용 순서</h2><ol><li>설명서 레시피를 참고해 재료를 올립니다.</li><li>재료가 빠지지 않게 꾹 눌러 잠금장치를 닫습니다.</li><li>전자레인지에서 3분 조리합니다.</li><li>주방장갑을 낀 채 꺼내 잠금을 풀고 뚜껑을 엽니다.</li><li>충분히 식힌 뒤 분리해 세척합니다.</li></ol>' + video("SQUFKPFmIFc"),
    [("/microwave-cooking-guide/menu/", "샌드위치 메이커로 만드는 간식"), ("/microwave-cooking-guide/care/", "세척과 인증"), ("/microwave-cooking-guide/", "내게 맞는 조리도구 추천받기")],
    [SRC_SW], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/menu/",
    "전자레인지로 만드는 한 끼·간식 메뉴 | 키텐실",
    "멀티 쿠커로 밥, 라면, 떡볶이, 순두부찌개, 삶은 달걀, 달걀찜. 샌드위치 메이커로 핫도그 식빵, 가래떡 구이, 붕어빵, 초코바나나.",
    "전자레인지 메뉴와 레시피", "멀티 쿠커로는 밥·라면·떡볶이·순두부찌개·삶은 달걀·달걀찜을, 샌드위치 메이커로는 그릴드 샌드위치와 간식을 만들 수 있습니다.",
    table("조리도구별 메뉴", ["조리도구", "메뉴"], [
        ["전자레인지 멀티 쿠커", "쌀밥, 라면, 떡볶이, 순두부찌개, 삶은 달걀, 달걀찜"],
        ["미니 샌드위치 메이커", "그릴드 샌드위치, 핫도그 식빵, 가래떡 구이, 네모 붕어빵(핫케이크 믹스), 초코바나나, 구운 밥바"]], row_head=True)
    + f'<p>멀티 쿠커는 메뉴별 재료 양과 조리 시간을 정리한 키텐실 공식 레시피가 있습니다. <a href="{RECIPE}" target="_blank" rel="noopener">공식 레시피 모음 보기</a></p>'
    + '<h2>조리 팁</h2><ul class="checks"><li>원하는 결과가 나올 때까지 재료와 시간을 조금씩 바꿔 보세요. 결과는 재료 종류·양·수분에 따라 다를 수 있습니다.</li><li>감자·고구마·마처럼 전분이 많은 재료는 멀티 쿠커 바닥에 찬물을 아주 조금 넣고 조리합니다.</li><li>냉장·냉동 보관한 음식은 꺼낸 직후 바로 돌리지 말고, 상온에서 온도가 올라간 뒤 조리합니다.</li></ul>',
    [("/microwave-cooking-guide/multi-cooker/", "멀티 쿠커 알아보기"), ("/microwave-cooking-guide/sandwich-maker/", "샌드위치 메이커 알아보기")],
    [SRC_MC, SRC_SW], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/single-household/",
    "자취·1인 가구 전자레인지 조리도구 추천 | 키텐실",
    "불 없이 한 끼, 설거지는 줄이고. 자취생·1인 가구·직장인에게 맞는 전자레인지 멀티 쿠커와 미니 샌드위치 메이커.",
    "1인 가구·자취 전자레인지 조리", "혼자 사는 집에서는 불 없이 밥과 라면을 해결하는 멀티 쿠커, 아침을 3분에 챙기는 샌드위치 메이커가 쓸모 있습니다.",
    table("상황별 추천", ["이런 분", "추천", "이유"], [
        ["1인 가구·자취생", "멀티 쿠커", "한 끼를 간단히 해결하고 조리한 그대로 먹을 수 있음"],
        ["바쁜 직장인", "샌드위치 메이커 또는 멀티 쿠커", "앞에서 지켜볼 필요 없이 전자레인지에 넣고 기다리면 됨"],
        ["아이 간식을 챙기는 부모", "샌드위치 메이커", "식빵·핫케이크 믹스로 매일 다른 간식"],
        ["캠핑·차박", "둘 다", "전자레인지가 있는 캠핑장에서 간편 조리"],
        ["가스 불이 부담스러운 집", "멀티 쿠커", "불을 쓰지 않고 전자레인지로 조리"]], row_head=True)
    + '<h2>설거지까지 줄이는 법</h2><ul class="checks"><li>멀티 쿠커는 조리 후 그릇에 옮기지 않고 그대로 먹기</li><li>두 제품 모두 식기세척기에 넣을 수 있음</li><li>논스틱 코팅이라 눌어붙은 음식을 불릴 필요가 적음</li></ul>',
    [("/microwave-cooking-guide/menu/", "만들 수 있는 메뉴"), ("/microwave-cooking-guide/", "상황으로 추천받기")],
    [SRC_MC, SRC_SW], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/safety/",
    "전자레인지 조리도구 사용 주의사항: 출력·시간·화상 | 키텐실",
    "멀티 쿠커는 최대 1200W 전자레인지용, 1회 15분 이내, 빈 상태 작동 금지, 전자레인지 모드만 사용, 꺼낼 때 오븐장갑. 샌드위치 메이커도 주방장갑 필수.",
    "전자레인지 조리도구 사용 주의사항", "조리 후 본체가 매우 뜨거우니 반드시 주방장갑을 끼고 꺼내고, 멀티 쿠커는 최대 1200W 전자레인지에서 한 번에 15분 이내로 사용합니다.",
    '<h2>멀티 쿠커</h2><ul class="checks"><li>최대 1200W 출력 전자레인지용입니다. 1200W를 넘는 전자레인지는 출력을 1200W 이하로 낮춥니다.</li><li>한 번에 15분을 넘겨 연속 사용하지 않고, 오래 쓴 뒤에는 완전히 식힌 다음 다시 조리합니다.</li><li>내용물 없이 빈 상태로 돌리거나 예열하지 않습니다.</li><li>전자레인지 모드에서만 사용합니다(그릴·오븐 콤비 모드 제외).</li><li>전자레인지 가운데에 두고, 내부 벽면과 3cm 이상 띄웁니다. 다른 액세서리나 식기를 함께 넣지 않습니다.</li><li>금속 바닥면에 직접 올리지 않습니다(아크·스파크 위험). 회전판이 없는 전자레인지는 시간을 조절하거나 중간에 섞어줍니다.</li><li>꺼낼 때는 반드시 마른 오븐장갑이나 주방장갑을 씁니다. 젖은 장갑은 스팀 화상 위험이 있습니다.</li><li>조리 중 자리를 비우지 않습니다. 성인용으로 설계되어 어린이는 사용하지 않습니다.</li></ul>'
    + '<h2>샌드위치 메이커</h2><ul class="checks"><li>조리 후 본체가 뜨거우니 반드시 주방장갑을 끼고 꺼냅니다.</li><li>충분히 식힌 뒤 분리해서 세척합니다.</li><li>정확한 사용법은 동봉된 설명서를 따릅니다.</li></ul>'
    + '<h2>이럴 땐 사용을 멈추세요</h2><p>제품이 변형되거나 휘었을 때, 균열이 생겼을 때, 실리콘이나 논스틱 코팅이 손상되거나 벗겨졌을 때, 스파크·불꽃·연기가 날 때는 즉시 사용을 멈춥니다.</p>',
    [("/microwave-cooking-guide/care/", "세척과 보관"), ("/microwave-cooking-guide/faq/", "자주 묻는 질문")],
    [SRC_MC, SRC_SW], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/care/",
    "전자레인지 조리도구 세척·소재 안전 인증 | 키텐실",
    "멀티 쿠커와 샌드위치 메이커 모두 식기세척기 사용 가능. 논스틱 코팅, 식약처·LFGB·FDA 인증과 유해물질 미검출 시험 안내.",
    "세척·보관과 안전 인증", "멀티 쿠커는 본체·뚜껑·손잡이까지, 샌드위치 메이커는 실리콘 외피와 팬을 분리해 모두 식기세척기에 넣을 수 있습니다.",
    '<h2>세척과 보관</h2><ul class="checks"><li>처음 쓰기 전에 용기와 뚜껑을 손으로 깨끗이 씻어 완전히 말립니다.</li><li>식기세척기에 넣기 전에는 제품을 완전히 식힙니다.</li><li>쓰기 전에 용기가 깨끗한지, 이전 음식물이 남지 않았는지 확인합니다.</li><li>멀티 쿠커는 냉장·냉동 보관이 가능하지만, 꺼낸 직후 바로 전자레인지에 넣지 않습니다.</li><li>샌드위치 메이커는 작아서 주방 서랍이나 틈새에 보관할 수 있습니다.</li></ul>'
    + table("상품 안내에 실린 시험·인증", ["제품", "내용"], [
        ["전자레인지 멀티 쿠커", "식약처 식품용 기구 안전성 확인, LFGB 식품 접촉 안전기준 통과, BPA·PFOS·PFOA 불검출, RoHS 유해물질 안전기준 통과, ISO 9001·ISO 14001 인증 제조사"],
        ["미니 샌드위치 메이커", "FDA(미국) 인증서, LFGB(독일) 인증서, 한국기능식품연구원 유해물질 미검출 시험"]], row_head=True),
    [("/microwave-cooking-guide/safety/", "사용 주의사항"), ("/microwave-cooking-guide/faq/", "자주 묻는 질문")],
    [SRC_MC, SRC_SW], section="microwave", faq_src=FAQ_MW)

add("/microwave-cooking-guide/faq/",
    "전자레인지 조리도구 자주 묻는 질문 | 키텐실",
    "전자레인지 밥 짓기, 샌드위치 메이커 조리 시간, 멀티 쿠커와 샌드위치 메이커 비교, 식기세척기, 사용 가능한 출력, 자취생 추천, 소재 안전.",
    "전자레인지 조리도구 자주 묻는 질문", "전자레인지 조리도구를 고를 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_MW),
    [("/microwave-cooking-guide/", "내게 맞는 조리도구 추천받기")],
    [SRC_MC, SRC_SW], faq_urls=[u for _, _, u in FAQ_MW], section="microwave", faq_src=FAQ_MW)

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
    "microwave": {"base": "/microwave-cooking-guide/", "name": "전자레인지 조리", "title": "전자레인지 조리도구 고르는 법", "tabs": MW_TABS,
                  "cta": "조리도구 추천받기", "cta_text": "나에게 맞는 전자레인지 조리도구가 궁금하다면",
                  "scripts": f'<script src="/assets/microwave-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
}


def header(active):
    cats = '<li><a href="/"' + (' aria-current="page"' if active == "home" else "") + '>전체</a></li>'
    cats += "".join(f'<li><a href="{v["base"]}"{" aria-current=" + chr(34) + "page" + chr(34) if active == k else ""}>{v["name"]}</a></li>' for k, v in SECTIONS.items())
    cats += "".join(f'<li><span class="cat-soon">{c["name"]}<small>준비 중</small></span></li>' for c in CATEGORIES[3:5] if not c["live"])
    return f'''<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-head">
  <div class="wrap-wide" style="display:flex;align-items:center;justify-content:space-between;height:52px">
    <a class="logo" href="/">Kitensil<span>주방 가이드</span></a>
    <nav class="gnav" aria-label="구매처">
      <details class="shopmenu"><summary>구매처</summary><ul>{"".join(f'<li><a href="{h}" target="_blank" rel="noopener">{n}</a></li>' for n, h in SHOPS)}</ul></details>
    </nav>
  </div>
  <nav class="catbar" aria-label="상품군 메뉴"><div class="wrap-wide"><ul>{cats}</ul></div></nav>
</header>'''


def subnav(path, sec="oil"):
    base = SECTIONS[sec]["base"]
    def cur(h):
        return h == path or (h != base and path.startswith(h))
    items = "".join((f'<li><a href="{h}"{" aria-current=\"page\"" if cur(h) else ""}>{n}</a></li>' if h else f'<li><span class="tab-soon">{n}</span></li>') for h, n in SECTIONS[sec]["tabs"])
    return f'<nav class="subnav" aria-label="{SECTIONS[sec]["name"]} 가이드 메뉴"><ul>{items}</ul></nav>'


def footer():
    seccols = "".join(f'<div><h2>{v["name"]} 가이드</h2><ul>' + "".join(f'<li><a href="{h}">{n if h != v["base"] else v["cta"]}</a></li>' for h, n in v["tabs"] if h) + '</ul></div>' for v in SECTIONS.values())
    cats = "".join(f'<li>{"<a href=" + chr(34) + c["href"] + chr(34) + ">" + c["name"] + "</a>" if c["live"] else c["name"] + " (준비 중)"}</li>' for c in CATEGORIES)
    return f'''<footer class="site-foot"><div class="wrap-wide">
  <div class="foot-grid">
    {seccols}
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
        {"@type": "Organization", "@id": "https://kitensil.co.kr/#org", "name": "키텐실", "alternateName": ["Kitensil", "키텐실 시노글라스"],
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
                    desc="오일병 용량은 몇 ml가 좋을까? 키텐실 시노글라스 오일병의 병 7종·노즐 3종(S캡·M캡·자동개폐 G캡)·뚜껑 18색을 비교하고, 질문 몇 개로 내 주방에 맞는 조합을 추천받으세요.",
                    src=f"{SRC_DETAIL}, {SRC_DECK}", img=IMG_COLOR, again="아직 고민되시나요? 질문 몇 개면 충분해요."),
        "grinder": dict(body=G_HUB_BODY, faq=FAQ_G, vids=["lVhilawCXH8", "_eAZKKxicK0"],
                        title="후추 그라인더 고르는 법 | 전동 그라인더 추천·비교 | 키텐실",
                        desc="전동 후추 그라인더 추천. 충전식 vs 건전지, 전동 vs 수동, 5단계 굵기 조절, 소금·깨·치즈까지. 질문 몇 개로 맞는 키텐실 그라인더를 골라보세요.",
                        src=f"{SRC_G}, {SRC_GTV}", img=IMG_GRINDER, again="아직 고민되시나요? 질문 두세 개면 충분해요."),
        "microwave": dict(body=MW_HUB_BODY, faq=FAQ_MW, vids=["BZa2QZ6e7zY", "SQUFKPFmIFc"],
                          title="전자레인지 조리도구 고르는 법 | 전자레인지 밥솥·샌드위치 메이커 | 키텐실",
                          desc="불 없이 전자레인지로 밥, 라면, 찌개, 샌드위치까지. 키텐실 전자레인지 멀티 쿠커와 미니 샌드위치 메이커 비교, 메뉴, 주의사항과 맞춤 추천.",
                          src=f"{SRC_MC}, {SRC_SW}", img=IMG_MC, again="아직 고민되시나요? 질문 두 개면 충분해요."),
    }
    urls = ["/"]
    for key, sec in SECTIONS.items():
        h = hubs[key]
        base = [("/", "주방 가이드 홈"), (sec["base"], sec["name"])]
        hub_faq = [(q, a) for q, a, _ in h["faq"][:5]]
        write(sec["base"],
              head(h["title"], h["desc"], sec["base"], ld_for(sec["base"], sec["title"], hub_faq, base, h["vids"]), og_img=h["img"])
              + header(key) + subnav(sec["base"], key) + '<main id="main">'
              + f'<div class="wrap-wide">{crumbs_html(base)}</div>' + h["body"]
              + f'<section class="block"><div class="wrap-wide"><div class="cta-band"><p>{h["again"]}</p><a href="#finder">추천 다시 받기</a></div><p class="sources" style="margin-top:20px">정보 최종 확인 {UPDATED_KO} · 출처: {h["src"]}</p></div></section>'
              + "</main>" + footer() + sec["scripts"] + VIDEO_JS + "</body></html>")
        urls.append(sec["base"])
        for p in [x for x in PAGES if x["section"] == key]:
            crumbs = base + ([p["parent"]] if p.get("parent") else []) + [(p["path"], p["label"])]
            sub = ""
            if p.get("sub"):
                sub = '<nav class="subnav2" aria-label="' + (p["parent"][1] if p.get("parent") else p["label"]) + ' 메뉴"><ul>' + "".join(f'<li><a href="{hh}"{" aria-current=" + chr(34) + "page" + chr(34) if hh == p["path"] else ""}>{n}</a></li>' for hh, n in p["sub"]) + '</ul></nav>'
            body = p["body"].replace("{CALC}", "")
            calc = CALC if "{CALC}" in p["body"] else ""
            rel = "".join(f'<li><a href="{hh}">{n}</a></li>' for hh, n in p["related"])
            SRC_URL = {SRC_DETAIL: P122, SRC_SPRAY: P166, SRC_G: P133, SRC_G99: P99, SRC_G18: P18, SRC_GTV: "https://www.youtube.com/@kitensil", SRC_MC: P167, SRC_SW: NAVER_SW}
            src = "".join((f'<li><a href="{SRC_URL[x]}" target="_blank" rel="noopener">{x}</a></li>' if x in SRC_URL else f"<li>{x}</li>") for x in p["sources"])
            write(p["path"],
                  head(p["title"], p["desc"], p["path"], ld_for(p["path"], p["h1"], p["faq"], crumbs, [v for v in VIDEOS if f'data-yt="{v}"' in body]), og_img=h["img"])
                  + header(key) + subnav(p["path"], key) + '<main id="main">'
                  + f'<div class="wrap">{crumbs_html(crumbs)}{sub}<div class="page-head"><h1>{p["h1"]}</h1><span class="verified">정보 최종 확인 {UPDATED_KO}</span><p class="answer">{p["answer"]}</p></div>'
                  + f'<div class="page-body">{body}</div></div>' + calc
                  + f'<section class="block"><div class="wrap"><div class="cta-band"><p>{sec["cta_text"]}</p><a href="{sec["base"]}#finder">{sec["cta"]}</a></div></div></section>'
                  + f'<section class="block related"><div class="wrap"><h2>함께 보면 좋은 글</h2><ul>{rel}</ul><div class="sources" style="margin-top:20px"><strong>출처</strong><ul>{src}</ul></div></div></section>'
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
