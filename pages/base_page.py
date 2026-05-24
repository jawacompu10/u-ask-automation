"""POM Base class"""

from typing import Literal
from loguru import logger
from playwright.sync_api import Page
from playwright._impl._errors import TimeoutError as PWTimeoutError

from config import settings


from urllib.parse import urlparse


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        # Disable Service Worker registration globally during testing to allow Playwright routing to capture SW requests in all browsers (including Firefox)
        try:
            self.page.add_init_script("""
            if (navigator.serviceWorker) {
                navigator.serviceWorker.register = function(scriptUrl, options) {
                    console.log("Service Worker registration blocked for testing: " + scriptUrl);
                    return Promise.reject(new Error("Service Workers disabled for testing"));
                };
            }
            """)
        except Exception:
            pass

    @property
    def current_locale(self) -> Literal["en", "ar"]:
        """Get current locale from URL with configuration fallback"""
        try:
            path = urlparse(self.page.url).path.strip("/")
            parts = path.split("/")
            if parts and parts[0] in ["en", "ar"]:
                return parts[0]
        except Exception as e:
            logger.warning(f"Failed to parse locale from URL: {e}")
        return settings.locale

    def accept_disclaimer(self) -> None:
        """Accept disclaimer if it is present"""
        button_name = "Accept and continue"
        if self.current_locale == "ar":
            button_name = "قبول ومتابعة"
        accept_button = self.page.get_by_role("button", name=button_name)
        main_app = self.page.locator("app-header")
        modal = self.page.locator("ngb-modal-window")
        
        try:
            # Wait for either the disclaimer or the main app header to be attached
            accept_button.or_(main_app).first.wait_for(state="attached", timeout=10000)
            if accept_button.is_visible():
                accept_button.click(timeout=15000)
                # Ensure the entire modal window is completely dismissed and hidden
                modal.wait_for(state="hidden", timeout=10000)
        except PWTimeoutError:
            # Ignore error if neither appears within timeout
            pass


