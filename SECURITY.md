# Security policy

Google Docs for Home Assistant uses OAuth credentials and can read and append text
in the documents associated with its entries. I treat credential exposure and
unauthorized access to document contents as security-sensitive issues.

## Supported versions

I maintain the current `main` branch. If releases are published, use the latest
release for security fixes. Older versions are not actively supported unless I
state otherwise in a release note.

## Reporting a vulnerability

Do not publish exploit details, credentials, tokens, private logs, document IDs,
document links, document text, or private Home Assistant configuration in an issue.

If the repository's **Security** tab offers **Report a vulnerability**, use that
private reporting option. Otherwise, open a minimal public issue saying that you
have a security concern and asking me to arrange private disclosure. Include no
sensitive details in that issue.

In a private report, include:

- The affected integration version or commit and Home Assistant version.
- A description of the issue and its likely impact.
- Safe reproduction steps using a test account and document.
- Relevant evidence with secrets and personal content removed.
- Any suggested mitigation.

## Sensitive areas

- Google OAuth client credentials, access tokens, and refresh tokens.
- Permission checks and selection of the entry's document.
- Action responses, automation traces, and logging of document contents.
- Google API requests and parsing in the separate `gdocs-client` library.

If a problem involves the client library, mention that in the private report so I
can coordinate the fix across both projects.

## Responsible testing and disclosure

Test only with accounts, documents, and Home Assistant instances you own or have
permission to use. Please give me time to investigate and prepare a fix before
publishing details. I cannot promise a response or fix within a specific time.
