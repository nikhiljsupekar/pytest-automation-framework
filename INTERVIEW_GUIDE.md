# Framework Guide & Interview Notes

Companion to [ARCHITECTURE.md](ARCHITECTURE.md). That file explains the *structure*; this one
explains the *behavior* — how a test actually runs, what `conftest.py` does and why, two real bugs
hit while building this against the live site, and a Q&A cheat sheet.

---

## 1. How to run it

```powershell
.\venv\Scripts\Activate.ps1
pytest                              # full suite, headless Chromium
pytest -m smoke                     # only tests marked @pytest.mark.smoke
pytest tests/test_login.py -v       # one file, verbose
pytest --headed --slowmo 300        # watch it run in a real browser window
pytest --browser firefox            # pytest-playwright flag — swap browsers with zero code changes
```

`pytest.ini` sets `addopts = --browser chromium --html=reports/report.html --self-contained-html`,
so every run also drops a self-contained HTML report — no config needed per-run.

---

## 2. What `conftest.py` is (and what ours does)

`conftest.py` is a pytest convention, not a framework feature: pytest **auto-discovers** any file
named exactly `conftest.py` in the test directory tree and loads it before collecting tests in that
directory — no import statement needed anywhere. It's the standard place for two things:

1. **Fixtures** shared by multiple test files.
2. **Hooks** that plug into pytest's own lifecycle (collection, setup, run, teardown, reporting).

Our `tests/conftest.py` has one of each:

```python
@pytest.fixture
def home_page(page) -> HomePage:
    return HomePage(page).load()
```

- `page` here is **not ours** — it's injected by the `pytest-playwright` plugin (installed via
  `requirements.txt`). That plugin provides a chain of fixtures — `playwright` → `browser` →
  `context` → `page` — each built from the one below it, each torn down automatically after the
  test. We never touch browser launch/teardown code at all.
- Our `home_page` fixture takes that raw `page`, wraps it in our `HomePage` page object, navigates
  to `/`, and hands the *page object* to the test. Any test that declares a `home_page` parameter
  gets a freshly loaded home page with zero boilerplate:

```python
def test_search_product(home_page):
    products_page = home_page.go_to_products()
    ...
```

The second piece is a **hook**, not a fixture — it plugs into pytest's own reporting phase instead
of being requested by a test:

```python
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            page.screenshot(path=f"screenshots/{item.name}.png")
```

`pytest_runtest_makereport` fires three times per test (`setup`, `call`, `teardown`). Marking it
`hookwrapper=True` lets our code run *around* pytest's own report-building instead of replacing it:
`yield` hands control to pytest to build the normal pass/fail report, and execution resumes after
with that report available to inspect. We only care about the `call` phase (the actual test body,
as opposed to fixture setup/teardown) failing, in which case we reach into `item.funcargs` — the
dict of fixture values pytest already resolved for this test — pull out the live `page` object, and
take a screenshot before the browser closes. This is exactly how this framework caught its own
real bugs during development (§4 below): the saved screenshot showed the *actual* DOM state at the
moment of failure, which is what pointed to the real cause each time.

---

## 3. Tracing one test end-to-end

Take `test_user_can_register_and_delete_account` in `test_signup.py`. Here's what happens between
typing `pytest` and seeing `PASSED`:

```mermaid
sequenceDiagram
    participant CLI as pytest CLI
    participant PWF as pytest-playwright<br/>(page fixture)
    participant CT as conftest.py<br/>(home_page fixture)
    participant Test as test_signup.py
    participant PO as Page objects
    participant Site as automationexercise.com

    CLI->>PWF: launch browser, open context
    PWF->>CT: inject page
    CT->>PO: HomePage(page).load()
    PO->>Site: goto("/")
    CT-->>Test: return home_page
    Test->>PO: home_page.go_to_login()
    PO->>Site: click Signup/Login link
    Site-->>PO: navigated to /login
    PO-->>Test: return LoginPage
    Test->>PO: login_page.signup(name, email)
    PO->>Site: fill + click Signup button
    PO-->>Test: return SignupPage
    Test->>PO: signup_page.fill_account_info(user)
    PO->>Site: fill form, click Create Account
    PO-->>Test: return AccountCreatedPage
    Test->>PO: account_created_page.is_account_created()
    Test->>PO: account_created_page.click_continue()
    PO-->>Test: return HomePage
    Test->>PO: home.is_logged_in_as(user["name"])
    Test->>PO: home.delete_account()
    CLI->>PWF: teardown context/browser
    CLI-->>CLI: report PASSED
```

