# Google Docs for Home Assistant

<!-- ha-marketplace:exclude-start -->

[![Release][release-badge]][release-url]
[![Marketplace][marketplace-badge]][marketplace-url]
[![Validate][validate-badge]][validate-url]
[![License][license-badge]][license-url]

<!-- ha-marketplace:exclude-end -->

---

## ❤️ Help support this project

Help support development of this integration through Ko-fi or GitHub Sponsors.

<p>
  <a href="https://ko-fi.com/Y5B124NZ2L"><img src="https://img.shields.io/badge/Support_on_Ko--fi-FF5E5B?style=for-the-badge&amp;logo=kofi&amp;logoColor=white" alt="Support on Ko-fi" height="36"></a>
  &nbsp;
  <a href="https://github.com/sponsors/moryoav"><img src="https://img.shields.io/badge/Sponsor_on_GitHub-EA4AAA?style=for-the-badge&amp;logo=githubsponsors&amp;logoColor=white" alt="Sponsor on GitHub" height="36"></a>
</p>

---

A Home Assistant custom integration for appending and reading text in
[Google Docs](https://docs.google.com/) from automations and scripts.

Each configuration entry creates a new document named **Home Assistant**. Add
another entry to create another document. Renaming a document in Google Docs
keeps it connected to Home Assistant because the integration uses its document ID.
The **Document** picker uses the entry's label in Home Assistant. Rename that
entry if you want the picker to match a new title in Google Docs.

## Features

- **One document per entry**, with support for multiple independent entries.
- **Append text** with `google_docs.append_text`.
- **Read text** with `google_docs.get_text`, including the document ID and title.
- **Google OAuth authorization** through Home Assistant's Application Credentials.
- **Limited file access** using the same `drive.file` scope as Google Sheets.

<!-- ha-marketplace:exclude-start -->

## Installation

### Home Assistant Marketplace

[![Open Google Docs in the Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=moryoav&repository=ha-google-docs&category=integration)

Add Google Docs as a custom repository in the built-in Marketplace on Home
Assistant 2026.11 and later.

1. Select the button above. Review and accept the Marketplace notice if prompted,
   then connect your GitHub account when asked.
2. Add `moryoav/ha-google-docs` when prompted and open the **Google Docs** listing.
3. Select **Install**, then confirm by selecting **Install** again.
4. Complete the [Configuration](#configuration) steps. If Home Assistant asks
   for a restart, restart it before setting up the integration.

To add the repository by URL, go to **Settings** > **Marketplace** >
**Add from link**. Enter `https://github.com/moryoav/ha-google-docs` in
**GitHub link** and select **Add**. Connect GitHub if prompted. If asked for a
type, select **Integration**. Open **Google Docs** and install it as above.

On Home Assistant 2026.10.2 or a later 2026.10 release with HACS, add the same
URL as a custom repository of type **Integration**, download **Google Docs**,
and restart Home Assistant before configuration.

### Manual

1. Download `google_docs.zip` from the [latest release][release-url].
2. Extract the ZIP directly into `config/custom_components/google_docs`, with
   `manifest.json` inside the `google_docs` directory.
3. Restart Home Assistant.
4. Complete the [Configuration](#configuration) steps.

To update a manual installation, replace the integration directory and restart
Home Assistant. Existing entries continue using their saved document IDs.

<!-- ha-marketplace:exclude-end -->

## Configuration

### Google Credentials

1. Open your project in the [Google Cloud console](https://console.cloud.google.com/).
   You can reuse the project and OAuth credentials from another Home Assistant
   Google integration.
2. Enable the [Google Docs API](https://console.cloud.google.com/apis/library/docs.googleapis.com)
   in that project.
3. If you need new OAuth credentials, configure the consent screen and create an
   OAuth client with the application type **Web application**. The
   [Google Sheets credential guide](https://www.home-assistant.io/integrations/google_sheets/#scenario-2-you-do-not-have-credentials-set-up-yet)
   describes the shared OAuth setup. Enable the Docs API for this integration.
4. Add `https://my.home-assistant.io/redirect/oauth` to the client's authorized
   redirect URIs, and keep its client ID and client secret for setup.

The old **Device Auth** credentials previously used for Google Calendar are not
compatible with this OAuth setup.

For an OAuth app left in **Testing**, add your Google account as a test user.
Google may expire its refresh token after seven days. The linked credential guide
also explains publishing the OAuth app for continued personal use.

### Add the Integration

[![Add the Google Docs integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=google_docs)

1. If the setup dialog did not open after installation, select the button above
   or go to **Settings** > **Devices & services** > **Add integration** and
   select **Google Docs**.
2. Enter your Google OAuth client ID and secret if requested.
3. Authorize your Google account and grant the requested file permission.
4. Follow the link shown after setup to open the new document.

Repeat these steps to create another document. Each entry keeps its own document
ID across Home Assistant restarts and document renames.

## Supported Functionality

Select the entry in the action editor's **Document** field, then switch to YAML
to copy its `config_entry` value into the examples. That value is the Home
Assistant entry ID. The read action returns the Google document ID separately.

### Append Text

Use `google_docs.append_text` to add text to the selected document.

```yaml
action: google_docs.append_text
data:
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  text: The washing machine finished.
  include_timestamp: true
  add_newline: true
```

Use **Add timestamp** to prefix the message with the current date and time in Home
Assistant's time zone. **End with newline** adds a newline if needed so the next
message starts on its own line. Both switches are optional and default to off.
You can template **Text** on its own to include sensor readings or other values.

The [append text guide](docs/append-text.md) includes visual-editor instructions,
a basic message example, and timestamped and car charging examples with the
newline handling preserved.

### Read Text

Use `google_docs.get_text` with a response variable in an automation or script.

```yaml
- action: google_docs.get_text
  data:
    config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  response_variable: document
- variables:
    current_text: "{{ document.text }}"
```

| Field | Value |
| --- | --- |
| `document_id` | The Google document ID, useful for links and later automation steps. |
| `title` | The current title in Google Docs. |
| `text` | The document's plain text. |

Text includes paragraphs, table cells, and table-of-contents text in document
order. The action removes Google's mandatory final newline and preserves the
other newlines.

The [read text guide](docs/get-text.md) explains the required response variable
and includes scripts for using the response and appending then reading a message.

## Known Limitations

- Both actions operate on the **first document tab**.
- Setup creates a new document. Selecting an existing document is not supported.
- Formatting, images, headers, footers, and footnotes are not returned.
- The integration provides actions without creating entities.
- Document text is fetched when an action runs, without background polling.
- Google Docs is a cloud service and requires an internet connection.

## Troubleshooting

### Google Docs Is Missing From Add Integration

For a Marketplace installation, open the Google Docs listing and check that it
shows as installed. For a manual installation, check that `manifest.json` is
directly inside `config/custom_components/google_docs`. Restart Home Assistant
and open **Add integration** again.

### Authorization or Document Creation Fails

Check that the Docs API is enabled in the same Google Cloud project as your OAuth
client. Confirm its application type, redirect URI, test users, and consent-screen
status. Grant the requested file permission when authorizing the account.

Review or remove unused, incorrect OAuth client credentials through Home
Assistant's [Application Credentials](https://www.home-assistant.io/integrations/application_credentials/)
page.

### Reconnect an Existing Document

If authorization expires, open **Settings > System > Repairs** and follow the
Google Docs reauthentication prompt. Sign in with the Google account that has
access to the document and grant the requested file permission. Home Assistant
keeps the same integration entry and document, so your automations keep using
the same **Document** selection.

If authorization keeps expiring, check whether the Google OAuth app is still in
**Testing**. Use the same Google Cloud project's application credentials when
reconnecting.

### The Document Is Inaccessible

Check that the document still exists and is accessible to the authorized Google
account. Renaming it does not break the connection. Temporary connection failures
during setup, including token-refresh timeouts, retry automatically.

### An Append Action Times Out

Inspect the document before repeating the action. Google may have saved the text
before the response was lost, so repeating the action could add the same text
twice. Home Assistant reports the timeout without retrying the append.

## Removal

1. Open **Settings** > **Devices & services** > **Google Docs**.
2. Delete the entries you no longer need. Remove all entries before uninstalling.
3. If you installed through the Marketplace, open the **Google Docs** listing,
   select **Uninstall** in the three-dot menu, and restart Home Assistant if
   prompted. For a manual installation, delete `custom_components/google_docs`
   and restart Home Assistant.
4. Remove unused Google Application Credentials separately if appropriate.

Removing an entry leaves its document in Google Drive. Delete the document in
Google Docs separately if it is no longer needed.

## Requirements

The integration requires Home Assistant **2026.10.2** or later. The built-in
Marketplace is available in **2026.11** and later.
Home Assistant installs the required [gdocs-client](https://github.com/moryoav/gdocs-client)
and Google API client packages automatically.

## Security and Privacy

Home Assistant stores the OAuth credentials and tokens locally. The requested
scope is `https://www.googleapis.com/auth/drive.file`. The integration uses the
document ID saved in the selected entry.

Read actions return the document's full text. Avoid putting long text in sensor
states or including private content in logs, traces, or notifications. Before
sharing a bug report, remove tokens, credentials, document IDs, links, and text.
See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Support and Contributions

For help or to report a problem, see [SUPPORT.md](SUPPORT.md) or
[open an issue](https://github.com/moryoav/ha-google-docs/issues/new/choose).
For fixes and improvements, see [CONTRIBUTING.md](CONTRIBUTING.md) and the
[code of conduct](CODE_OF_CONDUCT.md). See [ACCESSIBILITY.md](ACCESSIBILITY.md)
for reporting accessibility issues and [CHANGELOG.md](CHANGELOG.md) for changes.

## Acknowledgments

The OAuth setup, document model, and action selectors follow Home Assistant's
[Google Sheets integration](https://www.home-assistant.io/integrations/google_sheets/).
Attribution is included in [NOTICE](NOTICE).

## Disclaimer

This is an unofficial custom integration, independent of Google and the Home
Assistant project.

## License

[Apache License 2.0](LICENSE).

[release-badge]: https://img.shields.io/github/v/release/moryoav/ha-google-docs?style=flat-square
[release-url]: https://github.com/moryoav/ha-google-docs/releases/latest
[marketplace-badge]: https://img.shields.io/badge/Marketplace-41BDF5.svg?style=flat-square
[marketplace-url]: #installation
[validate-badge]: https://github.com/moryoav/ha-google-docs/actions/workflows/validate.yml/badge.svg
[validate-url]: https://github.com/moryoav/ha-google-docs/actions/workflows/validate.yml
[license-badge]: https://img.shields.io/github/license/moryoav/ha-google-docs?style=flat-square
[license-url]: LICENSE
