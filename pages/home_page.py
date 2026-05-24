"""POM class for the home page"""

from playwright.sync_api import Page, Locator

from config import settings
from pages.base_page import BasePage

# Labels
OPEN_CHAT_HISTORY = "open_chat_history"


class HomePage(BasePage):
    texts = {
        "en": {
            OPEN_CHAT_HISTORY: "Open Chat History",
        },
        "ar": {
            OPEN_CHAT_HISTORY: "فتح سجل المحادثات",
        },
    }

    def __init__(self, page: Page):
        super().__init__(page)

    def open(self) -> None:
        """Open the home page"""
        self.page.goto(settings.home_url)
        self.accept_disclaimer()

    @property
    def open_chat_history_button(self) -> Locator:
        """Get the open chat history button"""
        return self.page.get_by_role(
            "button",
            name=self.texts[self.current_locale][OPEN_CHAT_HISTORY],
        )

    @property
    def greeting_text(self) -> Locator:
        """Get the greeting text"""
        return self.page.get_by_role("heading", level=5)


    @property
    def input_textarea(self) -> Locator:
        """Get the input textarea"""
        return self.page.locator("#conversation")

    @property
    def sample_questions(self) -> Locator:
        """Get the sample questions"""
        return self.page.locator("swiper-slide div.card")
