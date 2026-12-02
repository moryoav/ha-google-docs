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
8. Select **Save**.

Select the entry through **Document**. This action does not support area, device,
entity, or label targets.

## Fields

| Visual editor | YAML field | Required | Value |
| --- | --- | --- | --- |
| Document | `config_entry` | Yes | The Home Assistant Google Docs entry ID. |
| Text | `text` | Yes | Nonempty text to append, including any separators or newlines. |

Select your document in the visual editor, switch the action to YAML, and copy
its `config_entry` value. Replace `YOUR_GOOGLE_DOCS_ENTRY_ID` in the examples with
that value. It is different from the Google document ID.

## Basic message

Paste this into an action's YAML editor:

```yaml
action: google_docs.append_text
data:
  text: |
    The washing machine finished.
  config_entry: YOUR_GOOGLE_DOCS_ENTRY_ID
```

The literal text block includes a final newline, so repeated calls write separate
lines. Keeping `config_entry` after the block preserves that newline even if
trailing whitespace is removed when copying the example.

## Newlines and templates

Text is appended to the first document tab exactly as supplied. The integration
does not add a timestamp, separator, or newline.

Home Assistant removes whitespace from the ends of
[template results](https://www.home-assistant.io/docs/templating/yaml/).
For a templated message, return the whole `data` mapping and put `\n` inside the
`text` string, as in the examples below. A template in a `text: |` block alone
does not preserve the final newline.

If an append times out, check the document before repeating the action. Google
may have accepted the text before the response was lost.

## Timestamped log entry

Add this action to an existing washing machine automation. Switch the action to
YAML to use the templated `data` mapping:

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

## Car charging data

This example uses two separately created helpers:
`input_number.car_charging_kwh` and `input_number.car_charging_cost`. Add it to an
existing car charging automation and switch the action to YAML. Replace the helper
IDs if yours differ.

```yaml
action: google_docs.append_text
data: >
  {{
    dict(
      config_entry='YOUR_GOOGLE_DOCS_ENTRY_ID',
      text='Date: ' ~ now().isoformat() ~ '\n'
        ~ 'Energy: '
        ~ (states('input_number.car_charging_kwh') | float(0))
        ~ ' kWh\n'
        ~ 'Cost: '
        ~ (states('input_number.car_charging_cost') | float(0))
        ~ '\n'
    )
  }}
```

The message contains separate date, energy, and cost lines, followed by a final
newline. The cost uses the numeric value from your helper without adding a
currency symbol.

To read the result in an automation or script, use
[Get text](get-text.md#append-and-read-a-message).
