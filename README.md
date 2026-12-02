# Google Docs for Home Assistant

[![Version][version-badge]][version-url]
[![Validate][validate-badge]][validate-url]
[![License][license-badge]][license-url]

---

## ❤️ Help support this project

If this project is useful to you, you can support my work:

<p>
  <a href="https://ko-fi.com/Y5B124NZ2L"><img src="https://img.shields.io/badge/Support_on_Ko--fi-FF5E5B?style=for-the-badge&amp;logo=kofi&amp;logoColor=white" alt="Support on Ko-fi" height="36"></a>
  &nbsp;
  <a href="https://github.com/sponsors/moryoav"><img src="https://img.shields.io/badge/Sponsor_on_GitHub-EA4AAA?style=for-the-badge&amp;logo=githubsponsors&amp;logoColor=white" alt="Sponsor on GitHub" height="36"></a>
</p>

---

I maintain this Home Assistant custom integration for [Google Docs](https://docs.google.com/).
It provides actions to append and read text from automations and scripts.

Each configuration entry creates a new document named **Home Assistant**.
Add more entries for separate documents. You can rename a document in Google Docs;
the integration keeps using its ID. You can also rename its entry in Home Assistant
to make the document easier to select in automations.

## Features

- **One document per entry**, with support for multiple independent entries.
- **Append text** with `google_docs.append_text`.
- **Read text** with `google_docs.get_text`, including the document ID and title.
- **Google OAuth authorization** through Home Assistant's Application Credentials.
- **Limited file access** using the same `drive.file` scope as Google Sheets.

## Installation

1. Download the [repository ZIP](https://github.com/moryoav/ha-google-docs/archive/refs/heads/main.zip)
   and extract it.
2. Copy `custom_components/google_docs` into your Home Assistant configuration
   directory, so the path is `config/custom_components/google_docs`.
3. Restart Home Assistant.
4. Continue with the configuration steps below.

For an update, replace the same integration directory and restart Home Assistant.
Existing entries continue using their saved document IDs.

## Configuration

### Google credentials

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

### Add the integration

[![Add the Google Docs integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=google_docs)

1. Select the button above, or open **Settings** > **Devices & services** >
   **Add integration** > **Google Docs**.
2. Enter your Google OAuth client ID and secret if requested.
3. Authorize your Google account and grant the requested file permission.
4. Follow the link shown after setup to open the new document.

Repeat these steps to create another document. Each entry keeps its own document
ID across Home Assistant restarts and document renames.

## Actions

Both actions select a configured **Document** entry. Use the visual action editor
to select it, then switch to YAML to copy its `config_entry` value into an example.
This is the Home Assistant entry ID; the Google document ID is a separate value.
Area, device, entity, and label targets are not supported by these actions.

### Append text

Use `google_docs.append_text` to add text to the selected document:

```yaml
action: google_docs.append_text
data: >
  {{
    dict(
      config_entry='YOUR_GOOGLE_DOCS_ENTRY_ID',
      text=now().isoformat() ~ ': The washing machine finished.\n'
    )
  }}
```

Text is appended exactly as supplied, immediately before Google's final document
newline. The example templates the whole `data` mapping to preserve the trailing
newline, so consecutive calls produce separate paragraphs. Include any timestamp
or newline you want in the text itself.

The [append text guide](docs/append-text.md) includes visual-editor instructions,
a basic message example, and timestamped and car charging examples with the
newline handling preserved.

### Read text

Use `google_docs.get_text` with a response variable in an automation or script:

```yaml
- action: google_docs.get_text
  data:
    config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  response_variable: document
- variables:
    current_text: "{{ document.text }}"
```

The response contains:

| Field | Value |
| --- | --- |
| `document_id` | The Google document ID, useful for links and later automation steps. |
| `title` | The current title in Google Docs. |
| `text` | The document's plain text. |

Text includes paragraphs, table cells, and table-of-contents text in document
order. Google's final mandatory newline is removed; other newlines are preserved.

The [read text guide](docs/get-text.md) explains the required response variable
and includes scripts for using the response and appending then reading a message.

## Known limitations

- Both actions operate on the **first document tab**. Other tabs are untouched.
- Setup creates a new document. Selecting an existing document is not supported.
- Formatting, images, headers, footers, and footnotes are not returned.
- The integration provides actions; it does not create sensors or other entities.
- Document text is fetched when an action runs, without background polling.
- Reauthentication is not included in this version.
- Google Docs is a cloud service and requires an internet connection.

## Troubleshooting

### Google Docs is missing from Add integration

Check that `manifest.json` is directly inside
`config/custom_components/google_docs`, then restart Home Assistant.

### Authorization or document creation fails

Check that the Docs API is enabled in the same Google Cloud project as your OAuth
client. Confirm its application type, redirect URI, test users, and consent-screen
status. Grant the requested file permission when authorizing the account.

Review or remove unused, incorrect OAuth client credentials through Home
Assistant's [Application Credentials](https://www.home-assistant.io/integrations/application_credentials/)
page.

If previously working authorization expires, check whether the OAuth app is still
in Testing. Adding a new entry creates a new document, so keep the original
document if you need its contents.

### The document is inaccessible

Check that the document still exists and is accessible to the authorized Google
account. Renaming it does not break the connection. Temporary connection failures
during setup, including token-refresh timeouts, retry automatically.

### An append action times out

Inspect the document before repeating the action. Google may have saved the text
before the response was lost; repeating it could add the same text twice.
Append requests are not automatically retried.

## Removal

1. Open **Settings** > **Devices & services** > **Google Docs**.
2. Delete the integration entries you no longer need.
3. To uninstall, delete `custom_components/google_docs` and restart Home Assistant.
4. Remove unused Google Application Credentials separately if appropriate.

Removing an entry leaves its document in Google Drive. Delete the document in
Google Docs separately if it is no longer needed.

## Requirements

I test this integration with Home Assistant **2026.10.2**. Home Assistant installs
the required [gdocs-client](https://github.com/moryoav/gdocs-client) and Google API
client packages automatically.

## Security and privacy

Home Assistant stores the OAuth credentials and tokens locally. The requested
scope is `https://www.googleapis.com/auth/drive.file`; the integration uses the
document ID saved in the selected entry.

Read actions return the document's full text. Avoid putting long text in sensor
states or including private content in logs, traces, or notifications. Before
sharing a bug report, remove tokens, credentials, document IDs, links, and text.
See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Support and contributions

For help or to report a problem, see [SUPPORT.md](SUPPORT.md) or
[open an issue](https://github.com/moryoav/ha-google-docs/issues/new/choose).
I welcome focused fixes and improvements; see [CONTRIBUTING.md](CONTRIBUTING.md),
the [code of conduct](CODE_OF_CONDUCT.md), and the [changelog](CHANGELOG.md).
Accessibility feedback is welcome through the same issue forms; see
[ACCESSIBILITY.md](ACCESSIBILITY.md).

## Acknowledgments

I modeled the OAuth setup, one-document-per-entry behavior, and action selectors
on Home Assistant's [Google Sheets integration](https://www.home-assistant.io/integrations/google_sheets/).
Attribution is included in [NOTICE](NOTICE).

## Disclaimer

I maintain this as an unofficial custom integration. It is not affiliated with
or endorsed by Google or the Home Assistant project.

## License

[Apache License 2.0](LICENSE).

[version-badge]: https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmoryoav%2Fha-google-docs%2Fmain%2Fcustom_components%2Fgoogle_docs%2Fmanifest.json&query=%24.version&label=version&style=flat-square
[version-url]: custom_components/google_docs/manifest.json
[validate-badge]: https://github.com/moryoav/ha-google-docs/actions/workflows/validate.yml/badge.svg
[validate-url]: https://github.com/moryoav/ha-google-docs/actions/workflows/validate.yml
[license-badge]: https://img.shields.io/github/license/moryoav/ha-google-docs?style=flat-square
[license-url]: LICENSE
