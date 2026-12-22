import os
import json
from playwright.sync_api import Page, expect

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


def test_full_checkout_happy_path(page: Page):
    """상품 조회 -> 장바구니 담기 -> 총액 확인 -> 결제 완료(Happy Path)"""
    page.goto(BASE_URL)

    # 상품 4개 정상 로드 확인
    expect(page.get_by_test_id("product-card-1")).to_be_visible()
    expect(page.get_by_test_id("product-card-4")).to_be_visible()

    # 키보드(129,000) + 마우스(59,000) 담기
    page.get_by_test_id("add-to-cart-1").click()
    page.get_by_test_id("add-to-cart-2").click()

    expect(page.get_by_test_id("cart-badge")).to_contain_text("2")
    expect(page.get_by_test_id("cart-total")).to_have_text("188,000원")

    # 결제 정보 입력 및 주문 완료
    page.get_by_test_id("customer-name").fill("임성수")
    page.get_by_test_id("customer-email").fill("qa@example.com")
    page.get_by_test_id("checkout-btn").click()

    success = page.get_by_test_id("success-banner")
    expect(success).to_be_visible()
    expect(success).to_contain_text("결제 완료! 주문번호: ORD-")
    expect(page.get_by_test_id("cart-badge")).to_contain_text("0")


def test_clear_cart_resets_ui_and_disables_checkout(page: Page):
    """장바구니 비우기 클릭 시 수량/금액 초기화 및 결제 버튼 비활성화 검증"""
    page.goto(BASE_URL)
    page.get_by_test_id("add-to-cart-3").click()
    expect(page.get_by_test_id("checkout-btn")).to_be_enabled()

    page.get_by_test_id("clear-cart-btn").click()
    expect(page.get_by_test_id("cart-badge")).to_contain_text("0")
    expect(page.get_by_test_id("cart-total")).to_have_text("0원")
    expect(page.get_by_test_id("checkout-btn")).to_be_disabled()


def test_mock_products_api_500_shows_error_banner(page: Page):
    """[Chaos Mocking] 상품 조회 API 500 장애 주입 시 에러 배너 노출 검증"""
    page.route(
        "**/api/products",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body=json.dumps({"detail": "Internal Server Error"}),
        ),
    )

    page.goto(BASE_URL)
    err = page.get_by_test_id("error-banner")
    expect(err).to_be_visible()
    expect(err).to_contain_text("500")


def test_mock_products_empty_state(page: Page):
    """[Boundary Mocking] 상품 API가 빈 배열을 반환할 때 Empty State 노출 검증"""
    page.route(
        "**/api/products",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps({"items": []}),
        ),
    )

    page.goto(BASE_URL)
    expect(page.get_by_test_id("empty-state")).to_be_visible()
    expect(page.get_by_test_id("empty-state")).to_have_text("표시할 상품이 없습니다.")


def test_mock_checkout_api_failure_keeps_cart(page: Page):
    """[Fault Tolerance Mocking] 결제 API 실패 시 장바구니 데이터가 보존되는지 검증"""
    page.route(
        "**/api/checkout",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body=json.dumps({"detail": "PG 결제 게이트웨이 응답 지연"}),
        ),
    )

    page.goto(BASE_URL)
    page.get_by_test_id("add-to-cart-4").click()
    page.get_by_test_id("customer-name").fill("테스트유저")
    page.get_by_test_id("customer-email").fill("fail@example.com")
    page.get_by_test_id("checkout-btn").click()

    err = page.get_by_test_id("error-banner")
    expect(err).to_be_visible()
    expect(err).to_contain_text("PG 결제 게이트웨이 응답 지연")
    # 장애 발생 시에도 장바구니(1개, 45,000원)가 초기화되지 않아야 함
    expect(page.get_by_test_id("cart-badge")).to_contain_text("1")
    expect(page.get_by_test_id("cart-total")).to_have_text("45,000원")
