# Testing notes

## Automated checks

I validate the custom component against the pinned Home Assistant 2026.10.2 runtime and the published `gdocs-client==0.1.0`, using Python 3.14. Integration tests mirror the current Core PR, with custom-component imports and fixtures.

The custom component has 48 passing tests with 100% statement and branch coverage. The suite covers OAuth setup and recovery, missing credentials and permissions, document-creation failures, duplicate entries, token refresh, permanent and transient errors, token-refresh timeouts, unloaded entries, and Unicode text. It also pauses refresh while unloading an entry, then verifies that both actions use the refreshed token successfully.

Reauthentication is deferred from the initial Core PR and the custom component. Authentication-failure tests verify that no unsupported reauthentication flow is started.

The integration tests mock the published client's document operations, with sockets disabled. The [client's 12 separate tests](https://github.com/moryoav/gdocs-client/tree/main/tests) exercise Google's actual discovery client with mocked HTTP transport, exact append requests, and extraction from paragraphs, nested tables, and tables of contents.

CI checks:

- Integration tests with 100% statement and branch coverage.
- Ruff checks and formatting.
- Hassfest validation of the custom manifest, action schemas, translations, dependencies, and icons.

Test dependencies are pinned in `pyproject.toml` and `uv.lock` to the same client versions as Core. The custom integration manifest uses minimum versions so it can follow Home Assistant's dependency updates.

## Earlier live Google Docs test

I completed the initial live test on October 22, 2026, using custom integration 0.1.1 on Home Assistant 2026.10.2. That earlier version had 52 automated tests, including protocol tests that now live in the client library.

After enabling the Docs API and authorizing an account, the integration successfully created its document and loaded its configuration entry.

The live check used the Home Assistant actions to read the document, append one labeled test line containing Hebrew and an emoji, and read it again. The returned document ID matched the selected entry. The returned text exactly matched the original text plus the appended text, and the test line appeared once. Existing text was preserved.

Account identifiers, OAuth credentials, document IDs, private document links, and document contents are omitted from this record.

## Continued local testing

I continue to use the custom integration for local testing while the Core contribution is under review. Useful checks include real automations, token refresh over time, temporary network failures, document renaming, and multiple entries. Additional tabs, document formatting, and arbitrary existing documents are outside the current feature scope.
