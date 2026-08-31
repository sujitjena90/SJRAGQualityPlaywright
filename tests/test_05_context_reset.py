import pytest
from playwright.sync_api import Page

from pages.chat_page import ChatPage
from tests.rag_assert import assert_quality

pytestmark = [pytest.mark.rag, pytest.mark.context, pytest.mark.regression]


def test_reset_clears_follow_up_memory(page: Page, rag_base_url: str, rag_cases: dict):
    chat = ChatPage(page, rag_base_url)
    chat.open()
    chat.ask("Who is the CEO of HelioCart?")
    chat.reset_context()
    answer = chat.ask("Tell me more")
    assert_quality(
        "test_reset_clears_follow_up_memory",
        "Context Reset",
        "Tell me more",
        answer,
        must_contain=["knowledge base"],
        must_not_contain=["Sujit Jena"],
        expect_refuse=True,
    )
