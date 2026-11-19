## Graph compartments

<a id="Graph-compartments"></a>

For larger projects that may involve hundreds of nodes, it becomes at some point essential to split the pipeline into smaller units, for example one for file handling, another for segmentation, and units for handling visualizations or generating statistics.

Graph compartments are JIPipe's main mode of visually separating the workflow into multiple units *without* splitting the pipeline from a functional standpoint. This means that nodes in two different compartments are technically still part of the same pipeline, but are organized via the user interface.

!!! tip

    If you want to split off parts of your pipeline into custom nodes, use [group nodes](../features/group-nodes.md).

!!! tip

    Compartments are different from [partitions](graph-partitions.md) that allow to tell JIPipe how to execute certain parts of the pipeline.

### Creating compartments

JIPipe always organizes pipelines into compartments. Just by default, there is only one ("Analysis") present that is opened immediately upon creating a new project. To create a new compartment, open the **Compartments** tab by either navigating to the tab (if present) or by clicking the **Compartments** button at the top-right of the window. ![Accessing the compartments editor](../assets/images/ui_compartments_editor_access.png){ loading=lazy } In the compartments editor, you can either drag the **Graph compartment** node into the pipeline or double-click the item, similar to how the [Add nodes](nodes/adding-nodes.md) panel behaves for workflow graphs.

<video controls preload="metadata" poster="../assets/images/video_ui_compartments_add.png" src="../assets/images/video_ui_compartments_add.mp4"></video>

The workflow represented by the compartment can be opened by double-clicking it.

!!! tip

    Compartments are represented by special nodes and have the same or similar operations to functional nodes. You can apply most of the principles behind the [workflow graph editor](pipeline-editor.md).

### Connecting compartments

By default, no data is passed between compartments. The data transfer is established by adding one or multiple outputs to the source compartment and connecting it to the **Input** slot of the target compartment.

Outputs are created similar to workflow-nodes by clicking the ![add](../assets/images/add.png){ loading=lazy } at the bottom of the compartment node.

![Adding compartment output](../assets/images/ui_compartments_add_output.png){ loading=lazy } The resulting output then can be connected to the input. ![Connected compartment](../assets/images/ui_compartments_connected_output.png){ loading=lazy } To determine which data should be passed to the other compartment, connect data to the newly created **Output** node that appeared in the source compartment. ![Connected inside the compartment](../assets/images/ui_compartments_connected_output_2.png){ loading=lazy } The output node is an **IO interface** node that passes data from the source to the target compartment. Here you then can connect it to the workflow. ![Connection in the target compartment](../assets/images/ui_compartments_connected_output_3.png){ loading=lazy }

### Executing compartments

Compartment nodes within the **Compartments** editor have a ![Run](../assets/images/run-play.png){ loading=lazy } button that is internally connected to the output IO interface nodes. The same applies to the **Results** panel of a compartment node.

This feature allows to run parts of the pipeline without navigating into the compartments, thus making your pipeline more user-friendly.

!!! note

    We recommend to also connect outputs for terminal compartments (e.g., visualizations or output files from exporter nodes).

<video controls preload="metadata" poster="../assets/images/video_ui_compartments_run.png" src="../assets/images/video_ui_compartments_run.mp4"></video>

### Compartment parameters

To ensure that users of your workflow are not required to navigate through your pipeline to change parameters, you can connect parameters from within your workflow to the compartment node.

To do this, select the compartment and navigate to **Parameters → Edit parameter references**.

![Parameter references button](../assets/images/ui_compartments_parameter_references.png){ loading=lazy } In the dialog you will first need to create a new group by clicking **Add → Add empty group**. You can set the group name and description and then will be able to add parameters into the group via **Add parameter reference ...**. Select the parameter of interest and confirm the selection. The parameter is now also available from within the compartment.

<video controls preload="metadata" poster="../assets/images/video_ui_compartments_parameter_references.png" src="../assets/images/video_ui_compartments_parameter_references.mp4"></video>
