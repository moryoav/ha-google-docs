# Read text from Google Docs

Use `google_docs.get_text` to read the document created during
[integration setup](../README.md#configuration). The action returns data for use
in later automation or script steps.

## In the visual editor

1. Open **Settings** > **Automations & scenes**.
2. Open an automation or select the **Scripts** tab and open a script. You can
   also create a new automation or script.
3. For a new automation, add a trigger in **When**. Scripts do not need a trigger.
4. In **Then do** for an automation, or **Sequence** for a script, select
   **Add action**.
5. Search for Google Docs and select **Get text**.
6. Under **Document**, select the document entry to read.
7. In **Response variable**, enter a name such as `document`.
8. Select **Save**.

Select the entry through **Document**. This action does not support area, device,
entity, or label targets.

## Fields

| Visual editor | YAML field | Required | Value |
| --- | --- | --- | --- |
| Document | `config_entry` | Yes | The Home Assistant Google Docs entry ID. |
| Response variable | `response_variable` | Yes, in automations and scripts | A name for the returned data, such as `document`. |

Select your document in the visual editor, switch the action to YAML, and copy
its `config_entry` value. Replace `YOUR_GOOGLE_DOCS_ENTRY_ID` in the examples with
that value. It is different from the Google document ID.

```yaml
action: google_docs.get_text
data:
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
response_variable: document
```

`response_variable` belongs to the action step, outside `data`.

## Response data

The response contains the Google document ID, its current title, and plain text:

```yaml
document_id: "GOOGLE_DOCUMENT_ID"
title: "Home Assistant"
text: "The washing machine finished."
```

Access these values as `{{ document.document_id }}`, `{{ document.title }}`, and
`{{ document.text }}` when the response variable is named `document`. The Google
ID remains the same after renaming the document.

Only the first document tab is read. Paragraphs, table cells, and tables of
contents are included in document order. Formatting, images, headers, footers,
and footnotes are not returned. Google's mandatory final newline is removed;
other newlines are preserved.

## Use text in later steps

This script reads the document and stores its text in `current_text` for later
actions. Paste it into a script's YAML editor:

```yaml
sequence:
  - action: google_docs.get_text
    data:
      config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
    response_variable: document
  - variables:
      current_text: "{{ document.text }}"
```

Home Assistant trims whitespace from that `current_text` template result. The
original `document.text` value in the response retains that whitespace.

## Append and read a message

This script appends a timestamped message, then reads the updated document into
`document`. Both actions select the same entry. The append step uses
**Add timestamp** and **End with newline** to format the log entry.

```yaml
sequence:
  - action: google_docs.append_text
    data:
      config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
      text: The washing machine finished.
      include_timestamp: true
      add_newline: true
  - action: google_docs.get_text
    data:
      config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
    response_variable: document
```

For other append examples and an explanation of newline handling, see
[Append text](append-text.md).
