"""U-Ask Chatbot programmatic API client and Promptfoo custom Python provider.

This client supports:
1. UAskAPIPlaywrightClient (Recommended for Evals): Reuses the HomePage Page Object Model 
   to simulate real browser activity, thereby obtaining a valid Google reCAPTCHA v3 score
   and cleanly bypassing WAF/datacenter IP blocks on sandboxed test runners.
2. UAskAPIClient (Raw REST): Sends a raw HTTP POST request to the beta-ask REST endpoint.
   Useful when running from residential or trusted IPs where reCAPTCHA scores are positive.
"""

import sys
import os
import uuid
import json
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from loguru import logger
import requests

# Ensure the root directory is in sys.path so we can import our Pages POM
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from playwright.sync_api import sync_playwright
from pages.home_page import HomePage


DEFAULT_XSRF_TOKEN = (
    "CfDJ8Kxj0uD__i1KilWBnuRBaqigI3eCSH48FycQr28yD4Dfz3FhM8pwywt9sEI5Zz-BbbyRVpjxJNh16"
    "bG0lTdTkydVOQDHyjSNCny1y-0dlnMqGz-9S7PNIdjEmzu1YnfdOCUPTKAnJOVpvX9d2SgD7nvRMi82YOm"
    "ntzi9J9d1tKaWVFuqEdoGyuriAc6whgQRzw"
)

DEFAULT_RECAPTCHA_TOKEN = (
    "0cAFcWeA7ma6wdF9d5dEE0FrrM7S2vA-Xsj48A6AuQwqmTCZC_tFs_6EQy-sKjXNyiZMSVJw50UR7rddKH"
    "L7eq4lYuyNsP36Xofio1jRaPEXeOQyYr7GXf7p1CorI47UlmDBFowX3vTwPQ30kRg-CP3H0RG8OTh0W4PN"
    "96hYlavuGwauVRGCrRdbWXPhYKbLSNnoxyafe-tNDN3-5GqAxOlYB1WaVWBpM6Abo_Nx1Qhsk3ftZPflhB"
    "rtutYK6LnYDLt6_A6F7aLrsJqtPTHt1ZQvTLtb6qiKyplTfrsd4cK_UuX4lVBEEvDyNUVCgBZSBVeSBRnE"
    "JK-eV6YgXtvZcxDyYlJSEMgDc9s8yTgrq0qlgf16Xgw4y4iUZ_5s7-DfaILRDrcGsldJCW7-7C5UHPhrya"
    "qb48u1HZWrQWKDngA6Zq-R_MOyVTy2Lk6O4WPgviFgGF2mqUgDdTFmDkEwqGptGFxjxokT9cxUf7KsJ26o"
    "ydAiYUOsQGZbAESdb3cBIH3UzkQ4zDP-zrw5b-rumFv0ISBJHOxM69NFCs5e7aeO2fTY3oj263JFQOL6mR"
    "VjHD8a_Pj7E-EjyZRsPbqoUry_8Zxj1tzyX1DdXynMbwd2O2AHozWRklNeAYBVDtK45akT2n39pM_-9H_X"
    "06lfbjbRtoewzLd1PHUSX5kOF-_HcWvVXc_TtEGl9m43nNn8FIVWs1NnfTtNs89QiqLAWi8vGfiwiXFg7h"
    "iyFzmutwS2GrXCvcGJ4mOasZf6Xk_XBkrnlPgQtImcqmD2wGqVY-9lGT65zhCx5n5GYeV6CPDNysTPzcMw"
    "j36Wud81hd2h1OpKyfqdp_kXp6xTZZyXDMbKMFk7vu-mnTUAEzMmE6EKwURpsTVmxUKjoejksbLUGGBtUq"
    "yTtL6GKhCSDu4Y21YOLDmyrqUQMyFdzq3JCiA4n95ZDCWnj9TNFTn_xn7IGCkFHgq0yUk0wBCJoMmcZSqS"
    "tlalz_1YLlYLhGVSETvXcMxoBMxvhdZVaGlynUiJ9ltMeq1H7HP72Rs_AOoMfo929vocpwOZBWt_VfSRRQ"
    "bFu_-0AvmZxZuxStOMJCYHcuknhvNyy3Lp1LV4sSjwrM3mtkSHmjyz2Ac6SwcgZepSNslPLpUOA-XjJ_Gf"
    "NA-mSr4YuUGW-VmC4ClXjN66y4aeCF1JjN2wANrp291gS4LGK8qgjkUuV-CefbQzBs0O3IjK7zRdusi0Jv"
    "KK40xOkOnHwa_W0uvKbFUahrwPryDhVCNdzU_JwdB03GCkPYwpblLyMD0pEuK2fwXOfrkH-fjx3RiVC7m1"
    "U3EKNcj47okPf0T-yQnhTbPPMk2-2XmiaNmifLD4XHeqnlH4Oj6-zMC3X0gelVMzXL1No9flMuKp0cjXtF"
    "ScShi6PEk8qcu3kTSiNJFBjfJK8z8JQFzWUvAblkLcNnT8DQxnOWoLYjskn0wCO5G8W6aNt-SE302agO-S"
    "W6vQqjLf1R0OxHG-_PI3F3fgz8kM_3i78vf37NATGzMGOZ2olGDgjBIP2nizQHCSZ6pP9FbCbyx3dzVKYi"
    "uhTEuNbyB7Fud8-0rT0mLTeWyPjxeYrqt_7nTIz1Mi7O6WMEuhmhgE98Rc_V9SyvqqvFy_ICDn1Ppsbl1s"
    "30PF4L8C75de4df6Cofe3FoBqCKp43UfjIZReWq_caqZqEheYgNwFBKgi4_aB9UvE_CeAgXFqYyoX-KKWq"
    "6EE3XRV-gpggLHTC7FWVaJ4kXAkJdc-BnPutiy2DtTcQtwr2LLYM2jPuR-gRHxPJlRO77DWyo3za4Ho-Ik"
    "rH9qlVcDidHx3k0NlADDOm_WKTkiEGDi-EV6lN3HHXoPdr-uKe5uhK6EwTV54iSvJZnplAW4U-tZCqXonu"
    "koHUZ6oZFdAxtvDW8FyIXMlPS2ZUFLre4McQBSieMOG8N-o1oS5lXgJiWvBrpsEp1GajrLFpBHhVBszi8T"
    "mtGe4uSEKqR5uXdJvLEPoek6wnEAdWvEo4RDSshOnumqicvN3uD1PIlkzSkHCYYiEJ46ZwO0i3d6Ayv857"
    "2_IVCAHv5ZL-z3A65QpgGPKeUWhLpRtIY6gFtO5se7O72a1gHuD-S19_pP62SDCJ4VKAK_7SzapvHfro6n"
    "9CimRKr37wJqiis0bk2-gwEBWf3atUrnkkrk"
)

