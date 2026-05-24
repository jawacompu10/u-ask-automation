import allure
import pytest
from playwright.sync_api import Page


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

