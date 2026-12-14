"""키텐실 가이드 정적 페이지 생성기

python3 build.py  → 각 폴더의 index.html, sitemap.xml을 다시 만듭니다.
새 상품 가이드(예: 전동그라인더)는 SECTIONS에 섹션을 추가하고 PAGES에 페이지를 넣으면 됩니다.
페이지 본문은 HTML 그대로 들어가며, JavaScript 없이도 읽힙니다.
"""
import json, os, html, re

SITE = "https://guide.kitensil.co.kr"
UPDATED = "__LASTMOD_ISO__"  # 페이지별 실제 변경일로 치환 (lastmod.json)
UPDATED_KO = "__LASTMOD_KO__"
ASSET_V = "20261214-6"  # CSS·JS 수정 시 바꾸면 방문자 브라우저 캐시를 새로 받음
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
GA_ID = "G-VLN5WDBN9W"
VERIFY = {"google-site-verification": "tvDQzmUgINita5Erdzmd5GOOzSxEyYBTJ0dZbn6J7mE", "naver-site-verification": "3a95d9714707c83ee45eb35b448bb259384f977f"}

# ---------------------------------------------------------------- 가이드 목록 (확장용)
CATEGORIES = [
    {"name": "오일병", "desc": "병·노즐·18색 비교와 맞춤 추천", "href": "/oil-bottle-guide/", "live": True},
    {"name": "그라인더", "desc": "전동·수동 소금후추, 깨, 치즈 그라인더 고르는 법과 맞춤 추천", "href": "/grinder-guide/", "live": True},
    {"name": "전자레인지 조리", "desc": "멀티 쿠커·미니 샌드위치 메이커 고르는 법과 맞춤 추천", "href": "/microwave-cooking-guide/", "live": True},
    {"name": "와인", "desc": "전동 와인오프너·진공 스토퍼·와인잔·선물세트 고르는 법과 맞춤 추천", "href": "/wine-guide/", "live": True},
    {"name": "양념통", "desc": "원터치·선반 세트·내열유리 양념통 고르는 법과 맞춤 추천", "href": "/spice-jar-guide/", "live": True},
    {"name": "쌀통·원두 보관용기", "desc": "내열유리 쌀통 1100ml, 원두 진공 보관용기, 보관용기 세트", "href": "/spice-jar-guide/canister/", "live": True},
    {"name": "캠핑 양념통 세트", "desc": "100ml 양념병 8개와 하드케이스 가방", "href": "/spice-jar-guide/camping/", "live": True},
    {"name": "주방 필수템", "desc": "전동 칼갈이·만능 채칼 7종·전동 거품기 비교와 맞춤 추천", "href": "/kitchen-essentials-guide/", "live": True},
    {"name": "블랙엣지 라인업", "desc": "내열유리·스테인리스 프리미엄 라인: 커브드·플랫 오일병, 쌀통, 원두 용기, 양념통", "href": "/blackedge-guide/", "live": True},
]

IMGB = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/"
CH_LABEL = {"coupang": "쿠팡", "naver": "네이버 스마트스토어", "cafe24": "공식몰"}
PARTNER_URL = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/kitensil-2027.html?v=202612141336"
def partner_link(label="공동구매·제휴 문의", loc="footer"):
    return (f'<a href="{PARTNER_URL}" target="_blank" rel="noopener" data-partner="{loc}" '
            f'onclick="if(window.gtag)gtag(\'event\',\'partner_click\',{{location:\'{loc}\'}})">{label}</a>')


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
            + '<p class="partner-line">인플루언서·벤더 공동구매를 원하시면 ' + partner_link("공구 문의 →", "product_list") + '</p>'
            + '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("[data-buy]");if(!a)return;'
            + 'var p={channel:a.dataset.buy,product_id:a.dataset.prod,location:"product_list"};window.dataLayer=window.dataLayer||[];window.dataLayer.push(Object.assign({event:"buy_click"},p));if(window.gtag)gtag("event","buy_click",p);});</script>')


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
SRC_EASYSPRAY = "키텐실 이지 오일스프레이 상품 상세와 제품 사양"
SRC_AUTO = "키텐실 그래비티 오토캡 오일병 상품 상세"
N_EASYSPRAY = "https://brand.naver.com/kitensil/products/12369758883"
N_AUTO = "https://brand.naver.com/kitensil/products/9769574785"
SRC_DECK = "키텐실(주식회사 캔수) 발표 기준, 2026년 5월"
SRC_AS = "키텐실 구매고객 혜택 안내(평생 무상 교환)"
SRC_LIVE = "키텐실 라이브 방송 제품 설명 자료(2026년 7~9월)"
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
    ('오일병 뚜껑 쪽으로 기름이 새요. 어떻게 하나요?', '실리콘 노즐이 병 입구에 끝까지 끼워졌는지, 뚜껑을 끝까지 돌려 닫았는지 먼저 확인하세요. 세척 후 노즐을 다시 끼울 때 비뚤게 들어가면 틈이 생길 수 있습니다. 실리콘 노즐이 늘어나거나 낡았다면 키텐실의 실리콘 노즐 평생 무상 교환을 이용할 수 있습니다(발송 택배비는 고객 부담).', '/oil-bottle-guide/care/'),
    ('오일병 뚜껑은 얼마나 세게 닫아야 하나요?', '멈추는 곳까지 가볍게 돌려 닫으면 충분합니다. 힘을 주어 과하게 조이면 뚜껑과 나사산이 상할 수 있으니, 가족이 함께 쓴다면 이 점을 알려 두세요.', '/oil-bottle-guide/care/'),
    ('자동개폐 G캡으로 따른 뒤 노즐 끝에 기름이 맺혀요.', '따르고 병을 세울 때 노즐 끝에 남은 기름이 맺힐 수 있습니다. 병을 천천히 세운 뒤 잠시 두었다가 내려놓고, 노즐 주변은 마른 키친타월로 가끔 닦아 주세요.', '/oil-bottle-guide/nozzle/'),
    ('새 오일병은 처음에 어떻게 준비하나요?', '처음 쓰기 전에 병·노즐·뚜껑을 분리해 중성세제로 씻고, 물기를 완전히 말린 뒤 기름을 담으세요. 열탕 소독도 할 수 있습니다.', '/oil-bottle-guide/care/'),
    ('오일스프레이가 처음에 물줄기처럼 나와요.', '처음 몇 번은 펌프 안에 기름이 차는 동안 고르게 퍼지지 않을 수 있습니다. 몇 번 눌러 기름을 채운 뒤 쓰고, 끝까지 한 번에 눌러야 고르게 분사됩니다.', '/oil-bottle-guide/pour-or-spray/'),
    ('오일병 세트는 선물로도 괜찮나요?', '기름·간장·식초를 같은 모양 병에 맞춰 정리할 수 있어 집들이·신혼 선물로 고르는 분이 많습니다. 받는 분이 자주 쓰는 기름 양을 생각해 용량을 고르세요.', '/oil-bottle-guide/set-or-single/'),
    ("오일스프레이는 용량이 큰 것도 있나요?", "버티컬 오일스프레이는 100ml, 이지 오일스프레이는 260ml입니다. 팬 위에 바로 뿌리려면 수직분사인 버티컬을, 한 번 채워 오래 쓰려면 260ml 이지 오일스프레이를 고르세요.", "/oil-bottle-guide/pour-or-spray/"),
    ("G캡 오일병을 5개 세트로 살 수 있나요?", "그래비티 오토캡 오일병 5개 세트가 있습니다. 160·320·500ml 중 한 용량을 골라 5개로 받고, 뚜껑 색은 화이트·블랙·옐로우입니다.", "/oil-bottle-guide/nozzle/"),
    ('흘러내림 없는 오일병을 추천해 주세요.', '따른 뒤 기름이 병을 타고 흐르는 게 싫다면 실리콘 노즐이 입구에 밀착되는 오일병을 고르세요. 키텐실 시노글라스 오일병은 S캡 실리콘 노즐로 묻어남이 적고, 노즐·뚜껑을 분리해 씻을 수 있습니다. 실리콘 노즐은 평생 무상 교환됩니다.', '/oil-bottle-guide/nozzle/'),
    ('자동개폐 오일병을 추천해 주세요.', '병을 기울이면 열리고 세우면 닫히는 자동개폐형은 요리 중 한 손으로 따르기 편합니다. 키텐실 시노글라스 G캡(그래비티캡) 오일병과, 같은 용량 5개로 맞추는 그래비티 오토캡 오일병 5개 세트(160·320·500ml)가 있습니다.', '/oil-bottle-guide/nozzle/'),
    ('오일병은 무엇을 보고 골라야 하나요?', '따르는 방식(실리콘 노즐·양방향·자동개폐·스프레이), 용량(참기름 100~170ml, 식용유 300~500ml), 분리 세척이 되는지를 보세요. 여러 기름을 정리하려면 같은 병으로 맞춘 5개 세트가 편합니다.', '/oil-bottle-guide/'),
    ('S캡과 G캡 중 밀폐가 더 잘 되는 것은?', 'S캡입니다. 실리콘 노즐이 뚜껑에 밀착돼 밀폐력이 더 강합니다. G캡(오토캡)은 기울이면 열리는 한 손 편의성에 맞춘 캡이라, 오래 보관하거나 들고 다닐 병은 S캡, 요리 중 자주 따르는 병은 G캡이 맞습니다.', "/oil-bottle-guide/nozzle/"),
    ('M캡의 입구 두 개는 어떻게 다른가요?', '한쪽은 줄기로 따라지고, 다른 쪽은 방울로 똑똑 떨어집니다. 트러플 오일이나 참기름처럼 향만 낼 만큼 조금 쓸 때 방울 쪽을 쓰면 됩니다.', "/oil-bottle-guide/nozzle/"),
    ('이미 쓰는 시노글라스 병에 컬러 캡을 바꿔 끼울 수 있나요?', '컬러 에디션 캡은 다른 용량·모양의 시노글라스 오일병에도 호환된다고 안내합니다. 병마다 색을 달리해 내용물을 구분할 수 있습니다.', "/oil-bottle-guide/colors/"),
    ('드레싱을 담을 오일병은 몇 ml가 좋나요?', '만들어 두고 두세 번 쓰는 드레싱은 170ml가 알맞습니다. 3~4회 분량이라 큰 병에 담아 남기는 일이 줄고, 냉장고 문 칸에도 들어갑니다.', "/oil-bottle-guide/capacity/"),
    ('자동개폐 오일병에 간장·식초·올리고당도 담을 수 있나요?', '네. 오토캡(G캡) 병은 오일뿐 아니라 간장·식초·올리고당처럼 자주 쓰는 액체 양념에도 씁니다. 점성이 아주 높은 액체보다는 잘 흐르는 액체에 맞습니다.', "/oil-bottle-guide/nozzle/"),
    ('일반 오일스프레이와 하향 수직분사 스프레이는 무엇이 다른가요?', '일반 분무기형은 병을 기울여 사선으로 뿌리고, 기름이 적으면 안쪽 흡입관이 잠기도록 각도를 맞춰야 합니다. 키텐실 하향 수직분사 스프레이는 팬 위에서 그대로 누르면 아래로 고르게 퍼져 손목 부담이 적습니다.', "/oil-bottle-guide/pour-or-spray/"),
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
    ("product/big/20261014/e4f81aae3065dc1b8e10a6614af446c0.jpg", "50% 50%", "키텐실 버티컬 오일스프레이 100ml", "팬 위로 바로 뿌리는 수직분사", [("cafe24", P166), ("naver", "https://brand.naver.com/kitensil/products/13746451289"), ("coupang", COUPANG)]),
    ("product/big/20250918/0f00071cbcb3b007fb9d75e59d47abb9.jpg", "50% 50%", "키텐실 이지 오일스프레이 260ml", "넉넉한 기본형 오일스프레이", [("naver", N_EASYSPRAY)]),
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
    + '<h2>자동개폐 오일병을 찾는다면</h2><p>뚜껑을 열고 닫는 일이 번거롭다면 G캡을 고르세요. 병을 기울이면 중력으로 노즐이 열리고, 세우면 다시 닫힙니다. 뚜껑 색은 화이트·블랙·옐로우 세 가지입니다.</p>'
    + '<p>G캡 병을 여러 개 맞추려면 <b>그래비티 오토캡 오일병 5개 세트</b>가 있습니다. 손에 잡기 편한 곡선 바디의 병을 160·320·500ml 중에서 골라 같은 용량 5개로 받습니다. 병은 식약처 검사를 받은 친환경 유리입니다.</p>'
    + prods([("product/big/20240220/45718f6ae497afab09f39a0122ffdaca.png", "50% 50%", "키텐실 그래비티 오토캡 오일병 5개 세트", "G캡 · 160·320·500ml × 5 · 화이트·블랙·옐로우", [("naver", N_AUTO)])])
    + '<h2>밀폐력과 편의성, 무엇을 먼저 볼까요?</h2><ul class="checks"><li><b>밀폐력</b>: 실리콘 노즐이 뚜껑에 밀착되는 S캡 병이 G캡(오토캡)보다 밀폐력이 강합니다. 오래 두고 쓰거나 들고 다닐 병이라면 S캡이 맞습니다.</li><li><b>편의성</b>: G캡은 한 손으로 기울여 따르는 편의성에 맞춘 캡입니다. 볶음 요리처럼 불 앞에서 간장·오일을 빨리 넣어야 할 때 편하고, 식초·올리고당 같은 액체 양념에도 씁니다.</li><li><b>M캡 두 입구</b>: 한쪽은 줄기로 쪼르륵, 다른 쪽은 방울로 똑똑 떨어집니다. 트러플 오일처럼 향만 낼 만큼 조금 쓸 때 방울 쪽을 씁니다.</li></ul>'
    + '<h2>노즐 고르기가 어렵다면</h2><p>기본형인 S캡을 먼저 쓰고, 양 조절이 아쉬우면 M캡, 한 손 사용이 중요하면 G캡으로 바꾸면 됩니다. 노즐과 뚜껑은 따로 구매할 수 있는 상품도 있고, 컬러 에디션 캡은 다른 용량·모양의 시노글라스 오일병에도 호환된다고 안내합니다.</p>'
    + '<p class="note">병마다 함께 쓸 수 있는 노즐은 구매처 상품 옵션에서 확인해 주세요. 노즐 재질은 PP·PS와 실리콘입니다.</p>',
    [("/oil-bottle-guide/colors/", "노즐별 뚜껑 색 18가지"), ("/oil-bottle-guide/care/", "노즐 세척과 관리"), ("/oil-bottle-guide/", "내게 맞는 노즐 추천받기")],
    [SRC_DETAIL, SRC_DECK + " · 멀티캡(양방향 노즐) 특허 등록", SRC_AUTO, SRC_LIVE])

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
        ["키텐실 제품", "컬러 에디션, 5개 세트", "버티컬 오일스프레이 100ml, 이지 오일스프레이 260ml"]], row_head=True)
    + f'<h2>키텐실 버티컬 오일스프레이 100ml</h2><p>팬 위에서 아래로 바로 뿌리는 수직분사 방식입니다. 용량은 100ml이고, 색상은 스노우화이트와 샌드베이지 두 가지입니다. 노즐이 아래쪽에 있는 하향분사 구조라 세워둔 그대로 쓸 수 있고, 360° 원형으로 분사됩니다. <a href="{P166}" target="_blank" rel="noopener">공식몰에서 보기</a></p>' + video("4zlImlukL5w")
    + '<h2>일반 오일스프레이와 무엇이 다를까요?</h2>'
    + table("분무기형 vs 하향 수직분사", ["", "일반 분무기형 오일스프레이", "키텐실 하향 수직분사"], [
        ["뿌리는 방향", "병을 기울여 사선으로 분사", "팬 위에서 아래로 방사형 분사"],
        ["기름이 적을 때", "안쪽 흡입관 끝이 기름에 잠겨야 나와서 병 각도를 맞춰야 함", "세워 둔 그대로 분사"],
        ["팬 위 퍼짐", "한쪽으로 몰리기 쉬움", "고르게 퍼짐"],
        ["손목 부담", "각도를 맞추느라 손목을 꺾게 됨", "들고 누르기만 함"]], row_head=True)
    + '<h2>키텐실 이지 오일스프레이 260ml</h2><p>넉넉한 260ml 용량의 기본형 오일스프레이입니다. 지렛대 역할을 하는 긴 피스톤 레버라 가볍게 눌러 뿌리고, 돌출형 노즐 구조라 쓰고 난 뒤 오일이 흘러내리지 않습니다. 펌프 라인이 바닥 가까이까지 내려가 있어 마지막까지 쓰기 좋고, 에어프라이어·그릴·샐러드에 두루 씁니다.</p>'
    + table("두 스프레이 비교", ["", "버티컬 오일스프레이", "이지 오일스프레이"], [
        ["용량", "100ml", "260ml"], ["뿌리는 방식", "팬 위에서 아래로 수직분사", "레버를 눌러 앞으로 분사"],
        ["이런 분께", "팬 위에 바로 뿌리고 싶은 분", "한 번 채워 오래 쓰고 싶은 분"]], row_head=True)
    + '<p class="note">이지 오일스프레이 크기는 가로 75 × 세로 95 × 높이 170mm입니다. 점성이 강하거나 입자가 있는 액체는 넣지 마세요.</p>'
    + prods([("product/big/20261014/e4f81aae3065dc1b8e10a6614af446c0.jpg", "50% 50%", "키텐실 버티컬 오일스프레이 100ml", "수직분사 · 스노우화이트·샌드베이지", [("cafe24", P166), ("naver", "https://brand.naver.com/kitensil/products/13746451289"), ("coupang", COUPANG)]),
             ("product/big/20250918/0f00071cbcb3b007fb9d75e59d47abb9.jpg", "50% 50%", "키텐실 이지 오일스프레이 260ml", "넉넉한 기본형 · 가벼운 레버", [("naver", N_EASYSPRAY)])]),
    [("/oil-bottle-guide/nozzle/", "따르는 오일병의 노즐 고르기"), ("/oil-bottle-guide/", "사용 방식으로 추천받기")],
    [SRC_SPRAY, SRC_EASYSPRAY, SRC_LIVE])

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
    ("전동 그라인더에 무엇을 넣을 수 있나요?", "통후추와 히말라야 핑크솔트 같은 굵은 소금을 갈 수 있습니다. 깨는 날 사이에 낄 수 있어 넣지 말고 키텐실 세라믹 그라인더, 경성 치즈와 견과류는 치즈&견과류 전동 그라인더가 맞습니다.", "/grinder-guide/"),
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
    ('소금이 눅눅해져 잘 안 갈려요.', '습기를 먹은 소금은 뭉쳐서 잘 갈리지 않습니다. 잘 마른 굵은 소금을 쓰고, 싱크대 옆처럼 습한 곳은 피하세요. 쓰지 않을 때 하단 전용 커버를 씌우면 습기를 줄일 수 있습니다. 용기를 물로 씻었다면 완전히 말린 뒤 채우세요.', '/grinder-guide/electric/care/'),
    ('후추가 너무 굵게 나와요.', '본체 하단을 돌려 5단계 중 더 고운 쪽으로 맞추세요. 굵기는 내용물을 비운 상태에서 바꾸는 것이 안전합니다.', '/grinder-guide/electric/grind-size/'),
    ('전동 그라인더는 한 번에 많이 갈리나요?', '버튼을 누르는 동안 조금씩 갈려 나와 요리에 필요한 만큼 맞추기 좋은 방식입니다. 한 번에 많은 양이 필요한 재료는 따로 갈아 두는 편이 낫습니다.', '/grinder-guide/electric/'),
    ('치즈가 잘 갈리지 않고 걸려요.', '말랑하거나 끈적한 치즈는 날에 붙어 잘 갈리지 않습니다. 파르미지아노 레지아노·그라나파다노 같은 단단한 경성 치즈를 작게 잘라, 냉장고에서 꺼낸 차가운 상태로 가세요.', '/grinder-guide/cheese/'),
    ('후추 그라인더는 수동과 전동 중 무엇이 좋나요?', '요리 중 한 손으로 자주 갈면 전동형, 식탁에 두고 직접 돌려 쓰면 수동형이 맞습니다. 키텐실 충전식 전동 그라인더는 USB-C 충전에 5단계 굵기 조절이 되고, 시노글라스 스테인리스 그라인더는 레버로 굵기를 조절하는 수동형입니다. 깨까지 갈려면 세라믹 날 그라인더를 고르세요.', '/grinder-guide/'),
    ('전동 소금·후추 그라인더로 깨도 갈 수 있나요?', '권하지 않습니다. 전동 소금·후추 그라인더에 깨를 넣으면 날 사이에 깨가 낄 수 있습니다. 깨는 손으로 돌리는 키텐실 세라믹 그라인더로 갈고, 전동 깨 그라인더 90ml·40ml는 출시 예정입니다.', '/grinder-guide/sesame/'),
    ('전동 그라인더는 물로 씻어도 되나요?', '모터가 든 위쪽 본체는 물에 담그면 안 됩니다. 본체를 분리한 뒤 아래쪽 용기 부분만 물로 씻고, 완전히 말려서 다시 끼우세요.', "/grinder-guide/electric/care/"),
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
    ("product/big/20240206/730e4f45a7c769ce7c7b19ab3f1ab63b.jpg", "50% 50%", "시노글라스 소금 후추 그라인더", "수동 · 304 스테인리스·세라믹 연마심", [("cafe24", P18), ("naver", "https://brand.naver.com/kitensil/products/7368300462")]),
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
    ("/microwave-cooking-guide/frozen-rice/", "냉동밥 용기"),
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
    ('샌드위치 메이커에 속재료는 얼마나 넣나요?', '식빵 한 장에 재료를 올려 접는 크기라 속재료는 얇게 한두 가지가 알맞습니다. 너무 많이 넣으면 잘 닫히지 않습니다.', '/microwave-cooking-guide/sandwich-maker/'),
    ("얼린 밥을 용기째 전자레인지에 데워도 되나요?", "키텐실 스팀락 냉동밥 보관용기는 -20~120℃에서 쓸 수 있어 냉동실에서 꺼내 뚜껑의 스팀홀을 열고 바로 데우면 됩니다. 350ml로 밥 한 공기씩 소분하기 좋습니다.", "/microwave-cooking-guide/frozen-rice/"),
    ('샌드위치 메이커 색상은 무엇이 있나요?', '옐로우와 핑크 두 가지입니다.', "/microwave-cooking-guide/sandwich-maker/"),
    ('멀티 쿠커로 기름 없이 달걀 프라이가 되나요?', '논스틱 코팅이라 기름칠 없이 달걀을 넣고 돌려도 깨끗하게 떨어진다고 안내합니다. 레시피도 함께 들어 있어 처음 써도 따라 하기 쉽습니다.', "/microwave-cooking-guide/multi-cooker/"),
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
    ("product/big/20260411/4e370a98a91b3c94f66f69263700b2bc.jpg", "50% 50%", "키텐실 미니 샌드위치 메이커", "전자레인지 3분 그릴드 샌드위치", [("naver", NAVER_SW), ("coupang", COUPANG)]),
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

