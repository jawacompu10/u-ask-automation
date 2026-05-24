"""POM class for the home page"""

from playwright.sync_api import Page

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
        self.page = page

    def open(self):
        self.page.goto(settings.home_url)
        self.accept_disclaimer()

    @property
    def open_chat_history_button(self):
        return self.page.get_by_role(
            "button",
            name=self.texts[self.current_locale][OPEN_CHAT_HISTORY],
        )