Notice the test file itself never touches a CSS selector or calls `page.click(...)` directly — it
only calls named methods and reads the return value's type as a contract ("I'm now on the account
page, because that's what `signup()` promised to return").

---

## 4. Two real bugs found while building this

These are worth knowing cold for an interview — they're genuine Playwright gotchas, not toy
examples, and they came from testing against the real live site rather than a mock.

### Bug 1 — `is_visible()` / `inner_text()` don't wait for content to *change*

**Symptom:** `products_page.search_product("Dress")` then immediately asserting the page title was
visible failed intermittently — searching is an AJAX call, not a full page navigation, so the title
element (`h2.title`) was already in the DOM and already visible *before* the search — Playwright had
nothing to wait for. `Locator.is_visible()` and `.inner_text()` check current state once; they don't
poll for a value to appear or change, unlike `.click()` or `.fill()`, which do auto-wait for
actionability.

**Fix:** added an explicit `wait_for_visible(selector, has_text=...)` helper on `BasePage` using
`Locator.wait_for(state="visible")`, and called it after the AJAX-triggering action, waiting for the
*new* text ("Searched Products") specifically — not just "the element exists."

```python
def search_product(self, name: str) -> "ProductsPage":
    self.fill(self.SEARCH_INPUT, name)
    self.click(self.SEARCH_BUTTON)
    self.wait_for_visible(self.PAGE_TITLE, has_text="Searched Products")
    return self
```

**Talking point:** this is the general lesson with Playwright's auto-wait — it waits for an element
to become *actionable* (attached, visible, stable, enabled), not for arbitrary application state to
settle. Anything driven by AJAX/JS after the triggering action needs an explicit wait for the
specific end-state you actually care about.

### Bug 2 — clicking a nav link can outrun the destination page's own JS

**Symptom:** the contact-us form submission was reliably clicking the wrong sequence of events —
no `confirm()` dialog ever fired, no AJAX request went out, yet the fields ended up empty as if
submitted. Debugged by attaching listeners (`page.on("dialog", ...)`, `page.on("response", ...)`)
and comparing a version that navigated via `page.goto("/contact_us")` directly (always worked)
against one that navigated by clicking the nav link from the home page (reliably failed).

**Root cause:** `Locator.click()` on a link *does* wait for the resulting navigation, but only up
to the browser's `load` event on the new page — it doesn't wait for that new page's own scripts to
finish running their `document.ready` setup. The contact form's success behavior (a JS `confirm()`
dialog, then an AJAX submit) is bound by jQuery on ready. Filling the form and clicking Submit
immediately after a nav-triggered click could race that binding: the click reached the DOM before
the site's own JS had attached its submit handler, so the button behaved like a plain unbound input.
`page.goto()`, by contrast, already waits for `load` before returning control, giving scripts more
of a head start — which is why that path never showed the bug.

**Fix:** made `BasePage.click()` always wait for `load` state after clicking, universally:

```python
def click(self, selector: str) -> None:
    self.page.locator(selector).first.click()
    self.page.wait_for_load_state("load")
```

`wait_for_load_state` returns immediately if that state was already reached (e.g. the click didn't
navigate at all), so this is safe and cheap to call unconditionally — it only actually waits on the
clicks that need it.

**Talking point:** "the assertion failed" and "the click didn't do what I clicked" are different
categories of bug, and the second one won't show up as a Playwright timeout — it shows up as
*wrong, silent behavior downstream*. Instrumenting `page.on("dialog"/"console"/"response")` and
comparing a minimal repro against the full flow was what isolated it; a screenshot alone wouldn't
have (the DOM looked plausible either way).

---

## 5. Design decisions, and the "why" behind each

| Decision | Why |
|---|---|
| Locators prefer `[data-qa="..."]` | These attributes exist on the site specifically for test automation, unlike CSS classes which change for styling reasons unrelated to tests. |
| Every page-object method that navigates returns the next page object | Makes illegal states hard to reach — you can't call a Products-page method on a Login-page variable, because its type is `LoginPage`. Also makes tests read as a linear user story. |
| `BasePage` centralizes `click`/`fill`/`wait_for_visible`/etc. | One place to fix cross-cutting behavior (like the `wait_for_load_state` fix above) that then applies to every page object instantly, instead of patching N files. |
| Test data via `Faker`, generated fresh per test | automationexercise.com rejects signup with a duplicate email; hardcoded test data would make the signup test pass exactly once. |
| `BASE_URL` read from an env var with a default | Lets the same suite point at a staging environment in CI without code changes: `BASE_URL=https://staging... pytest`. |
| Screenshot-on-failure via a pytest hook, not `pytest-playwright`'s built-in `--screenshot` flag | Shown here to demonstrate hook usage directly; in a real project either is reasonable — the built-in flag (`--screenshot=only-on-failure`) does the same thing with less code. Worth mentioning as the "I know the shortcut exists" answer. |
| `pythonpath = .` in `pytest.ini` | Lets `tests/` import `pages`, `utils`, `config` as plain packages without installing the project or hand-editing `sys.path`. |

