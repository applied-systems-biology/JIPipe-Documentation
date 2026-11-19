## Visual programming

<a id="Visual-programming"></a>

JIPipe is a *visual programming language*, meaning that it allows you to program your advanced own image/data analysis workflows, but without involving any (or only minimal in certain cases) writing of text-based scripts. The main goal is to allow everyone to create *reproducible* workflows, even if they are not a programmer.

### From ImageJ to visual flow charts

JIPipe is based on the popular image analysis tool [ImageJ](https://fiji.sc/) and inherits a large variety of its functions from this software and related plugins.

ImageJ is a very user-friendly <abbr title="GUI">GUI</abbr> that gives users access to image processing via menus.

![Screenshot of ImageJ](../assets/images/concepts_imagej.png){ loading=lazy }

For example, to count particles in an image, one would apply the following operations:

![Example image](../assets/images/concepts_blobs_3.png){ loading=lazy }

1. **File → Open** and select the image, which will open the image as window
2. **Process → Filters → Median...**, insert the value `3`, and press **OK**
3. **Image → Adjust → Threshold...**, set the value to `Otsu`, and press **Apply**
4. **Analyze → Analyze particles...**, enable **Display results** and **Add to Manager**, and press **OK**

Reproducing such a procedure for hundreds of images is error-prone and cumbersome. This is why ImageJ comes with a macro programming feature that allows you to record the applied operations and convert them into a script:

```c
open("Blobs-3.png");
selectImage("Blobs-3.png");
run("Median...", "radius=3");
setAutoThreshold("Default dark no-reset");
//run("Threshold...");
setAutoThreshold("Otsu dark no-reset");
//setThreshold(129, 255);
setOption("BlackBackground", true);
run("Convert to Mask");
run("Close");
run("Analyze Particles...", "clear add");
```

The code produced by the recorder is not 100% perfect and requires further additions like a `for` loop to make it suitable for automated batch processing. It is also not very accessible to non-programmers and cannot be easily extended or modified without learning the syntax of the macro language.

!!! tip

    LLM chatbots like [ChatGPT](https://chatgpt.com) are capable to producing and analyzing simple ImageJ macros.

One additional issue with code is that it is hard to read and to explain, for example in the environment of a publication or conference presentation/poster. A suitable alternative to displaying the code as-is is to create a flow chart:

```mermaid
graph TB
A[Open image] --> B["Apply median filter (r=3)"]
B --> C["Apply auto threshold (Otsu)"]
C --> D["Analyze particles"]
```

The idea behind a *visual programming language* is to skip the writing of the script and instead just design the flow-chart. Software like JIPipe then applies all necessary processing steps in the background.

!!! warning

    This doesn't mean that JIPipe writes an ImageJ macro in the background that can be extracted from the visual pipeline. JIPipe has its own internal way of handling data that is distinct from ImageJ. This allows JIPipe to support a higher variety of different data types compared to ImageJ1 and apply its own optimizations.

The equivalent workflow in JIPipe would look as following:

<a id="example"></a>![concepts_blobs_3_workflow.png](../assets/images/concepts_blobs_3_workflow.png){ loading=lazy } [Download JIPipe project (*.jip)](../assets/resources/blobs_3_example_pipeline.jip)

### Nodes in JIPipe

The building blocks that are formed into a pipeline are called *nodes*. There are thousands of nodes available in JIPipe, each representing a different data processing step. The visual programmer (you) then combines the building blocks in a suitable order to achieve the desired results.

To allow data to be transferred between nodes, each comes with a set of input and output *slots*. As shown in the [example](#example) above, the inputs and outputs can be [connected](../user-interface/nodes/index.md).

In JIPipe, inputs ➊ are always located at the *top* of a node and colored light gray. They are also always named (usually "Input"). Any outputs ➋ that are produced by the node are put into the output slots at the *bottom*. Outputs also have a name, as well as the node itself ➌.

![General node structure](../assets/images/ui_node_structure.png){ loading=lazy }

### Data types

JIPipe is designed to make it as conveniently as possible to work with a variety of different data types, including images, tables, ROI, 3D objects, AI models, and more. This affects the data consumed and produced by various nodes. For example **Find particles 2D** consumes a *Mask*, but produces *ROI* and measurement *tables*.

JIPipe indicates the data type of each slot via a representative icon next to the slot name. Additionally, you can right-click the slot to display a full description of the data type.

![Example of the ROI data type](../assets/images/concepts_data_types_example.png){ loading=lazy }

#### Converting data types

The data type system ensures that JIPipe is capable of automatically converting data to the correct format without involving any additional operation by the developer. For example, JIPipe ensures that images are converted to the correct bit depth.

!!! warning

    Not all data can be converted automatically. For such non-trivial conversions, there are usually specific nodes that provide the appropriate settings.

!!! tip

    You can manually enforce the automated conversion by utilizing the **Convert** node.

!!! tip

    To learn more about which data types can be converted from/to each other, go to **Help → Open data type documentation**