DEFAULT_REFERER_THREAD = "7b599ea6-5313-417d-b25b-56ca278c3feb"


class UAskAPIPlaywrightClient:
    """Browser-driven U-Ask client using Playwright.
    
    Bypasses reCAPTCHA v3 bot-detection because requests are initiated in a real,
    headless Chromium context, resolving a valid score for the backend REST API.
    """

    def ask(self, query: str, locale: str = "en") -> str:
        """Type and send a message through the UI context to retrieve the response text.

        Args:
            query: The user query to submit.
            locale: Chat language locale ('en' or 'ar').
        """
        logger.info(f"Launching headless Playwright context for locale: '{locale}'")
        with sync_playwright() as p:
            # Launch headless Chromium
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1280, "height": 720}
            )
            page = context.new_page()

            # Temporarily configure target locale in global settings
            from config import settings
            original_locale = settings.locale
            settings.locale = locale

            try:
                # Open home page & accept disclaimer automatically
                home_page = HomePage(page)
                home_page.open()

                logger.info(f"Sending message: '{query}'")
                home_page.send_message(query)

                logger.info("Waiting for U-Ask response rendering...")
                home_page.wait_for_ai_response(timeout_ms=25000)

                # Extract markdown text
                response_text = home_page.latest_bot_response_markdown.text_content()
                if not response_text:
                    raise ValueError("U-Ask chatbot response was empty or null.")

                response_clean = response_text.strip()
                logger.info(f"Successfully retrieved response: '{response_clean[:100]}...'")
                return response_clean

            finally:
                # Revert locale configuration and close browser
                settings.locale = original_locale
                browser.close()


