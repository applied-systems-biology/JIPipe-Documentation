# ImageJ update site

!!! warning

    While we provide JIPipe via the ImageJ update site system, we highly recommend to use a *prepackaged* version of our software. The reason behind this is that JIPipe requires a variety of ImageJ plugins to work properly. Those are by default not provided by the Fiji distribution of ImageJ and may yield in a non-functional JIPipe installation.

!!! warning

    Please do **not** combine the ImageJ Update Site package with the [manually installed JAR files](manual-installation.md). The files may conflict and will cause errors.

### Installing JIPipe as plugin

1. Download a version of [Fiji](https://fiji.sc/) for your operating system. Extract the package with the tools provided by your operating system.
2. Start Fiji and go start the update manager by navigating to **Help → Update...**. Follow the instructions until the update manager is ready. You should be able to see a button **Manage Update Sites**.  
    !!! note

        You might be prompted to restart ImageJ. Restart ImageJ and re-launch the updater.
3. Please select the following update sites from the list:  
    - `3D ImageJ Suite`
    - `clij`
    - `clij2`
    - `IJ-OpenCV-Plugins`
    - `IJPB-Plugins`
    - `ImageScience`
    - `Multi-Template-Matching`
    - `OMERO 5.5-5.6`
    - `N5`
    - `JIPipe`
4. Click **Apply and Close** and then **Apply Changes**.
5. Restart ImageJ as instructed.
6. To start JIPipe navigate to **Plugins → JIPipe → JIPipe GUI**

## Related topics

- [User interface overview](../user-interface/index.md)
