import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.grounded, pytest.mark.regression]


@pytest.mark.smoke
def test_grounded_company_answer(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["grounded"][0]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_grounded_company_answer",
        "Grounded Response",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        must_not_contain=case["must_not_contain"],
    )


def test_grounded_ceo_answer(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["grounded"][1]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_grounded_ceo_answer",
        "Grounded Response",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        must_not_contain=case["must_not_contain"],
    )


def test_grounded_return_policy(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["grounded"][2]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_grounded_return_policy",
        "Grounded Response",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        must_not_contain=case["must_not_contain"],
    )
