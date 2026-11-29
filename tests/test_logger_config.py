from src.logger_config import configure_logger


def test_info_level_hides_debug_messages(monkeypatch, capsys):
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    logger = configure_logger("test_logger_info")

    logger.debug("detailed progress")
    logger.info("important result")

    output = capsys.readouterr().out

    assert "detailed progress" not in output
    assert "important result" in output


def test_debug_level_shows_debug_messages(monkeypatch, capsys):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    logger = configure_logger("test_logger_debug")

    logger.debug("detailed progress")
    logger.info("important result")

    output = capsys.readouterr().out

    assert "detailed progress" in output
    assert "important result" in output


def test_logger_does_not_propagate_to_root():
    logger = configure_logger("test_logger_propagation")

    assert logger.propagate is False


def test_invalid_log_level_defaults_to_info(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "INVALID_LEVEL")

    logger = configure_logger("test_logger_invalid_level")

    assert logger.level == 20


def test_configure_logger_does_not_add_duplicate_handlers(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "INFO")

    logger = configure_logger("test_logger_no_duplicate_handlers")
    original_handlers = list(logger.handlers)

    configure_logger("test_logger_no_duplicate_handlers")

    assert logger.handlers == original_handlers
    assert len(logger.handlers) == 1


def test_dynamic_stdout_handler_uses_current_stdout(monkeypatch):
    import io
    import sys

    logger = configure_logger("test_logger_dynamic_stdout")
    current_stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", current_stdout)

    logger.info("written to current stdout")

    assert "written to current stdout" in current_stdout.getvalue()
