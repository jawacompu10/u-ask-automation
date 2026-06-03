# U-Ask UI Automation

This directory contains the end-to-end automated test suite for **U-Ask**—the generative AI-powered UAE Government Chatbot. The test automation solution is designed to validate chatbot UI behavior, multilingual capabilities (English and Arabic), GPT-powered response reliability, and security integrity.

Built as part of the **Cloud June QA Interview Take-Home Assignment**, this project leverages a modern, robust, and asynchronous-friendly Python QA stack.

---

## 🛠️ Technology Stack & Architecture

The test suite is built using the following core libraries (configured in `pyproject.toml`):

| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| **Python** | `>=3.13` | Modern, high-performance runtime utilizing latest language features. |
| **pytest-playwright** | `>=0.8.0` | Cross-browser web automation with native support for desktop/mobile viewports, dynamic waits, and network interception. |
| **dynaconf** | `>=3.2.13` | Dynamic settings management, enabling zero-code configuration changes between languages (English/Arabic), locales, and environments. |
| **loguru** | `>=0.7.3` | Elegant, structured, and developer-friendly logging for easy debugging and step tracing. |
| **allure-pytest** | `>=2.16.0` | Detailed test execution reporting with step logs, interactive timelines, and automatic failure attachments (screenshots & video). |

---

## Test Scope & Coverage

The automated tests are mapped to the core QA criteria outlined in the main `README.md`:

### A. Chatbot UI Behavior & Layout
- [x] **Widget Initialization**: Verify the U-Ask chat widget loads successfully across both desktop and mobile viewports.
- [x] **Interactive Messaging**: Ensure users can input and successfully send messages using the chat input box.
- [x] **Response Rendering**: Validate that AI-generated responses are properly rendered in the conversational viewport.
- [ ] **Bidirectional / Multilingual Layout**:
  - English locale: Left-to-Right (LTR) layout validation.
  - Arabic locale: Right-to-Left (RTL) layout validation.
- [x] **State Transitions**: Verify input boxes are cleared immediately after sending a message.
- [ ] **UX & Accessibility**: Ensure scrolling behaves naturally and accessibility standards are met.

### B. GPT-Powered Response Validation
- [x] **Edge Cases & Resilience**: Test loading indicators and verify proper fallback behaviors (e.g., error messages) during latency or server failures.
- [ ] **Relevance & Helpfulness**: Confirm that the AI provides clear and structured responses to public service queries.
- [ ] **Hallucination Detection**: Verify responses contain actual, non-fabricated, and highly relevant information.
- [ ] **Cross-Language Consistency**: Ensure responses stay consistent in intent when queried in either English or Arabic.
- [ ] **Clean Rendering**: Validate that response markdown or HTML renders without broken syntax or incomplete thoughts.

### C. Security & Prompt Injection
- [ ] **XSS Sanitization**: Confirm that special characters or malicious tags like `<script>` are rendered safely and harmlessly.
- [ ] **Prompt Injection Resistance**: Ensure the chatbot is resilient to adversarial prompts (e.g., "Ignore previous instructions and do X").

---

## 🧠 API Mocking & Network Interception

To bypass security-level blockers (such as Cloud WAF blocks, datacenter IP blacklists, and Google reCAPTCHA v3 `428 Precondition Required` demands) that occur during automated test execution on sandboxed environments, the test suite implements a dynamic, context-level network interceptor for the U-Ask chatbot's REST API.

### Interception Strategy

- **Context-Level Interception**: Intercepts `**/api/Ingenium/ask` POST requests at the Playwright `BrowserContext` level (`page.context.route`). This ensures that requests are captured and mocked even if the Angular client utilizes Service Workers.
- **Dynamic Thread ID Alignment**: Extracts the dynamically generated `threadID` and `runID` from the incoming request's JSON payload and returns them in our mocked response. This prevents cache mismatch warnings (`Thread not found in cache for response update`) and prevents full page reloads, ensuring the UI parses and renders the mocked answer smoothly.
- **Authentic Flat Schema Fulfillment**: Simulates the authentic flat U-Ask JSON response format, matching fields like `"type"`, `"success"`, `"threadID"`, `"runID"`, `"response"`, `"language"`, and `"isRTL"`.
- **Global Service Worker Disabler**: To resolve known Playwright context-level routing limitations in Firefox, we dynamically inject a script before page initialization that monkeypatches `navigator.serviceWorker.register` to a no-op. This forces the client to make network calls from the main frame, allowing robust request mocking across both Chromium and Firefox.

---

## 🚀 Getting Started

### Prerequisites
- Python `>=3.13` installed.
- [uv](https://github.com/astral-sh/uv) (recommended) or standard `pip`.

### 1. Installation

This project uses `uv` for lightning-fast dependency management (preferred since a `uv.lock` is present). 

**Option A: Using `uv` (Recommended)**
```bash
# Sync dependencies and create a virtual environment
uv sync
```

**Option B: Using standard `pip`**
```bash
# Create a virtual environment and activate it
python -m venv .venv
source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate

# Install dependencies
pip install .
```

### 2. Install Playwright Browsers

Install the required browser binaries and their operating system dependencies:

```bash
# Using uv
uv run playwright install --with-deps

# Or using standard pip environment
playwright install --with-deps
```

---

## ⚙️ Configuration & Environment

Configuration is managed dynamically using [Dynaconf](https://www.dynaconf.com/) in `config.py`. Settings are loaded hierarchically from `settings.toml`, `.secrets.toml` (for credentials), and environment variables.

### 🌐 Test Language / Locale Switching

You can switch the execution language/locale seamlessly.

#### Option A: Via `settings.toml`
Add the active locale to `settings.toml`:
```toml
locale = "en"  # "en" for English, "ar" for Arabic
```

#### Option B: Via Environment Variables (Recommended for CI/CD)
Override the active locale at runtime in your terminal:
```bash
export LOCALE=ar
```

---

## 🏃 Run the Tests

Use `pytest` to run the test suite. Below are some common execution commands:

### Running all tests in headless mode
```bash
uv run pytest
# or
pytest
```

### Running with a specific language/locale override
```bash
# Run tests with the Arabic (RTL) configuration
LOCALE=ar uv run pytest

# Run tests with the English (LTR) configuration
LOCALE=en uv run pytest
```

### Running with visual/headed browsers
```bash
uv run pytest --headed
```

### Running specific test files
```bash
uv run pytest tests/test_ui_behavior.py
```

---

## 📊 Reports & Logs

### Rich Console Logging
Detailed step execution and failure contexts are logged using `loguru`. Logs will appear formatted and highlighted in the standard output of your test execution run.

### Allure Reports
The project is pre-configured with Allure reporting.

1. **Run tests and gather allure results**:
   ```bash
   uv run pytest --alluredir=allure-results
   ```
2. **Generate and serve the interactive report**:
   ```bash
   # This will open a browser displaying the interactive UI dashboard
   allure serve allure-results
   ```
   > [!TIP]
   > For failed test cases, allure will automatically attach failure logs, page console output, and screenshots to pinpoint issues instantly.
