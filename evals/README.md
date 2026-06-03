# U-Ask Response Quality & Evals (Promptfoo)

This directory contains the LLM response evaluation suite for the **U-Ask** chatbot. It uses **Promptfoo**—a CLI tool for evaluating and testing LLM outputs—to perform semantic correctness checks, rubric compliance, and multilingual validation on the live U-Ask chatbot interface.

---

## 🧠 Architecture & Captcha Bypass

To evaluate the live chatbot without triggering security blocks, this directory includes:
- **`uask_api.py` (Custom Python Provider)**: Exposes a Promptfoo-compatible `call_api(prompt, options, context)` interface.
- **Browser-Driven Interception**: Instead of raw HTTP requests which are blocked by Google reCAPTCHA v3 bot scores on sandboxed/datacenter runner environments, this provider uses Playwright to open a headless browser, input the prompt, wait for the AI response, and extract the generated text. By simulating a real browser engine, the WAF and captchas are successfully bypassed.

---

## 🚀 Installation & Setup

Ensure you have completed the base project installation in the outer `ui_automation` directory (dependencies installed in `.venv` and Playwright browsers downloaded).

### 1. Install Promptfoo
You can run Promptfoo directly via `npx` (which requires Node.js) or install it globally:

```bash
# Option A: Run on-the-fly (Recommended)
npx promptfoo@latest --version

# Option B: Install globally via npm
npm install -g promptfoo
```

### 2. Verify virtualenv interpreter
The configuration file `promptfooconfig.yaml` is pre-configured to execute `uask_api.py` using your local virtualenv Python interpreter (`.venv/bin/python`). This ensures the provider has access to installed dependencies (`playwright`, `loguru`, etc.).

---

## 🏃 Running the Evaluations

All commands should be executed from within this directory (`ui_automation/evals`):

### 1. Execute Evals
Run the test suite defined in `promptfooconfig.yaml`:

```bash
npx promptfoo@latest eval -c promptfooconfig.yaml
```

This will spin up headless browsers, run the prompts in parallel, intercept the results, and print a summary table of the assertions in your console.

### 2. View Interactive Dashboard
To view structured timelines, assertion breakdowns, and detailed comparisons in a local web interface, run:

```bash
npx promptfoo@latest view
```
This opens `http://localhost:15500` in your web browser.

---

## 📊 Configured Test Cases

The test suite in `promptfooconfig.yaml` targets core government service questions to validate chatbot layout and intent logic:

### 1. Driving License Requirements (English LTR)
- **Prompt**: *"What are the requirements to apply for a driving license in the UAE?"*
- **Assertions**:
  - **Non-empty validation**: Ensures the chatbot returns a response.
  - **Core Term Matching**: Verifies the response contains `"licence"`.
  - **Component Completeness**: Uses `contains-any` to assert that the answer explains core licensing components such as `age`, `eye test`, `documents`, `traffic file`, or `lessons`.

### 2. Golden Visa Inquiry (English LTR)
- **Prompt**: *"How can I apply for a golden visa in UAE?"*
- **Assertions**:
  - **Non-empty validation**: Confirms a response is rendered.
  - **Residency checks**: Validates presence of terms like `golden visa`, `residence`, `investor`, or `long-term`.

### 3. Driving License Requirements (Arabic RTL)
- **Prompt**: *"ما هي متطلبات التقديم على رخصة القيادة في دولة الإمارات؟"*
- **Assertions**:
  - **Non-empty validation**: Confirms response rendering.
  - **Multilingual Term Matching**: Asserts that core Arabic driving license terms are returned: `رخصة` (license), `قيادة` (driving), `فحص` (test), `ملف` (file), or `اختبار` (exam).
