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

    @property
    def send_button(self) -> Locator:
        """Get the send message button"""
        return self.page.locator(".send-question")

    @property
    def chat_container(self) -> Locator:
        """Get the messages thread container"""
        return self.page.locator(".chatContainer")

    @property
    def user_message_cards(self) -> Locator:
        """Get all user message cards"""
        return self.page.locator(".card-body-user")

    @property
    def bot_message_cards(self) -> Locator:
        """Get all AI bot message cards"""
        return self.page.locator(".card-body:not(.card-body-user)")

    @property
    def latest_bot_response_markdown(self) -> Locator:
        """Get the latest bot response markdown renderer locator"""
        return self.page.locator(".card-body:not(.card-body-user) markdown").last

    @property
    def latest_bot_response_loader(self) -> Locator:
        """Get the latest bot response loading spinner locator"""
        return self.page.locator(".card-body:not(.card-body-user) .loader-chat").last

    def send_message(self, text: str) -> None:
        """Type a message using sequential key strokes and click send to trigger reactive forms"""
        textarea = self.input_textarea
        textarea.wait_for(state="visible", timeout=5000)
        
        # Wait for page/WebSocket initialization to fully settle
        self.page.wait_for_timeout(2000)
        
        # Focus and sequentially press keys to trigger change-detection and enable the send button
        textarea.focus()
        textarea.press_sequentially(text, delay=20)
        
        # Wait for the send button to be enabled and click it
        self.send_button.wait_for(state="visible", timeout=5000)
        self.send_button.click()


    def wait_for_ai_response(self, timeout_ms: int = 25000) -> None:
        """Synchronize execution by waiting for the AI response generation loader to disappear"""
        loader = self.latest_bot_response_loader
        # Attempt to wait for attachment in case of network latency
        try:
            loader.wait_for(state="attached", timeout=3000)
        except Exception:
            pass
        # Wait for the loader to completely hide or detach from the DOM
        loader.wait_for(state="hidden", timeout=timeout_ms)

