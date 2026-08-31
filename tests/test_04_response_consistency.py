import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.consistency, pytest.mark.regression]


def test_same_question_is_consistent(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["consistency"]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    first = chat.ask(case["question"])
    chat.reset_context()
    second = chat.ask(case["question"])
    assert_quality(
        "test_same_question_is_consistent",
        "Response Consistency",
        case["question"],
        second,
        must_contain=case["must_contain"],
        previous_answer=first,
    )
