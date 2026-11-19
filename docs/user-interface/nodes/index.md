### Nodes

<a id="Nodes"></a>

!!! tip

    We highly recommend to learn about the basic principles behind [visual programming](../../concepts/visual-programming.md) if you are not yet familiar with that concept.

!!! tip

    Graph annotation nodes do not follow the basic structure that will be presented here, as they are only used for visual guidance.

JIPipe allows you to combine processing steps into a pipeline by drawing a flow chart. Processing steps are represented as *nodes* that all follow a basic structure.

![Basic node](../../assets/images/ui_node_structure.png){ loading=lazy }

`➊ Input slots`

:   All incoming data is received from the top via input slots. The number of input slots may vary depending on the node type and for some nodes can be even modified. Each slot features a name and a representative icon of the supported data type (e.g., images, ROI).

`➋ Handle`

:   At the center of each node, there is a (usually colored) handle that contains a button to execute the node (if supported), the representative icon of the node, and the name of the node.

    !!! tip

        The color depends on the category of the node. You can find more information about this [here](adding-nodes.md).

`➌ Output slots`

:   All data produced by the node are placed in its output slots. Similar to the set of input slots, the number of outputs varies depending on the node. Each slot features a name and a representative icon of the supported data type (e.g., images, ROI).

    !!! note

        There are also some nodes that synchronize the inputs and outputs. One example is the **IO interface** node.

#### Selecting and moving nodes

Nodes can be selected with a ++"🖱 left click"++ or by ++"🖱 dragging"++ a selection rectangle around them. You can also hold ++"Shift"++ and click/drag to add or remove nodes from the selection.

<video controls preload="metadata" poster="../../assets/images/video_ui_selecting_nodes.png" src="../../assets/images/video_ui_selecting_nodes.mp4"></video>

Nodes can be moved by ++"🖱 dragging"++ them by the *colored* (central) area or by selecting them with a ++"🖱 left click"++ and moving them with the arrow keys ++"←"++++"↑"++ ++"→"++++"↓"++.

<video controls preload="metadata" poster="../../assets/images/video_ui_moving_nodes.png" src="../../assets/images/video_ui_moving_nodes.mp4"></video>

#### Connecting and disconnecting nodes

To create a workflow, you need to connect nodes via their input and output slots. JIPipe supports simple (chain) connections, the formation of branches to process data with multiple paths, and due to JIPipe's [unique way of batch processing](../../concepts/batch-processing.md) also the merging of multiple data sources. ![Example of connection types](../../assets/images/ui_node_connection_types.png){ loading=lazy } There are multiple ways to create and delete connections between nodes:

`Using your mouse`

:   Node inputs/outputs can be connected by ++"🖱 dragging"++ a line between the input and output. It does not matter if the connection is started from the output or the input.

    <video controls preload="metadata" poster="../../assets/images/video_ui_connect_disconnect_nodes.png" src="../../assets/images/video_ui_connect_disconnect_nodes.mp4"></video>

`Using the context menu`

:   If nodes are further away, you can also use the slot's context menu that can be opened by clicking ![Slot context icon](../../assets/images/configure.png){ loading=lazy } or ++"🖱 right-click"++. Here you can create new connections, manage existing connections, and also quickly remove all connections at once.

    <video controls preload="metadata" poster="../../assets/images/video_ui_connect_disconnect_context_menu.png" src="../../assets/images/video_ui_connect_disconnect_context_menu.mp4"></video>

`Using the node finder`

:   You can also use the **Find matching node** function to create connections between existing nodes or even automatically insert new nodes. The function can be accessed from within the slot's context menu or by ++"🖱 double-clicking the slot"++.

    <video controls preload="metadata" poster="../../assets/images/video_ui_connect_algorithm_finder_existing.png" src="../../assets/images/video_ui_connect_algorithm_finder_existing.mp4"></video>

#### Rewiring connections

If you want to move all connections from one input/output to another input/output, you can use the **Rewire** tool that can be accessed via ![Icon](../../assets/images/editpath.png){ loading=lazy } or by pressing ++"F3"++.

This tool "grabs" all connections from an input or output and moves the connections to another input/output, similar to if you unplug a power plug and put it into another socket.

!!! note

    Please ensure that you do not plug a node into itself or create a loop. The tool will fail with an error message.

!!! tip

    A less interactive, but more fine-grained version of the tool can be found in **Slot context menu → Manage existing connections ... → Rewire to different input/output ...**.

<video controls preload="metadata" poster="../../assets/images/video_ui_graph_editor_tool_rewire.png" src="../../assets/images/video_ui_graph_editor_tool_rewire.mp4"></video>
