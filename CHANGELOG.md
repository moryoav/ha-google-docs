# Changelog

## 0.1.5

- Fixed Google authorization recovery. Reconnect an existing entry when its
  authorization expires and keep the same document and automation references.
- Checked file permission, offline access, and access to the existing document
  before saving renewed authorization.

## 0.1.4

- Added optional **Add timestamp** and **End with newline** switches to
  `google_docs.append_text`. Both default to off.
- Updated the action guides with YAML examples for the new switches.

## 0.1.3

### Changed

- Updated the README for the standalone custom integration, with donation banners,
  setup instructions, action examples, troubleshooting, and support links.
- Removed obsolete Core contribution preparation notes.

### Added

- Added the first tagged Google Docs release with `google_docs.zip` for Marketplace,
  HACS, and manual installation.
- Added HACS validation and automatic ZIP publication after HACS, Hassfest, and
  tests pass for a release tag.
- Added contribution, conduct, security, support, and accessibility guidance.
- Added bug and feature request forms and a pull request template.
- Backported the reviewed append and read action guides, including script-editor
  instructions, required response data, and examples that preserve newlines.

## 0.1.2

- Moved Google API operations and text extraction to the published `gdocs-client`.
- Applied reviewed timeout handling, OAuth session handling, action definitions,
  and translations while keeping custom integration compatibility and branding.
- Aligned integration tests with the reviewed implementation.