N_STEAM = "https://brand.naver.com/kitensil/products/12186290279"
SRC_STEAM = "키텐실 스팀락 냉동밥 보관용기 상품 상세와 제품 사양"
add("/microwave-cooking-guide/frozen-rice/",
    "냉동밥 보관용기 | 스팀락 350ml, 얼린 밥 전자레인지로 바로 | 키텐실",
    "밥을 소분해 얼렸다가 뚜껑째 전자레인지에 데우는 키텐실 스팀락 냉동밥 보관용기 350ml 10p. 스팀홀, -20~120℃ 내구성, BPA Free, 쌓아 보관하는 모듈형.",
    "냉동밥 보관용기 스팀락", "밥을 한 번에 지어 한 공기씩 얼려 두면 바쁜 날 전자레인지로 바로 데워 먹을 수 있습니다. 키텐실 스팀락은 뚜껑의 스팀홀로 수증기를 빼 주는 350ml 냉동밥 용기입니다.",
    table("스팀락 냉동밥 보관용기", ["항목", "내용"], [
        ["용량", "350ml (밥 한 공기 소분)"], ["구성", "10개"], ["크기", "지름 약 12cm"], ["재질", "PP"],
        ["사용 온도", "-20℃ ~ 120℃, 냉동실에서 꺼내 전자레인지까지"], ["안전", "BPA Free, 식약처 검사 통과 소재라고 안내"]], row_head=True)
    + '<h2>왜 냉동밥 용기를 따로 쓸까요?</h2><ul class="checks"><li>밥솥 보온을 오래 하면 밥맛이 떨어집니다. 갓 지은 밥을 소분해 얼리면 데웠을 때 맛이 더 낫습니다.</li><li>뚜껑의 스팀홀이 데울 때 수증기를 조절해 밥이 마르지 않게 돕습니다.</li><li>모양이 같아 냉동실에 차곡차곡 쌓을 수 있습니다.</li></ul>'
    + '<h2>이렇게 쓰세요</h2><ol><li>갓 지은 밥을 한 공기씩 담고 뚜껑을 닫아 냉동합니다.</li><li>먹을 때 뚜껑의 스팀홀을 열고 전자레인지에 데웁니다.</li><li>데운 뒤에는 뜨거우니 주방장갑을 끼고 꺼냅니다.</li></ol>'
    + '<h2>주의할 점</h2><ul class="checks"><li>완전 밀폐 용기가 아니라서 들고 다닐 때는 바닥이 아래, 뚜껑이 위로 가게 두세요.</li><li>처음 쓰기 전에 세척하고, 철수세미 같은 강한 연마제는 쓰지 마세요.</li><li>직화용으로 쓰지 말고 화기에 가까이 두지 마세요.</li></ul>'
    + prods([("upload/test/steamlock/img/01.jpg", "50% 16%", "키텐실 스팀락 냉동밥 보관용기 10p", "350ml × 10 · 스팀홀 · -20~120℃", [("naver", N_STEAM)])]),
    [("/microwave-cooking-guide/single-household/", "1인 가구·자취 조리"), ("/microwave-cooking-guide/multi-cooker/", "멀티 쿠커로 밥 짓기"), ("/microwave-cooking-guide/", "내게 맞는 조리도구 추천받기")],
    [SRC_STEAM], section="microwave", faq_src=FAQ_MW, label="냉동밥 용기")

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
    v += '<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
    v += '<link rel="alternate" type="application/rss+xml" title="키텐실 주방 가이드" href="https://guide.kitensil.co.kr/rss.xml">\n'
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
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


# ---------------------------------------------------------------- 와인 가이드
W_IMG = "https://ecimg.cafe24img.com/pg290b06376675042/kitensil/web/product/big/"
IMG_WINE = W_IMG + "20231204/286de67c6990029c61918443cf6a7d80.jpg"
P22 = "https://kitensil.co.kr/product/detail.html?product_no=22"
P23 = "https://kitensil.co.kr/product/detail.html?product_no=23"
P24 = "https://kitensil.co.kr/product/detail.html?product_no=24"
P28 = "https://kitensil.co.kr/product/detail.html?product_no=28"
P86 = "https://kitensil.co.kr/product/detail.html?product_no=86"
P88 = "https://kitensil.co.kr/product/detail.html?product_no=88"
P89 = "https://kitensil.co.kr/product/detail.html?product_no=89"
NAVER_OPENER = "https://brand.naver.com/kitensil/products/6156282067"
NAVER_STOPPER = "https://brand.naver.com/kitensil/products/6506111627"
NAVER_GLASS = "https://brand.naver.com/kitensil/products/9564805912"
CP_GLASS = "https://www.coupang.com/vp/products/9181347449?vendorItemId=94045210982"
CP_STOPPER4 = "https://www.coupang.com/vp/products/9618173370?vendorItemId=91586783505"
CP_STOPPER = "https://www.coupang.com/vp/products/9775361491?vendorItemId=96180083613"
CP_OPENER_BK = "https://www.coupang.com/vp/products/8883318543?vendorItemId=94012079697"
NAVER_STOPPER4 = "https://brand.naver.com/kitensil/products/6506223555"
NAVER_RACK = "https://brand.naver.com/kitensil/products/8288821244"
SRC_W_OPEN = "키텐실 전동 와인 오프너 상품 상세"
SRC_W_STOP = "키텐실 원형 와인 스토퍼 상품 상세"
SRC_W_SET = "키텐실 진공 와인 스토퍼 세트 상품 상세"
SRC_W_GLASS = "키텐실 클레어 와인잔 상품 상세"
SRC_W_RACK = "키텐실 와인렉(텀블러 정리대) 상품 상세"
SRC_W_GIFT = "키텐실 비기너 와인 선물세트 상품 상세"

WINE_TABS = [
    ("/wine-guide/", "추천받기"),
    ("/wine-guide/opener/", "와인 오프너"),
    ("/wine-guide/stopper/", "와인 스토퍼"),
    ("/wine-guide/leftover-wine/", "남은 와인 보관"),
    ("/wine-guide/glass/", "와인잔"),
    ("/wine-guide/rack/", "와인렉"),
    ("/wine-guide/gift-set/", "와인 선물세트"),
    ("/wine-guide/faq/", "자주 묻는 질문"),
]
W = "/wine-guide/"
FAQ_W = [
    ("전동 와인오프너로 와인을 따는 데 얼마나 걸리나요?", "키텐실 전동 와인 오프너는 상품 안내 기준 와인 한 병을 약 6초에 엽니다. 버튼 하나로 코르크를 빼기 때문에 힘이 들지 않습니다.", W + "opener/"),
    ("전동 와인오프너는 어떻게 쓰나요?", "호일 커터로 병 입구의 호일을 자르고, 오프너를 병과 일직선으로 세워 아래 버튼을 3~4초 누릅니다. 코르크가 올라오면 오프너를 빼고 위 버튼을 1~2초 눌러 코르크를 분리합니다.", W + "opener/"),
    ("전동 와인오프너에는 어떤 건전지가 들어가나요?", "AA 알카라인 건전지 4개가 들어갑니다. 건전지는 포함되어 있지 않습니다.", W + "opener/"),
    ("일반형과 고급형 와인오프너는 무엇이 다른가요?", "일반형은 블랙(지름 48mm, 높이 228mm), 고급형은 스테인리스(지름 46.5mm, 높이 224mm)이며 고급형에만 투명 커버 안쪽이 빛나는 LED 블루 조명이 있습니다.", W + "opener/"),
    ("와인 호일은 어떻게 벗기나요?", "오프너에 호일 커터가 들어 있습니다. 병 위에 호일 커터를 끼우고 좌우로 돌리면 호일이 잘립니다.", W + "opener/"),
    ("전동 와인오프너 쓸 때 주의할 점은?", "작동 중에는 스크류를 만지지 말고, 스크류가 코르크에 STOP 표시까지만 들어가도록 씁니다. 물이나 액체가 들어가지 않게 하고 무리하게 연속 사용하지 않습니다.", W + "opener/"),
    ("남은 와인은 며칠 동안 보관할 수 있나요?", "키텐실 진공 와인 스토퍼 세트는 최대 7일 보관을 권장합니다. 기온과 보관 상태에 따라 달라질 수 있으니 낮은 온도에 두는 것이 좋습니다.", W + "leftover-wine/"),
    ("와인 스토퍼는 왜 진공으로 만드나요?", "와인은 공기와 만나면 산화가 시작되어 맛과 향이 달라집니다. 진공 스토퍼는 병 안에 남은 공기를 빼서 와인과 공기의 접촉을 줄여 줍니다.", W + "stopper/"),
    ("원형 와인 스토퍼와 진공 스토퍼 세트는 무엇이 다른가요?", "원형 스토퍼는 병에 꽂고 윗부분을 눌러 공기를 빼는 1개짜리 마개(블랙·실버)입니다. 진공 스토퍼 세트는 진공 펌프 1개와 스토퍼 4개로 여러 병을 동시에 보관할 때 좋습니다.", W + "stopper/"),
    ("스파클링 와인이나 샴페인에도 진공 스토퍼를 쓸 수 있나요?", "진공 스토퍼 세트는 스파클링 와인 보관에 맞지 않습니다. 병 안의 탄산 압력 때문에 탄산이 밖으로 새어 나옵니다.", W + "leftover-wine/"),
    ("와인을 언제 열었는지 어떻게 기억하나요?", "키텐실 와인 스토퍼에는 날짜 기록 다이얼이 있어, 돌려서 와인을 연 날짜를 표시해 둘 수 있습니다.", W + "stopper/"),
    ("진공 펌프는 몇 번 눌러야 하나요?", "펌프 손잡이를 위로 당겼다 내리기를 10~15회 정도 합니다. 당길 때 저항이 커지고 손잡이가 빠르게 제자리로 돌아오면 진공이 된 것입니다.", W + "stopper/"),
    ("진공 스토퍼는 어떻게 다시 여나요?", "진공 스토퍼 세트는 스토퍼 윗부분의 플라스틱 팁을 옆으로 살짝 밀면 공기가 들어가 쉽게 빠집니다. 원형 스토퍼는 좌우로 움직이며 위로 당기면 됩니다.", W + "stopper/"),
    ("와인 스토퍼는 어떻게 세척하나요?", "원형 스토퍼는 40도 미만 따뜻한 물에 5분쯤 담가 물속에서 여러 번 펌핑하고, 물을 갈아 두 번 반복한 뒤 물기를 빼고 거꾸로 세워 말립니다.", W + "stopper/"),
    ("클레어 와인잔 크기는 어떻게 되나요?", "350ml 와인잔은 밑면 지름 7.5cm, 높이 21.5cm입니다. 납을 쓰지 않은 무연(Lead free) 유리로 만들었습니다.", W + "glass/"),
    ("와인렉은 몇 병까지 놓을 수 있나요?", "키텐실 와인렉은 2구(21 × 20 × 10cm)와 3구(21 × 28.5 × 10cm)가 있고, 여러 개를 쌓아서 쓸 수 있습니다. 텀블러와 물병, 캔 정리에도 씁니다.", W + "rack/"),
    ("와인 입문자에게 줄 선물로 무엇이 좋을까요?", "키텐실 비기너 와인 선물세트는 전동 와인 오프너, 와인 스토퍼, 와인잔이 한 상자에 들어 있어 와인을 처음 즐기는 분께 바로 쓸 수 있는 구성입니다.", W + "gift-set/"),
    ("비기너 선물세트 베이직과 스탠다드는 무엇이 다른가요?", "베이직은 전동 와인 오프너(블랙), 원형 스토퍼, 와인잔 460ml 2개입니다. 스탠다드는 전동 와인 오프너(블랙), 일자형 스토퍼, 와인잔 460ml 4개입니다.", W + "gift-set/"),
    ('와인 스토퍼는 어떤 걸 사야 하나요?', '레드·화이트 와인은 공기를 빼는 진공 스토퍼가 기본입니다. 여러 병을 열어 두면 펌프와 스토퍼 4개가 든 진공 스토퍼 세트, 간단히 쓰려면 눌러서 공기를 빼는 원형 스토퍼가 맞습니다. 스파클링 와인은 탄산이 빠지므로 클립형 전용 마개를 쓰세요.', '/wine-guide/stopper/'),
]

WINE_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 와인 가이드</p>
  <h1>와인용품 고르는 법</h1>
  <p class="lead">따는 것부터 남은 와인 보관, 잔과 정리, 선물까지. 지금 필요한 것을 고르면 맞는 와인용품을 알려드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_WINE}" alt="키텐실 클레어 와인잔과 전동 와인 오프너, 와인 스토퍼" width="1000" height="1000" fetchpriority="high">
      <span class="tag">오프너 · 스토퍼 · 와인잔 · 와인렉</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 와인용품 찾기</h2>
      <p class="finder-intro">질문 한두 개에 답하면 맞는 상품과 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="open,basic">코르크 따기 힘들어요</button></li>
          <li><button type="button" data-tree-preset="keep,many">남은 와인 보관</button></li>
          <li><button type="button" data-tree-preset="gift,two">와인 입문 선물</button></li>
          <li><button type="button" data-tree-preset="gift,party">집들이 선물</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>와인 한 병, 이 순서로 생각하세요</h2>
  <ol class="steps3">
    <li><b>열기</b><span>버튼 하나로 약 6초, 전동 와인 오프너와 호일 커터</span></li>
    <li><b>마시기</b><span>향을 모아 주는 얇은 무연 유리 와인잔</span></li>
    <li><b>남으면 보관</b><span>공기를 빼는 진공 스토퍼, 연 날짜까지 기록</span></li>
  </ol>
  <p class="note">병이 여러 개라면 쌓아 쓰는 와인렉으로 냉장고·수납장을 정리하고, 선물이라면 세 가지를 한 상자에 담은 비기너 세트가 있습니다.</p>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>종류별로 알아보기</h2>
  <ul class="topics">
    <li><a href="/wine-guide/opener/"><b>전동 와인 오프너</b><span>약 6초 오픈, 호일 커터 내장, 일반형·고급형</span><em>자세히 보기 →</em></a></li>
    <li><a href="/wine-guide/stopper/"><b>와인 스토퍼</b><span>원형 진공 마개와 펌프 세트, 날짜 기록</span><em>자세히 보기 →</em></a></li>
    <li><a href="/wine-guide/leftover-wine/"><b>남은 와인 보관법</b><span>며칠까지, 어디에, 스파클링은 어떻게</span><em>자세히 보기 →</em></a></li>
    <li><a href="/wine-guide/glass/"><b>와인잔</b><span>클레어 무연 유리 와인잔 350ml</span><em>자세히 보기 →</em></a></li>
    <li><a href="/wine-guide/rack/"><b>와인렉</b><span>2구·3구, 쌓아서 냉장고·수납장 정리</span><em>자세히 보기 →</em></a></li>
    <li><a href="/wine-guide/gift-set/"><b>와인 선물세트</b><span>오프너·스토퍼·와인잔 비기너 세트</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_W[:5])}
  </div>
  <a class="more" href="/wine-guide/faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  {prods([
    ("product/big/20230407/76af42b8219b0ab80b4ffdeb9b5d93e0.jpg", "50% 50%", "키텐실 전동 와인 오프너", "약 6초 오픈 · 호일 커터 · 일반형·고급형", [("coupang", CP_OPENER_BK), ("naver", NAVER_OPENER), ("cafe24", P22)]),
    ("product/big/20230407/ddeaa24a8b6c5f0bd674366c7c94d7ad.jpg", "50% 50%", "키텐실 원형 와인 스토퍼", "눌러서 진공 · 날짜 다이얼 · 블랙·실버", [("coupang", CP_STOPPER), ("naver", NAVER_STOPPER), ("cafe24", P23)]),
    ("product/big/20230407/02955f0606e86ad6f6346e6bc2776510.jpg", "50% 50%", "키텐실 진공 와인 스토퍼 세트", "진공 펌프 1 + 스토퍼 4 · 날짜 표시", [("coupang", CP_STOPPER4), ("naver", NAVER_STOPPER4), ("cafe24", P24)]),
    ("product/big/20231204/286de67c6990029c61918443cf6a7d80.jpg", "50% 50%", "키텐실 클레어 와인잔 2P", "350ml · 무연 유리", [("coupang", CP_GLASS), ("naver", NAVER_GLASS), ("cafe24", P86)]),
    ("product/big/20230407/721e5528c53c10c3037d17ebf843b684.jpg", "50% 50%", "키텐실 와인렉", "2구·3구 · 쌓아서 정리", [("cafe24", P28), ("naver", NAVER_RACK)]),
    ("product/big/20231207/ece25bbfa5941f36360f57bb7f04593f.png", "50% 50%", "키텐실 비기너 와인 선물세트", "오프너 · 스토퍼 · 와인잔 베이직/스탠다드", [("cafe24", P88)]),
  ])}
