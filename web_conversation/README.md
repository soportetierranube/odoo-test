# Conversation View — Odoo 19

Experimental first implementation of a native multi-record view (not a separate app).
Depends only on web and mail; no application-specific production code.

## Enable
Install `web_conversation` in an Odoo 19 test database. Add `conversation` to the
view_mode of a compatible window action, for example `list,form,conversation`.
The default architecture is generated automatically for models with mail.thread.
No menus or existing action modes are changed by installation.

Optional custom architecture:
```xml
<conversation limit="40" default_order="id desc">
    <field name="partner_id"/>
    <field name="state"/>
</conversation>
```
Optional scalar fields must belong to the model. Display name and the standard
message action counter are injected automatically. Counter reflects Odoo's
need-action semantics, not a custom unread-message tracking feature.

## Design
The existing web relational model loads records using the action domain/context
and standard ORM access rules; the native chatter handles mail, notes,
attachments, followers and activities when supported. No sudo, new mail tables,
message duplication or application overrides. Selection is confined to the
currently loaded page or expanded groups. Standard pager and search UI are used.

## Validation
The GitHub Actions workflow installs Sale, Account and Project in a disposable
database and runs server-side tests for registration, default and custom view
architecture, action composition, rejection of unsupported models and chatter
message separation. These tests do not constitute browser/UI verification.

Manual acceptance on Odoo 19 staging:
- Enable the view on sale.order, account.move, project.task and a custom model
  inheriting mail.thread. Verify the view switcher and opening the form.
- Try paging, grouping (including nested groups), search, favorites, no results,
  switching records and resizing/collapsing the panel.
- Post a note and send a test message to controlled recipients only; verify
  attachments, activities, followers, and correct record association.
- Verify read-only, restricted records, company isolation, and access denial.
- Check responsive and dark-mode layouts, composer draft switching, and
  concurrent message updates against standard chatter behavior.
- Test installation/upgrade/uninstallation; before uninstalling, remove
  conversation from explicitly configured action view_mode strings.

Status: initial implementation. Browser testing and Odoo runtime execution
are required before production use or marketplace distribution.
