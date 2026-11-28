# Contributing to auto2john

Thanks for helping improve auto2john. The project is for authorized security testing,
digital forensics, CTF environments, and research. Contributions must respect that boundary.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Ways to contribute

- Add or correct a converter profile, filename hint, or magic signature.
- Add a regression test for a format, platform, or edge case.
- Improve Windows, macOS, or BSD compatibility.
- Improve documentation, examples, and profile provenance.
- Review tool resolution, output safety, or argument handling.
- Triage issues and help other users reproduce problems.

Please open an issue or start a discussion before starting a large feature so the design can
be agreed first. Small, focused pull requests are easier to review and merge.

## Development setup

Requirements: Python 3.10 or newer and a John the Ripper installation for real conversions.

```bash
git clone https://github.com/vulnquest58/auto2john.git
cd auto2john

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

python -m unittest discover -s tests -v
python -m ruff check auto2john.py tests/test_auto2john.py
```

Install optional libmagic support with `python -m pip install -e ".[dev,magic]"`. The test
suite uses fake converter scripts and does not require John to be installed.

## Adding a converter profile

1. Add a `Profile` entry to `PROFILES` in `auto2john.py`.
2. Provide the profile key, converter name, category, description, and default extensions.
3. Add filename hints only when the filename is specific enough to be reliable.
4. Add a magic predicate only when the signature is stable and low-risk.
5. Add a test in `tests/test_auto2john.py` using a generated fixture.
6. Update the supported-profile table in `README.md`.
7. Run `python auto2john.py --list` and the full test suite.

Profiles that can produce false positives should use `weak_extension=True` or require
`--profile`. Directory inputs must set `input_kind="dir"`.

## Detection and test rules

- Do not commit real credentials, customer data, private keys, or engagement material.
- Generate fixtures in temporary directories during tests.
- Prefer deterministic tests that do not require a network connection.
- A detection change needs a test that fails before the change and passes after it.
- Keep output paths and subprocess arguments safe: no shell interpolation, no untrusted
  path fragments, and no writes through symlinks.

## Security

Report vulnerabilities privately using the process in [SECURITY.md](SECURITY.md). Do not open
a public issue containing exploit details, secrets, or sensitive evidence.

## Pull request process

1. Fork the repository and create a focused branch.
2. Make the change and add tests and documentation.
3. Run the test and lint commands above.
4. Open a pull request using the template and describe the security impact.
5. Keep unrelated formatting or refactoring out of the same pull request.

Maintainers may ask for a smaller change, a threat-model note, or a compatibility test before
merging.
