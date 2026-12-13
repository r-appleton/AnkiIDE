# Common blocks

Common blocks can be any arbitrary text, including Anki markup.

Common blocks are stored in a single directory, specified in the [settings](settings.html) - all files within that
directory are assumed to contain common blocks.

## Markers

Anki IDE uses start and end markers within the card template to indicate where the common block should be.
Everything between these markers is managed by Anki IDE, and should not be edited.

The markers used by Anki IDE are:

> `<!-- BASENAME_START -->`
> for the start marker
>
>`<!-- BASENAME_END -->`
> for the end marker
>
> where `BASENAME` is the filename of the file containing the common block definition, with the '.'
> replaced by an underscore.

So in a card template there could be:
>     <!-- COMMON_JS_START -->
>     (contents of the file 'common.js' managed by Anki IDE)
>     <!-- COMMON_JS_END -->

Note that Anki IDE encloses the contents of javascript files (those with a 'js' file extension) in a `<script>` tag.
