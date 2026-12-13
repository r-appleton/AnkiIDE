# Editors

Editors are used to edit card templates or file contents (HTML, stylesheets or scripts).

![editor features](assets/editor-features.png)

Editors include the following features:

- line numbering
- current line highlighting
- automatic closing of brackets `(`, `[`, `{` and HTML elements
- smart indenting of new lines
> When starting a new line within an a pair of brackets, or HTML opening and closing tags the new line will be
> indented an additional amount (default is 4 spaces). The indent amount can be changed using the *Indent size*
> [setting](settings.html).
- syntax highlighting
> Syntax highlighting adapts according to the type of content shown in the editor (HTML, stylesheets or scripts). The
> highlighting colour scheme can be changed using the *Syntax highlighter style* [setting](settings.html), or can be
> turned off completly using the *Use syntax highlighting?* [setting](settings.html).
- hover tips
> Hover tips show basic information about keywords, variables, etc with (where applicable) a clickable reference to
> more detailed information.
- code collapsing
> The ▾ or ▸ arrows next to the line number are used to hide or show the contents of HTML, css and javascript
> elements. When showing Anki card templates or parameterised code collapsing includes common blocks.
- code auto completion
> When editing Anki card templates or parameterised card templates auto completion will also suggest a list of Anki
> field names when inside of an Anki field specification `{{…}}` - this list includes Anki special fields, field
> prefixes (eg. `type:`) and field conditions (`#`, `^`, `/`)
>
> ![editor Anki field completion](assets/editor-field-completion.png)
>
> Likewise when editing parameterised card templates a list of available parameters is displayed when inside of a
> parameter specification `${…}` or parameter mapping specification `$${…}`.

There are [settings](settings.html) to enable or disable each feature.

When viewing differences, rather than the content itself, editors are read only. Also editors are only displayed if
their content matches the current selection criteria.

*The implementation of line numbering, code folding, hover tips and auto complete all depend on a local LSP server,
which can make startup slower. The LSP server is only started when one or more of these features is enabled.*
