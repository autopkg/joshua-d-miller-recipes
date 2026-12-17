#!/usr/local/autopkg/python
"""Turn a release date found on a vendor page into a version that sorts, e.g. "24 March 2026" -> 2026.0324."""

from datetime import datetime

from autopkglib import Processor, ProcessorError

__all__ = ["DateVersioner"]


def date_version(text, date_format="%d %B %Y"):
    """Return YYYY.MMDD for text in date_format; raises ValueError if it doesn't match."""
    return datetime.strptime(" ".join(text.split()), date_format).strftime("%Y.%m%d")


class DateVersioner(Processor):
    """Sets version to YYYY.MMDD from a date string, for vendors whose rebuilds keep the same version number."""

    description = __doc__
    input_variables = {
        "date_string": {"required": True, "description": "The date text, e.g. 24 March 2026."},
        "date_format": {"required": False, "default": "%d %B %Y", "description": "strptime format of date_string."},
    }
    output_variables = {"version": {"description": "YYYY.MMDD"}}

    def main(self):
        try:
            self.env["version"] = date_version(self.env["date_string"], self.env["date_format"])
        except ValueError as err:
            raise ProcessorError(f"Can't read a date from {self.env['date_string']!r}: {err}") from err
        self.output(f"Version: {self.env['version']}")


if __name__ == "__main__":
    PROCESSOR = DateVersioner()
    PROCESSOR.execute_shell()