---

## 6. Interview Q&A cheat sheet

**Q: What is the Page Object Model, and why use it?**
A design pattern that separates *how to interact with the UI* (locators + actions, in page-object
classes) from *what behavior to verify* (assertions, in test files). When the UI changes, you fix
one page object instead of every test that touched that element. It also makes tests read at the
level of user intent rather than raw DOM calls.

**Q: Why did you build page objects to return the next page object from navigating methods?**
It's the "fluent"/chained-navigation variant of POM. It gives you a compile-time-ish guardrail:
after `login_page.signup(...)`, the variable's static type is `SignupPage`, so an IDE or type
checker flags a call to a `ProductsPage`-only method immediately, and a human reading the test can
follow the user journey without reading any selectors.

**Q: How does Playwright's auto-wait work, and where does it *not* help you?**
Actions like `click()`/`fill()` auto-wait for the target to be attached, visible, stable, and
enabled before acting. Assertions/reads like `is_visible()` and `inner_text()` check current state
once — they do not wait for a value to *change*. Anything that updates via AJAX after a triggering
action needs an explicit `locator.wait_for(state=...)` (or Playwright's `expect()` assertions, which
do auto-retry) targeted at the actual end-state, not just presence of the element. (See Bug 1 above
for a real example.)

**Q: What's the difference between `page.goto()` and clicking a link that navigates?**
Both eventually reach the `load` state, but `goto()` waits for it before returning control, while a
navigating `click()` can return control to your script slightly before the destination page's own
scripts have finished attaching their event handlers. If the very next action depends on JS having
initialized (a submit handler, a modal), that's a real race condition. (See Bug 2 above.)

**Q: What does `conftest.py` do, and how is it different from a regular import?**
It's a pytest-specific filename that's auto-discovered per directory — pytest loads it before
collecting tests in that directory and any subdirectory, making its fixtures and hooks available to
every test file there without an explicit import. It's the standard place for shared fixtures
(setup/teardown logic tests can request by parameter name) and hooks (code that plugs into pytest's
own lifecycle, like `pytest_runtest_makereport` for custom reporting).

**Q: What's a pytest fixture vs. a pytest hook?**
A fixture is *requested* — a test lists it as a parameter and pytest resolves and injects it. A hook
is *pytest calling you* at a defined point in its own lifecycle (collection, setup, call, teardown,
reporting) whether or not any test asked for it. Our `home_page` is a fixture; our screenshot logic
is a hook (`pytest_runtest_makereport`).

**Q: How would you scale this to a larger suite / CI?**
- `pytest-xdist` for parallel execution across workers (`pytest -n auto`).
- A `pytest-base-url`/env-var driven `BASE_URL` (already in place) to target staging vs. prod.
- `pytest.mark.parametrize` for data-driven variants of the same flow instead of copy-pasted tests.
- A GitHub Actions/CI job that runs `playwright install --with-deps` then `pytest --browser chromium
  --browser firefox` (or a matrix) and publishes the HTML report as a build artifact.
- Optionally an authenticated-session fixture (`storage_state`) to skip re-logging-in per test.

**Q: Why Faker for test data instead of fixed strings?**
The target site rejects duplicate signup emails, so a fixed email would make the signup test pass
exactly once and fail on every subsequent run. Faker generates fresh, realistic data per run,
avoiding that collision without needing manual cleanup between runs.

**Q: How do you debug a flaky UI test?**
Reproduce with the smallest possible script outside pytest to remove framework variables; attach
Playwright's own event listeners (`dialog`, `console`, `requestfailed`, `response`) to see what the
browser actually did, not just what the assertion says; compare a known-good path against the
failing one to isolate the actual variable (this is literally how Bug 2 above was found — comparing
`goto()` vs. a nav-click side by side). A failure screenshot alone often isn't enough — it shows the
DOM outcome, not the sequence of events that produced it.

**Q: Sync API vs. async API in Playwright Python — which did you use and why?**
The sync API (`playwright.sync_api`) — pytest tests are ordinary synchronous functions, so
`pytest-playwright`'s fixtures hand you a sync `Page` and there's no need for `async`/`await` or an
event loop in test code. The async API exists for integrating Playwright into an already-async
application (e.g. FastAPI), which doesn't apply here.
