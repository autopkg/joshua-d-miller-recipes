#!/usr/local/autopkg/python
"""Find the newest release of a versioned URL when the vendor publishes no version list."""

import subprocess

from autopkglib import ProcessorError
from autopkglib.URLGetter import URLGetter

__all__ = ["URLVersionProber"]


def newest_version(exists, start):
    """Walk forward from start, trying the next patch, then minor, then major, while each exists.

    shortcut: a vendor that skips a number (4.1 -> 4.3) is not followed; raise the floor input when that happens.
    """
    if not exists(start):
        raise ProcessorError(f"Starting version {'.'.join(map(str, start))} not found; the URL pattern may have changed.")
    ver = start
    while True:
        major, minor, patch = ver
        for cand in ((major, minor, patch + 1), (major, minor + 1, 0), (major + 1, 0, 0)):
            if exists(cand):
                ver = cand
                break
        else:
            return ver


class URLVersionProber(URLGetter):
    """Outputs major, minor, patch and version for the newest URL that exists.

    url_template uses {major}, {minor} and {patch}, e.g.
    https://example.com/m-{major}{minor}{patch}/App_{major}_{minor}_{patch}.dmg
    """

    description = __doc__
    input_variables = {
        "url_template": {"required": True, "description": "URL with {major}, {minor}, {patch} placeholders."},
        "minimum_version": {"required": True, "description": "A version known to exist, e.g. 4.2.0. Probing starts here."},
        "request_headers": {"required": False, "description": "Optional HTTP headers."},
    }
    output_variables = {
        "major": {"description": "Major version found."},
        "minor": {"description": "Minor version found."},
        "patch": {"description": "Patch version found."},
        "version": {"description": "major.minor.patch"},
        "url": {"description": "URL of the newest version found."},
    }

    def exists(self, ver):
        url = self.env["url_template"].format(major=ver[0], minor=ver[1], patch=ver[2])
        cmd = self.prepare_curl_cmd()
        self.add_curl_headers(cmd, self.env.get("request_headers") or {})
        cmd += ["--head", "--fail", "--silent", "--show-error", url]
        # Not execute_curl: it raises on any non-zero exit, and a missing version is the expected answer here
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
        if result.returncode == 22:  # --fail on HTTP 4xx/5xx: that version doesn't exist
            return False
        if result.returncode != 0:
            raise ProcessorError(f"curl failed probing {url}: {result.stderr.strip()}")
        return True

    def main(self):
        start = tuple(int(x) for x in self.env["minimum_version"].split("."))
        if len(start) != 3:
            raise ProcessorError("minimum_version must look like 4.2.0")
        major, minor, patch = newest_version(self.exists, start)
        self.env.update(major=str(major), minor=str(minor), patch=str(patch), version=f"{major}.{minor}.{patch}")
        self.env["url"] = self.env["url_template"].format(major=major, minor=minor, patch=patch)
        self.output(f"Newest version found: {self.env['version']} at {self.env['url']}")


if __name__ == "__main__":
    PROCESSOR = URLVersionProber()
    PROCESSOR.execute_shell()
