"""Sample test to verify configuration"""

from playwright.sync_api import Page

from pages.home_page import HomePage


class TestSample:
    def test_sample(self, page: Page):
        home_page = HomePage(page)
        home_page.open()
        assert home_page.open_chat_history_button.is_enabled()
