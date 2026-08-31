import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.context, pytest.mark.regression]


@pytest.mark.smoke
def test_follow_up_retains_context(page: Page, rag_base_url: str, rag_cases: dict):
    case = rag_cases["context"]
    chat = ChatPage(page, rag_base_url)
    chat.open()
    chat.ask(case["seed"])
    answer = chat.ask(case["follow_up"])
    assert_quality(
        "test_follow_up_retains_context",
        "Context Retention",
        case["follow_up"],
        answer,
        must_contain=case["must_contain"],
    )
