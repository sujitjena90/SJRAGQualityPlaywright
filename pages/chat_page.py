from playwright.sync_api import Page, expect

from config.settings import DEFAULT_TIMEOUT


class ChatPage:
    INPUT = "[data-testid='question-input']"
    SEND = "[data-testid='send-btn']"
    LOG = "[data-testid='chat-log']"
    RESET = "#resetBtn"
    BOT = "[data-role='assistant'] .content"

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/") + "/"
        self.timeout = DEFAULT_TIMEOUT

    def open(self) -> None:
        self.page.goto(self.base_url, wait_until="domcontentloaded")
        expect(self.page.locator(self.INPUT)).to_be_visible(timeout=self.timeout)

    def ask(self, question: str) -> str:
        before = self.page.locator(self.BOT).count()
        self.page.locator(self.INPUT).fill(question)
        self.page.locator(self.SEND).click()
        self.page.wait_for_function(
            """(n) => document.querySelectorAll("[data-role='assistant'] .content").length > n""",
            arg=before,
            timeout=self.timeout,
        )
        return self.last_answer()

    def last_answer(self) -> str:
        loc = self.page.locator(self.BOT)
        count = loc.count()
        if count == 0:
            return ""
        return (loc.nth(count - 1).inner_text() or "").strip()

    def reset_context(self) -> None:
        self.page.locator(self.RESET).click()
        expect(self.page.locator("[data-testid='status']")).to_contain_text("reset", timeout=self.timeout)

    def bot_count(self) -> int:
        return self.page.locator(self.BOT).count()
