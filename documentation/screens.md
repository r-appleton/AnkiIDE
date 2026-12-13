# Screens

The following screens are provided:

- [Card Templates](screen_templates.html) for editing card templates from the Anki collection
- [Parameterised Templates](screen_parameterised.html) for maintaining parameterised card templates
- [Common Blocks](screen_common_blocks.html) for maintaining reusable blocks of HTML and code
- [Stylesheets](screen_files.html) for maintaining CSS stylesheets from the Anki `collection.media` directory
- [Scripts](screen_files.html) for maintaining javascript scripts from the Anki `collection.media` directory
- [Changes](screen_changes.html) for reviewing all changes before saving them

All screens share a common layout pattern:

![general screen design](assets/screens.png)

The selection view on the left hand side shows a list of fields or card templates that can be selected. When an item is
selected its content is displayed on the right hand side in the content view. Note that editors are only visible in the
content view if their content is applicable with the current selections.

Above each selection area there is a toolbar, which contains some screen dependent actions, as well as a search area.
The content view toolbar also contains context dependent actions. There is also a toggle button to switch the content
view between showing all of the content or just the differences from the original version.

These toolbar actions are common across screens:

> |                      Button                       | Purpose                                                                                                                                                                                                        |
> |:-------------------------------------------------:|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
> |               *application toolbar*               |                                                                                                                                                                                                                |
> |      ![revert all button](assets/revert.png)      | Revert all changes, ie. discard all pending changes and revert to the original version.<br/>*It also reverts all additions or deletions of files or card templates.*                                           |
> |        ![save all button](assets/save.png)        | Save all pending changes to Anki and local files.<br>If changes are not saved they are lost when Anki IDE is closed.                                                                                           |
> |      ![settings button](assets/settings.png)      | Display dialog to change configuration [settings](settings.html)                                                                                                                                               |
> |         ![about button](assets/help.png)          | Display program and help information                                                                                                                                                                           |
> |                       <hr/>                       | <hr/>                                                                                                                                                                                                          |
> |                 *selection view*                  |                                                                                                                                                                                                                |
> |       ![search bar](assets/search_text.png)       | Search text. Entering text will filter the selection view for items that contain that text.                                                                                                                    |
> |       ![replace button](assets/replace.png)       | In all items shown in the selection view replace the search text with new text.                                                                                                                                |
> |   ![clear search text button](assets/clear.png)   | Clear search text, and display all selection view items.                                                                                                                                                       |
> |                       <hr/>                       | <hr/>                                                                                                                                                                                                          |
> |                  *content view*                   | *editor actions*                                                                                                                                                                                               |
> |           ![cut button](assets/cut.png)           | Cut selected text                                                                                                                                                                                              |
> |          ![copy button](assets/copy.png)          | Copy selected text                                                                                                                                                                                             |
> |         ![paste button](assets/paste.png)         | Paste text from system clipboard                                                                                                                                                                               |
> |          ![undo button](assets/undo.png)          | Undo last edit                                                                                                                                                                                                 |
> |          ![redo button](assets/redo.png)          | Redo edit                                                                                                                                                                                                      |
> |     ![highlight button](assets/highlight.png)     | Highlight all instances of specified text.                                                                                                                                                                     |
> |                       <hr/>                       | <hr/>                                                                                                                                                                                                          |
> |                  *content view*                   | *tree actions*                                                                                                                                                                                                 |
> | ![toggle expand button](assets/toggle_expand.png) | Toggle expansion of the selected tree item.                                                                                                                                                                    |
> |      ![expand all button](assets/expand.png)      | Expand all tree items.                                                                                                                                                                                         |
> |    ![collapse all button](assets/collapse.png)    | Collapse all tree items.                                                                                                                                                                                       |
> |                       <hr/>                       | <hr/>                                                                                                                                                                                                          |
> |                  *content view*                   |                                                                                                                                                                                                                |
> |      ![mode toggle switch](assets/mode.png)       | Toggle editor between showing the current text, or differences between the copy in Anki IDE and the version in Anki or source file. When showing differences all [editors](editors.html) are read-only.        |
> |        ![revert button](assets/revert.png)        | Reverts the editor content to the original version from Anki or source file, ie. discards all changes to this single card template or file.<br/>*It does not undo adding or deleting a file or card template.* |

