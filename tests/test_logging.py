import json
import logging
from datetime import datetime, timedelta

from portfolio_iq.logging_config import JsonFormatter


def test_application_log_has_structured_utc_fields():
    record = logging.LogRecord(
        "portfolio_iq",
        logging.INFO,
        __file__,
        1,
        "Configured %s",
        ("PortfolioIQ",),
        None,
    )

    fields = json.loads(JsonFormatter().format(record))

    assert fields["level"] == "INFO"
    assert fields["logger"] == "portfolio_iq"
    assert fields["message"] == "Configured PortfolioIQ"
    assert datetime.fromisoformat(fields["timestamp"]).utcoffset() == timedelta(0)
