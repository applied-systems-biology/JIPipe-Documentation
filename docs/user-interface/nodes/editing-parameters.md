### Editing parameters

<a id="Editing-parameters"></a>

All parameters relevant to a node are displayed in the **Parameters** tab that can be accessed by selecting exactly one node. By default, it can be found on the right-hand side of the interface. ![Screenshot](../../assets/images/ui_sidebar_parameters_annotated.png){ loading=lazy }

`➊ Search bar`

:   Here you can search for parameters.

`➋ Advanced parameter options`

:   At the right-hand side of the search bar you can find more advanced parameter options, including [adaptive](adaptive-parameters.md) and [external](external-parameters.md) parameter modes.

    For certain nodes, you will also find a ![Icon](../../assets/images/quickopen.png){ loading=lazy } **Quick action** button that contains a variety of useful node-related tools.

`➌ Categories`

:   Depending on the node type, there can be a very large number of parameters. To make the navigation easier, parameters are grouped into categories.

    Each category has an **Info** button that will display the documentation of the category and all its parameters.

    You can also hide a category by clicking the **Hide content** button.

`❹ Parameter list`

:   Parameters are listed below the category. Use the provided controls to change the parameter. To open the documentation of the parameter, click the ![Help](../../assets/images/help.png){ loading=lazy } button next to the parameter.

    Next to the ![Help](../../assets/images/help.png){ loading=lazy } button, you can find a ![Menu](../../assets/images/caret-down.png){ loading=lazy } menu button that offers a variety of commands related to the parameter, including copy/paste, resetting the parameter to the default value, and making the parameter [adaptive](#chapter_adaptive_parameters).

#### Adaptive parameters { #chapter_adaptive_parameters }

Adaptive parameters allow to dynamically calculate the parameter values using an [expression](../../concepts/expressions.md) , even if the parameter itself is not expression-based. The feature is for example useful, if you want to set the radius of a median filter based on a precalculated value stored within [annotations](../../concepts/annotations.md).

You can learn more about adaptive parameters [here](adaptive-parameters.md).

#### External parameters { #chapter_external_parameters }

External parameters are used if you want to run a node for multiple parameter sets. For example, you want to run a **Median filter 2D** with radii 3, 5, 7, and 12 without creating four copies of the node. As the feature was designed to handle parameter *set* , you even make more advanced arrangements of multiple parameter combinations to be tested.

You can learn more about external parameters [here](external-parameters.md).
