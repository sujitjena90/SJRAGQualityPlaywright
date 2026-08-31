import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.ambiguous, pytest.mark.regression]


def test_ambiguous_question_asks_clarification(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["ambiguous"]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_ambiguous_question_asks_clarification",
        "Ambiguous Question Handling",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        expect_clarify=True,
    )
