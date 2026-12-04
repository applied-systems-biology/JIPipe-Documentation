# Frequently asked questions

## I installed JIPipe via the ImageJ plugin manager and it doesn't start or is broken in other ways

JIPipe requires some other ImageJ update sites to function correctly. You can learn more about this by reading through the [manual installation guide](installation/manual-installation.md).

We also generally recommend to just use the [prepackaged JIPipe](installation/prepackaged-jipipe.md) versions, as they are already configured and tested.

## What is the JIPipe.tmp.dir directory?

JIPipe stores temporary files into this directory. You can delete it safely if no JIPipe project in the containing directory is currently open.

## Can I convert a JIPipe workflow into an ImageJ macro?

No, JIPipe has its own implementation of a workflow engine (the component that runs the pipeline) that does not involve ImageJ macros in any form. This way, we ensure that JIPipe is not limited by the design of the ImageJ macro language that was not made for visual pipelines. Additionally, we gain a lot of additional flexibility regarding data types (for example, ImageJ does not understand what a Cellpose model is).

## How do I use my own installation of Python/Conda/R?

You can override environments on a node, project, and application level.

!!! warning

    This will make the project harder to reproduce for other people. Please do not forget to provide appropriate instructions.

`Overriding on a node level`

:   To for example make a node use a custom Python version, select the node, and enable the **Override Python environment** parameter. Click the **Configure...** button and select one of the provided options.

`Overriding on a project level`

:   To change the Python environment for a whole project, click the **Info &amp; Settings** button at the top right of the window and go to the **Settings** tab on the right-hand side. Go to the **Plugins → Python integration** page and click the **Configure...** button at the **Project default environment** item. Select one of the provided options.

`Overriding on an application level`

:   !!! note

        This will only affect new projects, unless the project's **Project default environment** item is turned off.

    Navigate to **Project → Application settings → Plugins → Python integration** and edit the default environment.

## JIPipe is available as plugin. Why do you provide installers/packages instead?

We experienced multiple times already that when ImageJ updates plugins/components, some functionality might break. This is avoided by providing a JIPipe installation as-is.

!!! tip

    You can still use the ImageJ updater to update/install plugins. Please note that when you distribute the pipeline, you should provide the whole ImageJ package to ensure that the reviewers/readers can still run your pipeline.

    As such a package is large, we recommend the usage of repositories like [Figshare](https://figshare.com/).

## I have many files to process. How can I make a loop?

You have two options:

1. If you have a small and self-contained set of nodes that should be looped, create a looped [group](features/group-nodes.md).
2. If you want to loop a section of your pipeline, setup [graph partitions](user-interface/graph-partitions.md).

## Can I make JIPipe run fully offline?

Yes, but you need to set up a local repository for the artifacts that may be required by the pipeline. You can find more information [here](user-interface/plugins-and-artifacts.md).

## Is JIPipe compatible with Java 21?

JIPipe should be compatible with Java 21 starting with version 5.0.0.

## Question not listed?

Please visit the [image.sc forum](https://forum.image.sc/). Here you can ask the community, including JIPipe users and developers for solutions.
