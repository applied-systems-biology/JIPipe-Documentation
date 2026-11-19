# Manual installation

!!! note

    We provide JAR files that can be manually installed into an existing ImageJ instance. This is different from using the ImageJ Updater.

!!! warning

    We highly recommend to only use our prepackaged JIPipe versions if possible, as JIPipe requires a variety of ImageJ plugins to work propertly. Those are not provided with the JAR package.

!!! warning

    Please do **not** enable the JIPipe update site while using a manually installed plugin. The files may conflict and will cause errors.

### Manual JIPipe installation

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
    !!! warning

        Do **not** select the `JIPipe` update site!
4. Click **Apply and Close** and then **Apply Changes**.
5. Restart ImageJ as instructed.
6. If applicable, download the [JAR package (custom installation)](https://jipipe.hki-jena.de/download) package from the JIPipe website.
7. Extract the package and copy its contents into the `Fiji.app/plugins/JIPipe` directory (create the directory if needed).  
    !!! tip

        macOS: Right-click the app and select **Show Package Contents** to display the plugins directory in Finder.
8. Restart Fiji
9. To start JIPipe navigate to **Plugins → JIPipe → JIPipe GUI**

## Related topics

- [User interface overview](../user-interface/index.md)
