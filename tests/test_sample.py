"""Sample test to verify configuration"""

from loguru import logger
from playwright.sync_api import Page, expect

from pages.home_page import HomePage


class TestSample:
    def test_sample(self, page: Page):
        home_page = HomePage(page)
        home_page.open()
        assert home_page.open_chat_history_button.is_enabled()
        logger.info(home_page.greeting_text.text_content())
        assert home_page.input_textarea.is_enabled()
        expect(home_page.sample_questions).to_have_count(3)
