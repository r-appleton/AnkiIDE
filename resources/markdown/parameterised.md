# Parameterised Card Templates

Parameterised card templates are a mechanism for creating and maintaining Anki multiple card templates using a single
template definition.

This is conderably easier than maintaining each card template separately using Anki, and ensures that no unintentional
differences between card templates are introduced.

To do this the Anki syntax is extended to allow for the use of parameters in the card template content. When generating
the Anki card templates Anki IDE substitutes the parameter value in place of the parameter placeholder.

By default Anki IDE uses `${name}` as parameter placeholders, where `name` is the parameter name.

Parameters must also be used in the card template name to ensure that each generate Anki card template has a unique
name.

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

In Anki IDE parameters can only be defined per template, not per side. To permit parameters to be used in reverse cards
an optional parameter mapping value can be provided. Anki IDE replaces a placeholder of `$${name}` with the parameter
mapping value.

> If a *PERSON* parameter is defined with a value of `yo`, and a mapping value of `I`, then `${PERSON}` would be
> replaced by `yo`, and `$${PERSON}` would be replaced by `I`.

Common blocks may be used within parameterised card templates. When saving the parameterised card template only the
common block markers are saved - the common block content is removed first. The whole block content is reinserted when
generating the Anki card templates from the parameterised card template. (This ensures that generated Anki card
templates always have the latest version of the common block).

Parameterised templates are managed using the  [Parameterised Templates](screen_parameterised.html) screen.

The parameter start and end markers can be changed in the [settings](settings.html).