# Contributing to Google Docs for Home Assistant

I welcome bug reports, documentation improvements, compatibility fixes, and
focused feature ideas. Please follow the [code of conduct](CODE_OF_CONDUCT.md).

## Before starting

Open an issue before starting a large change so I can discuss the approach with
you. Small fixes and documentation updates can go straight to a pull request.

This repository maintains the standalone custom integration. Each entry owns one
document, and actions use its saved Google document ID. Please discuss changes to
that model or the action response fields before implementing them.

## Bugs and feature requests

Use the [issue forms](https://github.com/moryoav/ha-google-docs/issues/new/choose).
For bugs, include the integration version, Home Assistant version, installation
method, reproduction steps, and expected and actual results. For features, explain
the automation or script you want to improve.

Remove OAuth client secrets, tokens, account information, document IDs, private
links, document text, and private Home Assistant configuration before sharing
anything. Report vulnerabilities through [SECURITY.md](SECURITY.md).

## Repository layout

- `custom_components/google_docs/`: setup, OAuth flow, actions, and translations.
- `tests/`: Home Assistant integration tests.
- `docs/testing.md`: automated coverage and the recorded live test.
- `.github/workflows/validate.yml`: tests, formatting, and Hassfest validation.

Google HTTP requests and text extraction belong to the separate
[gdocs-client](https://github.com/moryoav/gdocs-client) library. The integration
tests mock those operations; the library has its own protocol tests.

## Validation

Use Linux or WSL on Windows, Python 3.14, and [uv](https://docs.astral.sh/uv/).
The lockfile contains the Home Assistant test runtime and required dependencies.

```sh
uv sync --locked --group test
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync pytest --cov=custom_components.google_docs --cov-branch --cov-report=term-missing --cov-fail-under=100
```

For behavior changes, add meaningful coverage for the affected setup or action
paths. When practical, verify the result in Home Assistant, including a restart
or reload. Use your own test account and documents for live Google tests.
Describe what you checked and any remaining limitations in the pull request.

For documentation-only changes, check Markdown, links, paths, and YAML examples.
Runtime testing is only needed if the change affects runtime behavior.

## Pull requests

- Explain the problem and resulting behavior in plain English.
- Keep the change focused and link any related issue.
- Update documentation, action descriptions, and translations when needed.
- Include screenshots for changes to setup or action-editor text.
- Include testing notes and keep credentials and document contents out of the diff.
- Keep integration code thin; put Google API behavior in `gdocs-client`.
- Preserve the license and attribution in [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Releases

Set the same version in the integration manifest, `pyproject.toml`, and `uv.lock`,
and add notes under that version in `CHANGELOG.md`. Tag the validated commit as
`vX.Y.Z`. GitHub Actions runs the checks again, builds `google_docs.zip` from the
tagged files, and publishes the release with the matching changelog notes.
