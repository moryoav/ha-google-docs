# Home Assistant Core contribution

I have opened three linked PRs:

- [Core integration and tests](https://github.com/home-assistant/core/pull/187986)
- [Integration and action documentation](https://github.com/home-assistant/home-assistant.io/pull/49636)
- [Google Docs branding](https://github.com/home-assistant/brands/pull/11357)

I keep this custom component aligned with the [reviewed Core code at 43a41e7d](https://github.com/home-assistant/core/pull/187986/commits/43a41e7d9787acf68d167f2dcbd3323b6c08c86e). Both versions use the published [gdocs-client 0.1.0](https://pypi.org/project/gdocs-client/0.1.0/) for Google API calls and text extraction. The client source and its protocol tests live in [moryoav/gdocs-client](https://github.com/moryoav/gdocs-client).

I modeled the integration on Google Sheets: the same OAuth setup, one document per entry, Home Assistant token refresh, and actions with config-entry selectors. The append and read actions are the basic functionality. An OAuth-only first PR would leave automations with no way to use the document.

## Packaging differences

- Core integration files live under `homeassistant/components/google_docs`; custom integration files live under `custom_components/google_docs`.
- Core pins `gdocs-client==0.1.0` and `google-api-python-client==2.71.0`. The custom manifest uses those minimum versions so it can follow Home Assistant's dependency updates; its test environment uses Core's exact pins. The custom manifest also adds its version and repository links. Core supplies its documentation, category, and quality metadata.
- Core setup and unload return `None`. The custom component returns `True` for compatibility with Home Assistant 2026.10.2.
- Both versions use the same source translation references. The custom component ships the resolved English translations for local installation.
- The custom tests mirror the Core tests, with custom-component import paths, the custom test-helper package, and the fixture that enables custom integrations.
- The custom component includes local branding in its `brand` directory. Core Google grouping and brand assets are covered by the Core and branding PRs.
- Core's quality-scale checklist records implemented rules, genuine exemptions, and future work. Reauthentication remains deferred in both versions.

## Behavior kept in sync

I kept the reviewed timeout handling, the OAuth session reference across token refresh, the action enums, the shared Document-label translation, and the setup and action error handling.

Each entry still creates its own document and addresses it by its Google ID after renaming. The read response still contains `document_id`, `title`, and `text`. I have left the open architecture discussion unchanged.

Selecting existing documents, additional tabs, formatting, and document creation actions remain outside this contribution.

## Validation

The custom component has 48 integration tests with 100% statement and branch coverage. The tests exercise Home Assistant setup and actions while mocking the published client's operations. The separate client has 12 tests covering Google HTTP requests, exact appends, and structural text extraction, also with 100% statement and branch coverage.

The custom repository validates Home Assistant 2026.10.2 compatibility. The Core PR validates the development branch through its [CI checks](https://github.com/home-assistant/core/pull/187986/checks). [Testing notes](testing.md) record the automated checks and the earlier live verification.

The contribution is under review. The custom integration remains available for local testing.