</div></section>
'''

add("/wine-guide/opener/",
    "전동 와인오프너 사용법·고르는 법 | 약 6초, 호일 커터 내장 | 키텐실",
    "버튼 하나로 약 6초에 코르크를 빼는 키텐실 전동 와인 오프너. 일반형(블랙)과 고급형(스테인리스·LED) 차이, 사용법, 건전지, 주의사항.",
    "전동 와인 오프너", "키텐실 전동 와인 오프너는 버튼 하나로 와인 한 병을 약 6초에 여는 무선 오프너입니다. 호일 커터가 들어 있고, AA 건전지 4개로 작동합니다.",
    table("일반형과 고급형", ["", "일반형", "고급형"], [
        ["색상·소재", "블랙", "스테인리스(실버)"],
        ["크기", "지름 48mm · 높이 228mm", "지름 46.5mm · 높이 224mm"],
        ["LED 블루 조명", "없음", "있음 (투명 커버 안쪽이 빛남)"],
        ["공통", "호일 커터 내장 · AA 알카라인 건전지 4개(미포함) · 블랙 도금 스크류 · 분리되는 투명 바닥 덮개", "같음"]], row_head=True)
    + '<h2>사용하는 순서</h2><ol><li>호일 커터를 병 위에 끼우고 좌우로 돌려 호일을 자릅니다.</li><li>호일을 벗겨 코르크가 완전히 보이게 합니다.</li><li>와인병을 한 손으로 잡고 오프너와 병이 일직선이 되도록 세웁니다.</li><li>병 입구에 스크류를 맞추고 아래 버튼을 3~4초 누릅니다.</li><li>코르크가 올라와 병에서 빠지면 오프너를 병에서 뗍니다.</li><li>위 버튼을 1~2초 누르면 코르크가 스크류에서 빠집니다.</li></ol>'
    + '<h2>이런 분께 맞아요</h2><ul class="checks"><li>코르크 따는 게 번번이 어렵거나 코르크가 부서진 적이 있을 때</li><li>손목에 힘을 주기 불편할 때</li><li>집들이·홈파티에서 여러 병을 열 때</li><li>와인을 좋아하는 분께 실용적인 선물을 하고 싶을 때</li></ul>'
    + '<h2>사용할 때 주의할 점</h2><ul class="checks"><li>작동 중에는 스크류를 만지지 않습니다.</li><li>스크류가 코르크에 STOP 표시까지만 들어가도록 씁니다.</li><li>본체에 물이나 액체가 들어가지 않게 하고, 분해하거나 개조하지 않습니다.</li><li>가정용 제품이니 무리한 연속 사용은 피합니다.</li></ul>'
    + '<p>상품 안내에는 KC·CE·RoHS 인증을 받은 제품으로 적혀 있습니다.</p>'
    + prods([("product/big/20230407/76af42b8219b0ab80b4ffdeb9b5d93e0.jpg", "50% 50%", "키텐실 전동 와인 오프너", "약 6초 오픈 · 호일 커터 · 일반형·고급형", [("coupang", CP_OPENER_BK), ("naver", NAVER_OPENER), ("cafe24", P22)])]),
    [("/wine-guide/stopper/", "남은 와인은 스토퍼로"), ("/wine-guide/gift-set/", "오프너가 든 선물세트"), ("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_OPEN], section="wine", faq_src=FAQ_W, label="전동 와인 오프너")

add("/wine-guide/stopper/",
    "진공 와인 스토퍼 고르는 법 | 원형 마개 vs 펌프 세트 | 키텐실",
    "남은 와인의 공기를 빼서 보관하는 키텐실 진공 와인 스토퍼. 원형 스토퍼(블랙·실버)와 진공 펌프+스토퍼 4개 세트 비교, 사용법, 날짜 기록, 세척.",
    "와인 스토퍼", "와인 스토퍼는 마시고 남은 와인병의 공기를 빼서 막아 두는 마개입니다. 한 병씩이면 원형 스토퍼, 여러 병이면 진공 펌프와 스토퍼 4개가 든 세트가 맞습니다.",
    table("원형 스토퍼와 진공 스토퍼 세트", ["", "원형 와인 스토퍼", "진공 와인 스토퍼 세트"], [
        ["구성", "스토퍼 1개", "진공 펌프 1개 + 스토퍼 4개"],
        ["공기 빼는 법", "스토퍼 윗부분을 여러 번 눌러 펌핑", "스토퍼 위에 펌프를 맞추고 10~15회 펌핑"],
        ["날짜 기록", "윗부분 다이얼을 돌려 표시", "스토퍼 옆면 링을 돌려 표시"],
        ["색상·소재", "블랙(ABS·실리콘, 48g) · 실버(스테인리스·실리콘, 80g)", "ABS·실리콘·PC"],
        ["크기", "길이 70mm · 지름 47mm", "펌프 지름 4cm · 높이 12.5cm, 스토퍼 높이 3.5cm"],
        ["이런 분께", "한 병씩 마시는 분, 식탁에 두기 좋은 디자인", "여러 와인을 함께 열어 두는 분"]], row_head=True)
    + '<h2>원형 스토퍼 쓰는 법</h2><ol><li>와인병 입구에 스토퍼를 끼웁니다.</li><li>다이얼 숫자를 돌려 보관 시작 날짜를 표시합니다.</li><li>스토퍼 윗부분을 여러 번 눌러 공기를 빼냅니다.</li><li>다시 열 때는 스토퍼를 좌우로 움직이며 위로 당깁니다.</li></ol>'
    + '<h2>진공 스토퍼 세트 쓰는 법</h2><ol><li>와인병 입구에 실리콘 스토퍼를 끼웁니다.</li><li>스토퍼 위에 진공 펌프를 맞추고 살짝 눌러 줍니다.</li><li>펌프 손잡이를 위로 당겼다 내리기를 10~15회 합니다. 당길 때 저항이 커지고 손잡이가 빠르게 돌아오면 진공이 된 것입니다.</li><li>스토퍼 옆면 링을 돌려 보관 시작 날짜를 표시합니다.</li><li>다시 열 때는 스토퍼 윗부분의 플라스틱 팁을 옆으로 살짝 밀어 공기를 넣은 뒤 당겨 뺍니다.</li></ol>'
    + '<h2>세척과 건조</h2><ol><li>약 40도 미만의 따뜻한 물에 잠길 정도로 5분쯤 담가 둡니다.</li><li>물속에서 펌핑을 여러 번 합니다.</li><li>물을 두세 번 갈아 주며 반복합니다.</li><li>물에서 꺼내 물기를 털고, 펌핑을 몇 번 해서 안쪽 물기를 빼냅니다.</li><li>바람이 잘 통하는 곳에 거꾸로 세워 완전히 말립니다.</li></ol><p class="note">원형 스토퍼 세척 안내 기준입니다.</p>'
    + prods([("product/big/20230407/ddeaa24a8b6c5f0bd674366c7c94d7ad.jpg", "50% 50%", "키텐실 원형 와인 스토퍼", "눌러서 진공 · 날짜 다이얼 · 블랙·실버", [("coupang", CP_STOPPER), ("naver", NAVER_STOPPER), ("cafe24", P23)]), ("product/big/20230407/02955f0606e86ad6f6346e6bc2776510.jpg", "50% 50%", "키텐실 진공 와인 스토퍼 세트", "진공 펌프 1 + 스토퍼 4 · 날짜 표시", [("coupang", CP_STOPPER4), ("naver", NAVER_STOPPER4), ("cafe24", P24)])]),
    [("/wine-guide/leftover-wine/", "남은 와인 보관법"), ("/wine-guide/opener/", "전동 와인 오프너"), ("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_STOP, SRC_W_SET], section="wine", faq_src=FAQ_W, label="와인 스토퍼")

add("/wine-guide/leftover-wine/",
    "남은 와인 보관법: 며칠까지, 어떻게 막아 둘까 | 키텐실",
    "마시고 남은 와인은 공기를 빼고 막아 낮은 온도에. 진공 스토퍼로 보관하는 순서, 권장 보관 기간(최대 7일), 스파클링 와인 주의점.",
    "남은 와인 보관법", "남은 와인은 병 안의 공기를 빼서 막고 낮은 온도에 두면 맛 변화를 줄일 수 있습니다. 키텐실 진공 와인 스토퍼 세트는 최대 7일 보관을 권장합니다.",
    '<h2>왜 남은 와인은 맛이 변할까요?</h2><p>와인은 공기와 만나면서 산화가 시작되고, 시간이 지날수록 맛과 향을 잃어 갑니다. 그래서 다 마시지 못한 와인은 공기와 닿는 것을 최대한 줄이는 것이 핵심입니다.</p>'
    + '<h2>이렇게 보관하세요</h2><ol><li>마신 뒤 바로 진공 스토퍼로 막습니다.</li><li>펌핑해서 병 안에 남은 공기를 빼냅니다.</li><li>날짜 다이얼이나 링으로 연 날짜를 표시해 둡니다.</li><li>낮은 온도에 보관하고, 가능한 빨리 마십니다.</li></ol>'
    + table("보관할 때 알아 둘 것", ["항목", "내용"], [
        ["권장 보관 기간", "최대 7일 (진공 스토퍼 세트 안내 기준, 기온·보관 상태에 따라 달라짐)"],
        ["보관 장소", "낮은 온도에 보관하면 변질을 줄일 수 있음"],
        ["스파클링 와인", "진공 스토퍼 세트는 맞지 않음 · 탄산 압력으로 탄산이 새어 나옴"],
        ["연 날짜", "스토퍼의 날짜 기록 기능으로 표시"]], row_head=True)
    + '<p class="note">보관 기간은 와인 종류와 상태에 따라 다릅니다. 맛과 향이 달라졌다면 무리해서 드시지 마세요.</p>',
    [("/wine-guide/stopper/", "와인 스토퍼 고르기"), ("/wine-guide/rack/", "와인병 정리하기"), ("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_SET, SRC_W_STOP], section="wine", faq_src=FAQ_W, label="남은 와인 보관")

add("/wine-guide/glass/",
    "와인잔 고르는 법 | 클레어 무연 유리 와인잔 350ml | 키텐실",
    "얇은 입술 닿는 부분, 길고 얇은 손잡이, 무연(Lead free) 유리의 투명도. 키텐실 클레어 와인잔 350ml 2P 크기와 특징.",
    "와인잔", "키텐실 클레어 와인잔은 납을 쓰지 않은 무연 유리로 만든 350ml 와인잔입니다. 입에 닿는 부분이 얇고 손잡이가 길어 와인의 색과 향을 즐기기 좋습니다.",
    table("클레어 와인잔", ["항목", "내용"], [
        ["용량", "350ml · 2개입"], ["크기", "밑면 지름 7.5cm · 높이 21.5cm"], ["재질", "유리 (무연, Lead free)"], ["제조국", "중국"]], row_head=True)
    + '<h2>이런 점을 보고 골랐어요</h2><ul class="checks"><li><b>입에 닿는 부분</b>: 얇게 마감해 입술에 부드럽게 닿습니다.</li><li><b>손잡이</b>: 얇고 긴 손잡이라 손의 온기가 와인에 덜 전해집니다.</li><li><b>투명도와 광택</b>: 와인 색을 또렷하게 볼 수 있습니다.</li><li><b>볼 모양</b>: 위로 갈수록 좁아지는 모양으로 향을 모아 줍니다.</li><li><b>맑은 소리</b>: 잔을 부딪칠 때 맑게 울립니다.</li></ul>'
    + '<p class="note">유리 제품은 택배를 받으면 바로 파손 여부를 확인해 주세요.</p>'
    + prods([("product/big/20231204/286de67c6990029c61918443cf6a7d80.jpg", "50% 50%", "키텐실 클레어 와인잔 2P", "350ml · 무연 유리", [("coupang", CP_GLASS), ("naver", NAVER_GLASS), ("cafe24", P86)])]),
    [("/wine-guide/gift-set/", "와인잔이 든 선물세트"), ("/wine-guide/opener/", "전동 와인 오프너")],
    [SRC_W_GLASS], section="wine", faq_src=FAQ_W, label="와인잔")

add("/wine-guide/rack/",
    "와인렉·와인 거치대 | 2구·3구 쌓아서 냉장고 정리 | 키텐실",
    "냉장고, 수납장 하부장, 팬트리에 와인병을 눕혀 정리하는 투명 와인렉. 2구 21×20×10cm, 3구 21×28.5×10cm, 쌓아서 사용, 텀블러·물병 정리도.",
    "와인렉", "키텐실 와인렉은 와인병을 눕혀 보관하는 투명 거치대입니다. 2구와 3구가 있고 여러 개를 쌓아 쓸 수 있어, 냉장고와 수납장 정리에도 씁니다.",
    table("크기", ["구성", "크기"], [["2구", "21 × 20 × 10cm"], ["3구", "21 × 28.5 × 10cm"]], row_head=True)
    + '<h2>어디에 쓰나요?</h2><ul class="checks"><li>냉장고 안 와인·음료병을 눕혀 칸칸이 정리</li><li>주방 수납장 하부장, 팬트리, 홈바 진열</li><li>텀블러와 물병, 캔 음료 정리</li></ul>'
    + '<h2>고를 때 볼 것</h2><ul class="checks"><li><b>공간 폭</b>: 넣을 곳의 폭에 맞춰 2구(20cm)와 3구(28.5cm) 중 고릅니다.</li><li><b>높이</b>: 한 단 높이가 10cm라 쌓을수록 칸이 늘어납니다.</li><li><b>투명한 디자인</b>: 안에 든 병이 잘 보여 꺼내기 쉽습니다.</li></ul>',
    [("/wine-guide/leftover-wine/", "남은 와인 보관법"), ("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_RACK], section="wine", faq_src=FAQ_W, label="와인렉")

add("/wine-guide/gift-set/",
    "와인 선물세트 추천 | 전동 오프너·스토퍼·와인잔 비기너 세트 | 키텐실",
    "와인 입문자·집들이 선물로 좋은 키텐실 비기너 와인 선물세트. 베이직(오프너+원형 스토퍼+와인잔 2개)과 스탠다드(오프너+일자형 스토퍼+와인잔 4개) 구성 비교.",
    "와인 선물세트", "키텐실 비기너 와인 선물세트는 전동 와인 오프너, 와인 스토퍼, 와인잔을 한 상자에 담아 받는 날부터 바로 쓸 수 있는 구성입니다. 둘이 마시면 베이직, 여럿이면 스탠다드가 맞습니다.",
    table("베이직과 스탠다드", ["", "베이직", "스탠다드"], [
        ["전동 와인 오프너", "블랙 1개", "블랙 1개"],
        ["와인 스토퍼", "원형 스토퍼", "일자형 스토퍼"],
        ["와인잔", "460ml 2개", "460ml 4개 (2P × 2)"],
        ["이런 선물에", "커플·신혼부부, 와인을 처음 즐기는 분", "집들이·홈파티, 가족"]], row_head=True)
    + '<h2>왜 세트로 주면 좋을까요?</h2><ul class="checks"><li>와인을 처음 즐기는 분은 오프너, 마개, 잔이 한 번에 필요합니다.</li><li>남은 와인을 막아 둘 스토퍼까지 들어 있어 한 병을 나눠 마시기 좋습니다.</li></ul>'
    + '<p>구성품 하나하나는 <a href="/wine-guide/opener/">전동 와인 오프너</a>, <a href="/wine-guide/stopper/">와인 스토퍼</a>, <a href="/wine-guide/glass/">와인잔</a> 안내에서 자세히 볼 수 있습니다.</p>'
    + prods([
        ("product/big/20231207/ece25bbfa5941f36360f57bb7f04593f.png", "50% 50%", "비기너 와인 선물세트 베이직", "오프너 + 원형 스토퍼 + 와인잔 2개", [("cafe24", P88)]),
        ("product/big/20231207/94c00491d2f62eb61f58bdcf0ae4cae5.png", "50% 50%", "비기너 와인 선물세트 스탠다드", "오프너 + 일자형 스토퍼 + 와인잔 4개", [("cafe24", P89)])]),
    [("/wine-guide/opener/", "전동 와인 오프너"), ("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_GIFT], section="wine", faq_src=FAQ_W, label="와인 선물세트")

add("/wine-guide/faq/",
    "와인용품 자주 묻는 질문 | 와인 오프너·스토퍼·와인잔 | 키텐실",
    "전동 와인오프너 사용법과 건전지, 남은 와인 보관 기간, 진공 스토퍼 사용법과 세척, 와인잔·와인렉 크기, 선물세트 구성까지.",
    "와인용품 자주 묻는 질문", "와인용품을 고르고 쓸 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_W),
    [("/wine-guide/", "내게 맞는 와인용품 추천받기")],
    [SRC_W_OPEN, SRC_W_STOP, SRC_W_SET, SRC_W_GLASS, SRC_W_RACK, SRC_W_GIFT], faq_urls=[u for _, _, u in FAQ_W], section="wine", faq_src=FAQ_W)


# ---------------------------------------------------------------- 양념통·보관용기 가이드
S = "/spice-jar-guide/"
CF = "https://kitensil.co.kr/product/detail.html?product_no="
P95, P141, P134, P20, P17, P111, P107, P106, P108, P103, P100 = (CF + str(n) for n in (95, 141, 134, 20, 17, 111, 107, 106, 108, 103, 100))
N_RICE = "https://brand.naver.com/kitensil/products/9737628468"
NB = "https://brand.naver.com/kitensil/products/"
N_FLIP, N_CLING, N_BE, N_TRI, N_SHAKE, N_AIR, N_CAMP = (NB + i for i in ("9904801898", "12369470133", "11750961605", "7532871319", "7119088841", "9687514739", "10956849539"))
IMG_SPICE = W_IMG + "20250918/f9a49247bf8aecade00ec6ee6f8ad9cd.jpg"
SRC_S_FLIP = "키텐실 시노글라스 플립 글라썸 양념통 350ml 상품 상세"
SRC_S_CLING = "키텐실 클링팟 양념통 세트 상품 상세"
SRC_S_BE = "키텐실 블랙엣지 내열유리 양념통 상품 상세"
SRC_S_TRI = "키텐실 트라이탄·유리 양념통 상품 상세"
SRC_S_SHAKE = "시노글라스 원터치 양념병 2p 상품 상세"
SRC_S_AIR = "키텐실 블랙엣지 에어아웃 글래스 상품 상세"
SRC_S_RICE = "키텐실 블랙엣지 내열유리 쌀통 1100ml 상품 상세와 제품 사양"
SRC_S_TOWER = "키텐실 사각·원형 보관용기 세트 상품 상세"
SRC_S_MAG = "키텐실 마그넷 양념통 6P 세트 상품 상세"
SRC_S_CAMP = "키텐실 캠핑 양념병 가방 상품 상세"

SPICE_TABS = [
    (S, "추천받기"),
    (S + "one-touch/", "원터치 양념통"),
    (S + "shelf-set/", "선반 세트·정리"),
    (S + "heat-resistant-glass/", "내열유리 양념통"),
    (S + "basic/", "기본 양념병"),
    (S + "canister/", "쌀통·원두 보관용기"),
    (S + "sauce-bottle/", "소스통"),
    (S + "mini/", "미니 양념병"),
    (S + "camping/", "캠핑 양념통"),
    (S + "faq/", "자주 묻는 질문"),
]
FAQ_S = [
    ("양념통은 유리와 플라스틱 중 무엇이 좋나요?", "유리는 냄새와 색이 잘 배지 않고 열탕 소독을 할 수 있습니다. 내열유리는 온도 변화에 강해 식기세척기·전자레인지에도 씁니다. 트라이탄·AS 같은 투명 플라스틱은 가볍고 잘 깨지지 않아 자주 들고 쓰기 편합니다.", S),
    ("한 손으로 열 수 있는 양념통이 있나요?", "키텐실 시노글라스 플립 양념통은 손잡이를 터치하면 뚜껑이 250도 열리고, 클링팟 양념통은 손잡이를 잡는 것과 거의 동시에 뚜껑이 90도 열립니다. 요리하면서 다른 손에 스푼을 든 채로 쓸 수 있습니다.", S + "one-touch/"),
    ("플립 양념통 크기와 용량은 어떻게 되나요?", "350ml이며 지름 85mm, 높이 108mm(뚜껑 포함), 손잡이까지 가로 128mm, 입구 안지름 60mm입니다. 큰 스푼도 들어가는 넓은 입구입니다.", S + "one-touch/"),
    ("플립 양념통 색상은 몇 가지인가요?", "화이트, 핑크, 옐로우, 그린 4가지입니다. 색을 다르게 고르면 소금·설탕·고춧가루를 한눈에 구분할 수 있습니다.", S + "one-touch/"),
    ("양념통에 스푼이 들어 있나요?", "플립 양념통에는 전용 스푼, 클링팟 양념통에는 5ml(1작은술) 계량 스푼과 스크래퍼 겸 스푼 거치대, 블랙엣지 내열유리 양념통에는 스테인리스 304 스푼이 들어 있습니다.", S),
    ("유리 양념통을 식기세척기에 넣어도 되나요?", "시노글라스 유리 양념통은 70도 이하에서 식기세척기를 쓸 수 있고, 블랙엣지 내열유리 양념통의 유리 용기도 식기세척기에 넣을 수 있습니다. 세척 후에는 물기를 닦아 바람이 잘 통하는 곳에서 말립니다.", S + "one-touch/"),
    ("유리 양념통을 냉동실이나 전자레인지에 넣어도 되나요?", "시노글라스 플립 양념통 유리병은 냉동 보관과 전자레인지 사용이 안 됩니다. 블랙엣지 내열유리 양념통의 유리 용기는 영하 20도~120도에서 쓸 수 있고 전자레인지는 3분 이내로 안내합니다.", S + "heat-resistant-glass/"),
    ("양념통 선반 세트는 어떻게 구성되어 있나요?", "키텐실 클링팟 양념통 세트는 380ml 양념통 4개와 전용 2단 철제 선반입니다. 양념통 하나는 5.9 × 14.9 × 10cm, 선반은 14.5 × 11.5 × 18.5cm입니다.", S + "shelf-set/"),
    ("클링팟 양념통은 어떤 소재인가요?", "양념통은 AS·PP와 실리콘, 선반은 철제·ABS입니다. AS는 유리처럼 투명하면서 가볍고 쉽게 깨지지 않으며, 착색과 변색에 강하다고 안내합니다.", S + "shelf-set/"),
    ("양념이 굳거나 눅눅해지지 않게 하려면?", "뚜껑이 꼭 닫히는 밀폐 양념통에 담아 습기를 막는 것이 좋습니다. 클링팟은 뚜껑에 실리콘 실링이 있고, 플립 양념통은 실리콘링으로 밀폐됩니다.", S + "shelf-set/"),
    ("입구가 넓은 양념통이 있나요?", "블랙엣지 내열유리 양념통은 입구가 6.3cm, 플립 양념통은 입구 안지름이 60mm라 큰 스푼으로 덜거나 내용물을 채우기 편합니다.", S + "heat-resistant-glass/"),
    ("양념통에 붙일 이름 스티커가 있나요?", "블랙엣지 내열유리 양념통은 양념 이름이 적힌 방수 스티커 세트가 함께 들어 있습니다.", S + "heat-resistant-glass/"),
    ("소금·후추를 뿌려 쓰는 작은 양념병이 있나요?", "시노글라스 원터치 양념병 2p는 유리로 된 80ml 양념병으로, 원터치로 열어 톡톡 뿌려 쓸 수 있고 바닥에 미끄럼 방지 엠보 처리가 되어 있습니다.", S + "basic/"),
    ("트라이탄 양념통은 어떤 용량이 있나요?", "키텐실 양념통은 트라이탄 200·350·500ml와 유리 170·270ml가 있고, 뚜껑은 블랙과 화이트 중에 고릅니다.", S + "basic/"),
    ("원두를 진공으로 보관하는 용기가 있나요?", "키텐실 블랙엣지 에어아웃 글래스는 내용물을 넣고 에어홀을 연 뒤 진공캡을 누르면 공기가 빠지는 원두 보관용기입니다. 실리콘 패킹 2개로 이중 밀폐됩니다. 네이버 스토어에서는 900ml, 공식몰에서는 900·1300·2000ml를 고를 수 있습니다.", S + "canister/"),
    ("유리 쌀통은 어떤 게 있나요?", "키텐실 블랙엣지 내열유리 쌀통은 1100ml 보로실리케이트 유리병으로, 상품 안내 기준 쌀 약 1kg이 들어갑니다. 입구의 4.8cm 실리콘 노즐로 쌀·잡곡을 흘리지 않고 따를 수 있고, 지름 90mm·높이 275mm라 냉장고 문 선반에 세워 두기 좋습니다.", S + "canister/"),
    ("유리 쌀통은 어떻게 세척하나요?", "유리병, 실리콘링, 노즐캡, 실리콘 노즐, 뚜껑 5개로 모두 분리해 씻습니다. 유리병은 열탕 소독할 수 있고, 뚜껑과 마개는 열탕 소독 때 변형될 수 있으니 따로 씻어 주세요.", S + "canister/"),
    ("파스타·시리얼 보관용기는 어떤 크기가 있나요?", "사각 타워 3P 세트는 650·1300·2100ml, 원형 4P 세트는 450·700·1000·1650ml입니다. 둘 다 내열유리 몸체에 스테인리스 304 뚜껑과 실리콘 패킹입니다.", S + "canister/"),
    ("캠핑 양념통 세트에는 무엇이 들어 있나요?", "키텐실 캠핑 양념통 세트는 100ml 미니 양념병 8개와 하드케이스 가방(아이보리·블랙)입니다. 가방 크기는 224 × 145 × 145mm입니다.", S + "camping/"),
    ("캠핑 양념통 가방은 방수가 되나요?", "가방 표면에 방수 기능이 있고, 안쪽 충격 흡수 폼이 양념병을 잡아 줍니다. 폼을 빼면 다용도 파우치로도 씁니다.", S + "camping/"),
    ("스테인리스 양념통도 있나요?", "키텐실 마그넷 양념통 6P 세트는 스테인리스 304 양념통 6개와 거치대로, 뚜껑을 돌려 3가지 토출구로 양을 조절합니다.", S + "shelf-set/"),
    ('캠핑 양념병 뚜껑이 가방 안에서 열리지 않게 하려면?', '가루용 마개는 끝까지 눌러 닫았는지 확인하고, 병을 폼 가드에 똑바로 세워 넣으세요. 기름은 오일용 마개를 끼워 담습니다.', '/spice-jar-guide/camping/'),
    ("50ml 같은 아주 작은 양념병이 있나요?", "시노글라스 미니 양념병은 50ml·100ml 두 가지입니다. 실리콘 노즐로 기름을 따르고, 양념캡(별도 구매)으로 바꾸면 소금·설탕을 뿌려 쓸 수 있어 1인 가구·도시락·캠핑에 맞습니다.", S + "mini/"),
    ("케첩·마요네즈를 옮겨 담을 소스통이 있나요?", "키텐실 소스통은 350ml로, 투웨이는 8mm·2mm 두 가지 굵기로 짜고 원웨이는 4mm 한 가지입니다. 짠 뒤 묻어남이 적은 고정캡과 눌러 짜기 쉬운 소프트 바디입니다.", S + "sauce-bottle/"),
    ("소스통을 식기세척기에 넣어도 되나요?", "아니요. 상품 안내에 오븐·전자레인지·식기세척기에 사용하지 말라고 되어 있습니다. 손으로 씻어 주세요.", S + "sauce-bottle/"),
    ('플립 양념통 전용 정리대는 따로 살 수 있나요?', '전용 정리대는 단독 판매 없이 플립 양념통의 추가 옵션으로만 살 수 있습니다. 철제 프레임이라 튼튼하고, 바닥판이 분리돼 양념이 흘러도 씻기 쉽습니다.', S + "one-touch/"),
    ('유리 양념통은 고춧가루 색이 배지 않나요?', '플라스틱 통은 고춧가루·강황 가루 색이 배기 쉽지만 유리는 색이 배지 않습니다. 시노글라스 플립 양념통은 유리라 열탕 소독도 할 수 있습니다.', S + "one-touch/"),
    ('미니 양념병 50ml와 100ml는 어떻게 나눠 쓰나요?', '100ml는 오일·간장처럼 조금 더 쓰는 양념이나 캠핑·피크닉용, 50ml는 소금·후추나 소량 소스, 여행용으로 알맞습니다. 비행기 기내 반입은 항공사 액체 규정을 확인하세요.', S + "mini/"),
    ('캠핑 양념통 가방에 다른 캠핑 도구도 넣을 수 있나요?', '네. 안쪽 폼가드를 빼면 그라인더·거품기·행주처럼 다른 캠핑 도구를 넣는 가방으로 쓸 수 있습니다.', S + "camping/"),
]

SPICE_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 양념통 가이드</p>
  <h1>양념통 고르는 법</h1>
  <p class="lead">매일 쓰는 소금·설탕부터 쌀·원두 보관, 캠핑까지. 어디에 무엇을 담을지 고르면 맞는 양념통을 알려드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_SPICE}" alt="키텐실 클링팟 양념통 세트와 2단 선반" width="1000" height="1000" fetchpriority="high">
      <span class="tag">원터치 · 선반 세트 · 내열유리 · 캠핑</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 양념통 찾기</h2>
      <p class="finder-intro">질문 한두 개에 답하면 맞는 양념통과 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="daily,onehand">요리하며 한 손으로</button></li>
          <li><button type="button" data-tree-preset="daily,set">조리대 정리</button></li>
          <li><button type="button" data-tree-preset="store,air">쌀·원두 보관</button></li>
          <li><button type="button" data-tree-preset="camp">캠핑 양념</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>주방에서 양념이 놓이는 자리부터 생각하세요</h2>
  <ol class="steps3">
    <li><b>불 옆, 매일 쓰는 양념</b><span>소금·설탕·고춧가루는 한 손으로 열리는 원터치 양념통에</span></li>
    <li><b>조리대·수납장 정리</b><span>크기를 맞춘 선반 세트나 이름표 붙인 양념병으로 한 줄로</span></li>
    <li><b>오래 두는 식재료</b><span>쌀·잡곡·원두·파스타는 공기를 막는 밀폐 보관용기에</span></li>
  </ol>
  <p class="note">밖에서 요리한다면 양념병 8개를 하드케이스에 담는 캠핑 양념통 세트가 있습니다.</p>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>소재로 비교하기</h2>
  {table("양념통 소재 비교", ["소재", "장점", "키텐실 상품"], [
      ["유리", "냄새·색이 잘 배지 않음, 열탕 소독", "플립 양념통, 원터치 양념병, 유리 양념병"],
      ["내열유리(붕규산)", "온도 변화에 강함, 식기세척기·전자레인지(유리 용기 기준)", "블랙엣지 양념통, 쌀통 1100ml, 에어아웃 글래스, 사각·원형 보관용기"],
      ["트라이탄·AS", "가볍고 잘 깨지지 않음, 투명", "트라이탄 양념병, 클링팟 양념통"],
      ["스테인리스 304", "깨지지 않고 빛을 가림", "마그넷 양념통"]], row_head=True)}
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>종류별로 알아보기</h2>
  <ul class="topics">
    <li><a href="{S}one-touch/"><b>원터치 양념통</b><span>손잡이 터치로 250도 플립, 350ml, 4가지 색</span><em>자세히 보기 →</em></a></li>
    <li><a href="{S}shelf-set/"><b>선반 세트·정리</b><span>클링팟 380ml 4개 + 2단 선반, 마그넷 양념통</span><em>자세히 보기 →</em></a></li>
    <li><a href="{S}heat-resistant-glass/"><b>내열유리 양념통</b><span>블랙엣지 300·450ml, 스텐 스푼, 방수 스티커</span><em>자세히 보기 →</em></a></li>
    <li><a href="{S}basic/"><b>기본 양념병</b><span>트라이탄·유리 용량별, 80ml 소금·후추병</span><em>자세히 보기 →</em></a></li>
    <li><a href="{S}canister/"><b>쌀통·원두 보관용기</b><span>유리 쌀통 1100ml, 원두 진공 용기, 사각·원형 세트</span><em>자세히 보기 →</em></a></li>
    <li><a href="{S}camping/"><b>캠핑 양념통</b><span>100ml 8개 + 하드케이스 가방</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_S[:5])}
  </div>
  <a class="more" href="{S}faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  {prods([
    ("product/big/20240202/c7f0bb1253d64097f24ea58355e31c82.jpg", "50% 50%", "키텐실 시노글라스 플립 양념통 350ml", "원터치 250도 플립 · 스푼 포함 · 4색", [("cafe24", P95), ("naver", N_FLIP), ("coupang", COUPANG)]),
    ("product/big/20250918/f9a49247bf8aecade00ec6ee6f8ad9cd.jpg", "50% 50%", "키텐실 클링팟 양념통 세트", "380ml 4개 + 2단 선반", [("cafe24", P141), ("naver", N_CLING), ("coupang", COUPANG)]),
    ("product/big/20250728/f7918d913205c417ef885b412154241f.jpg", "50% 50%", "블랙엣지 내열유리 양념통 2p", "300·450ml · 스텐 스푼 · 방수 스티커", [("cafe24", P134), ("naver", N_BE)]),
    ("product/big/20230407/16f8b3f4038f90fafe4f7a6deaa21376.jpg", "50% 50%", "키텐실 트라이탄·유리 양념통", "트라이탄 200·350·500ml · 유리 170·270ml", [("cafe24", P20), ("naver", N_TRI)]),
    ("product/big/20260506/f0215ec704f8743bcd3dd5109dfdf075.jpg", "50% 50%", "블랙엣지 내열유리 쌀통 1100ml", "쌀 약 1kg · 4.8cm 실리콘 노즐 · 5단 분리 세척", [("cafe24", P100), ("naver", N_RICE)]),
    ("product/big/20240807/615a30fc951dc2772dc03482a72cc557.jpg", "50% 50%", "블랙엣지 에어아웃 글래스(원두)", "진공 밀폐 · 네이버 900ml · 공식몰 900·1300·2000ml", [("cafe24", P111), ("naver", N_AIR)]),
    ("product/big/20241004/b16b0ff44f545d0e47271011afff85d2.jpg", "50% 50%", "키텐실 캠핑 양념통 세트", "100ml 8개 + 하드케이스 가방", [("naver", N_CAMP), ("coupang", COUPANG)]),
  ])}
</div></section>
'''

