### Filament creation

<a id="Filament-creation"></a>

The standard way of generating a filament graph requires an already existing mask image or ROI that contains the objects to be converted into filaments.

#### Converting masks to filaments

The most commonly used mode of obtaining filament data involves an existing mask/skeleton image.

1. Ensure that the mask is a skeleton. If this is not the case, you can utilize the **Morphological skeletonize 2D** or **Morphological skeletonize 3D** node.
2. Convert the skeleton image into a filament graph via the **Binary skeleton to 2D filaments** or **Binary skeleton to 3D filaments** node.  
    !!! note

        Both nodes produce the same data type. The difference is that the 2D filament converter marks the filaments as 2D by setting the Z voxel size to zero.
3. The resulting filament has a very high resolution, as the conversion algorithm generates vertices on a pixel-level. To make filament-based operations more performant and to suppress issues caused by the skeletonization, post-process the filament data with **Smooth filaments** that will merge vertices based on distance (by default 5 pixels).

##### Example

=== "Input"

    ![Input image](../../assets/images/filaments_create_from_mask_example_mask.png){ loading=lazy }

=== "Pipeline"

    ![Pipeline](../../assets/images/filaments_create_from_mask_example_nodes.png){ loading=lazy }

=== "Result"

    ![Result](../../assets/images/filaments_create_from_mask_example_result.png){ loading=lazy }

[Download pipeline](../../assets/resources/filaments-create-from-mask-example.zip)

#### Converting ROI to filaments

ImageJ 2D ROIs are points that are connected to form an outline around an area. This similarity enables the direct conversion of ROIs to filaments.

!!! warning

    This currently only will yield the *outline*, not the *skeleton* of ROIs. If you need a skeleton, convert the ROIs to a mask first and use convert the mask into filaments.

    In the case you have overlapping ROIs, you can first split them via **Split into individual 2D ROI lists** and merge the filaments later via **Merge filaments**.

1. Obtain a 2D ImageJ ROI, for example via **Find particles 2D**.
2. Convert the ROI data into filaments via **Convert 2D ROI to filaments**.
3. The resulting filament may have a very high resolution. While optional for ROI to filament conversion, a **Smooth filaments** that will merge vertices based on distance (by default 5 pixels) can be useful.

##### Example

=== "ROI"

    ![Input image](../../assets/images/filaments_create_from_roi_roi.png){ loading=lazy }

=== "Pipeline (including import)"

    ![Pipeline](../../assets/images/filaments_create_from_roi_nodes.png){ loading=lazy }

=== "Result"

    ![Result](../../assets/images/filaments_create_from_roi_result.png){ loading=lazy }

[Download pipeline](../../assets/resources/filaments-create-from-roi-example.zip)
