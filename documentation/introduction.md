# Introduction

It is not possible to use included javascript files in AnkiDroid. AnkiDroid also does not allow use of css
to define SVG element sizes, etc. Due to this, for cards that must work across both Anki desktop and
AnkiDroid there is no option but to include the SVG or javacript directly into the card.

In Anki it is difficult to update the same script or block of card markup across multiple card templates.
Each card template has to be edited individually, which is a laborious process if there are many affected
card templates.

This difficulty acts a disincentive to modify and improve card designs.

A better approach would be to have a single place to edit a shared block of a card template and have all
card templates that use that shared block import it.

Anki does not support importing portions of a card template, so an alternative approach must be used.

Anki IDE provides a mechanism for managing common blocks of card templates, and then injecting them into
card templates. When a common block is changed Anki IDE can update the common block in all of the card
templates that use it.

In addition it supports parameterised card templates, where a basic card design is reused to generate
multiple card templates. As well as being much less laborious to make changes to all of the similar card
templates this approach ensures that all of those card templates have a consistent implementation.
