# Testing notes

## Automated checks

I validate the custom component against the pinned Home Assistant 2026.10.2 runtime and the published `gdocs-client==0.1.0`, using Python 3.14. Integration tests use the Home Assistant custom-component test helpers.

The custom component has 65 passing tests with 100% statement and branch coverage. The suite covers OAuth setup and recovery, missing credentials and permissions, document-creation failures, duplicate entries, token refresh, permanent and transient errors, token-refresh timeouts, unloaded entries, and Unicode text. It also checks timestamp formatting in Home Assistant's time zone, final newlines after templating, and that both actions use the refreshed token when an entry unloads during refresh.

Reauthentication tests use the real Home Assistant OAuth flow with mocked
Google responses. They check that reconnecting updates and reloads the original
entry and saves the new token against the same document ID. A grant without the
required permission, offline access, or access to that document leaves the old
authorization in place.

The integration tests mock the published client's document operations, with sockets disabled. The [client's 12 separate tests](https://github.com/moryoav/gdocs-client/tree/main/tests) exercise Google's actual discovery client with mocked HTTP transport, exact append requests, and extraction from paragraphs, nested tables, and tables of contents.

CI checks:

- Integration tests with 100% statement and branch coverage.
- Ruff checks and formatting.
- Hassfest validation of the custom manifest, action schemas, translations, dependencies, and icons.

Test dependencies are pinned in `pyproject.toml` and `uv.lock`. The custom integration manifest uses minimum versions so it can follow Home Assistant's dependency updates. [CONTRIBUTING.md](../CONTRIBUTING.md) contains the local validation commands.

## Documentation examples

I checked the two README examples and all six examples from the
[append text](append-text.md) and [read text](get-text.md) guides twice through
the script engine on Home Assistant 2026.10.2 and 2026.11.3. The checks use the
real integration with only the Google client calls mocked.

The checks cover copied YAML with trailing whitespace removed, exact final
newlines in plain and templated messages, changing car charging helper values,
response variables, and appending before reading. They also check that the
action editor gets both switch labels and that a Google rename preserves the
Home Assistant label and document ID across a reload.

## Earlier live Google Docs test

I completed the initial live test on October 22, 2026, using custom integration 0.1.1 on Home Assistant 2026.10.2. That earlier version had 52 automated tests, including protocol tests that now live in the client library.

After enabling the Docs API and authorizing an account, the integration successfully created its document and loaded its configuration entry.

The live check used the Home Assistant actions to read the document, append one labeled test line containing Hebrew and an emoji, and read it again. The returned document ID matched the selected entry. The returned text exactly matched the original text plus the appended text, and the test line appeared once. Existing text was preserved.

Account identifiers, OAuth credentials, document IDs, private document links, and document contents are omitted from this record.

## Continued local testing

I maintain this repository as a standalone custom integration. Useful live checks include real automations, token refresh over time, temporary network failures, document renaming, and multiple entries. Additional tabs, document formatting, and arbitrary existing documents are outside the current feature scope.
