# Accessibility

I want Google Docs for Home Assistant to be usable with different input methods
and assistive technologies.

## Interface

The integration uses Home Assistant's standard configuration dialogs, document
selectors, and action editor. It does not include custom cards or a separate web
interface. Google handles the account authorization screens and document editor.

The README provides text instructions alongside the setup button, and action
examples are available as copyable YAML. Donation and setup images have text
alternatives.

## Limitations

I have not completed a formal accessibility audit or verified every browser and
assistive technology. Accessibility also depends on the Home Assistant frontend
and Google's interfaces.

## Reporting a barrier

Use the [bug report form](https://github.com/moryoav/ha-google-docs/issues/new?template=bug_report.yml).
Describe the task, the barrier, your Home Assistant version, browser or app, and
assistive technology if relevant. Include what you expected and any workaround.
Remove private information from screenshots and logs.

I will review accessibility reports alongside other bugs. For a barrier in an
upstream interface, I can help identify where to report it.
