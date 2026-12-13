# Parameterised Templates Screen

The **Parameterised Templates** screen provides a means to manage [parameterised templates](parameterised.html), ie.
manage Anki multiple card templates using a single template definition and template parameters.

As well as the common [screen](screens.html) functions the following actions are available in this screen:

> |                     Button                      | Purpose                                                                                                                                                                       |
> |:-----------------------------------------------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
> |                *selection view*                 |                                                                                                                                                                               |
> |         ![new template](assets/new.png)         | Add a new parameterised template.                                                                                                                                             | 
> |      ![delete template](assets/delete.png)      | Delete a parameterised template.                                                                                                                                              | 
> | ![regenerate templates](assets/regenerate.png)  | Regenerate Anki card templates from the parameterised templates for a selected note type or a single parameterised template.                                                  | 
> |                 *content view*                  | *editor actions*                                                                                                                                                              |
> |    ![insert common block](assets/insert.png)    | Insert a common block.<br>The common block is inserted into the card template at the current cursor location, and with the same indent as the cursor.                         |
> |    ![delete common block](assets/delete.png)    | Remove a common block from the card.<br/>*Unless the 'Auto delete common block use?' setting is enabled a confirmation dialog is displayed and the common block highlighted.* |
> | ![highlight common block](assets/highlight.png) | Highlight the common block within the card<br>*The highlight colour can be changed via the 'Common blocks' colour setting.*                                                   |
> |                 *content view*                  | *tree actions*                                                                                                                                                                |
> |       ![add parameter](assets/param.png)        | Add a new parameter.                                                                                                                                                          | 
> |     ![delete parameter](assets/delete.png)      | Delete a parameter, including all of its child parameters.                                                                                                                    | 
> |                 *content view*                  | *table actions*                                                                                                                                                               |
> |        ![add variable](assets/param.png)        | Add a new variable.                                                                                                                                                           | 
> |      ![delete variable](assets/delete.png)      | Delete a variable.                                                                                                                                                            | 
> |                 *content view*                  |                                                                                                                                                                               |
> |   ![statistics button](assets/statistics.png)   | Display the number of note types, card templates and usage of common blocks within card templates.                                                                            |


## Parameters

Parameters are displayed in a tree:

![example parameter tree](assets/params.png)

The leftmost column shows the parameter value, as well as its level in the hierarchy. The middle column shows the
parameter's mapping value (if defined), and the righthand column shows the parameter name.

When adding a new parameter the name can only be defined if it is the first parameter at that level. This is because all
parameters at the same level of the tree must have the same name.

Parameter values can be changed by double clicking on a value in the parameter tree.

Note that when a parameter value is changed all values shown in the tree derived from the same parameter are also
updated with the new value.

## Variables

Variables are displayed in a table, showing their name and value:

![example variable table](assets/variables.png)

Variable values can be changed by double clicking, or typing, in a table cell.

Variables can be sorting by clicking on the column headers.