## Graph partitions

<a id="Graph-partitions"></a>

JIPipe allows to *partition* the workflow into units that are executed one-after-the other. The feature should not be mixed up with [graph compartments](graph-compartments.md) that instead separate the pipeline *visually*

!!! tip

    Partitions are tracked across [compartments](graph-compartments.md). Just ensure that the output node(s) are assigned to the correct partition.

The functionality behind partitions can be explained easier by an example:

Assuming there is a pipeline that has to process hundreds or thousands of images, JIPipe's default behaviour of executing all [iteration steps](../concepts/batch-processing.md) of a node in one go before continuing with the next operation. This would require that all the images would be stored in memory, thus likely crashing the workflow.

Partitions allow the creation of *loops* by functionally splitting a pipeline into parts that are executed in a standard way and parts that are repeated per iteration step.

![Concept behind partitions](../assets/images/ui_graph_partitions_concept.png){ loading=lazy } In the example above we have four partitions:

1. One containing all operations related to handling files,
2. Another partition that is repeated *per file*,
3. A partition that receives all data from the looped partition and is not looped anymore,
4. and finally a partition that receives all generated statistics and processes them.

As you can see, only the "Default" partition is set to loop.

When JIPipe runs a workflow with multiple partitions, it splits the pipeline by the partition *borders*, meaning that you can re-use partitions. Then the software will determine the order of the partitions based on inter-dependence and execute the *partitions* in the correct order.

In the provided example, JIPipe would first execute all nodes in "File system", then proceed to loop over "Default", and pass *all* the collected results to the visualization and statistics nodes.

### Assigning partitions

To assign nodes to a different partition, right-click a node or selection and choose an option in the **Move to partition ...** menu. ![Assigning graph partitions](../assets/images/ui_graph_partitions_assign.png){ loading=lazy }

!!! note

    JIPipe provides a variety of pre-made partitions that can be assigned. You do not have to in any form adhere to those presets. Feel free to add more partition types or (not) use pre-made partitions as you see fit.

### Creating loops

!!! tip

    If you have a relatively small and self-contained set of nodes, you can also create a looped [group](../features/group-nodes.md).

To create a looped partition, assign a set of connected nodes to the partition that should be looped.

!!! tip

    As it is quite common that the majority of the workload involves memory-intensive image processing, we recommend to use the "Default" partition that is always assigned to newly created nodes as a looped partition.

The partition then needs to be configured to operate as a loop by right-clicking a node assigned to the looped partition and selecting the **Edit partition** button. ![Editing partitions](../assets/images/ui_graph_partitions_edit.png){ loading=lazy } This will open a dialog where the **Iteration mode** can be set from **Passthrough** to **Loop (single data per slot)** or **Loop (multiple data per slot)**.

!!! note

    If you are unsure, set the mode to **Loop (single data per slot)**. You can read more about iteration modes in the [batch processing guide](../concepts/batch-processing.md).

!!! tip

    We highly recommend to enable the option **Disable iteration in 'Update cache'**, while you are still developing your pipeline. In this case, the loop will only apply if you run the whole pipeline with the **Run** option (top-right of the JIPipe window). If you use **Update cache** or related operations, no looping will be applied. This is useful, as looped partitions cannot "continue" from cached data.

#### Recommended structure

Due to the data-oriented workflow of JIPipe, loops can be tricky to set up in more complex scenarios that would yield unexpected results. Additionally, as of now, there is not yet an [input manager](nodes/input-manager.md) available for debugging looped graph partitions. We *highly recommend* to structure the pipeline using **Check iteration steps** nodes that would act as *single entry point* into a looped partition.

For **Loop (single data per slot)** partitions, add a **Check iteration steps (one data per slot)** before all data that is passed into the loop and ensure that this interface is the only entry point. Then you can use the [input manager](nodes/input-manager.md) of that node to check the iteration steps. Also, please do not forget to *assign the interface to the previous partition*.

![Example of using an interface for looped partitions](../assets/images/ui_graph_partitions_loop_interface_example.png){ loading=lazy }

### Continue on failure

Partitions can be used to mark sections of the JIPipe workflow as "failable", meaning that the pipeline will continue to run even if the section or a loop iteration failed. JIPipe will generate notifications in the user interface and log and can be setup to store the inputs of the failed section for later analysis.

!!! tip

    Since JIPipe 4.2.0: We recommend to enable the option that disabled the feature for **Update cache** and related operations, as the "Continue on failure" feature might mask issues with the pipeline.
