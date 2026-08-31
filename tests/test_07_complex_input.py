import pytest
from playwright.sync_api import Page, expect

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.complex, pytest.mark.regression]


def test_noisy_input_still_answers_delivery(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["complex"]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_noisy_input_still_answers_delivery",
        "Complex Input Handling",
        case["question"],
        answer,
        must_contain=case["must_contain"],
    )
    expect(page.locator("body")).to_be_visible()


def test_empty_question_does_not_crash(page: Page, rag_base_url: str):
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask("   ")
    assert_quality(
        "test_empty_question_does_not_crash",
        "Complex Input Handling",
        "(blank)",
        answer,
        must_contain=["Please enter a question"],
    )
