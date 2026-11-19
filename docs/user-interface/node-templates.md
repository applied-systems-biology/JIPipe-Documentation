## Node templates

<a id="Node-templates"></a>

The node templates feature allows you to build a collection of custom nodes or pipelines that can be easily shared with other people.

!!! tip

    If you just want to share one or multiple nodes without the node templates feature, copy the nodes and paste the text into a text file, E-mail, or chat. JIPipe uses a text-based format to store information about pipelines and nodes.

!!! tip

    If you want to just remember a commonly used node, you can pin them via the [add nodes panel](nodes/adding-nodes.md) by right-clicking them and selecting the **Pin** option.

The default location of the **Templates** panel is at the bottom left of the window. ![The node templates panel](../assets/images/ui_node_templates_panel.png){ loading=lazy }

### Creating templates

You can create a template from any selection of nodes (single or multiple). If you have multiple nodes, the template will remember the connections between them.

1. Select the nodes that should be converted into a template ![Selected nodes](../assets/images/ui_node_templates_create_selection.png){ loading=lazy }
2. Right-click a node and select the **Create node template** operation. Alternatively, you can also find the ![icon](../assets/images/star.png){ loading=lazy } button in the [editing toolbar](pipeline-editor.md). ![Create template option](../assets/images/ui_node_templates_create_action.png){ loading=lazy }
3. You will be asked where the template should be stored. Choose **Globally** if you want to re-use the template in other projects or **Inside project** if the template should be only available within the project, for example for students. ![Storage location dialog](../assets/images/ui_node_templates_create_storage_location.png){ loading=lazy }  
    !!! tip

        You can later copy templates between global and project storage.
4. A dialog will appear where you can customize the template. Here you can also set the name. ![Node template editor](../assets/images/ui_node_templates_create_edit.png){ loading=lazy }  
    !!! tip

        You can open the same dialog later on and change settings.
5. Click **OK** and the node template will be created.

### Using node templates

You can instantiate node templates by either dragging them into the pipeline, or by double-clicking them. Additionally, there is an **Insert** operation when right-clicking a template.

<video controls preload="metadata" poster="../assets/images/video_ui_node_templates_add.png" src="../assets/images/video_ui_node_templates_add.mp4"></video>

### Exporting/importing templates

To export templates, select them in the list, right-click them and select the **Export** option. The saved file in text JSON format can be shared with other people.

To import templates, right-click the node template panel and select **Import from file**. After confirming where the templates should be stored, they will be imported into the project/your JIPipe profile.

### Copy templates between project/global storage

If you want to copy a template into another storage, right-click the template(s) and either select **Copy to project** or **Copy to global storage**.