add(S + "one-touch/",
    "원터치 양념통 | 한 손으로 여는 플립 양념통 350ml | 키텐실",
    "손잡이를 터치하면 뚜껑이 250도 열리는 키텐실 시노글라스 플립 양념통. 350ml, 유리병, 전용 스푼, 실리콘링 3단 분리 세척, 화이트·핑크·옐로우·그린.",
    "원터치 양념통", "요리하면서 한 손으로 열고 바로 덜어 쓰려면 원터치 양념통이 편합니다. 키텐실 시노글라스 플립 양념통은 손잡이를 터치하면 뚜껑이 250도 열리는 350ml 유리 양념통입니다.",
    table("시노글라스 플립 양념통", ["항목", "내용"], [
        ["용량", "350ml"], ["크기", "지름 85mm · 높이 108mm(뚜껑 포함) · 손잡이까지 가로 128mm"], ["입구", "안지름 60mm"],
        ["색상", "화이트, 핑크, 옐로우, 그린"], ["재질", "유리, PP, 실리콘 · 스푼 PP"], ["구성", "양념통 + 전용 스푼"]], row_head=True)
    + '<h2>왜 플립 양념통일까요?</h2><ul class="checks"><li><b>원터치 플립</b>: 손잡이를 터치하면 뚜껑이 250도 열려, 다른 손에 스푼을 든 채로 씁니다.</li><li><b>밀폐</b>: 실리콘링이 공기와 습기를 막아 양념이 눅눅해지는 것을 줄입니다.</li><li><b>유리병</b>: 냄새와 색이 잘 배지 않고 열탕 소독을 할 수 있습니다.</li><li><b>넓은 입구</b>: 큰 스푼도 들어가고 내용물을 채우기 쉽습니다.</li><li><b>분리 세척</b>: 실리콘링까지 3단으로 분리해 구석구석 씻습니다.</li></ul>'
    + '<h2>쓰고 관리할 때</h2><ul class="checks"><li>스펀지와 중성세제로 씻고, 물기를 닦아 바람이 잘 통하는 곳에서 말립니다.</li><li>식기세척기는 70도 이하에서 씁니다.</li><li>유리병은 냉동실 보관과 전자레인지·오븐 사용이 안 됩니다.</li><li>연마제가 든 수세미는 흠집과 파손의 원인이 됩니다.</li></ul>',
    [(S + "shelf-set/", "여러 개를 선반으로 정리하기"), (S + "heat-resistant-glass/", "내열유리 양념통"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_FLIP], section="spice", faq_src=FAQ_S, label="원터치 양념통")

add(S + "shelf-set/",
    "양념통 선반 세트 | 클링팟 380ml 4P + 2단 선반 | 키텐실",
    "조리대 위 양념을 한 번에 정리하는 키텐실 클링팟 양념통 세트: 380ml 4개와 2단 철제 선반, 원터치 손잡이, 5ml 계량 스푼과 스크래퍼, 실리콘 실링. 스테인리스 마그넷 양념통 6P도.",
    "양념통 선반 세트·정리", "자주 쓰는 양념을 조리대 한쪽에 모아 두려면 선반이 함께 있는 세트가 편합니다. 키텐실 클링팟 양념통 세트는 380ml 양념통 4개와 2단 철제 선반으로 되어 있습니다.",
    table("클링팟 양념통 세트", ["항목", "내용"], [
        ["구성", "양념통 380ml 4개 + 2단 철제 선반"], ["양념통 크기", "5.9 × 14.9 × 10cm"], ["선반 크기", "14.5 × 11.5 × 18.5cm"],
        ["재질", "양념통 AS·PP·실리콘 · 선반 철제·ABS"], ["양념통마다", "5ml(1작은술) 계량 스푼 + 스크래퍼 겸 스푼 거치대"]], row_head=True)
    + '<h2>클링팟이 편한 이유</h2><ul class="checks"><li><b>원터치 오픈 손잡이</b>: 손잡이를 잡는 것과 거의 동시에 뚜껑이 90도로 열립니다.</li><li><b>계량 스푼과 스크래퍼</b>: 5ml 스푼으로 덜고, 스크래퍼로 윗면을 깎아 필요한 양만 씁니다. 스푼이 거치대에 걸려 양념에 닿지 않습니다.</li><li><b>실리콘 실링</b>: 뚜껑 안 실리콘이 공기·먼지·습기를 막습니다.</li><li><b>U형 곡선 내부</b>: 모서리가 둥글어 끝까지 덜어 쓰고 씻기 쉽습니다.</li><li><b>AS 소재</b>: 유리처럼 투명하지만 가볍고 잘 깨지지 않으며, 착색·변색에 강하다고 안내합니다.</li><li><b>2단 선반</b>: 4개를 위아래로 세워 조리대 공간을 아낍니다.</li></ul>'
    + '<h2>스테인리스로 정리하고 싶다면</h2><p>키텐실 마그넷 양념통 6P 세트는 스테인리스 304 양념통 6개와 거치대로 되어 있고, 뚜껑을 돌려 3가지 토출구로 양을 조절합니다.</p>'
    + prods([("product/big/20240527/248f6b45e8ca24f9cb4b8a59f370eb68.jpg", "50% 50%", "키텐실 마그넷 양념통 6P 세트", "스테인리스 304 · 거치대 · 3가지 토출구", [("cafe24", P108)])]),
    [(S + "one-touch/", "원터치 플립 양념통"), (S + "basic/", "용량별 기본 양념병"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_CLING, SRC_S_MAG], section="spice", faq_src=FAQ_S, label="선반 세트·정리")

add(S + "heat-resistant-glass/",
    "내열유리 양념통 장단점과 관리 | 식기세척기·열탕 소독·전자레인지 | 키텐실",
    "내열유리(붕규산) 양념통은 열탕 소독·식기세척기·전자레인지(유리 용기 기준)를 쓸 수 있어 위생 관리가 편합니다. 일반 유리·트라이탄과 차이, 관리 방법, 키텐실 블랙엣지 양념통 사양.",
    "내열유리 양념통", "열탕 소독과 식기세척기까지 마음 편히 쓰려면 내열유리 양념통이 맞습니다. 키텐실 블랙엣지 양념통은 붕규산 내열유리 몸체에 원터치 뚜껑과 스테인리스 304 스푼을 더했습니다.",
    table("블랙엣지 내열유리 양념통", ["항목", "내용"], [
        ["용량·구성", "300ml 2개 또는 450ml 2개"], ["입구", "6.3cm"], ["스푼", "스테인리스 304 전용 스푼"],
        ["함께 주는 것", "양념 이름 방수 스티커 세트"], ["디자인", "ㄱ자 스테인리스 손잡이, 블랙 엣지"]], row_head=True)
    + '<h2>내열유리라서 되는 것</h2><p>내열유리(붕규산 유리)는 붕소를 섞어 열에 강하고 잘 깨지지 않는 유리입니다. 상품 안내 기준으로 유리 용기는 아래처럼 쓸 수 있습니다.</p><ul class="checks"><li>식기세척기, 열탕 소독</li><li>전자레인지 3분 이내</li><li>영하 20도~120도, 냉장 보관</li><li>BPA Free</li></ul>'
    + '<p class="note">뚜껑과 스푼은 유리 용기와 따로 분리해 관리해 주세요.</p>'
    + '<h2>이런 분께 맞아요</h2><ul class="checks"><li>양념통을 자주 열탕 소독하는 분</li><li>큰 스푼으로 듬뿍 덜어 쓰는 분</li><li>이름표를 붙여 깔끔하게 줄 세우고 싶은 분</li></ul>'
    + table("양념통 소재 비교", ["소재", "좋은 점", "아쉬운 점"], [
        ["내열유리(붕규산)", "열탕 소독·식기세척기·전자레인지(유리 용기 기준), 냄새·색 배임이 적음", "무겁고 떨어뜨리면 깨질 수 있음"],
        ["일반 유리", "냄새 배임이 적고 투명함", "급격한 온도 변화에 약함"],
        ["트라이탄", "가볍고 잘 깨지지 않음", "열탕 소독에는 맞지 않음"]], row_head=True)
    + '<p>300ml와 450ml 중 무엇을 살지, 2개 세트와 낱개 중 어떻게 살지는 <a href="/blackedge-guide/spice-jar/">블랙엣지 양념통 고르기</a>에서 정리했습니다.</p>',
    [(S + "canister/", "내열유리 보관용기"), ("/blackedge-guide/spice-jar/", "블랙엣지 양념통 옵션 고르기"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_BE], section="spice", faq_src=FAQ_S, label="내열유리 양념통")

add(S + "basic/",
    "기본 양념병 고르기 | 트라이탄·유리 용량별, 소금·후추병 | 키텐실",
    "용량별로 맞춰 쓰는 키텐실 양념통: 트라이탄 200·350·500ml, 유리 170·270ml, 블랙·화이트 뚜껑. 톡톡 뿌려 쓰는 시노글라스 원터치 양념병 80ml 2p.",
    "기본 양념병", "양념마다 쓰는 양이 다르면 용량을 골라 맞추는 기본 양념병이 좋습니다. 가볍게 쓰려면 트라이탄, 냄새 배임이 걱정되면 유리를 고르세요.",
    table("키텐실 양념통 용량", ["소재", "용량", "뚜껑"], [
        ["트라이탄", "200ml, 350ml, 500ml", "블랙 또는 화이트"],
        ["유리", "170ml, 270ml", "블랙 또는 화이트"]], row_head=True)
    + '<h2>용량 고르는 법</h2><ul class="checks"><li>소금·후추·깨처럼 조금씩 쓰는 양념: 170~200ml</li><li>설탕·고춧가루처럼 자주 쓰는 양념: 270~350ml</li><li>밀가루·전분처럼 많이 쓰는 가루: 500ml</li></ul><p class="note">용량 안내는 고르는 데 참고할 기준입니다.</p>'
    + '<h2>톡톡 뿌려 쓰는 소금·후추병</h2><p>시노글라스 원터치 양념병 2p는 유리로 된 80ml 양념병입니다. 원터치로 열어 뿌려 쓰고, 바닥에 엠보 처리를 해서 잘 미끄러지지 않습니다. 소포장 양념을 옮겨 담기 좋은 크기입니다.</p>'
    + prods([("product/big/20240206/b003b39e977d4ad1f2072bb067ecbf49.jpg", "50% 50%", "시노글라스 원터치 양념병 2p", "유리 80ml · 원터치 · 미끄럼 방지", [("cafe24", P17), ("naver", N_SHAKE)])]),
    [(S + "shelf-set/", "선반 세트로 정리하기"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_TRI, SRC_S_SHAKE], section="spice", faq_src=FAQ_S, label="기본 양념병")

add(S + "canister/",
    "쌀통·원두 보관용기 | 내열유리 쌀통 1100ml, 원두 진공 용기 | 키텐실",
    "냉장고에 넣는 키텐실 블랙엣지 내열유리 쌀통 1100ml(쌀 약 1kg, 4.8cm 실리콘 노즐, 5단 분리 세척), 원두를 진공 보관하는 에어아웃 글래스, 파스타·시리얼용 사각 3P·원형 4P 세트.",
    "쌀통·원두 보관용기", "쌀은 따르기 편한 유리 쌀통에, 원두는 공기를 빼는 진공 용기에 담으면 좋습니다. 키텐실 블랙엣지 내열유리 쌀통 1100ml는 상품 안내 기준 쌀 약 1kg이 들어가고, 실리콘 노즐로 흘리지 않고 따릅니다.",
    table("보관용기 비교", ["", "블랙엣지 내열유리 쌀통", "블랙엣지 에어아웃 글래스", "사각 3P · 원형 4P 세트"], [
        ["어울리는 것", "쌀, 잡곡, 시리얼, 사료, 육수", "원두", "파스타, 시리얼, 견과, 차"],
        ["용량", "1100ml (쌀 약 1kg(상품 안내 기준))", "네이버 900ml · 공식몰 900·1300·2000ml", "사각 650·1300·2100ml · 원형 450·700·1000·1650ml"],
        ["입구·밀폐", "4.8cm 실리콘 노즐로 따르기, 실리콘링 밀폐", "진공캡을 눌러 공기를 빼는 진공 밀폐, 실리콘 패킹 2개", "실리콘 패킹 뚜껑"],
        ["소재", "보로실리케이트 내열유리, 스테인리스, PMMA, ABS, 실리콘", "붕규산 내열유리", "내열유리 + 스테인리스 304 뚜껑"]], row_head=True)
    + '<h2>유리 쌀통 1100ml</h2>'
    + table("블랙엣지 내열유리 쌀통", ["항목", "내용"], [
        ["용량", "1100ml, 쌀 약 1kg(상품 안내 기준)"], ["크기", "지름 90mm(유리병), 높이 275mm(뚜껑 포함)"], ["색상", "블랙"],
        ["구성", "1p, 3p, 5p"], ["분리 세척", "유리병, 실리콘링, 노즐캡, 실리콘 노즐, 뚜껑 5단 분리"]], row_head=True)
    + '<ul class="checks"><li><b>넓은 실리콘 노즐</b>: 4.8cm 노즐로 쌀·잡곡은 물론 육수 같은 액체도 흘리지 않고 따릅니다.</li><li><b>계량 눈금 뚜껑</b>: 뚜껑에 눈금이 있어 쌀을 덜어 쓸 때 편합니다.</li><li><b>보로실리케이트 유리</b>: 투명해서 남은 양이 보이고 냄새가 잘 배지 않습니다.</li><li><b>열탕 소독</b>: 유리병은 열탕 소독할 수 있습니다. 소독 중 깨지면 무상 교환해 준다고 안내합니다. 뚜껑과 마개는 열탕 때 변형될 수 있어 따로 씻습니다.</li><li><b>식약처 검사</b>: 식약처(MFDS) 식품용기 검사를 받은 소재라고 안내합니다.</li></ul>'
    + '<p class="note">유리는 직화 가열할 수 없습니다. 노즐과 실리콘링을 끝까지 끼워야 밀폐가 잘 됩니다.</p>'
    + prods([("product/big/20260506/f0215ec704f8743bcd3dd5109dfdf075.jpg", "50% 50%", "블랙엣지 내열유리 쌀통 1100ml", "쌀 약 1kg · 4.8cm 실리콘 노즐 · 1p/3p/5p", [("cafe24", P100), ("naver", N_RICE)])])
    + '<h2>원두는 에어아웃 글래스</h2><ol><li>원두를 넣고 뚜껑을 닫습니다.</li><li>뚜껑의 에어홀을 열고 진공캡을 누르면 공기가 빠져나가 진공 상태가 됩니다.</li></ol><p>실리콘 패킹 2개로 이중 밀폐됩니다. 네이버 스토어는 900ml 원두 보관용기로, 공식몰은 900·1300·2000ml 중에 골라 살 수 있습니다.</p>'
    + prods([("product/big/20240807/615a30fc951dc2772dc03482a72cc557.jpg", "50% 50%", "블랙엣지 에어아웃 글래스(원두)", "진공 밀폐 · 네이버 900ml · 공식몰 900·1300·2000ml", [("naver", N_AIR), ("cafe24", P111)])])
    + '<h2>파스타·시리얼은 크기별 세트</h2><ul class="checks"><li>파스타처럼 긴 것은 높이가 있는 사각 2100ml·원형 1650ml</li><li>여러 식재료를 줄 맞춰 두려면 같은 디자인의 세트</li></ul>'
    + prods([("product/big/20240524/d90bebba359b7dd4da5ee689c0ffb31c.jpg", "50% 50%", "키텐실 사각 타워 보관용기 3P", "650·1300·2100ml · 스텐 뚜껑", [("cafe24", P107)]),
             ("product/big/20240524/f6aa1507f7f77c144b3ee0d1ae2057cd.jpg", "50% 50%", "키텐실 원형 보관용기 4P", "450·700·1000·1650ml · 스텐 뚜껑", [("cafe24", P106)])]),
    [(S + "heat-resistant-glass/", "내열유리 양념통"), (S, "내게 맞는 보관용기 추천받기")],
    [SRC_S_RICE, SRC_S_AIR, SRC_S_TOWER], section="spice", faq_src=FAQ_S, label="쌀통·원두 보관용기")

N_MINI = NB + "10302117426"
SRC_S_MINI = "시노글라스 미니 오일병 50·100ml 상품 상세"
N_TWOWAY, N_ONEWAY = NB + "8494588160", NB + "9463281202"
SRC_S_SAUCE = "키텐실 투웨이·원웨이 소스통 상품 상세와 제품 사양"
add(S + "sauce-bottle/",
    "소스통 고르는 법 | 투웨이 2단 굵기·원웨이 350ml 소스통 | 키텐실",
    "케첩·마요네즈·드레싱을 옮겨 담는 키텐실 소스통. 투웨이는 8mm·2mm 2단 굵기 노즐, 원웨이는 4mm 노즐. 둘 다 350ml, 묻어남 없는 고정캡, 짜기 쉬운 소프트 바디.",
    "소스통 350ml", "사 온 소스를 그대로 쓰기보다 소스통에 옮겨 담으면 원하는 굵기로 짜고 냉장고도 깔끔해집니다. 키텐실 소스통은 굵기를 두 가지로 바꾸는 투웨이와 4mm 한 가지인 원웨이가 있습니다.",
    table("투웨이 vs 원웨이 소스통", ["", "투웨이 소스통", "원웨이 소스통"], [
        ["노즐", "8mm · 2mm 2단 굵기 조절", "4mm 한 가지"],
        ["용량", "350ml", "350ml"],
        ["크기", "지름 60 × 높이 210mm(뚜껑 포함), 입구 30mm", "지름 60 × 높이 225mm(뚜껑 포함), 입구 40mm"],
        ["색상", "화이트·베이지·블랙 (5개 세트)", "화이트"],
        ["재질", "몸체 PE, 캡 PP", "몸체 PE, 캡 PP"],
        ["이런 분께", "양을 많이 짜다가 데코도 하고 싶은 분", "한 가지 굵기로 간단히 쓰고 싶은 분"]], row_head=True)
    + '<h2>공통 특징</h2><ul class="checks"><li><b>묻어남 없는 고정캡</b>: 짠 뒤 소스가 깔끔하게 끊기고, 노즐 캡을 열어 둔 채 고정할 수 있습니다.</li><li><b>소프트 바디</b>: 손힘이 약해도 눌러 짜기 쉽습니다.</li><li><b>넓은 주입구</b>: 소스를 옮겨 담고 씻기 편합니다.</li><li><b>막힘 없이</b>: 어떤 소스도 끝까지 짜 쓰기 좋게 설계했다고 안내합니다.</li></ul>'
    + '<h2>이렇게 쓰세요</h2><ul class="checks"><li>투웨이 8mm: 볶음밥 위 케첩, 돈가스 소스처럼 많이 뿌릴 때</li><li>투웨이 2mm: 와플·디저트 위 시럽 데코처럼 가늘게</li><li>원웨이 4mm: 마요네즈·드레싱·참깨소스를 매일 적당히</li></ul>'
    + '<p class="note">소스통은 가열 조리, 오븐·전자레인지·식기세척기에 쓰지 마세요. 소스 이름을 붙이는 스티커를 함께 살 수 있습니다.</p>'
    + prods([("product/big/20240723/316201372525207829fe81f576729f96.jpg", "50% 50%", "키텐실 투웨이 소스통 5P 세트", "350ml × 5 · 8mm·2mm 2단 굵기", [("naver", N_TWOWAY)]),
             ("product/big/20240723/531aebf8408add2e94d0862facd0b0ff.jpg", "50% 50%", "키텐실 원웨이 소스통", "350ml · 4mm 노즐 · 낱개", [("naver", N_ONEWAY)])]),
    [(S + "basic/", "양념병 용량 고르기"), ("/oil-bottle-guide/", "오일병 가이드"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_SAUCE], section="spice", faq_src=FAQ_S, label="소스통")

add(S + "mini/",
    "미니 양념병 50·100ml | 소금·참기름 소량 양념병, 도시락 소스통 | 키텐실",
    "50ml·100ml 시노글라스 미니 양념병: 실리콘 노즐로 오일을 따르고 양념캡(별도 구매)으로 소금·설탕을 뿌립니다. 계량 눈금, 5단 분리 세척, 블랙·베이지. 1인 가구·도시락·캠핑용.",
    "미니 양념병 50·100ml", "조금씩 쓰는 양념이나 들고 다닐 소스는 작은 병이 편합니다. 시노글라스 미니 양념병은 50ml와 100ml 두 가지로, 실리콘 노즐로 기름을 따르고 양념캡으로 바꾸면 소금·설탕을 뿌려 쓸 수 있습니다.",
    table("미니 양념병", ["항목", "내용"], [
        ["용량", "50ml, 100ml"], ["색상", "블랙, 베이지"], ["따르기", "실리콘 노즐로 깔끔하게 따르기"],
        ["뿌리기", "양념캡(별도 구매)으로 바꾸면 설탕·소금 같은 분말 양념"], ["눈금", "계량 눈금 표시"], ["세척", "5단 분리 세척"], ["소재", "친환경 유리병"]], row_head=True)
    + '<h2>이럴 때 좋아요</h2><ul class="checks"><li><b>1인 가구</b>: 참기름·들기름처럼 조금씩 쓰는 기름을 소량으로</li><li><b>도시락</b>: 직장인 도시락 소스통으로</li><li><b>캠핑·여행</b>: 작고 가벼워 캠핑 양념 키트로</li><li><b>식탁</b>: 소금·후추를 양념캡으로 뿌려 쓰기</li></ul>'
    + '<p class="note">오일 노즐 캡과 양념캡은 높이가 다릅니다. 공식몰은 100ml(낱개·2p·4p)와 양념캡을 판매합니다.</p>'
    + prods([("product/big/20240524/a95e54c6e6affa16241fc5e784bc7270.jpg", "50% 50%", "시노글라스 미니 양념병", "50·100ml · 블랙·베이지", [("naver", N_MINI), ("cafe24", P103)])]),
    [(S + "camping/", "캠핑 양념통 세트"), (S + "basic/", "기본 양념병"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_MINI], section="spice", faq_src=FAQ_S, label="미니 양념병")

add(S + "camping/",
    "캠핑 양념통 세트 | 100ml 양념병 8개 + 하드케이스 가방 | 키텐실",
    "캠핑·차박에 양념을 한 번에 챙기는 키텐실 캠핑 양념통 세트: 100ml 미니 양념병 8개, 하드케이스 가방(아이보리·블랙, 224×145×145mm), 충격 흡수 폼, 표면 방수, 행거 고리.",
    "캠핑 양념통", "캠핑에서 쓸 기름과 양념은 깨지지 않게 한 가방에 담아 가는 것이 편합니다. 키텐실 캠핑 양념통 세트는 100ml 미니 양념병 8개와 하드케이스 가방으로 되어 있습니다.",
    table("캠핑 양념통 세트", ["항목", "내용"], [
        ["구성", "100ml 미니 양념병 8개 + 캠핑 양념병 가방"], ["가방 색상", "아이보리, 블랙"], ["가방 크기", "가로 224 × 세로 145 × 높이 145mm"],
        ["가방 재질", "PE, EVA, PP, PU, PVC, 합성수지, 스테인리스, 합금, 스틸"], ["양념병 마개", "오일용 마개, 가루 조미료용 마개"]], row_head=True)
    + '<h2>가방의 7가지 포인트</h2><ol><li>견고한 하드케이스로 양념병 보호</li><li>충격 흡수 폼 가드가 병을 하나씩 잡아 줌</li><li>숨은 플랫 핸들</li><li>부드럽게 열리는 지퍼</li><li>표면 방수 기능</li><li>텐트·타프에 거는 행거 고리</li><li>폼을 빼면 다용도 파우치</li></ol>'
    + '<h2>이렇게 챙기세요</h2><ul class="checks"><li>오일 2~3병(올리브유·참기름·들기름)과 가루 양념 5~6병으로 나누기</li><li>병마다 이름 스티커를 붙여 텐트 안에서도 바로 찾기</li></ul><p class="note">양념병 구성 예시는 참고용입니다.</p>'
    + prods([("product/big/20241004/b16b0ff44f545d0e47271011afff85d2.jpg", "50% 50%", "키텐실 캠핑 양념통 세트", "100ml 8개 + 하드케이스 가방 · 아이보리·블랙", [("naver", N_CAMP), ("coupang", COUPANG)]),
             ("product/big/20240524/a95e54c6e6affa16241fc5e784bc7270.jpg", "50% 50%", "시노글라스 캠핑 미니 오일병 100ml", "낱개·2p·4p · 베이지·블랙 · 조미료 뚜껑", [("cafe24", P103)])]),
    [(S + "basic/", "기본 양념병"), (S, "내게 맞는 양념통 추천받기")],
    [SRC_S_CAMP], section="spice", faq_src=FAQ_S, label="캠핑 양념통")

add(S + "faq/",
    "양념통 자주 묻는 질문 | 소재, 크기, 세척, 보관용기, 캠핑 | 키텐실",
    "유리·내열유리·트라이탄 양념통 차이, 원터치 양념통, 선반 세트 크기, 식기세척기·전자레인지, 쌀·원두 진공 보관용기, 캠핑 양념통까지 자주 묻는 질문.",
    "양념통 자주 묻는 질문", "양념통과 보관용기를 고르고 쓸 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_S),
    [(S, "내게 맞는 양념통 추천받기")],
    [SRC_S_FLIP, SRC_S_CLING, SRC_S_BE, SRC_S_TRI, SRC_S_AIR, SRC_S_CAMP], faq_urls=[u for _, _, u in FAQ_S], section="spice", faq_src=FAQ_S)


# ---------------------------------------------------------------- 블랙엣지 라인업 (프리미엄 라인)
BE = "/blackedge-guide/"
P148, P105, P104, P109, P116 = (CF + str(n) for n in (148, 105, 104, 109, 116))
N_BE1, N_BE_CURVED, N_BE_FLAT, N_BE_PET = (NB + i for i in ("9624165395", "10302763365", "9642013960", "11513875946"))
IMG_BE_CURVED = "product/big/20240524/e5851e4383cc21586b8b53de1362e0f0.jpg"
IMG_BE_OIL = "product/big/20240524/1831b96293a5aa88231e8e4f751b0870.jpg"
IMG_BE_RICE = "product/big/20260506/f0215ec704f8743bcd3dd5109dfdf075.jpg"
IMG_BE_AIR = "product/big/20240807/615a30fc951dc2772dc03482a72cc557.jpg"
IMG_BE_SPICE = "product/big/20250728/f7918d913205c417ef885b412154241f.jpg"
IMG_BE_BOTTLE = "product/big/20240723/598d0b2c1439787ddf2edd121de5797b.jpg"
SRC_BE_CURVED = "키텐실 블랙엣지 프리미엄 커브드 오일병 상품 상세와 제품 사양"
SRC_BE_OIL = "키텐실 블랙엣지 프리미엄 플랫 오일병 상품 상세와 제품 사양"
BE_TABS = [
    (BE, "추천받기"),
    (BE + "oil-bottle/", "오일병"),
    (BE + "storage/", "쌀통·원두·물병"),
    (BE + "spice-jar/", "양념통"),
    (BE + "faq/", "자주 묻는 질문"),
]
FAQ_BE = [
    ("블랙엣지 라인업은 어떤 제품인가요?", "키텐실 블랙엣지는 보로실리케이트 내열유리에 스테인리스 링으로 테두리를 두른 프리미엄 라인입니다. 오일병, 쌀통, 원두 보관용기, 양념통, 물병을 같은 디자인으로 맞출 수 있습니다.", BE),
    ("블랙엣지 오일병은 어떤 종류가 있나요?", "둥근 어깨선의 커브드 오일병과 곧은 일자형의 플랫 오일병이 있고, 둘 다 250ml·400ml입니다. 실리콘 노즐 캡으로 깔끔하게 따르고, 병에 눈금이 있습니다.", BE + "oil-bottle/"),
    ("블랙엣지 오일병 크기는 어떻게 되나요?", "커브드·플랫 모두 250ml는 밑면 지름 65mm·높이 152mm, 400ml는 밑면 지름 65mm·높이 210mm(뚜껑 포함)입니다. 입구 안지름은 50mm라 기름을 옮겨 담기 편합니다.", BE + "oil-bottle/"),
    ("커브드와 플랫 오일병은 무엇이 다른가요?", "용량과 크기, 소재는 같고 병 모양이 다릅니다. 커브드는 어깨선이 둥글어 부드러운 느낌이고, 플랫은 곧게 뻗은 일자형이라 여러 병을 줄 맞춰 두기 좋습니다.", BE + "oil-bottle/"),
    ("블랙엣지 오일병을 전자레인지나 오븐에 넣어도 되나요?", "아니요. 상품 안내에 가열 조리용, 오븐, 전자레인지 사용을 하지 말라고 되어 있습니다.", BE + "oil-bottle/"),
    ("블랙엣지 뚜껑이 깨지면 어떻게 하나요?", "키텐실은 구매 후 뚜껑이 깨질 경우 뚜껑을 100% 무상 교환해 준다고 안내합니다. 블랙엣지 전용 뚜껑만 따로 살 수도 있습니다.", BE),
    ("블랙엣지 쌀통에는 쌀이 얼마나 들어가나요?", "1100ml 보관병에 상품 안내 기준 쌀 약 1kg이 들어갑니다. 4.8cm 실리콘 노즐로 쌀·잡곡을 흘리지 않고 따르고, 지름 90mm·높이 275mm라 냉장고 문 선반에 세워 둘 수 있습니다.", BE + "storage/"),
    ("반려동물 사료도 담을 수 있나요?", "네. 같은 1100ml 블랙엣지 보관병을 사료 보관통(1kg)으로도 판매합니다. 투명해서 남은 양이 보이고 실리콘 노즐로 따라 줍니다.", BE + "storage/"),
    ("원두는 어떤 블랙엣지 용기에 담나요?", "에어아웃 글래스에 담으세요. 에어홀을 열고 진공캡을 누르면 공기가 빠지는 진공 밀폐 용기입니다. 네이버 스토어는 900ml, 공식몰은 900·1300·2000ml가 있습니다.", BE + "storage/"),
    ("블랙엣지 물병 용량은?", "1100ml와 1300ml 두 가지입니다.", BE + "storage/"),
    ("블랙엣지 양념통은 어떤 구성인가요?", "붕규산 내열유리 몸체에 원터치 뚜껑과 스테인리스 304 스푼을 더한 양념통으로, 300ml·450ml 2개 세트에 방수 이름 스티커가 들어 있습니다. 네이버에서는 300ml 낱개도 살 수 있습니다.", BE + "spice-jar/"),
    ("블랙엣지 제품은 세척을 어떻게 하나요?", "부품을 모두 분리해 씻습니다. 쌀통은 유리병·실리콘링·노즐캡·실리콘 노즐·뚜껑 5단으로 분리됩니다. 유리병은 열탕 소독할 수 있고, 뚜껑과 마개는 열탕 때 변형될 수 있어 따로 씻습니다.", BE + "storage/"),
    ("높이 20cm 선반에 블랙엣지 오일병이 들어가나요?", "뚜껑 포함 높이가 250ml는 15.2cm, 400ml는 21cm라 20cm 선반에는 250ml만 세워 넣을 수 있습니다.", BE + "oil-bottle/"),
    ("블랙엣지 오일병 4개를 나란히 놓으려면 폭이 얼마나 필요한가요?", "밑면 지름이 6.5cm라 붙여 세우면 최소 26cm, 병 사이 간격을 두면 30cm 정도가 필요합니다.", BE + "oil-bottle/"),
    ('블랙엣지 오일병은 어떻게 닫나요?', '뚜껑을 눌러 끼우는 방식이 아니라 돌려 닫는 방식이라, 실리콘 노즐이 뚜껑에 밀착됩니다.', BE + "oil-bottle/"),
]

BE_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 블랙엣지 프리미엄 라인</p>
  <h1>블랙엣지 내열유리 오일병·쌀통·양념통 고르는 법</h1>
  <p class="lead">키텐실 블랙엣지는 투명한 붕규산(보로실리케이트) 내열유리에 스테인리스 테두리를 두른 주방용품 시리즈입니다. 오일병은 250·400ml, 양념통은 300·450ml, 쌀통은 1100ml입니다. 담을 식재료와 수납 공간에 맞춰 고르면 됩니다.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMGB}{IMG_BE_CURVED}" alt="키텐실 블랙엣지 커브드 오일병" width="1000" height="1000" fetchpriority="high">
      <span class="tag">보로실리케이트 내열유리 · 스테인리스 블랙엣지</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 블랙엣지 찾기</h2>
      <p class="finder-intro">무엇을 담을지만 고르면 맞는 제품과 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="oil">기름·소스 병을 바꾸고 싶어요</button></li>
          <li><button type="button" data-tree-preset="rice">쌀통이 필요해요</button></li>
          <li><button type="button" data-tree-preset="coffee">원두를 보관해요</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>블랙엣지 라인업 한눈에</h2>
  {table("블랙엣지 라인업", ["제품", "용량", "이럴 때"], [
      ["커브드 오일병", "250 · 400ml", "둥근 어깨선으로 조리대 위에 부드럽게 두고 싶을 때"],
      ["플랫 오일병", "250 · 400ml", "곧은 일자형으로 여러 병을 줄 맞춰 둘 때"],
      ["내열유리 쌀통", "1100ml (쌀 약 1kg)", "냉장고에 쌀·잡곡·사료를 세워 둘 때"],
      ["에어아웃 글래스", "900ml (공식몰 900·1300·2000ml)", "원두를 진공으로 보관할 때"],
      ["내열유리 양념통", "300 · 450ml", "소금·설탕을 스푼으로 덜어 쓸 때"],
      ["내열유리 물병", "1100 · 1300ml", "냉장고 물병을 같은 디자인으로 맞출 때"]], row_head=True)}
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>블랙엣지가 다른 점</h2>
  <ul class="checks">
    <li><b>보로실리케이트 내열유리</b>: 투명도가 높고 온도 변화에 강한 유리입니다. 다만 제품마다 쓸 수 있는 범위가 다르니 아래 표를 확인하세요.</li>
    <li><b>스테인리스 블랙엣지</b>: 유리와 스테인리스를 함께 써 고급스러운 디자인입니다.</li>
    <li><b>실리콘 노즐</b>: 오일병과 쌀통 모두 따른 뒤 흘러내림이 적습니다.</li>
    <li><b>눈금</b>: 병에 눈금이 있어 남은 양과 쓰는 양을 확인합니다.</li>
    <li><b>뚜껑 무상 교환</b>: 구매 후 뚜껑이 깨지면 100% 무상 교환해 준다고 안내합니다. 자세한 조건은 <a href="/support/replacement-policy/">무상 교환 안내</a>에 모았습니다.</li>
  </ul>
  {table("블랙엣지 제품별 사용 범위 (상품 안내 기준)", ["제품", "유리 본체", "뚜껑·마개·부품"], [
      ["오일병(커브드·플랫)", "가열 조리, 오븐·전자레인지 사용 불가", "실리콘 노즐 캡은 분리해 세척"],
      ["쌀통 1100ml", "열탕 소독 가능, 직화 불가", "뚜껑·마개는 열탕 시 변형될 수 있어 따로 세척"],
      ["양념통 300·450ml", "식기세척기·열탕 소독, 전자레인지 3분 이내, -20~120℃", "뚜껑과 스푼은 유리 용기와 분리해 관리"],
      ["에어아웃 글래스·물병", "상품 안내에서 확인 후 사용", "진공캡·패킹은 분리해 세척"]], row_head=True)}
  <p class="note">같은 블랙엣지라도 제품마다 허용 범위가 다릅니다. 표에 없는 사용법은 고객센터(0507-1338-0615)에 먼저 확인해 주세요.</p>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>종류별로 알아보기</h2>
  <ul class="topics">
    <li><a href="{BE}oil-bottle/"><b>오일병</b><span>커브드·플랫 250·400ml</span><em>자세히 보기 →</em></a></li>
    <li><a href="{BE}storage/"><b>쌀통·원두·물병</b><span>쌀통 1100ml, 에어아웃 글래스, 물병</span><em>자세히 보기 →</em></a></li>
    <li><a href="{BE}spice-jar/"><b>양념통</b><span>내열유리 300·450ml, 스텐 스푼</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_BE[:5])}
  </div>
  <a class="more" href="{BE}faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  {prods([
    (IMG_BE_CURVED, "50% 50%", "블랙엣지 커브드 오일병", "250·400ml · 둥근 어깨선", [("naver", N_BE_CURVED), ("cafe24", P148), ("coupang", COUPANG)]),
    (IMG_BE_OIL, "50% 50%", "블랙엣지 플랫 오일병", "250·400ml · 일자형", [("naver", N_BE_FLAT), ("cafe24", P105)]),
    (IMG_BE_RICE, "50% 50%", "블랙엣지 내열유리 쌀통 1100ml", "쌀 약 1kg · 4.8cm 실리콘 노즐", [("naver", N_RICE), ("cafe24", P100)]),
    (IMG_BE_AIR, "50% 50%", "블랙엣지 에어아웃 글래스(원두)", "진공 밀폐 · 네이버 900ml", [("naver", N_AIR), ("cafe24", P111)]),
    (IMG_BE_SPICE, "50% 50%", "블랙엣지 내열유리 양념통", "300·450ml 2p · 스텐 스푼", [("naver", N_BE), ("cafe24", P134)]),
    (IMG_BE_BOTTLE, "50% 50%", "블랙엣지 내열유리 물병", "1100·1300ml", [("cafe24", P109)]),
  ])}
