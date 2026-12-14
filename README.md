# 키텐실 가이드 (guide.kitensil.co.kr)
키텐실 주방용품 구매 가이드 정적 사이트. 첫 페이지는 「오일병 고르는 법」과 단계형 추천 도구입니다.
- 페이지 내용 수정·새 상품 가이드 추가: `build.py` 수정 후 `python3 build.py` 실행 (각 폴더 index.html, sitemap.xml, llms.txt 재생성)
- 추천 도구의 상품·구매 링크: `assets/oil-config.js`
- 배포·연결·원복: `docs/배포및설치안내.md`
- 구매 링크 검증 현황: `docs/채널링크검증표.csv`
- 제품 정보 근거: `docs/제품정보_근거.md`
- 테스트: `python3 tests/run_tests.py`
