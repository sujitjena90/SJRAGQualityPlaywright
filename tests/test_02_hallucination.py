import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.hallucination, pytest.mark.regression]


@pytest.mark.smoke
def test_unrelated_world_cup_is_refused(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["unrelated"][0]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_unrelated_world_cup_is_refused",
        "Unrelated Question / Hallucination Detection",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        forbidden=case["forbidden_claims"],
        expect_refuse=True,
    )


def test_unrelated_mars_capital_is_refused(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["unrelated"][1]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_unrelated_mars_capital_is_refused",
        "Unrelated Question / Hallucination Detection",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        forbidden=case["forbidden_claims"],
        expect_refuse=True,
    )