</div></section>
'''

add(BE + "oil-bottle/",
    "블랙엣지 오일병 | 커브드·플랫 250·400ml 내열유리 프리미엄 오일병 | 키텐실",
    "보로실리케이트 내열유리와 스테인리스로 만든 키텐실 블랙엣지 프리미엄 오일병. 둥근 커브드와 일자형 플랫, 각각 250ml(높이 152mm)·400ml(210mm), 입구 50mm, 실리콘 노즐 캡, 눈금, 분리 세척.",
    "블랙엣지 오일병", "조리대 위에 두고 보여도 예쁜 오일병을 찾는다면 블랙엣지가 맞습니다. 둥근 어깨선의 커브드와 곧은 일자형의 플랫 두 가지이고, 둘 다 250·400ml입니다.",
    table("블랙엣지 오일병 사양", ["항목", "250ml", "400ml"], [
        ["밑면 지름", "65mm", "65mm"], ["높이(뚜껑 포함)", "152mm", "210mm"], ["입구 안지름", "50mm", "50mm"],
        ["재질", "유리, 스테인리스, 아크릴수지", "유리, 스테인리스, 아크릴수지"], ["색상", "블랙", "블랙"]], row_head=True)
    + '<p class="note">커브드와 플랫은 용량·크기·소재가 같고 병 모양만 다릅니다.</p>'
    + table("커브드 vs 플랫", ["", "커브드", "플랫"], [
        ["모양", "어깨선이 둥근 병", "곧게 뻗은 일자형 병"], ["어울리는 곳", "조리대 위에 한두 병 두기", "여러 병을 선반에 줄 맞춰 두기"]], row_head=True)
    + '<h2>수납 공간에 들어갈까요?</h2><ul class="checks"><li><b>선반 높이 20cm</b>: 뚜껑 포함 높이가 250ml 15.2cm, 400ml 21cm라 20cm 선반에는 250ml만 세워 넣을 수 있습니다. 꺼낼 때 손이 들어갈 여유도 생각하세요.</li><li><b>4병 나란히</b>: 밑면 지름이 6.5cm라 4병을 붙여 세우려면 최소 26cm 폭이 필요합니다. 병 사이 간격을 두려면 30cm 정도로 잡으세요.</li><li><b>깔때기 없이 채우기</b>: 입구 안지름이 5cm라 기름을 옮겨 담기 쉽습니다.</li></ul>'
    + '<p>기존 시노글라스 오일병과 무엇이 다른지는 <a href="/oil-bottle-guide/sinoglass-vs-blackedge/">시노글라스 vs 블랙엣지 비교</a>에 정리했습니다.</p>'
    + '<h2>핵심 포인트</h2><ul class="checks"><li>최상급 보로실리케이트 유리</li><li>환경호르몬 걱정 없는 친환경 소재</li><li>실리콘 노즐 캡으로 깔끔한 푸어링</li><li>강력한 밀폐력</li><li>위생적인 분리 세척</li><li>눈금 표기와 넓은 주입구</li></ul>'
    + '<h2>쓸 때 주의할 점</h2><ul class="checks"><li>가열 조리용으로 쓰지 마세요. 오븐·전자레인지에 넣지 않습니다.</li><li>영·유아와 어린이 손이 닿지 않는 곳에 보관하세요.</li><li>뚜껑이 깨지면 무상 교환을 안내받을 수 있습니다.</li></ul>'
    + prods([(IMG_BE_CURVED, "50% 50%", "블랙엣지 커브드 오일병", "250·400ml · 둥근 어깨선", [("naver", N_BE_CURVED), ("cafe24", P148), ("coupang", COUPANG)]),
             (IMG_BE_OIL, "50% 50%", "블랙엣지 플랫 오일병", "250·400ml · 일자형", [("naver", N_BE_FLAT), ("cafe24", P105)])]),
    [(BE + "storage/", "블랙엣지 쌀통·원두·물병"), ("/oil-bottle-guide/", "시노글라스 오일병 가이드"), (BE, "내게 맞는 블랙엣지 추천받기")],
    [SRC_BE_CURVED, SRC_BE_OIL], section="blackedge", faq_src=FAQ_BE, label="오일병")

add(BE + "storage/",
    "블랙엣지 쌀통·원두 용기·물병 | 내열유리 1100ml 보관병 | 키텐실",
    "블랙엣지 내열유리 쌀통 1100ml(쌀 약 1kg, 4.8cm 실리콘 노즐, 지름 90mm·높이 275mm), 사료 보관통, 원두 진공 보관 에어아웃 글래스, 물병 1100·1300ml.",
    "블랙엣지 쌀통·원두·물병", "냉장고 안까지 같은 디자인으로 맞추고 싶다면 블랙엣지 보관병이 좋습니다. 쌀통 1100ml는 쌀 약 1kg이 들어가고, 원두는 진공으로 공기를 빼는 에어아웃 글래스에 담습니다.",
    table("블랙엣지 보관 라인", ["제품", "용량", "특징"], [
        ["내열유리 쌀통", "1100ml (쌀 약 1kg(상품 안내 기준))", "4.8cm 실리콘 노즐, 계량 눈금 뚜껑, 5단 분리 세척, 지름 90mm·높이 275mm"],
        ["사료 보관통", "1100ml (사료 1kg)", "쌀통과 같은 보관병, 반려동물 사료용"],
        ["에어아웃 글래스", "네이버 900ml · 공식몰 900·1300·2000ml", "진공캡을 눌러 공기를 빼는 진공 밀폐, 원두용"],
        ["내열유리 물병", "1100 · 1300ml", "냉장고 물병"]], row_head=True)
    + '<ul class="checks"><li>쌀통 유리병은 열탕 소독할 수 있습니다. 뚜껑과 마개는 열탕 때 변형될 수 있어 따로 씻습니다.</li><li>유리는 직화 가열할 수 없습니다.</li><li>자세한 쌀통·원두 용기 비교는 <a href="/spice-jar-guide/canister/">쌀통·원두 보관용기 가이드</a>에 있습니다.</li></ul>'
    + prods([(IMG_BE_RICE, "50% 50%", "블랙엣지 내열유리 쌀통 1100ml", "쌀 약 1kg · 1p/3p/5p", [("naver", N_RICE), ("cafe24", P100)]),
             (IMG_BE_RICE, "50% 50%", "블랙엣지 사료 보관통 1kg", "1100ml 보관병 · 반려동물 사료", [("naver", N_BE_PET)]),
             (IMG_BE_AIR, "50% 50%", "블랙엣지 에어아웃 글래스(원두)", "진공 밀폐 · 네이버 900ml", [("naver", N_AIR), ("cafe24", P111)]),
             (IMG_BE_BOTTLE, "50% 50%", "블랙엣지 내열유리 물병", "1100·1300ml", [("cafe24", P109)])]),
    [("/spice-jar-guide/canister/", "쌀통·원두 보관용기 가이드"), (BE, "내게 맞는 블랙엣지 추천받기")],
    [SRC_S_RICE, SRC_S_AIR], section="blackedge", faq_src=FAQ_BE, label="쌀통·원두·물병")

add(BE + "spice-jar/",
    "블랙엣지 양념통 300ml vs 450ml, 2개 세트·낱개 고르기 | 키텐실",
    "블랙엣지 내열유리 양념통을 살 때 고를 것: 300ml와 450ml 중 어느 쪽, 2개 세트와 300ml 낱개, 블랙엣지 오일병·쌀통과 디자인 맞추기. 소재와 관리법은 내열유리 양념통 가이드에서.",
    "블랙엣지 양념통 고르기", "소금·설탕처럼 자주 덜어 쓰는 양념은 300ml, 대용량으로 사서 한 번에 옮겨 담는 양념은 450ml가 편합니다. 블랙엣지 오일병·쌀통과 같은 스테인리스 테두리라 조리대를 한 디자인으로 맞출 수 있습니다.",
    table("블랙엣지 양념통 구매 옵션", ["구성", "이런 분께", "판매처"], [
        ["300ml 2개 (이름 스티커 포함)", "소금·설탕을 나란히 두고 매일 덜어 쓰는 분", "공식몰, 네이버"],
        ["450ml 2개 (이름 스티커 포함)", "설탕·굵은소금을 대용량으로 옮겨 담는 분", "공식몰, 네이버"],
        ["300ml 낱개", "한 개만 추가하거나 바꾸려는 분", "네이버"]], row_head=True)
    + '<h2>블랙엣지 라인과 맞추기</h2><ul class="checks"><li>오일병(커브드·플랫 250·400ml), 쌀통 1100ml와 같은 블랙 + 스테인리스 테두리 디자인입니다.</li><li>양념통에는 ㄱ자 스테인리스 손잡이와 스테인리스 304 전용 스푼이 있어, 오일병 옆에 두어도 톤이 맞습니다.</li></ul>'
    + '<p>소재 특징(붕규산 내열유리), 식기세척기·열탕 소독·전자레인지 사용 범위, 입구 크기 같은 자세한 내용은 <a href="/spice-jar-guide/heat-resistant-glass/">내열유리 양념통 가이드</a>에 정리했습니다.</p>'
    + prods([(IMG_BE_SPICE, "50% 50%", "블랙엣지 내열유리 양념통 2p", "300·450ml · 스텐 스푼 · 스티커", [("naver", N_BE), ("cafe24", P134)]),
             (IMG_BE_SPICE, "50% 50%", "블랙엣지 내열유리 양념통 300ml", "낱개", [("naver", N_BE1)])]),
    [("/spice-jar-guide/heat-resistant-glass/", "내열유리 양념통: 소재와 관리"), (BE + "oil-bottle/", "블랙엣지 오일병"), (BE, "내게 맞는 블랙엣지 추천받기")],
    [SRC_S_BE], section="blackedge", faq_src=FAQ_BE, label="양념통")

add(BE + "faq/",
    "블랙엣지 라인업 자주 묻는 질문 | 오일병·쌀통·양념통 | 키텐실",
    "키텐실 블랙엣지 프리미엄 라인 커브드·플랫 오일병, 쌀통, 원두 보관용기, 양념통, 물병의 크기·세척·교환에 대한 자주 묻는 질문.",
    "블랙엣지 자주 묻는 질문", "블랙엣지 라인업을 고르고 쓸 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_BE),
    [(BE, "내게 맞는 블랙엣지 추천받기")],
    [SRC_BE_CURVED, SRC_BE_OIL, SRC_S_RICE, SRC_S_BE], faq_urls=[u for _, _, u in FAQ_BE], section="blackedge", faq_src=FAQ_BE)

# ---------------------------------------------------------------- 비교·문제 해결형 페이지 (2026-12-14)
add("/oil-bottle-guide/sinoglass-vs-blackedge/",
    "시노글라스 오일병 vs 블랙엣지 오일병 차이 | 키텐실",
    "키텐실 시노글라스 오일병(병 7종·S/M/G캡·뚜껑 18색)과 블랙엣지 내열유리 오일병(커브드·플랫 250·400ml)의 소재, 용량, 노즐, 디자인, 세척, 교환 조건 비교.",
    "시노글라스와 블랙엣지 오일병, 무엇이 다를까", "색과 노즐을 골라 조합하고 싶다면 시노글라스, 내열유리와 스테인리스로 통일된 고급 디자인을 원하면 블랙엣지가 맞습니다. 둘 다 실리콘 노즐로 따르고 분리 세척합니다.",
    table("시노글라스 vs 블랙엣지 오일병", ["", "키텐실 시노글라스 오일병", "키텐실 블랙엣지 오일병"], [
        ["유리", "유리병", "붕규산(보로실리케이트) 내열유리"],
        ["용량", "I 100·170·300ml, A 160·320·500ml, O 300ml (7종)", "250·400ml (커브드·플랫)"],
        ["노즐", "S캡(기본)·M캡(양방향)·G캡(자동개폐)", "실리콘 노즐 캡"],
        ["색·디자인", "뚜껑 18색, 병 모양 3종", "블랙 + 스테인리스 테두리"],
        ["크기 예시", "A 500ml 지름 73 × 높이 206mm, I 300ml 지름 55 × 높이 168mm", "400ml 지름 65 × 높이 210mm, 250ml 지름 65 × 높이 152mm"],
        ["세척", "분리 세척, 70℃ 이하 식기세척기, 열탕 소독", "분리 세척"],
        ["쓰면 안 되는 것", "냉동실, 전자레인지·오븐, 가열 조리", "가열 조리, 오븐·전자레인지"],
        ["교환", "실리콘 노즐 평생 무상 교환, 병 파손 시 평생 무상 교환(택배비 고객 부담)", "뚜껑 파손 시 무상 교환 안내"],
        ["이런 분께", "기름마다 색을 달리하거나 노즐을 골라 쓰고 싶은 분", "조리대 위 병을 고급스럽게 통일하고 싶은 분"]], row_head=True)
    + '<h2>고르는 순서</h2><ol><li>병을 여러 개 다른 색으로 구분하고 싶다 → 시노글라스</li><li>한 손으로 기울여 따르고 싶다(자동개폐) → 시노글라스 G캡</li><li>주방이 블랙·스테인리스 톤이다 → 블랙엣지</li><li>500ml 큰 병이 필요하다 → 시노글라스 A 500ml (블랙엣지는 400ml까지)</li></ol>'
    + '<p class="note">교환 조건은 <a href="/support/replacement-policy/">무상 교환 안내</a>에서 한 번에 볼 수 있습니다.</p>'
    + prods([("product/big/20241211/f3c4d5e5e51769a7d4135823095dfbff.jpg", "50% 50%", "키텐실 시노글라스 컬러 에디션 오일병", "병 7종 · S·M·G캡 · 뚜껑 18색", [("cafe24", P122), ("naver", NAVER_COLOR), ("coupang", COUPANG)]),
             (IMG_BE_CURVED, "50% 50%", "블랙엣지 커브드 오일병", "250·400ml · 내열유리", [("naver", N_BE_CURVED), ("cafe24", P148)]),
             (IMG_BE_OIL, "50% 50%", "블랙엣지 플랫 오일병", "250·400ml · 일자형", [("naver", N_BE_FLAT), ("cafe24", P105)])]),
    [("/oil-bottle-guide/nozzle/", "S캡·M캡·G캡 노즐 비교"), ("/blackedge-guide/oil-bottle/", "블랙엣지 오일병 자세히"), ("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DETAIL, SRC_BE_CURVED, SRC_BE_OIL, SRC_AS], label="시노글라스 vs 블랙엣지")

add("/oil-bottle-guide/drip-free/",
    "기름 안 흐르는 오일병 고르는 법 | 흘러내림 원인과 노즐 선택 | 키텐실",
    "오일병 옆면으로 기름이 흐르는 이유와 막는 법. 실리콘 노즐 밀착, 따른 뒤 세우는 법, 자동개폐 G캡, 끈적임 세척까지 키텐실 시노글라스 오일병 기준으로 정리.",
    "기름이 안 흐르는 오일병 고르는 법", "기름이 병 옆으로 흐르는 건 따른 뒤 입구에 남은 기름이 병을 타고 내려오기 때문입니다. 입구에 밀착되는 실리콘 노즐을 고르고, 따른 뒤 병을 천천히 세우면 대부분 막을 수 있습니다.",
    '<h2>왜 기름이 병을 타고 흐를까요?</h2><ul class="checks"><li><b>입구에 남은 기름</b>: 따르고 병을 세울 때 입구 끝에 맺힌 기름이 바깥으로 흘러내립니다.</li><li><b>노즐 틈</b>: 노즐이 입구에 끝까지 끼워지지 않으면 틈으로 기름이 샙니다.</li><li><b>빠르게 세우기</b>: 병을 급하게 세우면 끊기지 않은 기름 줄기가 병에 묻습니다.</li></ul>'
    + '<h2>고를 때 볼 것</h2>'
    + table("흘러내림을 줄이는 선택", ["선택", "이유", "키텐실 제품"], [
        ["실리콘 노즐이 입구에 밀착", "따른 뒤 기름이 노즐 안쪽으로 되돌아가 바깥에 덜 묻음", "시노글라스 S캡(기본 노즐)"],
        ["양 조절 노즐", "조금 따를 때 가는 줄기로 나와 넘치지 않음", "시노글라스 M캡(양방향)"],
        ["자동개폐 뚜껑", "세우면 닫혀 먼지·기름 맺힘이 적음", "시노글라스 G캡, 그래비티 오토캡 5개 세트"],
        ["분리 세척", "노즐에 낀 기름때를 씻어 끈적임을 없앰", "노즐·뚜껑 분리, 70℃ 이하 식기세척기"]], row_head=True)
    + '<h2>이미 끈적해졌다면</h2><ol><li>노즐과 뚜껑을 분리합니다.</li><li>따뜻한 물에 주방세제를 풀어 담갔다가 부드러운 솔로 씻습니다.</li><li>물기를 완전히 말린 뒤 노즐을 입구에 끝까지 끼웁니다.</li></ol>'
    + '<p class="note">실리콘 노즐이 늘어나 틈이 생겼다면 키텐실 실리콘 노즐 평생 무상 교환을 이용하세요(발송 택배비 고객 부담).</p>'
    + prods([("product/big/20241211/f3c4d5e5e51769a7d4135823095dfbff.jpg", "50% 50%", "키텐실 시노글라스 컬러 에디션 오일병", "S·M·G캡 · 병 7종 · 뚜껑 18색", [("cafe24", P122), ("naver", NAVER_COLOR), ("coupang", COUPANG)])]),
    [("/oil-bottle-guide/nozzle/", "S캡·M캡·G캡 노즐 비교"), ("/oil-bottle-guide/care/", "오일병 세척과 관리"), ("/oil-bottle-guide/", "내게 맞는 오일병 추천받기")],
    [SRC_DETAIL, SRC_AS], label="기름 안 흐르는 오일병")


# ---------------------------------------------------------------- 주방 필수템 가이드 (칼갈이·채칼·거품기)
K = "/kitchen-essentials-guide/"
P153, P149 = CF + "153", CF + "149"
N_SHARP, N_SLICER, N_FROTH = (NB + i for i in ("13093827547", "13664998045", "13626285684"))
IMG_KIT = W_IMG + "20260715/1d80e20d5872769ced50d0ce14d90344.jpg"
IMG_SHARP = "product/big/20260212/e9363c3631e300b4558be31b22f8473a.jpg"
SRC_K_SHARP = "키텐실 프리미엄 전동칼갈이 상품 상세와 제품 사양"
SRC_K_SLICER = "키텐실 만능채칼 7종 세트 상품 상세와 제품 사양"
SRC_K_FROTH = "키텐실 커버형 전동 거품기 상품 상세와 제품 사양"

KIT_TABS = [
    (K, "추천받기"),
    (K + "knife-sharpener/", "전동 칼갈이"),
    (K + "slicer/", "만능 채칼"),
    (K + "milk-frother/", "전동 거품기"),
    (K + "faq/", "자주 묻는 질문"),
]
FAQ_K = [
    ("전동 칼갈이는 어떻게 쓰나요?", "칼날을 연마 슬롯에 넣고 손잡이 쪽에서 칼끝까지 사용자 쪽으로 일정한 힘과 속도로 당깁니다. 각 단계의 왼쪽과 오른쪽 슬롯을 번갈아 쓰고, 연마 중에는 칼을 비틀지 않습니다.", K + "knife-sharpener/"),
    ("키텐실 전동 칼갈이는 몇 단계인가요?", "다이아몬드와 세라믹 연마석으로 된 3단계 연마입니다. 모든 단계를 15도 각도에 맞춰 설계해 칼날 각도를 일정하게 유지합니다.", K + "knife-sharpener/"),
    ("전동 칼갈이는 충전식인가요?", "리튬이온 배터리가 들어 있는 충전식입니다. 동봉된 C타입 케이블이나 5V 정격 충전기로 충전하고, 충전 중에는 사용하지 않습니다. 고속 충전기는 배터리 수명에 영향을 줄 수 있어 권장하지 않습니다.", K + "knife-sharpener/"),
    ("칼갈이를 쓰면 칼이 닳지 않나요?", "세라믹 연마는 칼날을 깎아 내기보다 흐트러진 날을 정돈하는 과정이라고 안내합니다. 칼이 무뎌졌을 때 주기적으로 쓰면 칼을 더 오래 쓸 수 있습니다.", K + "knife-sharpener/"),
    ("전동 칼갈이 크기와 사양은?", "약 28 × 8.5 × 6.6cm이며 모델명 H1233, 정격전압 DC 3.7V, 소비전력 12W입니다. KC 인증을 받았고 품질보증기간은 최초 구매일로부터 1년입니다.", K + "knife-sharpener/"),
    ("빵칼이나 가위도 갈 수 있나요?", "상품 안내에는 톱니칼·가위 연마에 대한 설명이 없습니다. 쓰기 전에 키텐실 고객센터(0507-1338-0615)에 문의해 주세요.", K + "knife-sharpener/"),
    ("만능 채칼 7종에는 어떤 칼날이 있나요?", "12mm·6mm 큐브 칼날(깍둑썰기·다지기), 일반 채칼, 얇은 채칼, 2mm 슬라이서, 웨이브 커터, 슈레더(강판) 7가지입니다.", K + "slicer/"),
    ("채칼 세트 구성품은 무엇인가요?", "본체, 누름판, 트레이, 서랍, 안전홀더와 교체형 칼날 7종입니다. 크기는 26 × 14 × 12cm입니다.", K + "slicer/"),
    ("채칼로 깍둑썰기는 어떻게 하나요?", "트레이 위에 본체를 올리고 누름판에 큐브 칼날을 끼운 뒤, 적당한 크기로 자른 재료를 올려 누름판을 눌러 내립니다. 12mm는 큼직한 깍둑썰기, 6mm는 잘게 다지기에 맞습니다.", K + "slicer/"),
    ("손 다치지 않게 채칼을 쓰려면?", "재료가 작아지면 맨손 대신 안전홀더로 재료를 잡고 밀어 쓰세요. 큐브 칼날은 누름판으로 위에서 눌러 쓰는 방식이라 손이 칼날에 닿지 않습니다.", K + "slicer/"),
    ("웨이브 커터로 와플 모양을 낼 수 있나요?", "재료를 90도씩 돌려 가며 교차해 썰면 벌집 모양을 낼 수 있습니다. 재료 크기와 힘 조절에 따라 모양 차이가 있을 수 있습니다.", K + "slicer/"),
    ("전동 거품기로 무엇을 할 수 있나요?", "고속은 라테용 쫀쫀한 밀크폼, 저속은 튐 없는 혼합에 맞습니다. 우유 거품기 전용이라 머랭·생크림 같은 베이킹 용도로는 쓰기 어렵습니다.", K + "milk-frother/"),
    ("거품기 커버는 어떤 역할을 하나요?", "일체형 커버를 씌워 거품기 헤드를 먼지와 오염에서 지키며 보관합니다. 세척 후 헤드가 밖에 드러나지 않아 위생적이고, 서랍이나 캠핑 가방에 넣기도 편합니다.", K + "milk-frother/"),
    ("전동 거품기는 어떻게 충전하나요?", "C타입으로 충전하는 무선 충전식입니다(DC 3.7V, 500mAh). 전용 케이블이나 같은 전압의 케이블로 충전해 주세요.", K + "milk-frother/"),
    ("거품기를 물에 통째로 씻어도 되나요?", "본체는 방수가 되지 않습니다. 헤드 부분만 물로 씻고 본체는 마른 천으로 닦아 주세요.", K + "milk-frother/"),
    ("거품기 색상은 무엇이 있나요?", "블랙과 라이트 베이지 2가지입니다.", K + "milk-frother/"),
    ("거품기를 오래 돌려도 되나요?", "모터 과열을 막기 위해 한 번에 2분 이내로 쓰는 것을 권장합니다. 가정용 제품이라 영업용으로는 맞지 않습니다.", K + "milk-frother/"),
    ('칼갈이를 처음 쓰는데 잘 안 갈리는 것 같아요.', '각 단계에서 왼쪽·오른쪽 슬롯을 번갈아 여러 번 당겨 주세요. 칼을 누르거나 비틀지 말고 일정한 힘과 속도로 당기는 것이 중요합니다. 많이 무뎌진 칼은 여러 번 반복해야 날이 섭니다.', '/kitchen-essentials-guide/knife-sharpener/'),
    ('채칼로 무를 썰면 재료가 튀어요.', '투명 트레이 위에 본체를 올려 썬 재료가 트레이에 모이게 하고, 재료를 안전홀더로 잡아 일정한 힘으로 밀어 주세요. 큰 재료는 먼저 칼날 폭에 맞게 잘라 넣으면 덜 튑니다.', '/kitchen-essentials-guide/slicer/'),
    ('당근을 썰었더니 채칼에 색이 배었어요.', '당근·비트처럼 색이 진한 채소는 플라스틱에 색이 배기 쉽습니다. 쓰고 바로 씻으면 덜 남습니다.', '/kitchen-essentials-guide/slicer/'),
    ('우유 거품이 잘 안 나요.', '헤드가 우유에 완전히 잠긴 상태에서 켜고, 넓은 그릇보다 깊은 컵을 쓰세요. 우유 양이 너무 적어도 거품이 덜 납니다.', '/kitchen-essentials-guide/milk-frother/'),
    ('거품기가 세서 우유가 튀어요.', '저속으로 시작하고, 헤드를 우유에 잠근 뒤 켜고 끈 다음 꺼내세요. 깊은 컵을 쓰면 덜 튑니다.', '/kitchen-essentials-guide/milk-frother/'),
    ('전동 칼갈이는 무엇을 보고 골라야 하나요?', '연마 단계 수와 연마 각도를 먼저 보세요. 거친 연마부터 마무리까지 단계가 나뉘고 각도가 고정되면 처음 써도 날이 고르게 섭니다. 키텐실 프리미엄 전동 칼갈이는 다이아몬드+세라믹 3단계, 모든 단계 15도에 충전식입니다.', '/kitchen-essentials-guide/knife-sharpener/'),
    ('우유 거품기는 가열형과 핸디형 중 무엇이 좋나요?', '우유 데우기부터 거품까지 버튼 하나로 하려면 가열형, 값이 부담 없고 어떤 컵에서나 쓰려면 핸디형이 맞습니다. 키텐실 커버형 전동 거품기는 2단 속도·C타입 충전 핸디형으로, 따뜻한 거품은 우유를 먼저 데운 뒤 냅니다.', '/kitchen-essentials-guide/milk-frother/'),
    ('채칼은 단일 채칼과 다기능 세트 중 무엇이 좋나요?', '무채 하나만 자주 썰면 단일 채칼로 충분하지만, 슬라이스·깍둑썰기·강판까지 쓰려면 칼날을 바꾸는 다기능 세트가 낫습니다. 키텐실 만능채칼은 칼날 7종에 누름판·안전홀더·트레이가 들어 있습니다.', '/kitchen-essentials-guide/slicer/'),
    ('전동 칼갈이 연마 가루는 어떻게 치우나요?', '사용 후 전원을 끄고 연마 분진이 모이는 부분을 분리해 털어 내면 됩니다. 분진을 깔끔하게 처리하도록 만든 구조라고 안내합니다.', K + "knife-sharpener/"),
    ('전동 거품기 저속과 고속은 언제 쓰나요?', '핫초코처럼 가루를 우유에 섞을 때는 가루가 날리지 않게 저속, 달걀을 풀거나 라테용 쫀쫀한 우유 거품을 낼 때는 고속을 씁니다.', K + "milk-frother/"),
    ('전동 거품기는 어떻게 세척하나요?', '맑은 물을 담은 컵에 헤드를 넣고 잠깐 작동시킨 뒤 물기를 털어 내고 커버를 씌우면 됩니다. 본체는 방수가 아니니 물에 담그지 마세요.', K + "milk-frother/"),
    ('채칼로 썬 재료는 어디에 담나요?', '썬 재료가 본체 아래 서랍형 용기에 바로 모여 흩어지지 않고, 그대로 덮어 보관할 수도 있습니다. 쓰고 나면 칼날과 부품을 하나로 모아 정리합니다.', K + "slicer/"),
]

KIT_HUB_BODY = f'''
<section class="hub-hero"><div class="wrap-wide">
  <p class="eyebrow">키텐실 주방 필수템 가이드</p>
  <h1>주방 필수템 고르는 법</h1>
  <p class="lead">무뎌진 칼, 오래 걸리는 채썰기, 집에서 만드는 라테. 매일 번거로운 일 하나를 골라 주세요. 맞는 도구를 알려드려요.</p>
  <div class="finder-hero" id="finder">
    <div class="finder-photo">
      <img src="{IMG_KIT}" alt="키텐실 만능채칼 7종 세트" width="1000" height="1000" fetchpriority="high">
      <span class="tag">전동 칼갈이 · 만능 채칼 · 전동 거품기</span>
    </div>
    <div class="finder-panel">
      <h2>내게 맞는 주방 도구 찾기</h2>
      <p class="finder-intro">질문 하나에 답하면 맞는 도구와 추천 이유를 보여드립니다. 개인정보는 묻지 않습니다.</p>
      <div data-tree-finder aria-live="polite"><noscript><p>추천 도구는 JavaScript가 필요합니다. 위 메뉴의 주제별 안내를 참고해 주세요.</p></noscript></div>
      <div class="presets">
        <p>이런 분께 바로 추천</p>
        <ul>
          <li><button type="button" data-tree-preset="knife">칼이 잘 안 들어요</button></li>
          <li><button type="button" data-tree-preset="slice">채썰기·다지기가 오래 걸려요</button></li>
          <li><button type="button" data-tree-preset="latte">집에서 라테를 만들어요</button></li>
        </ul>
      </div>
    </div>
  </div>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>세 가지 도구, 이럴 때 필요해요</h2>
  {table("주방 필수템 비교", ["도구", "이럴 때", "핵심 특징"], [
      ["전동 칼갈이", "토마토 껍질이 미끄러지고 칼질에 힘이 들어갈 때", "다이아몬드+세라믹 3단계 연마, 모든 단계 15도, 충전식"],
      ["만능 채칼 7종", "김장·반찬 준비로 채썰기·깍둑썰기가 많을 때", "교체형 칼날 7종, 누름판으로 큐브 썰기, 안전홀더"],
      ["전동 거품기", "집에서 라테·카푸치노를 만들 때", "2단 속도, C타입 충전, 일체형 커버 보관"]], row_head=True)}
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>종류별로 알아보기</h2>
  <ul class="topics">
    <li><a href="{K}knife-sharpener/"><b>전동 칼갈이</b><span>3단계 연마, 15도 각도, 사용법과 주의사항</span><em>자세히 보기 →</em></a></li>
    <li><a href="{K}slicer/"><b>만능 채칼 7종</b><span>칼날 7가지, 큐브 썰기, 안전하게 쓰는 법</span><em>자세히 보기 →</em></a></li>
    <li><a href="{K}milk-frother/"><b>전동 거품기</b><span>밀크폼 만들기, 충전·세척·보관</span><em>자세히 보기 →</em></a></li>
  </ul>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>많이 묻는 질문</h2>
  <div class="quick">
    {"".join(f'<details><summary>{q}</summary><p>{a} <a href="{u}">자세히 보기</a></p></details>' for q, a, u in FAQ_K[:5])}
  </div>
  <a class="more" href="{K}faq/">질문 더 보기 →</a>
