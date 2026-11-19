## Group nodes

<a id="Group-nodes"></a>

Group nodes are a way to convert a set of nodes into a single node, thus making the algorithm easier to re-use and share. Groups can be also setup to repeat their contents per input (loop) for memory efficiency.

!!! note

    Groups are independent pipelines and thus do not have access to the project cache. This means that you cannot run nodes inside a group, but only the whole group at once. If you are looking for a way to visually organize your pipeline, please use [graph compartments](../user-interface/graph-compartments.md).

### Creating a group

You can create groups manually by adding the **Group** node into the pipeline: ![A new group node](../assets/images/features_group_empty.png){ loading=lazy } Alternatively, you can also select a set of nodes and group them via a context menu action.

To edit the contents of a group, **🖱 double-click** the node or open the [node parameters](../user-interface/nodes/editing-parameters.md) and click the **Edit graph** button.

This will open a dedicated pipeline editor that by default has only two nodes **Group input** and **Group output**. ![IO nodes](../assets/images/features_group_io.png){ loading=lazy } Use the **+** buttons to add the desired inputs and outputs to the interface nodes. The changes will be reflected in the group node: ![Configured slots](../assets/images/features_group_slots.png){ loading=lazy }

### Creating a loop

Groups can be configured to loop over their inputs, meaning if for example a group receives 10 image files, you can configure that the group's content is executed 10 times, once per image file.

!!! tip

    If you want to loop a section of your existing workflow (that is not in a group), you can use [graph partitions](../user-interface/graph-partitions.md).

To enable the loop feature, set the **Graph iteration mode** to **Loop (single data per slot)** or **Loop (multiple data per slot)**.

!!! note

    If you are unsure, set the mode to **Loop (single data per slot)**. You can read more about iteration modes in the [batch processing guide](../concepts/batch-processing.md).

![Loop configuration](../assets/images/features_group_looped.png){ loading=lazy }

### Continue on failure

Similar to [graph partitions](../user-interface/graph-partitions.md), group nodes support the "Continue on failure" feature that would ignore failed loop iterations and instead create a notification.
