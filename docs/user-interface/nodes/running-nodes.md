### Running nodes

<a id="Running-nodes"></a>

!!! note

    If you want to follow along without creating a project from scratch, you can download an [example project](../../assets/resources/blobs-example-single.zip) . Just extract the *.zip file and open the blobs-example.jip in JIPipe.

!!! note

    This article is about running a single node. If you want to run the whole project, you can find a guide [here](../running-projects.md).

Each runnable node has a ![Play](../../assets/images/run-play.png){ loading=lazy } button that opens a menu with various commands to execute the pipeline up to the specified node. This is useful if you want to only run specific parts of your workflow, for example to export specific results or to evaluate an intermediate step. ![Menu displayed on running a node](../../assets/images/ui_run_nodes_context_menu.png){ loading=lazy }

!!! tip

    Output slots with a ![Database icon](../../assets/images/database.png){ loading=lazy } indicator show that results are stored in the [memory cache](../../concepts/memory-management.md).

`Update cache`

:   (Commonly used) Executes the workflow up until the selected node and stores *only* the results of the selected node to a [memory cache](../../concepts/memory-management.md). After running this command, you will be able to [browse the results](results-browser.md). ![Update cache](../../assets/images/ui_run_nodes_update_cache.png){ loading=lazy }

`Cache intermediate results`

:   (Commonly used) Executes the workflow up until the selected node and stores the results of the selected node *and* its predecessors to a [memory cache](../../concepts/memory-management.md). After running this command, you will be able to [browse the results](results-browser.md). ![Cache intermediate results](../../assets/images/ui_run_nodes_cache_intermediate_results.png){ loading=lazy }

`Update predecessor cache`

:   Executes the workflow up until the *predecessors* of the selected node and store their results into a [memory cache](../../concepts/memory-management.md). The selected node is not executed. After running this command, you will be able to [browse the results of the predecessors](results-browser.md). ![Update predecessor cache](../../assets/images/ui_run_nodes_cache_predecessors.png){ loading=lazy }

`Run & show results`

:   Same as **Update cache**, but stores the results to the hard drive. Use this if you expect very large results.

`Show intermediate results`

:   Same as **Cache intermediate results**, but stores the results to the hard drive. Use this if you expect very large results.

`Clear cache`

:   Clear results stored in the [memory cache](../../concepts/memory-management.md) for this node.