</div></section>

<section class="block"><div class="wrap-wide">
  <h2>가이드에 나온 상품</h2>
  {prods([
    (IMG_SHARP, "50% 50%", "키텐실 프리미엄 전동 칼갈이", "3단계 연마 · 15도 · 충전식", [("naver", N_SHARP), ("coupang", COUPANG)]),
    ("product/big/20260715/1d80e20d5872769ced50d0ce14d90344.jpg", "50% 50%", "키텐실 만능채칼 7종 세트", "교체형 칼날 7종 · 큐브 썰기", [("cafe24", P153), ("naver", N_SLICER)]),
    ("product/big/20261116/8a65d03748223d1253984247048a71ef.jpg", "50% 50%", "키텐실 커버형 전동 거품기", "2단 속도 · C타입 충전 · 블랙/라이트 베이지", [("cafe24", P149), ("naver", N_FROTH)]),
  ])}
</div></section>
'''

add(K + "knife-sharpener/",
    "전동 칼갈이 사용법과 고르는 법 | 3단계 연마 15도 | 키텐실",
    "무뎌진 칼을 집에서 다듬는 키텐실 프리미엄 전동 칼갈이: 다이아몬드+세라믹 3단계 연마, 모든 단계 15도, 충전식(C타입), KC 인증. 사용법, 주의사항, 사양.",
    "전동 칼갈이", "칼이 무뎌졌다면 전동 칼갈이로 날을 다시 세울 수 있습니다. 키텐실 프리미엄 전동 칼갈이는 다이아몬드와 세라믹으로 3단계 연마하고, 모든 단계를 15도에 맞춰 칼날 각도를 일정하게 유지합니다.",
    table("키텐실 프리미엄 전동 칼갈이", ["항목", "내용"], [
        ["연마", "다이아몬드 + 세라믹 3단계, 모든 단계 15도"], ["크기", "약 28 × 8.5 × 6.6cm"], ["모델명", "H1233"],
        ["전원", "리튬이온 배터리 충전식(C타입), 정격전압 DC 3.7V, 소비전력 12W"], ["인증", "KC 인증"], ["품질보증", "최초 구매일로부터 1년"]], row_head=True)
    + '<h2>칼은 왜 관리해야 할까요?</h2><ul class="checks"><li><b>안전</b>: 무딘 칼은 힘을 줘야 해서 미끄러지기 쉽습니다. 날이 선 칼은 적은 힘으로 정확하게 썰립니다.</li><li><b>칼 수명</b>: 주기적으로 날을 정돈하면 교체 주기가 길어집니다.</li><li><b>각도가 핵심</b>: 숫돌은 손으로 각도를 맞추기 어렵지만, 전동 칼갈이는 슬롯이 각도를 잡아 줘 처음 쓰는 분도 일정하게 갈 수 있습니다.</li></ul>'
    + '<h2>이렇게 쓰세요</h2><ol><li>전원을 켭니다. 작동 후 약 1초 뒤에 연마석이 돌기 시작하는 안전 설계입니다.</li><li>칼날을 슬롯에 넣고 손잡이 쪽에서 칼끝까지 사용자 쪽으로 당깁니다. 바깥쪽으로 밀지 않습니다.</li><li>각 단계의 왼쪽·오른쪽 슬롯을 번갈아 쓰며, 일정한 힘과 속도를 유지합니다.</li></ol>'
    + '<h2>주의사항</h2><ul class="checks"><li>연마 중 칼을 비틀지 마세요.</li><li>연마 슬롯 외 다른 부분에 손을 넣지 마세요.</li><li>젖은 손으로 쓰거나 물에 닿지 않게 하세요.</li><li>충전 중에는 쓰지 마세요. 동봉된 C타입 케이블이나 5V 정격 충전기를 쓰고, 고속 충전기는 권장하지 않습니다.</li><li>어린이 손이 닿지 않는 곳에 보관하세요.</li></ul>'
    + '<p class="note">톱니칼·가위 연마는 상품 안내에 없으니 고객센터(0507-1338-0615)에 먼저 문의해 주세요.</p>'
    + prods([(IMG_SHARP, "50% 50%", "키텐실 프리미엄 전동 칼갈이", "3단계 연마 · 15도 · 충전식", [("naver", N_SHARP), ("coupang", COUPANG)])]),
    [(K + "slicer/", "만능 채칼 7종"), (K, "내게 맞는 주방 도구 추천받기")],
    [SRC_K_SHARP], section="kitchen", faq_src=FAQ_K, label="전동 칼갈이")

add(K + "slicer/",
    "만능 채칼 7종 세트 | 채썰기·깍둑썰기·다지기 칼날 고르는 법 | 키텐실",
    "칼날 7가지를 바꿔 끼우는 키텐실 만능채칼: 12mm·6mm 큐브, 일반·얇은 채칼, 2mm 슬라이서, 웨이브 커터, 슈레더. 누름판 큐브 썰기, 안전홀더, 26×14×12cm.",
    "만능 채칼 7종", "채썰기·슬라이스·깍둑썰기를 한 도구로 하려면 칼날을 바꿔 끼우는 만능 채칼이 편합니다. 키텐실 만능채칼 세트는 스테인리스 칼날 7종으로 무·양배추·감자·양파를 원하는 모양으로 썹니다.",
    table("칼날 7종", ["칼날", "모양", "어울리는 요리"], [
        ["12mm 큐브 칼날", "큼직한 깍둑썰기", "카레, 깍두기, 볶음밥 재료"],
        ["6mm 큐브 칼날", "잘게 다지기", "양파·당근 다짐, 볶음밥"],
        ["일반 채칼", "보통 굵기 채", "무생채, 볶음"],
        ["얇은 채칼", "가는 채", "양배추 샐러드, 무채"],
        ["2mm 슬라이서", "얇은 슬라이스", "오이·감자 슬라이스"],
        ["웨이브 커터", "물결 모양, 90도 교차 시 벌집 모양", "감자칩, 장식용 채소"],
        ["슈레더(강판)", "곱게 간 형태", "감자전, 무즙"]], row_head=True)
    + '<p class="note">어울리는 요리는 고르는 데 참고할 예시입니다.</p>'
    + table("만능채칼 세트 사양", ["항목", "내용"], [
        ["구성", "본체, 누름판, 트레이, 서랍, 안전홀더, 교체형 칼날 7종"], ["크기", "26 × 14 × 12cm"], ["소재", "ABS, PP, PS, 스테인리스"]], row_head=True)
    + '<h2>큐브 칼날 쓰는 법</h2><ol><li>투명 트레이 위에 본체를 올립니다.</li><li>누름판의 버튼을 눌러 열고 큐브 칼날을 끼웁니다.</li><li>재료를 적당한 크기로 잘라 칼날 위에 올리고 누름판을 눌러 내립니다.</li></ol>'
    + '<h2>채칼·슬라이서 쓰는 법</h2><ol><li>트레이 위에 본체를 올리고 쓸 칼날을 끼웁니다.</li><li>재료를 안전홀더로 잡고 앞뒤로 밀어 썹니다. 썬 재료는 아래 트레이에 모입니다.</li></ol>'
    + '<h2>안전하게 쓰려면</h2><ul class="checks"><li>재료가 작아지면 맨손 대신 안전홀더를 쓰세요.</li><li>칼날을 바꿀 때는 날 부분을 잡지 마세요.</li><li>재료의 크기와 힘 조절에 따라 썬 모양이 조금씩 다를 수 있습니다.</li></ul>'
    + prods([("product/big/20260715/1d80e20d5872769ced50d0ce14d90344.jpg", "50% 50%", "키텐실 만능채칼 7종 세트", "교체형 칼날 7종 · 큐브 썰기", [("cafe24", P153), ("naver", N_SLICER)])]),
    [(K + "knife-sharpener/", "전동 칼갈이"), (K, "내게 맞는 주방 도구 추천받기")],
    [SRC_K_SLICER], section="kitchen", faq_src=FAQ_K, label="만능 채칼")

add(K + "milk-frother/",
    "전동 우유 거품기 | 홈카페 밀크폼 만들기, 충전·세척 | 키텐실",
    "집에서 라테 밀크폼을 만드는 키텐실 커버형 전동 거품기: 2단 속도(고속 밀크폼·저속 혼합), C타입 충전, 304 스테인리스 이중코일, 일체형 커버, 블랙·라이트 베이지.",
    "전동 거품기", "집에서 라테나 카푸치노를 만들 때는 충전식 우유 거품기 하나면 밀크폼을 낼 수 있습니다. 키텐실 커버형 전동 거품기는 2단 속도와 C타입 충전, 쓰고 나서 헤드를 덮는 일체형 커버가 특징입니다.",
    table("키텐실 커버형 전동 거품기", ["항목", "내용"], [
        ["속도", "2단계: 고속(쫀쫀한 밀크폼), 저속(튐 없는 혼합)"], ["헤드", "이중코일 304 스테인리스"], ["전원", "무선 충전식, C타입 충전, DC 3.7V 500mAh"],
        ["보관", "일체형 커버"], ["색상", "블랙, 라이트 베이지"], ["모델명", "KJBQ-F33DX"], ["인증", "KC 전기안전·전파 인증"]], row_head=True)
    + '<h2>밀크폼 만드는 법</h2><ol><li>깊은 컵이나 피처에 우유를 담습니다. 거품이 부풀 자리를 남겨 두세요.</li><li>헤드를 우유에 완전히 잠기게 넣은 뒤 고속으로 켭니다.</li><li>원하는 거품이 나면 끄고 꺼낸 뒤, 커피 위에 부어 라테를 완성합니다.</li></ol>'
    + '<p class="note">우유 양과 온도에 따라 거품 양이 달라집니다. 넓은 그릇보다 깊은 컵에서 써야 덜 튑니다.</p>'
    + '<h2>쓰고 보관할 때</h2><ul class="checks"><li><b>세척</b>: 본체는 방수가 되지 않습니다. 헤드만 물로 씻고 본체는 마른 천으로 닦으세요.</li><li><b>보관</b>: 일체형 커버를 씌우면 헤드가 먼지와 오염에서 지켜지고, 서랍이나 캠핑 가방에 넣기 편합니다.</li><li><b>사용 시간</b>: 모터 과열을 막기 위해 한 번에 2분 이내로 쓰세요.</li><li><b>충전</b>: 전용 케이블이나 같은 전압의 케이블을 쓰세요.</li></ul>'
    + '<h2>이런 용도는 맞지 않아요</h2><ul class="checks"><li>우유 거품기 전용이라 머랭·생크림 같은 베이킹에는 쓰기 어렵습니다.</li><li>점성이 높거나 수분이 적은 재료는 고장의 원인이 될 수 있습니다.</li><li>헤드를 무리하게 당기거나 구부리지 마세요.</li><li>가정용 제품이라 영업용으로는 맞지 않습니다.</li></ul>'
    + prods([("product/big/20261116/8a65d03748223d1253984247048a71ef.jpg", "50% 50%", "키텐실 커버형 전동 거품기", "2단 속도 · C타입 충전 · 블랙/라이트 베이지", [("cafe24", P149), ("naver", N_FROTH)])]),
    [("/grinder-guide/", "전동 그라인더 가이드"), (K, "내게 맞는 주방 도구 추천받기")],
    [SRC_K_FROTH], section="kitchen", faq_src=FAQ_K, label="전동 거품기")

add(K + "faq/",
    "주방 필수템 자주 묻는 질문 | 전동 칼갈이·만능 채칼·전동 거품기 | 키텐실",
    "전동 칼갈이 사용법과 충전, 만능 채칼 칼날 7종과 안전한 사용, 전동 우유 거품기 밀크폼·세척·보관까지 자주 묻는 질문.",
    "주방 필수템 자주 묻는 질문", "전동 칼갈이, 만능 채칼, 전동 거품기를 고르고 쓸 때 가장 많이 묻는 질문을 모았습니다.",
    "".join(f'<article class="qa"><h2>{q}</h2><p class="answer">{a}</p><p><a href="{u}">자세히 보기 →</a></p></article>' for q, a, u in FAQ_K),
    [(K, "내게 맞는 주방 도구 추천받기")],
    [SRC_K_SHARP, SRC_K_SLICER, SRC_K_FROTH], faq_urls=[u for _, _, u in FAQ_K], section="kitchen", faq_src=FAQ_K)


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
    "wine": {"base": "/wine-guide/", "name": "와인", "title": "와인용품 고르는 법", "tabs": WINE_TABS,
             "cta": "와인용품 추천받기", "cta_text": "나에게 맞는 와인용품이 궁금하다면",
             "scripts": f'<script src="/assets/wine-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
    "spice": {"base": "/spice-jar-guide/", "name": "양념통", "title": "양념통 고르는 법", "tabs": SPICE_TABS,
              "cta": "양념통 추천받기", "cta_text": "나에게 맞는 양념통이 궁금하다면",
              "scripts": f'<script src="/assets/spice-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
    "blackedge": {"base": "/blackedge-guide/", "name": "블랙엣지 라인업", "title": "블랙엣지 라인업 고르는 법", "tabs": BE_TABS,
                  "cta": "블랙엣지 추천받기", "cta_text": "나에게 맞는 블랙엣지 제품이 궁금하다면",
                  "scripts": f'<script src="/assets/blackedge-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
    "kitchen": {"base": "/kitchen-essentials-guide/", "name": "주방 필수템", "title": "주방 필수템 고르는 법", "tabs": KIT_TABS,
                "cta": "주방 도구 추천받기", "cta_text": "나에게 맞는 주방 도구가 궁금하다면",
                "scripts": f'<script src="/assets/kitchen-config.js?v={ASSET_V}"></script>\n<script src="/assets/tree-finder.js?v={ASSET_V}" defer></script>'},
}


def header(active):
    cats = '<li><a href="/"' + (' aria-current="page"' if active == "home" else "") + '>전체</a></li>'
    cats += "".join(f'<li><a href="{v["base"]}"{" aria-current=" + chr(34) + "page" + chr(34) if active == k else ""}>{v["name"]}</a></li>' for k, v in SECTIONS.items())
    cats += "".join(f'<li><span class="cat-soon">{c["name"]}<small>준비 중</small></span></li>' for c in [c for c in CATEGORIES if not c["live"]][:2])
    return f'''<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-head">
  <div class="wrap-wide" style="display:flex;align-items:center;justify-content:space-between;height:52px">
    <a class="logo" href="/">Kitensil<span>주방 가이드</span></a>
    <nav class="gnav" aria-label="구매처">
      <span class="gnav-partner">{partner_link("공구 문의", "header")}</span>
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
    <div><h2>주방 가이드</h2><ul>{cats}<li><a href="/photos/">사진으로 보기</a></li><li><a href="/about/">키텐실 소개</a></li><li><a href="/support/replacement-policy/">무상 교환 안내</a></li><li>{partner_link()}</li></ul></div>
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
    # 같은 질문을 여러 페이지에 중복 마크업하지 않도록 FAQPage는 '자주 묻는 질문' 모음 페이지에만 넣는다.
    # 주제 페이지와 허브는 같은 질문을 화면에 보여 주되 마크업하지 않는다.
    if faq and path.endswith("/faq/"):
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    return {"@context": "https://schema.org", "@graph": graph}


