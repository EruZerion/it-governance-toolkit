# Contributing

Thanks for helping improve `it-governance-toolkit`. This project is small on
purpose: standard-library Python, clear modules and a fast test suite.

## Development setup

```bash
git clone https://github.com/EruZerion/it-governance-toolkit.git
cd it-governance-toolkit
python --version          # 3.10 or newer
```

No dependencies need to be installed.

## Before you open a pull request

1. Run the full test suite from the repository root:

   ```bash
   python -m unittest discover -s tests -v
   ```

2. Add or update tests for any behaviour change. Bug fixes should include a
   test that fails before the fix and passes after it.
3. Keep the project dependency-free. Do not add third-party runtime packages.
4. Update the README when you change the public API, JSON formats or scoring
   behaviour.

## Code style

- Follow PEP 8 and keep lines readable rather than maximally long.
- Use type hints for public functions.
- Prefer small, documented functions in the existing modules:
  `domains`, `assessment`, `gap`, `questionnaire`, `report`.
- Raise `ValidationError` with human-readable messages for invalid input.
- Never include real personal data, credentials or customer information in
  code, tests or sample data. Use clearly dummy values.

## Commit messages

Use short imperative subjects, for example:

```text
Add domain-level gap grouping
Fix target level validation
```

## Pull request checklist

- [ ] Tests pass locally with the command above.
- [ ] New behaviour is covered by tests.
- [ ] Documentation is updated if needed.
- [ ] No secrets, real personal data or external dependencies were added.
- [ ] The change stays inside this repository.

## Reporting bugs and proposing features

Open a GitHub issue with a minimal reproduction (code, JSON input and the
actual error). For security matters, follow [SECURITY.md](SECURITY.md) instead
of opening a public issue.

By participating you agree to follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
