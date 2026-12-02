# Append text to Google Docs

Use `google_docs.append_text` to add text to the document created during
[integration setup](../README.md#configuration). This is useful for messages and
text logs from Home Assistant.

## In the visual editor

1. Open **Settings** > **Automations & scenes**.
2. Open an automation or select the **Scripts** tab and open a script. You can
   also create a new automation or script.
3. For a new automation, add a trigger in **When**. Scripts do not need a trigger.
4. In **Then do** for an automation, or **Sequence** for a script, select
   **Add action**.
5. Search for Google Docs and select **Append text**.
6. Under **Document**, select the document entry to append to.
7. Enter the **Text** to append.
8. Enable **Add timestamp** or **End with newline** if desired.
9. Select **Save**.

Select the entry through **Document**. This action does not support area, device,
entity, or label targets.

## Fields

| Visual editor | YAML field | Required | Value |
| --- | --- | --- | --- |
| Document | `config_entry` | Yes | The Home Assistant Google Docs entry ID. |
| Text | `text` | Yes | Nonempty text to append. Templates are supported. |
| Add timestamp | `include_timestamp` | No | Prefix the text with the current date and time in Home Assistant's time zone. Defaults to `false`. |
| End with newline | `add_newline` | No | Add one final newline if needed. Defaults to `false`. |

Select your document in the visual editor, switch the action to YAML, and copy
its `config_entry` value. Replace `YOUR_GOOGLE_DOCS_ENTRY_ID` in the examples with
that value. It is different from the Google document ID.

## Basic message

Paste this into an action's YAML editor.

```yaml
action: google_docs.append_text
data:
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  text: The washing machine finished.
  add_newline: true
```

Each call ends with a newline, so repeated calls write separate lines.

## Newlines and templates

The action appends to the first document tab. With both switches off, it sends
the text exactly as supplied by Home Assistant.

Home Assistant removes whitespace from the ends of
[template results](https://www.home-assistant.io/docs/templating/yaml/).
Use `add_newline: true` to add a final newline after Home Assistant renders the
text. Existing final newlines are preserved. To preserve exact whitespace in an
advanced template, return the whole `data` mapping with the whitespace inside
its `text` value.

If an append times out, check the document before repeating the action. Google
may have accepted the text before the response was lost.

## Timestamped log entry

Add this action to an existing washing machine automation. **Add timestamp**
adds the local date and time with its UTC offset, using ISO 8601 to the second.

```yaml
action: google_docs.append_text
data:
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  text: The washing machine finished.
  include_timestamp: true
  add_newline: true
```

## Car charging data

This example uses two separately created helpers:
`input_number.car_charging_kwh` and `input_number.car_charging_cost`. Add it to an
existing car charging automation and switch the action to YAML. Replace the helper
IDs if yours differ.

```yaml
action: google_docs.append_text
data:
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
  text: |
    Date: {{ now().isoformat() }}
    Energy: {{ states('input_number.car_charging_kwh') | float(0) }} kWh
    Cost: {{ states('input_number.car_charging_cost') | float(0) }}
  add_newline: true
```

The message contains separate date, energy, and cost lines, followed by a final
newline. The cost uses the numeric value from your helper without adding a
currency symbol.

To read the result in an automation or script, use
[Get text](get-text.md#append-and-read-a-message).
