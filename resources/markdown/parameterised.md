# Parameterised Card Templates

Parameterised card templates are a mechanism for creating and maintaining Anki multiple card templates using a single
template definition.

This is conderably easier than maintaining each card template separately using Anki, and ensures that no unintentional
differences between card templates are introduced.

To do this the Anki syntax is extended to allow for the use of parameters in the card template content.

## Parameters

Parameters are placeholders that are replaced by a value when generating the Anki card templates from the parameterised
card template.

Parameters can have child parameters. When generating the Anki card templates a separate template is generated for each
child value. Child parameters may have their own child parameters.

> As an example, a parameterised card template called `"${MOOD} ${TENSE} (${PERSON})"`, when *MOOD* has a value of
> `indicativo` with 2 child parameters called *TENSE* (with values of  `presente` or `futuro`) each of which has 2 child
> parameters called *PERSON* with values of (`yo` or `tú`), would generate the following Anki card templates:
>
> - `"indicativo presente (yo)"`
> - `"indicativo presente (tú)"`
> - `"indicativo futuro (yo)"`
> - `"indicativo futuro (tú)"`
>
> and if the parameterised card template content is:
>
> ```{{#${MOOD}, ${TENSE} (${PERSON})}}
> {{Spanish}}
> <p/>
> <div class="row ${MOOD} ${TENSE}">
>     ${PERSON} <input type="text" value="${TENSE}" disabled/>
> </div>
> {{/${MOOD}, ${TENSE} (${PERSON})}}
> ```
>
> the content of `indicativo presente (yo)` would be:
>
> ```{{#indicativo, presente (yo)}}
> {{Spanish}}
> <p/>
> <div class="row indicativo presente">
>     yo <input type="text" value="presente" disabled/>
> </div>
> {{/indicativo, presente (yo)}}
> ```

By default Anki IDE uses `${name}` as parameter placeholders, where `name` is the parameter name.

## Parameter mappings

In Anki IDE parameters can only be defined per template, not per side.

To permit parameters to be used in reverse cards an optional parameter mapping value can be provided.

Anki IDE replaces a placeholder of `$${name}` with the parameter mapping value.

> If a *PERSON* parameter is defined with a value of `yo`, and a mapping value of `I`, then `${PERSON}` would be
> replaced by `yo`, and `$${PERSON}` would be replaced by `I`.

## Variables

There may be situations where the final Anki card templates are basically the same, but differ in a way that is more
complex than simple parameter and parameter mapping substitution can manage.

To enable such templates to be parameterised Anki IDE provides variables, which can be defined for each parameterised
card template.

When generating the Anki card templates from the parameterised card template the parameters and parameter mappings are
replaced, and then any variables found are replaced.

This permits the variable name to be generated using parameters, which in turn provides for more complex substitutions
base on parameter values.

> If a *TENSE* parameter is defined with values of `present` and `future` then `$(ENGLISH-${TENSE})` would be
> replaced by the value of the 'ENGLISH-present' variable or 'ENGLISH-future' variable, depending on the parameter value
> used in the card generation.

Variable values can be any arbitary text, including HTML.

By default Anki IDE uses `%{name}` as variable placeholders, where `name` is the variable name.

## Common blocks

Common blocks may be used within parameterised card templates. When saving the parameterised card template only the
common block markers are saved - the common block content is removed first. The whole block content is reinserted when
generating the Anki card templates from the parameterised card template.

This ensures that generated Anki card templates always have the latest version of the common block.

## Notes

As a single parameterised card template generates multiple Anki card templates parameters **must** be used in the
parameterised card template name to ensure that each generate Anki card template has a unique name.

As parameters are defined per card template, and styling is defined for a note type, it is not possible to use
parameters or variables within styling.

Parameterised templates are managed using the  [Parameterised Templates](screen_parameterised.html) screen.

Parameter and variable start and end markers can be changed in the [settings](settings.html). Note that variable start
markers cannot be the same as parameter or parameter mapping start markers.
