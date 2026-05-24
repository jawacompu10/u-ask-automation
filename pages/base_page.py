"""POM Base class"""

from loguru import logger
from playwright.sync_api import Page

from config import settings


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    @property
    def current_locale(self):
        url = self.page.url
        endpoint = url.replace(settings.base_url, "")
        logger.info(f"Endpoint: {endpoint}")
        locale = endpoint.split("/")[1]
        logger.info(f"Current locale: {locale}")
        return locale

    def accept_disclaimer(self):
        button_name = "Accept and continue"
        if self.current_locale == "ar":
            button_name = "قبول ومتابعة"
        accept_button = self.page.get_by_role("button", name=button_name)
        try:
            accept_button.click(timeout=5000)
        except TimeoutError:
            # Ignore error if disclaimer is already accepted
            pass
