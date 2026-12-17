autopkg-recipes
===============

My recipes for autopkg https://github.com/autopkg

Every app has three recipes:

- `.download` finds the latest version, downloads it and verifies it (code signature, or a SHA-256 pin for abandoned apps whose certificates have expired).
- `.munki` imports it into Munki.
- `.pkg` builds an installer package.

All parent recipes and processors live in this repo, so no other recipe repos need to be added. QnA (`HCL/QnA.munki`) is the BigFix client imported under another name, so it reuses `HCL/BigFix.download` and has no download or pkg recipe of its own.

Logi Options+ and Adobe Creative Cloud only ship vendor installer apps. Their `.pkg` recipes build a package with no payload: the vendor installer is bundled with it and a postinstall script runs it silently.

NVivo for Mac is still Intel-only and needs Rosetta 2. Lumivero says it intends to ship a native Apple silicon version before macOS 28 (late 2027), the first macOS without Rosetta for Intel apps. See [their article](https://community.lumivero.com/s/article/NVivo---Apple-Silicon-version).

Deprecated (frozen)
-------------------

These apps are abandoned and Intel-only. Their recipes still run but print a deprecation warning, and they will be removed in a future update: 
- Box Sync
- VOIP Connect
- Fathom
- Drobo Dashboard
- ChronoViz.

mBlock is also deprecated: Makeblock serves its downloads only after a browser verification puzzle, so its recipe prints a warning and stops without downloading. Import mBlock into Munki by hand until Makeblock offers a direct Mac link.

Checks
------

`.pre-commit-config.yaml` runs [pre-commit-macadmin](https://github.com/homebysix/pre-commit-macadmin)'s `check-autopkg-recipes` on every PR (through pre-commit.ci). Run it locally with `pre-commit run --all-files`.

Shared processors
-----------------

`SharedProcessors/` holds three processors:

- `DateVersioner` turns a release date into a version (24 March 2026 -> 2026.0324), for vendors whose rebuilds keep the same version number.
- `HashVerifier` checks a download against a pinned SHA-256.
- `URLVersionProber` finds the newest version when a vendor only publishes versioned URLs.

Recipes call them as `com.github.joshua-d-miller.SharedProcessors/<Name>`. Run AutoPkg with `--search-dir SharedProcessors`, or add this repo with `autopkg repo-add`.

Automated checks
----------------

`.github/workflows/verify-downloads.yml` runs on a macOS GitHub runner:

- **Pull requests:** runs the recipes in the app folders the PR changes.
- **Every Monday, and on manual runs:** runs every download, munki and pkg recipe. A manual run can be limited to recipes whose path contains some text.
- **Failures:** a scheduled run that fails opens an issue titled "Weekly recipe check is failing", or comments on the open one. The issue closes itself once a full run passes.
- **Summary:** each run's summary shows a ✅/❌ table.

`.github/workflows/test-install.yml` is a manual helper. It builds one `.pkg` recipe, installs the package on the runner and lists what landed in `/Applications`.

`.github/workflows/inspect-signature.yml` is a manual helper. It runs one download recipe and prints the `codesign`/`pkgutil` details of what it fetched. Use it when a vendor changes its signing identity.
