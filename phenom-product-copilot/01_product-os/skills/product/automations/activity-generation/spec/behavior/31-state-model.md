# State model

Build this spec **before** HTML. Do not paste production `ActivityInfo` / `uiFields` JSON into markup. Map notes or API JSON through this shape first.

```
name            string          required (or user waived)
description     string          panel subtitle
summary         string          node text (short)
groupName       string          node caps label (e.g. Data Capture)
category        DEFAULT | TRIGGER | CONDITION   // icon palette only; not a chip
iconKey         string?         unused unless notes give inline SVG
tabs            (CONFIGURATION | ADVANCED | USER_INTERFACE)[]
sections[]      { tab, title?, copy[]?, collapsible?, fields[] }
fields[]        { id?, label, type, placeholder?, value?, hint?, options?, multiple?, includeExclude?, dependsOn?, required?, grouped?, disabled? }   // multiple + includeExclude: dropdown only
layoutPicker?   { options[], selected }   // UI tab only
branches?       string[]        outcome labels on the canvas (e.g. Completed, Failed)
```

## Field `type` whitelist

`text` | `textarea` | `number` | `date` | `dropdown` | `checkbox` | `radio` | `boolean` | `media` | `divider` | `copy` | `group`

`code` is out of v1. If notes demand it, **ask** (do not invent a code editor).

## Production JSON mapping (if the user pastes activity JSON)

| Source | Spec |
| --- | --- |
| `name` / `displayName` | `name` |
| `description` | `description` |
| `groupType` | `category` (icon palette) |
| `groupName` | `groupName` |
| `uiFields[].config.attributeLabel` | field `label` |
| `uiFields[].config.type` `text` | `text` |
| `uiFields[].config.type` `single-choice` | **ask** radio vs `boolean` if unclear; consent Yes/No in AE is often a **toggle** |
| `config.optIns` | boolean fields on Configuration |
| `resumeEnabled` / capability flags | Advanced tab candidates |
| `config.defaultConfigs.labels` | User Interface copy/fields if candidate-facing |
| `type: user-attribute-question` | ignore wrapper; use inner `config.type` |

Never copy emotion class names (`css-xxxx`) from dumped HTML.

## ids

If notes omit ids, slugify the label (`email-template`). Must be unique in the document.