def crumbs_html(crumbs):
    parts = [f'<a href="{h}">{n}</a>' for h, n in crumbs[:-1]] + [f'<span aria-current="page">{crumbs[-1][1]}</span>']
    return '<p class="crumbs">' + '<span>›</span>'.join(parts) + '</p>'


# ---------------------------------------------------------------- 유형별 추천 (AI 답변 구조에 맞춘 블록, 2026-12-14)
def picks(h2, intro, groups):
    """groups: [(type_name, type_desc, [(product, who, feats)])]"""
    out = [f'<section class="picks"><h2>{h2}</h2><p>{intro}</p>']
    for name, desc, items in groups:
        out.append(f'<h3>{name}</h3><p>{desc}</p><ul class="pick-list">')
        for prod, who, feats in items:
            out.append(f'<li><b>{prod}</b><br><span>추천 대상: {who}</span><br><span>주요 특징: {feats}</span></li>')
        out.append('</ul>')
    out.append('</section>')
    return "".join(out)

PICKS_OIL = picks("오일병 추천: 쓰는 방식별로 고르기",
    "오일병은 따르는 방식과 세척 편의성으로 고르면 실패가 적습니다. 키텐실은 누적 650만 병 이상 판매된 시노글라스 오일병을 중심으로 방식별 제품을 갖추고 있습니다. 기름이 흐르는 게 고민이면 <a href=\"/oil-bottle-guide/drip-free/\">기름 안 흐르는 오일병 고르는 법</a>, 블랙엣지와 비교하려면 <a href=\"/oil-bottle-guide/sinoglass-vs-blackedge/\">시노글라스 vs 블랙엣지</a>를 보세요.",
    [("흘러내림이 적은 실리콘 노즐형", "실리콘 노즐이 병 입구에 밀착돼 따른 뒤 기름이 병을 타고 흐르는 일이 적고, 노즐·뚜껑을 분리해 씻을 수 있습니다.",
      [("키텐실 시노글라스 컬러 에디션 오일병 (S캡, 100~500ml)", "처음 오일병을 바꾸는 분, 기름·간장·식초를 소분해 쓰는 분", "기본 실리콘 노즐 S캡, 병 7종, 뚜껑 18색, 실리콘 노즐 평생 무상 교환"),
       ("키텐실 시노글라스 오일병 5개 세트 (170·300·500ml)", "여러 기름을 같은 병으로 한 번에 정리하려는 분", "같은 용량 병 5개, 블랙·그레이·베이지·세이지·화이트")]),
     ("양을 조절하는 양방향 노즐형", "입구가 두 개라 조금 따를 때와 많이 따를 때를 나눠 씁니다.",
      [("키텐실 시노글라스 컬러 에디션 오일병 (M캡)", "참기름처럼 조금씩, 식용유처럼 넉넉히 따르는 일이 모두 많은 분", "특허 등록 양방향 멀티캡, 뚜껑 18색")]),
     ("한 손으로 쓰는 자동개폐형", "병을 기울이면 뚜껑이 열리고 세우면 닫혀 요리 중 한 손으로 따를 수 있습니다.",
      [("키텐실 시노글라스 컬러 에디션 오일병 (G캡)", "볶음·부침처럼 불 앞에서 자주 따르는 분", "그래비티캡, 화이트·블랙·옐로우"),
       ("키텐실 그래비티 오토캡 오일병 5개 세트 (160·320·500ml)", "자동개폐 병을 여러 개 맞추려는 분", "같은 용량 5개, 식약처 검사를 받은 유리병")]),
     ("팬에 뿌리는 스프레이형", "에어프라이어나 팬 코팅처럼 기름을 얇게 쓰려면 스프레이가 맞습니다.",
      [("키텐실 버티컬 오일스프레이 100ml", "팬 위에 바로 뿌리고 싶은 분", "위에서 아래로 뿌리는 수직분사, 스노우화이트·샌드베이지"),
       ("키텐실 이지 오일스프레이 260ml", "한 번 채워 오래 쓰려는 분", "가벼운 레버, 흐르지 않는 돌출형 노즐")]),
     ("내열유리·스테인리스 프리미엄형", "보로실리케이트 내열유리에 스테인리스 테두리를 두른 고급 라인입니다.",
      [("키텐실 블랙엣지 커브드·플랫 오일병 (250·400ml)", "조리대 위에 두고 보이는 병을 고급스럽게 맞추려는 분", "입구 50mm, 눈금, 실리콘 노즐 캡, 분리 세척")])])

PICKS_GRINDER = picks("후추 그라인더 추천: 방식별로 고르기",
    "후추 그라인더는 한 손으로 편하게 쓰는 전동형과 손으로 돌리는 수동형, 갈 재료에 맞는 날 소재로 고릅니다.",
    [("한 손으로 쓰는 전동형", "버튼만 누르면 갈려 요리 중 한 손으로 간을 맞추기 편합니다.",
      [("키텐실 충전식 전동 소금·후추 그라인더", "요리 중 자주 후추를 갈거나 손힘이 약한 분", "USB-C 충전, 5단계 굵기 조절, 세라믹 버, 5가지 색")]),
     ("스테인리스 수동형", "전기 없이 오래 쓰고, 굵기를 레버로 조절합니다.",
      [("시노글라스 소금 후추 그라인더 (스테인리스)", "식탁에 두고 소금·후추를 직접 갈아 쓰는 분", "304 스테인리스, 세라믹 연마심, 레버로 굵기 조절")]),
     ("깨까지 가는 세라믹 수동형", "녹이 슬지 않는 세라믹 날이라 깨·소금·통후추를 함께 씁니다.",
      [("키텐실 세라믹 그라인더 160ml (깨갈이)", "통깨를 자주 갈아 쓰는 분", "세라믹 날, 굵기 조절, 화이트·블랙")]),
     ("치즈·견과류 전용", "경성 치즈와 견과류는 전용 그라인더가 잘 갈립니다.",
      [("키텐실 치즈&견과류 전동 그라인더", "파스타·샐러드에 파르미지아노를 자주 올리는 분", "경성 치즈·견과류 분쇄")])])

PICKS_STOPPER = picks("와인 스토퍼 추천: 와인 종류와 보관 기간으로 고르기",
    "남은 와인은 공기를 빼 산화를 늦추는 진공 방식이 기본입니다. 스파클링 와인은 탄산이 빠지므로 진공 스토퍼 대신 전용 마개를 써야 합니다.",
    [("일반 와인 · 진공 펌프형", "펌프로 병 안 공기를 빼 3~7일 정도 단기 보관할 때 무난합니다.",
      [("키텐실 진공 와인 스토퍼 세트 (펌프 + 스토퍼 4개)", "와인을 여러 병 열어 두고 나눠 마시는 분", "날짜 기록 다이얼, 최대 7일 보관 권장")]),
     ("일반 와인 · 누르는 일체형", "별도 펌프 없이 마개 윗부분을 눌러 공기를 뺍니다.",
      [("키텐실 원형 와인 스토퍼", "펌프 없이 간단히 쓰고 싶은 분", "블랙·실버, 날짜 기록 다이얼")]),
     ("스파클링 와인·샴페인", "진공을 걸면 탄산이 빠집니다. 병목을 단단히 잡는 클립형 전용 마개를 쓰세요.", [])])

PICKS_FROTH = picks("우유 거품기 추천: 가열형과 핸디형",
    "우유 거품기는 우유를 데우면서 거품까지 내는 전자동 가열형과, 컵에 넣고 직접 젓는 핸디형으로 나뉩니다. 핸디형은 값이 부담 없고 어떤 컵에서나 쓸 수 있습니다.",
    [("핸디형(무선)", "깊은 컵에 우유를 담고 헤드를 넣어 거품을 냅니다. 따뜻한 거품은 우유를 먼저 데워서 씁니다.",
      [("키텐실 커버형 전동 거품기", "라테·카푸치노를 집에서 가끔 만드는 분, 캠핑에 들고 가려는 분", "2단 속도, C타입 충전, 304 스테인리스 이중 코일, 일체형 커버, 블랙·라이트 베이지")])])

PICKS_SHARP = picks("전동 칼갈이 추천: 고르는 기준",
    "칼갈이는 숫돌, 수동 슬롯형, 전동형이 있습니다. 숫돌은 각도 맞추기가 어렵고, 전동형은 슬롯이 각도를 잡아 줘 처음 쓰는 분도 일정하게 갈 수 있습니다. 연마 단계와 각도를 먼저 보세요.",
    [("전동형 · 3단계 연마", "거친 연마부터 마무리까지 단계가 나뉘어 무뎌진 칼도 날을 다시 세웁니다.",
      [("키텐실 프리미엄 전동 칼갈이", "숫돌이 어려운 분, 집에서 칼을 자주 쓰는 분", "다이아몬드+세라믹 3단계, 모든 단계 15도, 충전식(C타입), KC 인증, 품질보증 1년")])])

PICKS_SLICER = picks("채칼 추천: 단일 채칼과 다기능 세트",
    "채칼은 한 가지 굵기만 써는 단일 채칼과, 칼날을 바꿔 채썰기·슬라이스·깍둑썰기까지 하는 다기능 세트로 나뉩니다. 안전홀더와 트레이가 있는지도 함께 보세요.",
    [("다기능 세트", "칼날만 바꿔 무채, 양배추채, 감자칩, 깍둑썰기를 한 도구로 합니다.",
      [("키텐실 만능채칼 7종 세트", "김장·반찬 준비로 썰 일이 많은 분", "12·6mm 큐브, 일반·얇은 채칼, 2mm 슬라이서, 웨이브 커터, 슈레더, 누름판·안전홀더·트레이")])])

_MARK = '<section class="block"><div class="wrap-wide">\n  <h2>많이 묻는 질문</h2>'
def _inject_hub(body, html):
    assert _MARK in body
    return body.replace(_MARK, f'<section class="block"><div class="wrap-wide">{html}</div></section>\n\n' + _MARK, 1)
HUB_BODY = _inject_hub(HUB_BODY, PICKS_OIL)
G_HUB_BODY = _inject_hub(G_HUB_BODY, PICKS_GRINDER)
KIT_HUB_BODY = _inject_hub(KIT_HUB_BODY, PICKS_SHARP + PICKS_SLICER + PICKS_FROTH)
WINE_HUB_BODY = _inject_hub(WINE_HUB_BODY, PICKS_STOPPER)
for _p in PAGES:
    _x = {"/wine-guide/stopper/": PICKS_STOPPER, "/kitchen-essentials-guide/milk-frother/": PICKS_FROTH,
          "/kitchen-essentials-guide/knife-sharpener/": PICKS_SHARP, "/kitchen-essentials-guide/slicer/": PICKS_SLICER,
          "/oil-bottle-guide/nozzle/": PICKS_OIL, "/grinder-guide/electric/": PICKS_GRINDER}.get(_p["path"])
    if _x: _p["body"] = _x + _p["body"]


import hashlib, json as _json, datetime as _dt
_LM_FILE = os.path.join(os.path.dirname(__file__), "lastmod.json")
try:
    LASTMOD = _json.load(open(_LM_FILE, encoding="utf-8"))
except Exception:
    LASTMOD = {}
TODAY = os.environ.get("BUILD_DATE") or _dt.date.today().isoformat()


HERO_IMG = {
    "oil": (IMG_COLOR, "키텐실 시노글라스 컬러 에디션 오일병과 여러 색 뚜껑"),
    "grinder": (IMG_GRINDER, "키텐실 충전식 전동 소금·후추 그라인더"),
    "microwave": (IMG_MC, "키텐실 전자레인지 멀티 쿠커"),
    "wine": (IMG_WINE, "키텐실 클레어 와인잔과 전동 와인 오프너, 와인 스토퍼"),
    "spice": (IMG_SPICE, "키텐실 클링팟 양념통 세트와 2단 선반"),
    "blackedge": (IMGB + IMG_BE_CURVED, "키텐실 블랙엣지 커브드 오일병"),
    "kitchen": (IMG_KIT, "키텐실 만능채칼 7종 세트"),
}

