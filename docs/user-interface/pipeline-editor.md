## Pipeline editor

<a id="Pipeline-editor"></a>

![Pipeline editor](../assets/images/ui_pipeline_editor.png){ loading=lazy }

The pipeline/workflow editor is the central component of JIPipe, as it allows you to determine the processing steps and their order. The user interface can be divided in three main regions:

`➊ Workflow`

:   The (by default) empty white region is the space where you build a flow graph of the processing steps that should be applied.

`➋ Sidebars`

:   To the left and to the right are panels that can be opened and closed by clicking the associated button at the left/right side. The panels contain a variety of tools that are helpful in the process of creation and execution of workflows, as well as the review of results.

`➌ Editing tools`

:   Directly above the pipeline is a toolbar that contains a variety of editing-related tools, including:

    - Tools for only moving processing steps or directly modifying connections
    - Creation of text boxes and other annotations that help in the organization of pipelines
    - Common operations related to the current selection of nodes
    - Other tools like undo/redo, creation of screenshots, and zooming in and out

!!! tip

    If you need a quick reminder on how to begin with the creation of pipelines, go to the **Quick help** panel, which will briefly guide you through the basics.

### Workflow

The workflow contains [nodes](nodes/index.md) that are connected into a pipeline. ![Small pipeline](../assets/images/example_small_pipeline_1.png){ loading=lazy }

!!! note

    You will need to add nodes into the pipeline yourself. You can learn more about the [**Add nodes** panel](nodes/adding-nodes.md) below.

#### Navigation

`Moving the view`

