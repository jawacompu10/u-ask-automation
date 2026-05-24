"""Interactive chat messaging, AI response rendering, and transition tests"""

# import time

from loguru import logger
from playwright.sync_api import Page, expect

from pages.home_page import HomePage


class TestInteractiveChat:
    def test_input_cleared_on_send(self, page: Page, viewport_config):
        """Verify that the input box clears immediately after clicking send (State Transition)"""
        name, config = viewport_config
        logger.info(f"Starting input clearance test on viewport: {name}")
        
        home_page = HomePage(page)
        home_page.open()
        
        # Enter a message
        textarea = home_page.input_textarea
        expect(textarea).to_be_visible()
        expect(textarea).to_be_enabled()
        
        test_message = "Test message to verify clearance"
        textarea.fill(test_message)

        
        # Check textarea is not empty before sending
        assert textarea.input_value() == test_message
        
        # Click send
        home_page.send_button.click()
        
        # Assert that textarea is cleared immediately
        expect(textarea).to_have_value("")
        logger.info("Verified chat input clears immediately upon clicking send.")

    def test_interactive_messaging_and_response_rendering(self, page: Page, viewport_config):
        """Verify interactive chat messaging and AI response rendering in the conversational viewport"""
        name, config = viewport_config
        logger.info(f"Starting messaging & response rendering test on viewport: {name}")
        
        home_page = HomePage(page)
        home_page.open()
        
        # Select query based on parsed locale
        locale = home_page.current_locale
        if locale == "ar":
            query = "ما هي عاصمة دولة الإمارات؟"
            expected_keywords = ["أبوظبي", "عاصمة"]
        else:
            query = "What is the capital of UAE?"
            expected_keywords = ["Abu Dhabi", "capital"]
            
        logger.info(f"Active locale: {locale}. Sending query: '{query}'")
        
        # Intercept and mock the ask endpoint at context level to handle service workers and sync dynamic thread/run IDs
        def handle_ask(route):
            post_data = route.request.post_data_json
            thread_id = post_data.get("threadID", "mock-thread-uuid")
            
            # Extract runID if present to match the client request
            run_id = "mock-run-uuid"
            if post_data.get("runs") and len(post_data["runs"]) > 0:
                req_run = post_data["runs"][0]
                if req_run.get("runId"):
                    run_id = req_run["runId"]

            mock_response = {
                "type": "normal",
                "success": True,
                "threadID": thread_id,
                "runID": run_id,
                "predictions": [],
                "topic": "UAE Capital Inquiry" if locale == "en" else "الاستفسار عن عاصمة الإمارات",
                "intents": [],
                "tags": [],
                "response": (
                    "The capital of the United Arab Emirates is Abu Dhabi."
                    if locale == "en"
                    else "عاصمة دولة الإمارات العربية المتحدة هي أبوظبي."
                ),
                "references": [],
                "language": "English" if locale == "en" else "Arabic",
                "isRTL": (locale == "ar"),
                "isStartThreadRating": False,
                "isThreadEnded": False,
                "locations": [],
                "isSatisfactory": False
            }
            route.fulfill(
                status=200,
                content_type="application/json",
                json=mock_response
            )

        page.context.route("**/api/Ingenium/ask", handle_ask)
        
        # Send message using dynamic keyboard strokes
        home_page.send_message(query)


        
        # Verify the user's message is correctly rendered in the conversational viewport
        expect(home_page.user_message_cards.first).to_contain_text(query)
        logger.info("User message verified in the conversational viewport.")
        
        # Wait for the AI loader to disappear (response fully rendered)
        logger.info("Waiting for AI response generation...")
        home_page.wait_for_ai_response(timeout_ms=25000)
        
        # Verify that the bot response card and markdown container are visible and populated
        expect(home_page.bot_message_cards.first).to_be_visible()
        expect(home_page.latest_bot_response_markdown).to_be_visible()
        
        response_text = home_page.latest_bot_response_markdown.text_content()
        assert response_text is not None, "AI bot response markdown content is null."
        response_text_clean = response_text.strip()
        assert len(response_text_clean) > 0, "AI bot response markdown content is empty."
        
        logger.info(f"AI response successfully rendered. Content: '{response_text_clean[:150]}...'")
        
        # Optional: Check if response contains expected keywords
        found_keywords = [kw for kw in expected_keywords if kw.lower() in response_text_clean.lower()]
        logger.info(f"Verified expected response keywords: {found_keywords}")
        assert len(found_keywords) > 0, f"None of the expected keywords {expected_keywords} were found in the AI response: '{response_text_clean}'"
