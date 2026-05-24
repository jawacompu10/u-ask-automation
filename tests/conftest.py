import allure
import pytest
import random
from loguru import logger
from playwright.sync_api import Page
from config import settings

VIEWPORTS = {
    "desktop": {
        "viewport": {"width": 1280, "height": 720},
        "is_mobile": False,
    },
    "mobile": {
        "viewport": {"width": 375, "height": 667},
        "is_mobile": True,
        "has_touch": True,
    },
    "tablet": {
        "viewport": {"width": 768, "height": 1024},
        "is_mobile": True,
        "has_touch": True,
    },
}


def pytest_generate_tests(metafunc):
    """Dynamically parameterize test viewport modes"""
    if "viewport_config" in metafunc.fixturenames:
        mode = settings.get("viewport_mode", "all").lower()
        if mode == "all":
            # Run all viewports
            metafunc.parametrize(
                "viewport_config",
                [(k, v) for k, v in VIEWPORTS.items()],
                ids=list(VIEWPORTS.keys()),
                indirect=True,
            )
        elif mode == "random":
            # Setup a special parameterized key to select a random viewport per test dynamically
            metafunc.parametrize(
                "viewport_config",
                [("random", None)],
                ids=["random"],
                indirect=True,
            )
        elif mode in VIEWPORTS:
            # Statically run only the chosen viewport mode
            metafunc.parametrize(
                "viewport_config",
                [(mode, VIEWPORTS[mode])],
                ids=[mode],
                indirect=True,
            )
        else:
            logger.warning(f"Unknown viewport mode: {mode}. Defaulting to desktop.")
            metafunc.parametrize(
                "viewport_config",
                [("desktop", VIEWPORTS["desktop"])],
                ids=["desktop"],
                indirect=True,
            )


@pytest.fixture
def viewport_config(request):
    """Fixture to resolve and log the viewport configuration"""
    name, config = request.param
    if name == "random":
        name = random.choice(list(VIEWPORTS.keys()))
        config = VIEWPORTS[name]
    logger.info(f"Resolving viewport for execution: {name} ({config['viewport']})")
    return name, config


@pytest.fixture
def browser_context_args(browser_context_args, viewport_config, browser_name):
    """Override playwright browser context arguments with our viewport configuration"""
    name, config = viewport_config
    args = {
        **browser_context_args,
        "viewport": config["viewport"],
    }
    # Playwright's Firefox does not support is_mobile or has_touch options in new_context
    if browser_name != "firefox":
        args["is_mobile"] = config.get("is_mobile", False)
        args["has_touch"] = config.get("has_touch", False)
    return args


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test execution status on the node for screenshots"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture(autouse=True)
def screenshot(page: Page, request):
    """Save a screenshot at the end of a test if it failed"""
    yield
    # Check if the test failed
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        try:
            filename = f"failure_{request.node.name}.png"
            page.screenshot(path=filename, full_page=True)
            allure.attach(
                page.screenshot(),
                attachment_type=allure.attachment_type.PNG,
            )
            print(f"Screenshot saved to {filename}")
        except Exception as e:
            print(f"Failed to take screenshot: {e}")
