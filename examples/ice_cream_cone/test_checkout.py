"""A made-up suite shaped like an ice cream cone, for demonstrating testpyramid."""

import subprocess
import time

import requests


def test_total_adds_prices():
    assert 2 + 3 == 5


def test_checkout_page_loads():
    response = requests.get("https://shop.example.com/checkout")
    assert response.status_code == 200


def test_payment_service_accepts_card():
    time.sleep(2)
    response = requests.post("https://payments.example.com/charge", json={"cents": 500})
    assert response.ok


def test_order_email_is_sent():
    time.sleep(5)
    response = requests.get("https://mail.example.com/inbox/latest")
    assert "Order confirmed" in response.text


def test_every_coupon_code_works():
    for code in ["SAVE10", "SAVE20", "FREESHIP"]:
        response = requests.post("https://shop.example.com/coupon", json={"code": code})
        if code != "FREESHIP":
            assert response.ok


def test_receipt_script_runs():
    result = subprocess.run(
        ["python", "print_receipt.py"], check=False, capture_output=True
    )
    assert result.returncode == 0
