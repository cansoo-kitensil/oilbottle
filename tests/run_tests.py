"""오일병 가이드 자동 테스트: python3 tests/run_tests.py (사이트 루트에서 실행)"""
import http.server, threading, functools, os, sys, re, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8765
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{PORT}/oil-bottle-guide/"
OUT = os.path.join(ROOT, "tests", "out"); os.makedirs(OUT, exist_ok=True)

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail else ""))

def pick(page, value):
    page.locator(f'.kt-option[data-value="{value}"]').click()

def channels(page):
    return page.eval_on_selector_all(".kt-buy-btn:not([data-also])", "els=>els.map(e=>e.dataset.channel+':'+e.dataset.status)")

with sync_playwright() as p:
    b = p.chromium.launch()
    # 외부 이미지·폰트 요청은 막아서 오프라인에서도 테스트
    def new_page(**kw):
        ctx = b.new_context(**kw)
        ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
        return ctx.new_page()

    # 0. JavaScript 없이 본문 읽기
    ctx = b.new_context(java_script_enabled=False)
    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    pg = ctx.new_page(); pg.goto(URL)
    txt = pg.inner_text("main")
    for kw in ["오일병 고르는 법", "내게 맞는 오일병 찾기", "키텐실 시노글라스", "S캡", "G캡", "18", "100~170ml", "650만 병"]:
        check(f"JS 없이 본문에 '{kw}'", kw in txt)
    check("JS 없이 상품 링크 122", pg.locator('a[href*="product_no=122"]').count() > 0)
    ld = pg.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent")
    check("canonical", pg.eval_on_selector('link[rel=canonical]', "e=>e.href") == "https://guide.kitensil.co.kr/oil-bottle-guide/")
    check("허브는 FAQ 마크업 없음(중복 방지)", not any(g["@type"] == "FAQPage" for g in json.loads(ld)["@graph"]))
    check("탭 메뉴 10개", pg.locator(".subnav a").count() == 10)
    # 하위 페이지: JS 없이 본문·구조화 데이터·canonical
    SUBS = {"capacity": "100~170ml", "nozzle": "자동개폐", "colors": "네이비", "set-or-single": "5개 세트", "pour-or-spray": "수직분사",
            "care": "식기세척기", "why-kitensil": "650만 병", "brand": "시노글라스", "faq": "자주 묻는 질문"}
    for slug, kw in SUBS.items():
        pg.goto(URL + slug + "/")
        ok = kw in pg.inner_text("main") and pg.locator("h1").count() == 1
        ldj = json.loads(pg.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        canon = pg.eval_on_selector('link[rel=canonical]', "e=>e.href")
        cur = pg.eval_on_selector('.subnav a[aria-current=page]', "e=>e.textContent")
        check(f"하위 페이지 {slug}: 본문·H1·FAQ·canonical·현재 탭", ok and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])) and canon.endswith(f"/oil-bottle-guide/{slug}/") and bool(cur), cur)
    ctx.close()

    # 1. 소량용 오일병 (S-CAP 100ml) — 검토 모드로 강제해 '검토용' 링크까지 확인
    pg = new_page(); pg.add_init_script("Object.defineProperty(window,'KT_OIL',{configurable:true,set(v){v.mode='review';Object.defineProperty(window,'KT_OIL',{value:v,writable:true})}})"); pg.goto(URL)
    errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.click("[data-start]")
    pick(pg, "pour"); pick(pg, "small"); pick(pg, "SCAP100")
    check("소량용: 결과 표시", pg.locator(".kt-result").count() == 1, pg.inner_text(".kt-step-title"))
    check("소량용: 쿠팡·네이버·공식몰", channels(pg) == ["coupang:verified", "naver:verified", "cafe24:verified"], str(channels(pg)))

    # 2. 300ml 5개 세트
    pg.click("text=처음부터"); pick(pg, "pour"); pick(pg, "multi"); pick(pg, "SET300")
    check("300ml 세트: 병 수 표시", "5개" in pg.inner_text(".kt-spec"))
    check("300ml 세트: 쿠팡·네이버(검토용)·공식몰", channels(pg) == ["coupang:verified", "naver:provided", "cafe24:verified"], str(channels(pg)))

    # 3. 자동개폐 G캡 → 색 3개만
    pg.click("text=처음부터"); pick(pg, "pour"); pick(pg, "daily"); pick(pg, "I300"); pick(pg, "G")
    cols = pg.eval_on_selector_all(".kt-option", "els=>els.map(e=>e.dataset.value)")
    check("G캡: 색 3개+상관없음", cols == ["화이트", "블랙", "옐로우", "any"], str(cols))
    pick(pg, "블랙")
    check("G캡 블랙: 세 채널", channels(pg) == ["coupang:verified", "naver:verified", "cafe24:verified"], str(channels(pg)))
    check("G캡: 조합 확인 문구", pg.locator(".kt-caution").count() == 1)
    check("G캡: 오토캡 5개 세트 안내", pg.locator('.kt-also a[href*="9769574785"]').count() == 1)
    pg.screenshot(path=os.path.join(OUT, "desktop_result_gcap.png"), full_page=False)

    # 4. 이전 단계 변경 → 후속 선택 해제
    pg.click("text=← 이전")  # 색 단계로
    pg.click("text=← 이전")  # 노즐 단계로
    check("이전: 노즐 단계 복귀", pg.locator('[data-step="nozzle"]').count() == 1)
    pick(pg, "S")
    cols = pg.eval_on_selector_all(".kt-option", "els=>els.length")
    check("S캡 변경 후 색 18+1개", cols == 19, str(cols))
    check("색 선택 해제됨", pg.evaluate("KT_FINDER.state().color") is None)

    # 5. 추천 가능한 구매처 없음 (공식몰 미등록 색 '스카이')
    pick(pg, "스카이")
    check("공식몰 미등록 색: 공식몰만 숨김", channels(pg) == ["coupang:verified", "naver:verified"], str(channels(pg)))
    pg.click("text=← 이전")
    pick(pg, "any")
    check("색상 상관없음: 세 채널", channels(pg) == ["coupang:verified", "naver:verified", "cafe24:verified"], str(channels(pg)))

    # 6. 100ml 수직분사형
    pg.click("text=처음부터"); pick(pg, "spray")
    check("스프레이: 수직분사 표시", "수직분사" in pg.inner_text(".kt-spec"))
    check("스프레이: 쿠팡·네이버(검토용)·공식몰", channels(pg) == ["coupang:verified", "naver:provided", "cafe24:verified"], str(channels(pg)))

    # 7. 잘 모르겠어요 → 기본 S캡
    pg.click("text=처음부터"); pick(pg, "pour"); pick(pg, "small"); pick(pg, "I170"); pick(pg, "unsure")
    pick(pg, "any")
    check("모르겠어요: S캡 추천 이유", "기본형" in pg.inner_text(".kt-why"))

    # 7b. 상황별 바로 추천 버튼
    pg.goto(URL); pg.click("text=참기름 조금씩 덜어 쓰기")
    vals = pg.eval_on_selector_all(".kt-option", "els=>els.map(e=>e.dataset.value)")
    check("바로 추천: 소량 병 후보로 시작", "I100" in vals and "SCAP100" in vals, str(vals))
    check("바로 추천: 버튼 묶음 숨김", not pg.is_visible(".presets"))
    pick(pg, "I170"); pick(pg, "unsure"); pick(pg, "any")

    # 8. 이벤트
    ev =pg.evaluate("window.__ktEvents.map(e=>e.name)")
    check("이벤트 start 기록", ev.count("guide_start") >= 1, str(ev))
    check("이벤트 complete 기록", "guide_complete" in ev)
    pg.evaluate("document.querySelector('.kt-buy-btn').addEventListener('click',e=>e.preventDefault())")
    pg.click(".kt-buy-btn")
    last = pg.evaluate("window.__ktEvents[window.__ktEvents.length-1]")
    check("이벤트 buy_click 값", last["name"] == "buy_click" and last["params"]["channel"] == "coupang" and last["params"]["recommendation_id"].startswith("i170-s"), json.dumps(last, ensure_ascii=False))
    check("콘솔 오류 없음", not errors, str(errors))

    # 9. 공개 모드: 검증 전 링크 숨김
    pg2 = new_page(); pg2.add_init_script("Object.defineProperty(window,'KT_OIL',{configurable:true,set(v){v.mode='live';Object.defineProperty(window,'KT_OIL',{value:v,writable:true})}})")
    pg2.goto(URL); pg2.click("[data-start]")
    pick(pg2, "pour"); pick(pg2, "multi"); pick(pg2, "SET300")
    check("공개 모드: 세트 미검증 네이버 숨김", channels(pg2) == ["coupang:verified", "cafe24:verified"], str(channels(pg2)))
    check("공개 모드: 검토 배너 숨김", not pg2.is_visible(".review-banner"))
    pg2.click("text=처음부터"); pick(pg2, "spray")
    check("공개 모드: 스프레이 쿠팡·공식몰", channels(pg2) == ["coupang:verified", "cafe24:verified"], str(channels(pg2)))

    # 9b. 구매처가 하나도 없는 조합
    pg3 = new_page(); pg3.add_init_script("Object.defineProperty(window,'KT_OIL',{configurable:true,set(v){v.products.color.channels.naver.status='none';v.products.color.channels.coupang.status='none';Object.defineProperty(window,'KT_OIL',{value:v,writable:true})}})")
    pg3.goto(URL); pg3.click("[data-start]")
    pick(pg3, "pour"); pick(pg3, "daily"); pick(pg3, "I300"); pick(pg3, "S"); pick(pg3, "스카이")
    check("구매처 없음: 버튼 없음", channels(pg3) == [])
    check("구매처 없음: 안내 문구", "스카이" in pg3.inner_text(".kt-empty"))
    pg3.click("text=다른 색 고르기")
    check("다른 색 고르기 → 색 단계", pg3.locator('[data-step="color"]').count() == 1)

    # 9c. 용량 계산기
    pc = new_page(); pc.goto(URL + "capacity/")
    pc.select_option("#c-times", "7"); pc.select_option("#c-amount", "15"); pc.select_option("#c-weeks", "4")
    check("계산기: 7×15×4=420ml → 500ml", pc.inner_text("[data-calc-ml]") == "420ml" and "500ml" in pc.inner_text("[data-calc-pick]"), pc.inner_text(".calc-out"))

    # 10. 모바일
    pm = new_page(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True)
    pm.goto(URL)
    sw = pm.evaluate("document.documentElement.scrollWidth")
    check("모바일: 가로 넘침 없음(허브)", sw <= 375, f"scrollWidth={sw}")
    for slug in ["capacity", "nozzle", "colors", "faq"]:
        pm2 = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); pm2.goto(URL + slug + "/")
        sw2 = pm2.evaluate("document.documentElement.scrollWidth")
        check(f"모바일: 가로 넘침 없음({slug})", sw2 <= 375, f"scrollWidth={sw2}")
        if slug == "nozzle": pm2.screenshot(path=os.path.join(OUT, "mobile_nozzle.png"))
    pm.screenshot(path=os.path.join(OUT, "mobile_top.png"))
    pm.click("[data-start]"); pick(pm, "pour"); pick(pm, "daily")
    pm.locator("[data-finder]").screenshot(path=os.path.join(OUT, "mobile_step_bottle.png"))
    pick(pm, "O300"); pick(pm, "M"); pick(pm, "세이지")
    pm.locator("[data-finder]").screenshot(path=os.path.join(OUT, "mobile_result.png"))
    check("모바일: 결과 표시", pm.locator(".kt-result").count() == 1)

    # 11. 그라인더 가이드
    GURL = f"http://127.0.0.1:{PORT}/grinder-guide/"
    gctx = b.new_context(java_script_enabled=False); gctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    gp = gctx.new_page(); gp.goto(GURL)
    gt = gp.inner_text("main")
    for kw in ["후추 그라인더 고르는 법", "내게 맞는 그라인더 찾기", "USB-C", "5단계", "애쉬 화이트"]:
        check(f"그라인더 JS 없이 '{kw}'", kw in gt)
    check("그라인더 종류 탭 6개(+커피 출시 예정)", gp.locator(".subnav a").count() == 6 and "커피" in gp.inner_text(".subnav"))
    check("상품군 메뉴: 그라인더 활성", gp.locator('.catbar a[aria-current=page]').inner_text() == "그라인더")
    check("상품군 메뉴: 전체·오일병·전자레인지 보임", all(gp.locator(f'.catbar a[href="{h}"]').count() == 1 for h in ["/", "/oil-bottle-guide/", "/microwave-cooking-guide/"]))
    gp.goto(GURL + "electric/colors/")
    check("색상은 전동 하위 메뉴", gp.locator('.subnav a[aria-current=page]').inner_text() == "전동 소금·후추" and gp.locator('.subnav2 a[aria-current=page]').inner_text() == "색상 고르기")
    check("대메뉴에 색상 없음", "색상" not in gp.inner_text(".subnav"))
    check("브레드크럼: 홈 › 그라인더 › 전동", "주방 가이드 홈" in gp.inner_text(".crumbs") and "전동 소금·후추 그라인더" in gp.inner_text(".crumbs"))
    for slug, kw in {"electric": "USB-C", "electric/charging": "6개월", "electric/grind-size": "5단계", "electric/colors": "딥 그린", "electric/care": "받침대", "manual": "세라믹", "sesame": "깨", "cheese": "파르미지아노", "faq": "자주 묻는 질문"}.items():
        gp.goto(GURL + slug + "/")
        ldj = json.loads(gp.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        check(f"그라인더 {slug}: 본문·FAQ 구조화", kw in gp.inner_text("main") and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])))
    gctx.close()
    g = new_page(); gerr = []; g.on("pageerror", lambda e: gerr.append(str(e))); g.goto(GURL)
    g.click("[data-start]")
    pick(g, "pepper"); pick(g, "two"); pick(g, "green")
    check("그라인더 2개: 결과·색상", "2개" in g.inner_text(".kt-spec") and "딥 그린" in g.inner_text(".kt-spec"))
    check("그라인더 2개: 세 채널", channels(g) == ["coupang:undefined", "naver:undefined", "cafe24:undefined"] or len(channels(g)) == 3, str(channels(g)))
    check("그라인더 2개: 받침대 안내", "받침대" in g.inner_text(".kt-caution"))
    g.click("text=← 이전"); pick(g, "any")
    check("그라인더 색상 상관없음: 색 줄 없음", "색상" not in g.inner_text(".kt-spec"))
    g.click("text=처음부터"); pick(g, "sesame")
    check("깨: 수동 그라인더 결과", "세라믹 그라인더" in g.inner_text(".kt-step-title") and len(channels(g)) == 3)
    g.click("text=처음부터"); pick(g, "cheese")
    check("치즈: 결과 2채널", "치즈" in g.inner_text(".kt-step-title") and len(channels(g)) == 2, str(channels(g)))
    g.goto(GURL); g.click("text=소금·후추 따로 2개")
    check("그라인더 바로 추천: 색 단계로", g.locator('[data-step="color2"]').count() == 1)
    check("그라인더 콘솔 오류 없음", not gerr, str(gerr))
    gm = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); gm.goto(GURL)
    check("그라인더 모바일 넘침 없음", gm.evaluate("document.documentElement.scrollWidth") <= 375)
    gm.screenshot(path=os.path.join(OUT, "grinder_mobile.png"))

    # 12. 전자레인지 조리 가이드
    MURL = f"http://127.0.0.1:{PORT}/microwave-cooking-guide/"
    mctx = b.new_context(java_script_enabled=False); mctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    mp = mctx.new_page(); mp.goto(MURL)
    mt = mp.inner_text("main")
    for kw in ["전자레인지 조리도구 고르는 법", "멀티 쿠커", "샌드위치 메이커", "식기세척기"]:
        check(f"전자레인지 JS 없이 '{kw}'", kw in mt)
    check("전자레인지 탭 9개", mp.locator(".subnav a").count() == 9)
    for slug, kw in {"multi-cooker": "HEATWAVE", "sandwich-maker": "3분", "menu": "달걀찜", "single-household": "자취", "safety": "1200W", "care": "LFGB", "faq": "자주 묻는 질문"}.items():
        mp.goto(MURL + slug + "/")
        ldj = json.loads(mp.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        check(f"전자레인지 {slug}: 본문·FAQ 구조화", kw in mp.inner_text("main") and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])))
    mctx.close()
    m = new_page(); merr = []; m.on("pageerror", lambda e: merr.append(str(e))); m.goto(MURL)
    m.click("[data-start]"); pick(m, "meal"); pick(m, "solo")
    check("멀티쿠커 결과 3채널", "멀티 쿠커" in m.inner_text(".kt-step-title") and len(channels(m)) == 3, str(channels(m)))
    m.click("text=처음부터"); pick(m, "snack"); pick(m, "kids")
    check("샌드위치 결과 2채널·간식 이유", "샌드위치" in m.inner_text(".kt-step-title") and len(channels(m)) == 2 and "붕어빵" in m.inner_text(".kt-why"))
    m.click("text=처음부터"); pick(m, "both"); pick(m, "camp")
    check("둘 다 결과", "+" in m.inner_text(".kt-step-title"))
    m.goto(MURL); m.click("text=출근 전 3분 아침")
    check("전자레인지 바로 추천 → 결과", m.locator(".kt-result").count() == 1)
    check("전자레인지 콘솔 오류 없음", not merr, str(merr))
    for path in ["", "safety/"]:
        mm = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); mm.goto(MURL + path)
        check(f"전자레인지 모바일 넘침 없음({path or 'hub'})", mm.evaluate("document.documentElement.scrollWidth") <= 375, str(mm.evaluate("document.documentElement.scrollWidth")))
        if not path: mm.screenshot(path=os.path.join(OUT, "mw_mobile.png"))

    WURL = f"http://127.0.0.1:{PORT}/wine-guide/"
    wctx = b.new_context(java_script_enabled=False); wctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    wp = wctx.new_page(); wp.goto(WURL)
    check("와인 JS 없이 본문", all(k in wp.inner_text("main") for k in ["와인용품 고르는 법", "전동 와인 오프너", "스토퍼"]))
    check("와인 탭 7개", wp.locator(".subnav a").count() == 7)
    check("상품군 메뉴에 와인 활성", wp.locator('.catbar a[aria-current=page]').inner_text() == "와인")
    for slug, kw in {"opener": "약 6초", "stopper": "10~15회", "leftover-wine": "최대 7일", "glass": "Lead free", "rack": "28.5", "faq": "자주 묻는 질문"}.items():
        wp.goto(WURL + slug + "/")
        ldj = json.loads(wp.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        check(f"와인 {slug}: 본문·FAQ 구조화", kw in wp.inner_text("main") and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])))
    wctx.close()
    w = new_page(); werr = []; w.on("pageerror", lambda e: werr.append(str(e))); w.goto(WURL)
    w.click("[data-start]"); pick(w, "keep"); pick(w, "many")
    check("와인 스토퍼 세트 결과 3채널(쿠팡 포함)", "스토퍼 세트" in w.inner_text(".kt-step-title") and len(channels(w)) == 3, str(channels(w)))
    w.click("text=처음부터"); pick(w, "glass")
    check("와인잔 1단계 결과", "와인잔" in w.inner_text(".kt-step-title"))
    w.goto(WURL); w.click("text=집들이 선물")
    check("와인 바로 추천 → 고급형 오프너", "고급형" in w.inner_text(".kt-step-title"), w.inner_text(".kt-step-title"))
    check("와인 콘솔 오류 없음", not werr, str(werr))
    wm = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); wm.goto(WURL)
    check("와인 모바일 넘침 없음", wm.evaluate("document.documentElement.scrollWidth") <= 375)

    SURL = f"http://127.0.0.1:{PORT}/spice-jar-guide/"
    sctx = b.new_context(java_script_enabled=False); sctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    sp = sctx.new_page(); sp.goto(SURL)
    check("양념통 JS 없이 본문·소재 비교", all(k in sp.inner_text("main") for k in ["양념통 고르는 법", "소재로 비교하기", "내열유리"]))
    check("양념통 탭 10개·메뉴 활성", sp.locator(".subnav a").count() == 10 and sp.locator('.catbar a[aria-current=page]').inner_text() == "양념통")
    for slug, kw in {"one-touch": "250도", "shelf-set": "380ml", "heat-resistant-glass": "6.3cm", "basic": "80ml", "canister": "2100ml", "camping": "224", "faq": "자주 묻는 질문"}.items():
        sp.goto(SURL + slug + "/")
        ldj = json.loads(sp.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        check(f"양념통 {slug}: 본문·FAQ 구조화", kw in sp.inner_text("main") and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])))
    sctx.close()
    sx = new_page(); serr = []; sx.on("pageerror", lambda e: serr.append(str(e))); sx.goto(SURL)
    sx.click("[data-start]"); pick(sx, "daily"); pick(sx, "set")
    check("클링팟 결과 3채널", "클링팟" in sx.inner_text(".kt-step-title") and len(channels(sx)) == 3, str(channels(sx)))
    sx.click("text=처음부터"); pick(sx, "store"); pick(sx, "air")
    check("에어아웃 결과", "에어아웃" in sx.inner_text(".kt-step-title"))
    sx.click("text=처음부터"); pick(sx, "store"); pick(sx, "rice")
    check("쌀통 결과 2채널", "쌀통" in sx.inner_text(".kt-step-title") and len(channels(sx)) == 2, str(channels(sx)))
    sx.goto(SURL); sx.click("[data-tree-preset=camp]")
    check("캠핑 바로 추천", "캠핑" in sx.inner_text(".kt-step-title"))
    check("양념통 콘솔 오류 없음", not serr, str(serr))
    sm = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); sm.goto(SURL)
    check("양념통 모바일 넘침 없음", sm.evaluate("document.documentElement.scrollWidth") <= 375)
    KURL = f"http://127.0.0.1:{PORT}/kitchen-essentials-guide/"
    kctx = b.new_context(java_script_enabled=False); kctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    kp = kctx.new_page(); kp.goto(KURL)
    check("주방 필수템 JS 없이 본문·비교표", all(k in kp.inner_text("main") for k in ["주방 필수템 고르는 법", "전동 칼갈이", "만능 채칼", "전동 거품기"]))
    check("주방 필수템 탭 5개·메뉴 활성", kp.locator(".subnav a").count() == 5 and kp.locator('.catbar a[aria-current=page]').inner_text() == "주방 필수템")
    for slug, kw in {"knife-sharpener": "15도", "slicer": "웨이브 커터", "milk-frother": "2분", "faq": "자주 묻는 질문"}.items():
        kp.goto(KURL + slug + "/")
        ldj = json.loads(kp.eval_on_selector('script[type="application/ld+json"]', "e=>e.textContent"))
        check(f"주방 필수템 {slug}: 본문·FAQ 구조화", kw in kp.inner_text("main") and ((slug == "faq") == any(g["@type"] == "FAQPage" for g in ldj["@graph"])))
    kctx.close()
    kx = new_page(); kerr = []; kx.on("pageerror", lambda e: kerr.append(str(e))); kx.goto(KURL)
    kx.click("[data-start]"); pick(kx, "slice")
    check("채칼 결과 2채널", "채칼" in kx.inner_text(".kt-step-title") and len(channels(kx)) == 2, str(channels(kx)))
    kx.goto(KURL); kx.click("[data-tree-preset=knife]")
    check("칼갈이 바로 추천", "칼갈이" in kx.inner_text(".kt-step-title"))
    kx.goto(KURL); kx.click("[data-tree-preset=latte]")
    check("거품기 바로 추천", "거품기" in kx.inner_text(".kt-step-title"))
    check("주방 필수템 콘솔 오류 없음", not kerr, str(kerr))
    km = new_page(viewport={"width": 375, "height": 812}, is_mobile=True); km.goto(KURL)
    check("주방 필수템 모바일 넘침 없음", km.evaluate("document.documentElement.scrollWidth") <= 375)
    BURL = f"http://127.0.0.1:{PORT}/blackedge-guide/"
    bx = new_page(); berr = []; bx.on("pageerror", lambda e: berr.append(str(e))); bx.goto(BURL)
    check("블랙엣지 허브 본문", all(k in bx.inner_text("main") for k in ["블랙엣지 내열유리 오일병·쌀통·양념통 고르는 법", "커브드", "쌀통", "제품별 사용 범위"]))
    check("블랙엣지 탭 5개·메뉴 활성", bx.locator(".subnav a").count() == 5 and bx.locator('.catbar a[aria-current=page]').inner_text() == "블랙엣지 라인업")
    bx.click("[data-start]"); pick(bx, "oil"); pick(bx, "curved")
    check("커브드 결과 3채널", "커브드" in bx.inner_text(".kt-step-title") and len(channels(bx)) == 3, str(channels(bx)))
    bx.goto(BURL); bx.click("[data-start]"); pick(bx, "oil"); pick(bx, "flat")
    check("플랫 결과 네이버 9642013960", "플랫" in bx.inner_text(".kt-step-title") and bx.locator(".kt-buy-btn[href*=\"9642013960\"]").count() == 1, str(channels(bx)))
    bx.goto(BURL); bx.click("[data-tree-preset=rice]")
    check("블랙엣지 쌀통 바로 추천 2채널", "쌀통" in bx.inner_text(".kt-step-title") and len(channels(bx)) == 2, str(channels(bx)))
    for slug, kw in {"oil-bottle": "152mm", "storage": "1100ml", "spice-jar": "450ml", "faq": "자주 묻는 질문"}.items():
        bx.goto(BURL + slug + "/"); check(f"블랙엣지 {slug}", kw in bx.inner_text("main"))
    bx.goto(f"http://127.0.0.1:{PORT}/spice-jar-guide/mini/")
    check("미니 양념병 페이지·네이버 링크", "50ml" in bx.inner_text("main") and bx.locator('a[href*="10302117426"]').count() >= 1)
    check("블랙엣지 콘솔 오류 없음", not berr, str(berr))
    tx = new_page(); tx.goto(f"http://127.0.0.1:{PORT}/spice-jar-guide/sauce-bottle/")
    check("소스통 페이지·투웨이·원웨이 링크", "8mm" in tx.inner_text("main") and tx.locator('a[href*="8494588160"]').count() >= 1 and tx.locator('a[href*="9463281202"]').count() >= 1)
    tx.goto(f"http://127.0.0.1:{PORT}/microwave-cooking-guide/frozen-rice/")
    check("냉동밥 용기 페이지·링크", "스팀홀" in tx.inner_text("main") and tx.locator('a[href*="12186290279"]').count() >= 1)
    tx.goto(f"http://127.0.0.1:{PORT}/oil-bottle-guide/pour-or-spray/")
    check("이지 오일스프레이 260ml", "260ml" in tx.inner_text("main") and tx.locator('a[href*="12369758883"]').count() >= 1)
    tx.goto(f"http://127.0.0.1:{PORT}/oil-bottle-guide/nozzle/")
    check("오토캡 5개 세트 링크", tx.locator('a[href*="9769574785"]').count() >= 1)
    ph = new_page(); ph.goto(f"http://127.0.0.1:{PORT}/photos/")
    check("사진 모아보기: 30장 이상·캡션·가이드 링크", ph.locator(".gallery figure").count() >= 30 and ph.locator(".gallery figcaption a").count() >= 30)
    check("사진 모아보기는 하단 메뉴에만", ph.locator('.site-foot a[href="/photos/"]').count() == 1 and ph.locator('.catbar a[href="/photos/"]').count() == 0)
    ph.goto(f"http://127.0.0.1:{PORT}/oil-bottle-guide/")
    check("오일병 유형별 추천 블록", ph.locator(".picks .pick-list li").count() >= 6 and "추천 대상" in ph.inner_text(".picks"))
    ax = new_page()
    for u, kw in {"/about/": "650만 병", "/support/replacement-policy/": "평생 무상 교환", "/oil-bottle-guide/sinoglass-vs-blackedge/": "붕규산", "/oil-bottle-guide/drip-free/": "실리콘 노즐", "/": "어떤 고민이 있으신가요?"}.items():
        ax.goto(f"http://127.0.0.1:{PORT}{u}"); check(f"새 페이지 {u}", kw in ax.inner_text("main"))
    ax.goto(f"http://127.0.0.1:{PORT}/oil-bottle-guide/care/")
    ld = ax.eval_on_selector_all('script[type="application/ld+json"]', "els=>els.map(e=>e.textContent).join(' ')")
    check("주제 페이지: 질문은 화면에, FAQ 마크업은 없음", ax.locator(".page-faq h3").count() >= 5 and '"FAQPage"' not in ld)
    ax.goto(f"http://127.0.0.1:{PORT}/oil-bottle-guide/faq/")
    ld = ax.eval_on_selector_all('script[type="application/ld+json"]', "els=>els.map(e=>e.textContent).join(' ')")
    qs = ax.eval_on_selector_all("article.qa h2", "els=>els.map(e=>e.textContent)")
    check("FAQ 모음: 마크업 질문 = 화면 질문", len(qs) >= 20 and all(q in ld for q in qs) and ld.count('"Question"') == len(qs), f"{len(qs)} vs {ld.count(chr(34)+'Question'+chr(34))}")
    b.close()

srv.shutdown()
ok = sum(1 for r in results if r[1]); print(f"\n{ok}/{len(results)} 통과")
with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as f:
    json.dump([{"name": n, "pass": p, "detail": d} for n, p, d in results], f, ensure_ascii=False, indent=1)
sys.exit(0 if ok == len(results) else 1)