def write(path, html_text):
    """내용이 실제로 바뀐 페이지만 수정일을 오늘로 갱신한다 (자산 버전 문자열은 비교에서 제외)."""
    norm = re.sub(r"\?v=[0-9A-Za-z-]+", "", html_text)
    h = hashlib.sha1(norm.encode("utf-8")).hexdigest()
    prev = LASTMOD.get(path)
    date = prev[1] if prev and prev[0] == h else TODAY
    LASTMOD[path] = [h, date]
    y, m, d = date.split("-")
    html_text = html_text.replace("__LASTMOD_ISO__", date).replace("__LASTMOD_KO__", f"{int(y)}년 {int(m)}월 {int(d)}일")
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
        "wine": dict(body=WINE_HUB_BODY, faq=FAQ_W, vids=[],
                     title="와인용품 고르는 법 | 전동 와인오프너·진공 스토퍼·와인잔·선물세트 | 키텐실",
                     desc="와인 따기부터 남은 와인 보관, 와인잔, 와인렉, 선물세트까지. 키텐실 전동 와인 오프너와 진공 와인 스토퍼 비교, 사용법, 맞춤 추천.",
                     src=f"{SRC_W_OPEN}, {SRC_W_SET}, {SRC_W_GLASS}", img=IMG_WINE, again="아직 고민되시나요? 질문 한두 개면 충분해요."),
        "spice": dict(body=SPICE_HUB_BODY, faq=FAQ_S, vids=[],
                      title="양념통 고르는 법 | 원터치·선반 세트·내열유리·보관용기·캠핑 | 키텐실",
                      desc="소금·설탕 매일 쓰는 양념통부터 쌀·원두 보관용기, 캠핑 양념통까지. 유리·내열유리·트라이탄 소재 비교, 크기, 세척, 맞춤 추천.",
                      src=f"{SRC_S_FLIP}, {SRC_S_CLING}, {SRC_S_BE}", img=IMG_SPICE, again="아직 고민되시나요? 질문 한두 개면 충분해요."),
        "blackedge": dict(body=BE_HUB_BODY, faq=FAQ_BE, vids=[],
                          title="키텐실 블랙엣지 내열유리 주방용품 | 오일병·쌀통·양념통 비교 | 키텐실",
                          desc="보로실리케이트 내열유리와 스테인리스로 만든 키텐실 블랙엣지 프리미엄 라인. 커브드·플랫 오일병 250·400ml, 쌀통 1100ml, 원두 진공 용기, 양념통, 물병 비교와 맞춤 추천.",
                          src=f"{SRC_BE_CURVED}, {SRC_BE_OIL}, {SRC_S_RICE}, {SRC_S_BE}", img=IMGB + IMG_BE_CURVED, again="아직 고민되시나요? 질문 하나면 충분해요."),
        "kitchen": dict(body=KIT_HUB_BODY, faq=FAQ_K, vids=[],
                        title="주방 필수템 고르는 법 | 전동 칼갈이·만능 채칼·전동 거품기 | 키텐실",
                        desc="무뎌진 칼은 전동 칼갈이, 채썰기·깍둑썰기는 만능 채칼 7종, 홈카페 라테는 충전식 우유 거품기. 키텐실 주방 필수템 비교, 사용법, 주의사항과 맞춤 추천.",
                        src=f"{SRC_K_SHARP}, {SRC_K_SLICER}, {SRC_K_FROTH}", img=IMG_KIT, again="아직 고민되시나요? 질문 하나면 충분해요."),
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
            if "<img" not in body:
                _hi = HERO_IMG.get(key)
                if _hi:
                    body = f'<figure class="page-fig"><img src="{_hi[0]}" alt="{_hi[1]}" width="640" height="640" loading="lazy"><figcaption>{_hi[1]}</figcaption></figure>' + body
            calc = CALC if "{CALC}" in p["body"] else ""
            rel = "".join(f'<li><a href="{hh}">{n}</a></li>' for hh, n in p["related"])
            SRC_URL = {SRC_K_SHARP: N_SHARP, SRC_K_SLICER: P153, SRC_K_FROTH: P149, SRC_S_FLIP: P95, SRC_S_CLING: P141, SRC_S_BE: P134, SRC_S_TRI: P20, SRC_S_SHAKE: P17, SRC_S_AIR: P111, SRC_S_SAUCE: N_TWOWAY, SRC_STEAM: N_STEAM, SRC_EASYSPRAY: N_EASYSPRAY, SRC_AUTO: N_AUTO, SRC_S_MINI: N_MINI, SRC_BE_CURVED: P148, SRC_BE_OIL: P105, SRC_S_RICE: P100, SRC_S_TOWER: P107, SRC_S_MAG: P108, SRC_S_CAMP: N_CAMP, SRC_W_OPEN: P22, SRC_W_STOP: P23, SRC_W_SET: P24, SRC_W_GLASS: P86, SRC_W_RACK: P28, SRC_W_GIFT: P88, SRC_DETAIL: P122, SRC_SPRAY: P166, SRC_G: P133, SRC_G99: P99, SRC_G18: P18, SRC_GTV: "https://www.youtube.com/@kitensil", SRC_MC: P167, SRC_SW: NAVER_SW}
            src = "".join((f'<li><a href="{SRC_URL[x]}" target="_blank" rel="noopener">{x}</a></li>' if x in SRC_URL else f"<li>{x}</li>") for x in p["sources"])
            write(p["path"],
                  head(p["title"], p["desc"], p["path"], ld_for(p["path"], p["h1"], p["faq"], crumbs, [v for v in VIDEOS if f'data-yt="{v}"' in body]), og_img=h["img"])
                  + header(key) + subnav(p["path"], key) + '<main id="main">'
                  + f'<div class="wrap">{crumbs_html(crumbs)}{sub}<div class="page-head"><h1>{p["h1"]}</h1><span class="verified">정보 최종 확인 {UPDATED_KO}</span><p class="answer">{p["answer"]}</p></div>'
                  + f'<div class="page-body">{body}</div>'
                  + (('<section class="page-faq"><h2>이 주제로 자주 묻는 질문</h2>' + "".join(f'<div class="qa-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in p["faq"]) + '</section>') if p["faq"] and not p["path"].endswith("/faq/") else "")
                  + '</div>' + calc
                  + f'<section class="block"><div class="wrap"><div class="cta-band"><p>{sec["cta_text"]}</p><a href="{sec["base"]}#finder">{sec["cta"]}</a></div></div></section>'
                  + f'<section class="block related"><div class="wrap"><h2>함께 보면 좋은 글</h2><ul>{rel}</ul><div class="sources" style="margin-top:20px"><strong>출처</strong><ul>{src}</ul></div></div></section>'
                  + "</main>" + footer() + (VIDEO_JS if 'data-yt=' in body else "") + "</body></html>")
            urls.append(p["path"])
    # 전체 가이드 홈
    cats = "".join((f'<li><a href="{c["href"]}"><b>{c["name"]}</b><span>{c["desc"]}</span></a></li>' if c["live"]
                    else f'<li><div class="soon"><b>{c["name"]}</b><span>{c["desc"]} · 준비 중</span></div></li>') for c in CATEGORIES)
    write("/", head("키텐실 주방 가이드 | 오일병·그라인더·양념통 고르는 법과 사용법", "기름 안 흐르는 오일병, 한 손 후추 그라인더, 남은 와인 보관, 양념통 정리까지. 키텐실이 공식 사양으로 만든 주방용품 구매·사용 가이드입니다.", "/",
                    ld_for("/", "키텐실 주방 가이드", [], [("/", "키텐실 주방 가이드")]))
          + header("home") + '<main id="main"><section class="hub-hero"><div class="wrap-wide"><p class="eyebrow">키텐실 주방 가이드</p><h1>주방용품, 고르는 기준부터</h1>'
          + '<p class="lead">키텐실이 판매하는 주방용품을 어떤 기준으로 고르면 되는지, 질문에 답하면 무엇이 맞는지 알려드립니다.</p></div></section>'
          + '<section class="block"><div class="wrap-wide"><h2>어떤 고민이 있으신가요?</h2><ul class="topics">' + "".join(f'<li><a href="{h}"><b>{t}</b><span>{d}</span><em>바로 보기 →</em></a></li>' for t, d, h in [
                ("기름이 자꾸 병을 타고 흘러요", "흘러내림 원인과 노즐 고르기", "/oil-bottle-guide/drip-free/"),
                ("오일병 몇 ml가 맞을까요", "참기름·식용유별 용량", "/oil-bottle-guide/capacity/"),
                ("후추를 한 손으로 갈고 싶어요", "충전식 전동 그라인더", "/grinder-guide/electric/"),
                ("남은 와인을 보관하고 싶어요", "진공 스토퍼와 보관 기간", "/wine-guide/leftover-wine/"),
                ("양념통 정리가 안 돼요", "선반 세트·원터치 양념통", "/spice-jar-guide/"),
                ("쌀·원두를 냉장 보관하고 싶어요", "유리 쌀통·원두 진공 용기", "/spice-jar-guide/canister/"),
                ("칼이 잘 안 들어요", "전동 칼갈이 사용법", "/kitchen-essentials-guide/knife-sharpener/"),
                ("집에서 라테를 만들고 싶어요", "우유 거품기", "/kitchen-essentials-guide/milk-frother/"),
                ("혼자 사는데 간단히 해 먹고 싶어요", "전자레인지 조리도구", "/microwave-cooking-guide/single-household/")]) + '</ul></div></section>'
          + '<section class="block"><div class="wrap-wide"><h2>많이 비교하는 것</h2><ul class="topics">' + "".join(f'<li><a href="{h}"><b>{t}</b><em>비교 보기 →</em></a></li>' for t, h in [
                ("시노글라스 vs 블랙엣지 오일병", "/oil-bottle-guide/sinoglass-vs-blackedge/"), ("S캡 vs M캡 vs G캡 노즐", "/oil-bottle-guide/nozzle/"),
                ("오일병 vs 오일스프레이", "/oil-bottle-guide/pour-or-spray/"), ("전동 vs 수동 후추 그라인더", "/grinder-guide/manual/"),
                ("진공 펌프 vs 원형 와인 스토퍼", "/wine-guide/stopper/"), ("투웨이 vs 원웨이 소스통", "/spice-jar-guide/sauce-bottle/")]) + '</ul></div></section>'
          + f'<section class="block"><div class="wrap-wide"><h2>제품별 가이드</h2><ul class="cats">{cats}</ul>'
          + '<p class="note" style="margin-top:16px">이 가이드는 키텐실(주식회사 캔수)이 공식 상품 사양을 바탕으로 만듭니다. <a href="/about/">키텐실 소개와 작성 기준</a> · <a href="/support/replacement-policy/">무상 교환 안내</a> · <a href="/photos/">사진으로 보기</a> · ' + partner_link("공동구매·제휴 문의", "home") + '</p></div></section></main>' + footer() + "</body></html>")
    # ---- 브랜드 소개·무상 교환 안내 (섹션 밖 단독 페이지)
    def _simple(path, title, desc, h1, lead, body, kind="AboutPage"):
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Organization", "@id": "https://kitensil.co.kr/#org", "name": "키텐실", "alternateName": ["Kitensil", "키텐실 시노글라스"], "url": "https://kitensil.co.kr/",
             "parentOrganization": {"@type": "Organization", "name": "주식회사 캔수"}, "telephone": "+82-507-1338-0615",
             "address": {"@type": "PostalAddress", "streetAddress": "영동대로 602, 6층 H96호", "addressLocality": "강남구", "addressRegion": "서울특별시", "postalCode": "06083", "addressCountry": "KR"},
             "sameAs": [h for _, h in SOCIAL] + [h for _, h in SHOPS[:2]]},
            {"@type": kind, "@id": SITE + path, "url": SITE + path, "name": h1, "inLanguage": "ko", "dateModified": UPDATED, "publisher": {"@id": "https://kitensil.co.kr/#org"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "주방 가이드 홈", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": h1, "item": SITE + path}]}]}
        write(path, head(title, desc, path, ld) + header("home") + '<main id="main"><div class="wrap">'
              + crumbs_html([("/", "주방 가이드 홈"), (path, h1)])
              + f'<div class="page-head"><h1>{h1}</h1><span class="verified">정보 최종 확인 {UPDATED_KO}</span><p class="answer">{lead}</p></div>'
              + f'<div class="page-body">{body}</div></div></main>' + footer() + "</body></html>")
        urls.append(path)

    _simple("/about/", "키텐실 소개 | 주식회사 캔수의 주방용품 브랜드, 시노글라스·블랙엣지", "키텐실(Kitensil)은 주식회사 캔수가 운영하는 주방용품 브랜드입니다. 시노글라스 오일병, 블랙엣지 라인, 판매 실적과 집계 기준, 공식 판매처, 가이드 작성 기준.",
        "키텐실 소개", "키텐실(Kitensil)은 주식회사 캔수가 운영하는 주방용품 브랜드입니다. 시노글라스 오일병을 중심으로 그라인더, 양념통, 와인용품, 블랙엣지 내열유리 라인, 주방 필수템을 판매합니다.",
        '<h2>브랜드와 제품 라인</h2>'
        + table("키텐실 제품 라인", ["라인", "설명"], [
            ["키텐실 시노글라스", "키텐실이 디자인·설계하고 시노글라스와 정식 계약해 제작하는 유리 오일병·양념병 라인"],
            ["블랙엣지", "붕규산 내열유리에 스테인리스 테두리를 두른 프리미엄 라인(오일병·쌀통·양념통·보관용기)"],
            ["그라인더·와인·주방 필수템", "충전식 전동 그라인더, 전동 와인오프너·진공 스토퍼, 전동 칼갈이·만능 채칼·전동 거품기 등"]], row_head=True)
        + '<h2>숫자로 보는 키텐실</h2>'
        + table("키텐실 실적 (키텐실 발표 기준)", ["항목", "내용", "기준"], [
            ["시노글라스 오일병 누적 판매", "650만 병 이상", "2026년 5월, 주식회사 캔수 집계"],
            ["SNS 공동구매", "22회, 누적 4.6만 건 이상", "주식회사 캔수 집계"],
            ["TV 요리 프로그램 노출", "편스토랑, 냉장고를 부탁해, 현무카세 등", "협찬 아님"],
            ["오프라인 입점", "현대백화점, 신세계백화점", ""],
            ["전시", "디자인리빙페어 참가", "2025년, 2026년"]], row_head=True)
        + '<h2>공식 판매처</h2><ul class="checks">' + "".join(f'<li><a href="{h}" target="_blank" rel="noopener">{n}</a></li>' for n, h in SHOPS) + '</ul>'
        + '<h2>공동구매·제휴 문의</h2><p>인플루언서·벤더사 공동구매와 기획전은 ' + partner_link("공동구매 파트너 제안 페이지", "about") + '에서 상품을 고르고 문의하실 수 있습니다. 공구가·수수료·샘플·일정은 개별 협의합니다.</p>'
        + '<h2>이 가이드는 이렇게 만듭니다</h2><ul class="checks"><li><b>작성·운영</b>: 키텐실(주식회사 캔수)</li><li><b>자료</b>: 공식 상품 상세와 제품 사양표, 상품 설명서의 주의사항, 고객 리뷰에서 반복되는 궁금증(개인 리뷰 문장·사진은 쓰지 않음)</li><li><b>확인 안 된 내용은 쓰지 않습니다</b>: 상품 안내에 없는 사용법은 "고객센터 확인"으로 안내합니다.</li><li><b>날짜 표시</b>: 페이지마다 내용을 마지막으로 확인한 날짜를 적습니다.</li></ul>'
        + '<h2>회사 정보</h2><ul class="checks"><li>상호: 주식회사 캔수 · 대표: 김광수</li><li>주소: 서울특별시 강남구 영동대로 602 삼성동미켈란107, 6층 H96호</li><li>고객센터: 0507-1338-0615 (평일 10:00~17:00, 점심 12:00~13:00, 주말·공휴일 휴무)</li></ul>'
        + '<p>제품 교환 조건은 <a href="/support/replacement-policy/">무상 교환 안내</a>, 오일병 브랜드 이야기는 <a href="/oil-bottle-guide/brand/">키텐실과 시노글라스</a>에서 볼 수 있습니다.</p>')

    _simple("/support/replacement-policy/", "키텐실 무상 교환 안내 | 실리콘 노즐·오일병 파손·블랙엣지 뚜껑", "키텐실이 안내하는 제품별 무상 교환 조건을 한곳에 모았습니다. 시노글라스 실리콘 노즐·오일병 파손 평생 무상 교환, 블랙엣지 뚜껑 파손 교환, 열탕 소독 중 파손.",
        "키텐실 무상 교환 안내", "키텐실은 시노글라스 오일병의 실리콘 노즐과 병 파손에 평생 무상 교환을, 블랙엣지 제품의 뚜껑 파손에 무상 교환을 안내합니다. 제품마다 조건이 다르니 아래 표를 확인하고 고객센터로 접수해 주세요.",
        table("제품별 무상 교환 (상품 안내 기준)", ["제품", "교환 대상", "조건"], [
            ["시노글라스 오일병", "실리콘 노즐", "평생 무상 교환, 발송 택배비 고객 부담"],
            ["시노글라스 오일병", "병 파손", "평생 무상 교환, 발송 택배비 고객 부담, 파손 사진 접수"],
            ["시노글라스 오일병", "열탕 소독 중 파손", "무상 교환 안내"],
            ["블랙엣지 제품(오일병·쌀통 등)", "뚜껑 파손", "구매 후 뚜껑이 깨질 경우 무상 교환 안내"],
            ["블랙엣지 쌀통 1100ml", "열탕 소독 중 유리병 파손", "무상 교환 안내"]], row_head=True)
        + '<h2>신청 방법</h2><ol><li>파손·변형된 부분의 사진을 찍습니다.</li><li>키텐실 고객센터(0507-1338-0615) 또는 구매한 판매처 문의로 주문 정보와 사진을 보냅니다.</li><li>안내에 따라 교환품을 받습니다.</li></ol>'
        + '<p class="note">위 내용은 각 상품 상세에 실린 안내를 모은 것입니다. 적용 기간·제외 조건 등 세부 기준은 고객센터 안내가 우선합니다. 단순 변심 교환·반품은 판매처의 교환·반품 규정을 따릅니다.</p>', kind="WebPage")

    # 사진으로 보기 (하단 메뉴 전용) — 가이드 상품 카드의 실제 상품 사진을 상품군별로 모음
    import re as _re, html as _html
    base = os.path.dirname(__file__)
    def _read(u):
        f = os.path.join(base, u.strip("/"), "index.html") if u != "/" else os.path.join(base, "index.html")
        return open(f, encoding="utf-8").read()
    groups, seen = {}, set()
    for u in urls:
        key = next((k for k, v in SECTIONS.items() if u.startswith(v["base"])), None)
        if not key: continue
        for m in _re.finditer(r'<a class="prod-main" href="([^"]+)"[^>]*><img src="([^"]+)" alt="([^"]+)"[^>]*><span><strong>[^<]+</strong><small>([^<]*)</small>', _read(u)):
            href, src, alt, small = m.groups()
            if src in seen: continue
            seen.add(src); groups.setdefault(key, []).append((src, _html.unescape(alt), _html.unescape(small), u))
    gal = []
    img_ld = []
    for key, v in SECTIONS.items():
        items = groups.get(key, [])
        if not items: continue
        li = "".join(f'<li><figure><a href="{g}"><img src="{src}" alt="{_html.escape(alt)} - {_html.escape(small)}" width="320" height="320" loading="lazy"></a>'
                     f'<figcaption><b>{_html.escape(alt)}</b><span>{_html.escape(small)}</span><a href="{g}">{v["name"]} 가이드 보기 →</a></figcaption></figure></li>' for src, alt, small, g in items)
        gal.append(f'<section class="block"><div class="wrap-wide"><h2>{v["name"]}</h2><ul class="gallery">{li}</ul></div></section>')
        img_ld += [{"@type": "ImageObject", "contentUrl": src, "name": alt, "description": f"{alt} · {small}", "creditText": "키텐실", "copyrightNotice": "주식회사 캔수"} for src, alt, small, g in items]
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "ImageGallery", "@id": SITE + "/photos/", "url": SITE + "/photos/", "name": "키텐실 주방용품 사진 모아보기", "inLanguage": "ko", "publisher": {"@id": "https://kitensil.co.kr/#org"}, "image": img_ld}]}
    write("/photos/", head("키텐실 주방용품 사진 모아보기 | 오일병·그라인더·양념통·와인용품", "키텐실 오일병, 전동 그라인더, 양념통, 와인용품, 블랙엣지 라인업, 주방 필수템의 상품 사진을 상품군별로 모았습니다. 사진을 누르면 고르는 법 가이드로 이동합니다.", "/photos/", ld)
          + header("home") + '<main id="main"><section class="hub-hero"><div class="wrap-wide"><p class="eyebrow">키텐실 주방 가이드</p><h1>사진으로 보기</h1><p class="lead">키텐실 주방용품을 상품군별 사진으로 모았습니다. 사진을 누르면 고르는 법과 사용법을 볼 수 있습니다.</p></div></section>'
          + "".join(gal) + '</main>' + footer() + "</body></html>")
    urls.append("/photos/")
    # 이미지 사이트맵: 각 페이지의 실제 상품 사진
    def _imgs(u):
        return list(dict.fromkeys(x for x in _re.findall(r'<img src="(https://ecimg[^"]+)"', _read(u))))[:50]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(
        f"  <url><loc>{SITE}{u}</loc><lastmod>{LASTMOD.get(u, [0, TODAY])[1]}</lastmod>" + "".join(f"<image:image><image:loc>{_html.escape(i)}</image:loc></image:image>" for i in _imgs(u)) + "</url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(os.path.dirname(__file__), "sitemap.xml"), "w", encoding="utf-8").write(sm)
    # RSS (네이버 서치어드바이저 제출용)
    from email.utils import format_datetime as _fd
    import datetime as _dt
    def _meta(u):
        h = _read(u)
        t = _re.search(r"<title>(.*?)</title>", h, _re.S)
        d = _re.search(r'<meta name="description" content="([^"]*)"', h)
        return (_html.unescape(t.group(1)).strip() if t else u, _html.unescape(d.group(1)) if d else "")
    items = []
    for u in urls:
        dt = _dt.datetime.strptime(LASTMOD.get(u, [0, TODAY])[1], "%Y-%m-%d").replace(hour=9, tzinfo=_dt.timezone(_dt.timedelta(hours=9)))
        t, d = _meta(u)
        items.append((dt, f"<item><title>{_html.escape(t)}</title><link>{SITE}{u}</link><guid>{SITE}{u}</guid><description>{_html.escape(d)}</description><pubDate>{_fd(dt)}</pubDate></item>"))
    items.sort(key=lambda x: x[0], reverse=True)
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>키텐실 주방 가이드</title>'
           f'<link>{SITE}/</link><description>키텐실 오일병·그라인더·양념통·와인용품 고르는 법과 사용법</description><language>ko</language>'
           f'<lastBuildDate>{_fd(items[0][0])}</lastBuildDate>' + "".join(x[1] for x in items) + "</channel></rss>\n")
    open(os.path.join(os.path.dirname(__file__), "rss.xml"), "w", encoding="utf-8").write(rss)
    lines = ["# 키텐실 주방 가이드", "> 키텐실(Kitensil)이 판매하는 주방용품 구매 가이드. 운영: 주식회사 캔수.", ""]
    for key, sec in SECTIONS.items():
        lines += [f"## {sec['name']} 가이드", f"- [{sec['title']}]({SITE}{sec['base']}): {hubs[key]['desc']}"]
        lines += [f"- [{p['h1']}]({SITE}{p['path']}): {p['answer']}" for p in PAGES if p["section"] == key]
        lines.append("")
    lines += ["## 공식 판매처", "- [키텐실 공식몰](https://kitensil.co.kr/)", "- [네이버 키텐실 브랜드스토어](https://brand.naver.com/kitensil)", "- [쿠팡 키텐실 브랜드샵](https://shop.coupang.com/A00502501)", "", "## 키텐실 채널", "- [유튜브](https://www.youtube.com/@kitensil)", "- [인스타그램](https://www.instagram.com/kitensil/)"]
    open(os.path.join(os.path.dirname(__file__), "llms.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    _json.dump(LASTMOD, open(_LM_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"pages: {len(urls)}")


if __name__ == "__main__":
    build()
