# QA Fullstack E-Commerce Lab (FastAPI + Playwright 3-Browser Matrix)

외부 연습 사이트가 아닌 **자체 구축한 FastAPI + HTML/JS 미니 이커머스 서비스**를 대상으로, **GitHub Actions 내부에서 서버를 직접 기동하고 `Chromium` / `Firefox` / `WebKit` 3개 브라우저 병렬 Matrix로 E2E 및 네트워크 장애 모킹(Chaos Testing)을 수행**하는 풀스택 QA 자동화 포트폴리오입니다.

## 🎯 Key Engineering Highlights
- **Self-Contained Fullstack App (`app/`):** FastAPI REST API(`/api/products`, `/api/checkout`, `/api/health`)와 `data-testid`가 적용된 반응형 프론트엔드 UI
- **Cross-Browser Parallel Matrix:** GitHub Actions Matrix 전략으로 `Chromium`, `Firefox`, `WebKit` 3개 브라우저 동시 검증 (`fail-fast: false`)
- **Network Mocking & Chaos Testing (`page.route()`):**
  - 상품 조회 API `500 Internal Server Error` 강제 주입 시 에러 배너 노출 검증
  - 상품 API 빈 배열(`[]`) 반환 시 Empty State UI 검증
  - 결제 API 장애 발생 시 사용자 장바구니 데이터 보존(Fault Tolerance) 검증
- **Automated Failure Diagnostics:** 실패 시 풀페이지 스크린샷(`conftest.py`) 및 Playwright Trace(`--tracing=retain-on-failure`) 자동 아티팩트 저장
- **GitHub Job Summary Report (`scripts/generate_summary.py`):** JUnit XML을 파싱해 `Actions` 요약 화면에 브라우저별 통과율 표와 접이식 테스트 케이스 상세 결과 자동 출력

## 📂 Project Structure
```text
qa-fullstack-ecommerce-lab/
├── app/
│   ├── main.py                  # FastAPI 백엔드 API (상품/장바구니/결제/헬스체크)
│   └── static/
│       └── index.html           # data-testid 기반 미니 이커머스 프론트엔드 UI
├── tests/
│   ├── conftest.py              # 실패 시 스크린샷 자동 캡처 Fixture
│   └── test_ecommerce_e2e.py    # Happy Path + Boundary + Chaos 모킹 테스트 5종
├── scripts/
│   └── generate_summary.py      # JUnit XML -> GitHub Job Summary 마크다운 생성기
├── .github/workflows/
│   └── fullstack_e2e.yml        # 서버 기동 -> 3브라우저 병렬 Matrix -> Summary CI
├── requirements.txt
└── README.md
