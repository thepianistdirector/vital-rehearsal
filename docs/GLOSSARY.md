# Reading a run

## Study

The settings for one question, recorded in `study.json`.

## Seal

A fingerprint of the settings. Editing a sealed value makes `research validate` reject the study.

## Attempt

One execution of a study, including a failure or interruption. Find it with `research list`.

## Bundle

The folder for one attempt. Start with its `report.html` and keep the other files beside it.

## Manifest

The file hashes in `manifest.json` help detect changes. They cannot prove authorship.

## Model card

A guide to what an example represents and leaves out. Read `model-card.json`.

## Card revision

The version of the card used for this study. Look for `card_revision` in the settings.

## Evidence category

A label in `model-card.json` that tells you which kind of check a result supports.

## PARTIAL

A planned warning for a question only partly covered by the model. Read the limits in `research models` before drawing conclusions.

## Synthetic

Invented for the exercise. The jobs in `schedule.csv` describe no real people.

## Qualified review

A domain expert checks whether an interpretation is justified. Look for the pending review notice in `report.html`.

## Source archive

The matching runner saved as `source.pyz`. Replay trusted bundles only, with the documented dependencies.
