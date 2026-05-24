from loguru import logger
import pytest

from config import settings


def pytest_configure(config):
    """Hook to dynamically inject browser options before test collection"""
    cli_browsers = config.option.browser
    if not cli_browsers:
        import random

        browser_mode = settings.get("browser_mode", "all").lower()
        configured_browsers = settings.get(
            "browsers", ["chromium", "firefox", "webkit"]
        )

        if browser_mode == "random":
            selected = [random.choice(configured_browsers)]
        elif browser_mode in configured_browsers:
            selected = [browser_mode]
        else:  # "all"
            selected = configured_browsers

        logger.info(
            f"Dynamically configuring browsers based on BROWSER_MODE={browser_mode}: {
                selected
            }"
        )
        config.option.browser = selected


@pytest.fixture(scope="session", autouse=True)
def print_test_config():
    print()
    logger.info("BASE URL: " + settings.base_url)
    logger.info("HOME URL: " + settings.home_url)
    logger.info("LOCALE: " + settings.locale)
