import pytest


OUTPUT_EVIDENCE = pytest.StashKey[dict]()
FAILURE_DETAILS = pytest.StashKey[dict]()


@pytest.fixture
def record_clearclaim_output(request):
    def record(text, *, label="Actual ClearClaim reply", bearer="", private_terms=()):
        if not request.config.getoption("htmlpath", default=None):
            return

        from src.layer1_report import redact_output

        outputs = request.config.stash.setdefault(OUTPUT_EVIDENCE, {})
        outputs[request.node.nodeid] = {
            "label": label,
            "text": redact_output(
                text, secrets=(bearer.removeprefix("Bearer "),), private_terms=private_terms
            ),
        }

    return record


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if item.path.name != "test_layer1_evals.py" or not report.failed or call.excinfo is None:
        return

    details = getattr(call.excinfo.value, "layer1_details", None)
    if details is None and call.when == "setup":
        from src.layer1_report import redact_output

        details = {
            "error_details": redact_output(
                call.excinfo.exconly(tryshort=True),
                private_terms=item.module.FORBIDDEN_CUSTOMER_DETAILS,
            )
        }
        report.longrepr = "[API setup] Test fixture raised an exception."

    if details is not None and item.config.getoption("htmlpath", default=None):
        item.config.stash.setdefault(FAILURE_DETAILS, {})[item.nodeid] = details


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    yield
    path = session.config.getoption("htmlpath", default=None)
    if not path:
        return

    from src.layer1_report import style_report

    try:
        style_report(
            path,
            session.config.stash.get(OUTPUT_EVIDENCE, {}),
            session.config.stash.get(FAILURE_DETAILS, {}),
        )
    except (OSError, ValueError, KeyError):
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if reporter:
            reporter.write_line("Could not style the HTML report. The pytest report is available.", yellow=True)
