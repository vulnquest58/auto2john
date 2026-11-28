## Summary

Describe the problem and the change.

## Type of change

- [ ] Bug fix
- [ ] New converter profile or detection signature
- [ ] Documentation
- [ ] Tests
- [ ] Packaging/CI
- [ ] HashVault integration
- [ ] Refactor (no behavior change)

## Verification

- [ ] `python -m unittest discover -s tests -v` passes
- [ ] New behavior has a regression test
- [ ] `python -m ruff check auto2john.py tests/test_auto2john.py` passes
- [ ] `python -m compileall -q auto2john.py tests` passes
- [ ] `README.md` profile table and docs were updated if needed

## Security checklist

- [ ] This change is limited to authorized security testing and research.
- [ ] No plaintext secrets, customer data, tokens, or private keys are included.
- [ ] New subprocess or file handling avoids shell interpolation and unsafe paths.
- [ ] Output safety, symlink refusal, and overwrite protection were considered.
- [ ] The change does not add telemetry or implicit uploads.

## Related issues

Closes #
