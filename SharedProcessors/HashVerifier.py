#!/usr/local/autopkg/python
"""Verify a download against a pinned SHA-256, for vendors that don't code sign."""

import hashlib

from autopkglib import Processor, ProcessorError

__all__ = ["HashVerifier"]


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


class HashVerifier(Processor):
    """Fails the recipe unless the file's SHA-256 matches expected_sha256."""

    description = __doc__
    input_variables = {
        "pathname": {"required": True, "description": "File to hash."},
        "expected_sha256": {"required": True, "description": "Expected SHA-256 (hex)."},
    }
    output_variables = {}

    def main(self):
        actual = sha256_of(self.env["pathname"])
        expected = self.env["expected_sha256"].strip().lower()
        if actual != expected:
            raise ProcessorError(
                f"SHA-256 mismatch for {self.env['pathname']}: expected {expected}, got {actual}. "
                "The vendor file changed; check it before updating the pinned hash."
            )
        self.output(f"SHA-256 verified: {actual}")


if __name__ == "__main__":
    PROCESSOR = HashVerifier()
    PROCESSOR.execute_shell()