class UAskAPIClient:
    """REST API Client for U-Ask.
    
    Sends raw HTTP requests directly to the REST backend. 
    Requires a trusted/residential IP to bypass HTTP 428 WAF blocks.
    """

    def __init__(
        self,
        xsrf_token: str = DEFAULT_XSRF_TOKEN,
        recaptcha_token: str = DEFAULT_RECAPTCHA_TOKEN,
        base_url: str = "https://beta-ask.u.ae",
    ):
        self.xsrf_token = xsrf_token
        self.recaptcha_token = recaptcha_token
        self.base_url = base_url
        self.session = requests.Session()

    @staticmethod
    def _get_uae_date_time_string() -> str:
        """Generate formatted timestamp matching Client-Date-Time for Asia/Dubai timezone."""
        uae_tz = timezone(timedelta(hours=4))
        now = datetime.now(uae_tz)
        date_str = now.strftime("%d-%m-%Y %I:%M:%S")
        am_pm = now.strftime("%p").lower()
        return f"{date_str} {am_pm} +04:00"

    def ask(
        self,
        query: str,
        locale: str = "en",
        thread_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a programmatic request to the backend REST API."""
        if not thread_id:
            thread_id = str(uuid.uuid4())

        url = f"{self.base_url}/api/Ingenium/ask"
        client_time = self._get_uae_date_time_string()
        is_rtl = locale.lower() == "ar"

        headers = {
            "Client-Date-Time": client_time,
            "ignore-cookies": "true",
            "Authorization": "",
            "Client-Local-Time-Zone": "Asia/Dubai",
            "X-XSRF-TOKEN": self.xsrf_token,
            "Referer": f"{self.base_url}/{locale}/uask/{thread_id}",
            "Accept-Language": locale,
            "sec-ch-ua": '"Not/A)Brand";v="99", "Chromium";v="148"',
            "org": "uask",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Linux"',
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/148.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
        }

        payload = {
            "additionalData": None,
            "recaptchaToken": self.recaptcha_token,
            "isRecaptchaV2": False,
            "threadID": thread_id,
            "runs": [
                {
                    "runId": None,
                    "type": "normal",
                    "content": query,
                    "role": "user",
                    "loaded": True,
                    "imageUrls": None,
                    "references": None,
                    "isRTL": is_rtl,
                    "language": locale,
                    "locations": None,
                    "visualizationTitle": None,
                    "visualizationDescription": None,
                    "visualizationFileSvg": None,
                    "chartModel": None,
                    "runRatingID": None,
                    "responseType": "b2c3d4e5-f6a7-4890-b1c2-d3e4f5a6b7c8",
                }
            ],
        }

        logger.info(f"Sending REST API request to {url}")
        response = self.session.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()


# ==============================================================================
# Promptfoo Custom Python Provider Hook
# ==============================================================================

def call_api(prompt: str, options: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
    """Promptfoo custom python provider call entry point.

    Args:
        prompt: The query string to send to U-Ask.
        options: Configuration dict from promptfooconfig.yaml providers config.
        context: Metavars for the current assertion test state.
    """
    # Parse configuration options
    config = options.get("config", {}) if options else {}
    locale = config.get("locale", "en")
    use_raw_http = config.get("useRawHttp", False)

    logger.info(f"Promptfoo calling U-Ask Custom Python Provider. Prompt: '{prompt}', Locale: '{locale}'")

    if use_raw_http:
        # Fallback raw REST HTTP request
        client = UAskAPIClient()
        try:
            res = client.ask(prompt, locale=locale)
            output = res.get("response", "")
            return {"output": output}
        except Exception as e:
            logger.error(f"Raw REST U-Ask API failed: {e}")
            return {"error": f"Raw REST request failed: {str(e)}"}
    else:
        # Preferred browser-based automation to seamlessly bypass Captchas on sandboxed runtimes
        client = UAskAPIPlaywrightClient()
        try:
            output = client.ask(prompt, locale=locale)
            return {"output": output}
        except Exception as e:
            logger.error(f"Browser-driven U-Ask flow failed: {e}")
            return {"error": f"Browser-driven request failed: {str(e)}"}


if __name__ == "__main__":
    # Standard script direct invocation for manual testing
    default_query = "What is the capital of UAE?"
    test_query = sys.argv[1] if len(sys.argv) > 1 else default_query

    print("=" * 70)
    print("U-ASK API Programmatic Trigger (Browser-driven)")
    print(f"Query: '{test_query}'")
    print("=" * 70)

    try:
        # Test the Playwright-driven flow manually
        client = UAskAPIPlaywrightClient()
        res_text = client.ask(test_query, locale="en")
        print("\nSUCCESS:")
        print(res_text)
    except Exception as e:
        print(f"\nFAILURE: {e}")
        sys.exit(1)
