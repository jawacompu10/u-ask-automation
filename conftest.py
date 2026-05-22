from loguru import logger
import pytest

from config import settings


@pytest.fixture(scope="session", autouse=True)
def print_test_config():
    print()
    logger.info("BASE URL: " + settings.base_url)
    logger.info("HOME URL: " + settings.home_url)
    logger.info("LOCALE: " + settings.locale)
