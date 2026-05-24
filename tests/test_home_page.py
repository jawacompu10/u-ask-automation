"""Home page element validation tests"""

from loguru import logger
from playwright.sync_api import Page, expect

from pages.home_page import HomePage


class TestHomePage:
    def test_home_page_elements(self, page: Page, viewport_config):
        """Verify home page widgets and elements load successfully"""
        name, config = viewport_config
        logger.info(f"Starting home page validation on viewport: {name}")
        home_page = HomePage(page)
        home_page.open()
        assert home_page.open_chat_history_button.is_enabled()
        logger.info(f"Greeting: {home_page.greeting_text.text_content().strip()}")
        assert home_page.input_textarea.is_enabled()
        expect(home_page.sample_questions).to_have_count(3)