:   For larger pipelines you can use the **scroll bars** or the [**Overview map**](#ui_sidebar_overview_map) to move the view to a different section.

    Alternatively, you can also ++"🖱 drag the view with the middle mouse button"++ . As the available space is (theoretically) infinite, JIPipe will automatically enlarge the canvas based on your inputs.

    <video controls preload="metadata" poster="../assets/images/video_ui_move_view.png" src="../assets/images/video_ui_move_view.mp4"></video>

`Resetting the view`

:   If you accidentally got lost while navigating, you can click ![Icon](../assets/images/zoom-original.png){ loading=lazy } or press ++"F12"++ to reset the view back to where the nodes are located.

    <video controls preload="metadata" poster="../assets/images/video_ui_reset_view.png" src="../assets/images/video_ui_reset_view.mp4"></video>

`Zooming`

:   You can zoom into/out of the pipeline by ...

    - Holding ++"Ctrl"++ and ++"🖱 moving the mouse wheels"++ ,
    - Pressing ++"Ctrl"+"Numpad\+"++ (zoom in), ++"Ctrl"+"Numpad-"++ (zoom out), or ++"Ctrl"+"Numpad0"++ (reset zoom to 100%),
    - or by using the zoom control ![Zoom controls](../assets/images/ui_toolbar_zoom.png){ loading=lazy }

    <video controls preload="metadata" poster="../assets/images/video_ui_zoom.png" src="../assets/images/video_ui_zoom.mp4"></video>

#### Node editing

<a id="node_editing_deflist"></a>

`Moving nodes`

:   Nodes can be moved by ++"🖱 dragging"++ them by the *colored* (central) area or by selecting them with a ++"🖱 left click"++ and moving them with the arrow keys ++"←"++ ++"↑"++ ++"→"++ ++"↓"++ .

    <video controls preload="metadata" poster="../assets/images/video_ui_moving_nodes.png" src="../assets/images/video_ui_moving_nodes.mp4"></video>

`Selecting nodes`

:   Nodes can be selected with a ++"🖱 left click"++ or by ++"🖱 dragging"++ a selection rectangle around them. You can also hold ++"Shift"++ and click/drag to add or remove nodes from the selection.

    <video controls preload="metadata" poster="../assets/images/video_ui_selecting_nodes.png" src="../assets/images/video_ui_selecting_nodes.mp4"></video>

`Connecting nodes`

:   Node inputs/outputs can be connected by ++"🖱 dragging"++ a line between the input and output. It does not matter if the connection is started from the output or the input. We recommend to read more about this in the [more comprehensive article](nodes/index.md).

    <video controls preload="metadata" poster="../assets/images/video_ui_connecting_nodes.png" src="../assets/images/video_ui_connecting_nodes.mp4"></video>

`Disconnecting nodes`

:   Node inputs/outputs can be disconnected by ++"🖱 dragging"++ the connection between two already connected nodes *again* . We recommend to read more about this in the [more comprehensive article](nodes/index.md).

    <video controls preload="metadata" poster="../assets/images/video_ui_disconnecting_nodes.png" src="../assets/images/video_ui_disconnecting_nodes.mp4"></video>

### Sidebars { #chapter_sidebar }

The following overview will briefly explain the purpose of each side panel. Please note that panels marked with an * are not always shown.

=== "Overview map"

    <a id="ui_sidebar_overview_map"></a>

    The map panel displays an overview of the whole pipeline. Nodes (processing steps) are shown as colored rectangles containing the node's representative icon. If a node is selected, it is highlighted with a thick outline.

    The blue region represents the currently displayed area. You can move it around by ++"🖱 Dragging it while holding the left mouse button"++ .

    ![Screenshot](../assets/images/ui_sidebar_overview_map.png){ loading=lazy }

=== "Add nodes"

    This panel is the main mode of adding new processing steps (nodes) into the workflow. It is structured into a search bar, a list of category filters, and the list of nodes that match the search/filters.

    Nodes can be added into the workflow by either ++"🖱 dragging them out of the list into the workflow"++ , by ++"🖱 double-clicking them"++ , or by pressing ++"Enter"++ when an item is highlighted in green.

    To learn more about the **Add nodes** panel, please take a look at our [more comprehensive documentation](nodes/adding-nodes.md).

    ![Screenshot](../assets/images/ui_sidebar_add_nodes.png){ loading=lazy }

=== "Templates"

    Contains a customizable list of re-usable pipeline parts to speed up the creation of workflows. Please visit the [node templates](node-templates.md) page to learn more about this feature.

    ![Screenshot](../assets/images/ui_sidebar_templates.png){ loading=lazy }

=== "History"

    Tracks the list of editing operations that were applied. This panel is directly connected to the undo ++"Ctrl"+"Z"++ and redo ++"Ctrl"+"Shift"+"Z"++ features that allow you to undo mistakes while editing the workflow.

    ![Screenshot](../assets/images/ui_sidebar_history.png){ loading=lazy }

=== "Quick guide"

    This panel is shown at the first start of JIPipe and briefly explains how to do basic operations. The **Start adding nodes** button will open the **Add nodes** panel.

    ![Screenshot](../assets/images/ui_sidebar_quick_guide.png){ loading=lazy }

=== "Parameters*"

    *Only shown if exactly one node is selected.*

    All parameters/settings of the selected node are displayed in the **Parameters** panel. Use it to review and modify the behavior of the selected node.

    To learn more about how to edit parameters and advanced features of the panel, please take a look at our [more comprehensive documentation](nodes/editing-parameters.md).

    ![Screenshot](../assets/images/ui_sidebar_parameters.png){ loading=lazy }

=== "Slots*"

    *Only shown if exactly one node is selected.*

    The **Slots** panel contains a list of all inputs and outputs of a [node](nodes/index.md). The panel also allows to edit and reorder slots.

    To learn more about how to control the inputs and outputs of a node, please take a look at our [more comprehensive documentation](nodes/index.md).

    ![Screenshot](../assets/images/ui_sidebar_slots.png){ loading=lazy }

=== "Inputs*"

    *Only shown if exactly one node that supports input management is selected.*

    The **Inputs** panel allows to review and control the behavior of JIPipe's [batch processing](../concepts/batch-processing.md) system. It showcases which data is processed together in an *iteration step* , making the feature a powerful tool to debug issues or achieve advanced data processing.

    !!! note

        We highly recommend to [learn about JIPipe's way of batch processing](../concepts/batch-processing.md) and the [input manager](nodes/input-manager.md) feature.

    ![Screenshot](../assets/images/ui_sidebar_inputs.png){ loading=lazy }

=== "Results*"

    *Only shown if exactly one node that produces results is selected.*

    Results that are generated by the node via an **Update cache** / **Cache intermediate results** [run](nodes/running-nodes.md) can be accessed via the **Results** panel.

    To learn more about how to generate and browse results, please take a look at our [more comprehensive documentation](nodes/running-nodes.md).

    ![Screenshot](../assets/images/ui_sidebar_results.png){ loading=lazy }

=== "Documentation*"

    *Only shown if exactly one node is selected. May also be opened by other actions.*

    Displays the documentation of the currently selected node (or other supported item).

    ![Screenshot](../assets/images/ui_sidebar_documentation.png){ loading=lazy }

=== "Errors"

    Displays the latest error messages if any were produced.

    ![Screenshot](../assets/images/ui_sidebar_errors.png){ loading=lazy }

=== "Log"

    If a process is running, displays the current status of the operation.

    ![Screenshot](../assets/images/ui_sidebar_log.png){ loading=lazy }

### Editing tools

![Annotated toolbar](../assets/images/ui_toolbar_annotated.png){ loading=lazy }

The toolbar displayed above the pipeline editor contains the following commands:

#### ❶ Node tools

The first tool category involves operations that are related to moving and connecting nodes.

`Default tool`

:   ![Icon](../assets/images/selection.png){ loading=lazy } or ++"Esc"++ or ++"🖱 Right-click"++

    The default tool that allows you to edit nodes and connections

    <video controls preload="metadata" poster="../assets/images/video_ui_graph_editor_tool_default.png" src="../assets/images/video_ui_graph_editor_tool_default.mp4"></video>

`Move tool`

:   ![Icon](../assets/images/transform-move.png){ loading=lazy } or ++"F1"++

    Tool that only allows you to move nodes. You will not be able to accidentally modify connections.

    <video controls preload="metadata" poster="../assets/images/video_ui_graph_editor_tool_move.png" src="../assets/images/video_ui_graph_editor_tool_move.mp4"></video>

`Connection editor tool`

:   ![Icon](../assets/images/lines-connector.png){ loading=lazy } or ++"F2"++

    Tool that only allows you to add/remove connections. You will not be able to accidentally move nodes.

    <video controls preload="metadata" poster="../assets/images/video_ui_graph_editor_tool_connect.png" src="../assets/images/video_ui_graph_editor_tool_connect.mp4"></video>

`Rewire tool`

:   ![Icon](../assets/images/editpath.png){ loading=lazy } or ++"F3"++

    "Grabs" all connections from an input or output and moves the connections to another input/output, similar to if you unplug a power plug and put it into another socket.

    !!! note

        Please ensure that you do not plug a node into itself or create a loop. The tool will fail with an error message.

    <video controls preload="metadata" poster="../assets/images/video_ui_graph_editor_tool_rewire.png" src="../assets/images/video_ui_graph_editor_tool_rewire.mp4"></video>

#### ❷ Graph annotation tools

The second category involves tools for creating graph annotations (e.g. text boxes) that are useful for annotating the pipeline.

!!! tip

    Graph annotations are also just (specialized) nodes, meaning that you can edit, copy, and paste them however you wish. You can also create [node templates](node-templates.md). All graph annotations can be further customized via the [parameter editor](nodes/editing-parameters.md).

`Text box`

:   ![Icon](../assets/images/insert-text-frame.png){ loading=lazy } or ++"F4"++

    ++"🖱 Drag"++ an area with your mouse and insert a text message to create a text box.

    ![Example](../assets/images/graph_annotation_text_box.png){ loading=lazy }

`Group box`

:   ![Icon](../assets/images/object-group.png){ loading=lazy } or ++"F5"++

    ++"🖱 Drag"++ an area with your mouse and insert a text message to create a text box that has a white background and where the text is located at the top left.

    ![Example](../assets/images/graph_annotation_group_box.png){ loading=lazy }

`Arrow`

:   ![Icon](../assets/images/draw-arrow.png){ loading=lazy } or ++"F5"++

    ++"🖱 Drag"++ to create an arrow.

    ![Example](../assets/images/graph_annotation_arrow.png){ loading=lazy }

`Image`

:   ![Icon](../assets/images/insert-image.png){ loading=lazy } or ++"F6"++

    ++"🖱 Drag"++ an area with your mouse and provide an image file (PNG/BMP/JPG) to insert it into the pipeline.

    !!! note

        The image may be compressed to reduce the performance impact. Generally we recommend to limit the amount of inserted images, as those increase the size of the project file considerably and may impact the performance.

    ![Example](../assets/images/graph_annotation_image.png){ loading=lazy }

#### ❸ Context-based commands

After the graph annotation tools, the toolbar displays actions that are based on the current selection of nodes. This means that none are displayed if you did not select a node.

#### ❹ Additional commands

Finally, the toolbar contains a variety of additional useful commands.

`Center view to nodes`

:   ![Icon](../assets/images/zoom-original.png){ loading=lazy } or ++"F12"++

    Resets the zoom and centers the view back to your nodes. This function will also remove large empty spaces around the bounds of all your nodes.

`Undo`

:   ![Icon](../assets/images/edit-undo.png){ loading=lazy } or ++"Ctrl"+"Z"++

    Reverts the last change made to the pipeline. Can be executed multiple times (up to 50 by default).

`Redo`

:   ![Icon](../assets/images/edit-redo.png){ loading=lazy } or ++"Ctrl"+"Shift"+"Z"++

    Restores a change that was undone by **Undo** .

`Layout menu`

:   ![Icon](../assets/images/sidebar.png){ loading=lazy }

    Opens a menu with a variety of layout (pipeline and UI) options.

`Snapshot menu`

:   ![Icon](../assets/images/camera.png){ loading=lazy }

    Opens a menu with operations that allow you to create screenshots of the graph and export them to PNG/SVG/Clipboard.

`Zoom controls`

:   ![Icon](../assets/images/ui_toolbar_zoom.png){ loading=lazy } or ++"Ctrl"+"Numpad\+"++ or ++"Ctrl"+"Numpad-"++ or ++"Ctrl"+"Numpad0"++ or ++"Ctrl"+"🖱 Mouse wheel up/down"++

    Allows to zoom into/out of the pipeline. You can also use the mouse wheel and keyboard shortcuts to modify the zoom.
