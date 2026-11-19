# Troubleshooting

<a id="Troubleshooting"></a>

## Windows: Fiji/JIPipe are not starting

Please note that the first startup might take longer due to antivirus scanner checks. Check the task manager for the ImageJ/Fiji/JIPipe process.

If JIPipe is still not starting, and you are running a newly installed Windows, you can try to install the [Visual C++ Runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe), which might not be at this point available.

Another cause may be a space within your Windows username. Please go to `C:\Users` and check the name of your user folder. If it has a space, then instead try to download the portable JIPipe package and extract it to another drive or directly to `C:\`

## Linux/macOS: R or TesseractOCR crash

Save the project, so JIPipe can put the temporary directory into a different location.

## macOS: JIPipe is being blocked for security reasons

macOS is an operating system that heavily enforces security, which is incompatible with plugin-heavy software like Fiji or JIPipe. Please follow the [official guide](https://support.apple.com/guide/mac-help/open-a-mac-app-from-an-unknown-developer-mh40616/mac) on allowing an exception.

## macOS: OpenCV not available

We unfortunately cannot fix this issue, as no compatible OpenCV version is provided within the ImageJ update sites.

## Windows: crashes during data saving with long paths

This is often happens during training/inference using Deep Learning tools like Cellpose, but can also happen if your projects are deep within the hierarchy of directories. The cause is the (by default) very short supported path length of 260 characters on Windows. You can follow the [official tutorial](https://learn.microsoft.com/en-us/windows/win32/fileio/maximum-file-path-limitation) to support long paths.

!!! note

    Linux and macOS also have path length limits, but they are higher compared to the default Windows settings.

JIPipe will mitigate some issues starting with version 5.0.0 due to the usage of shorter paths.

## Unable to find compatible artifact

This can happen if you use projects from other operating systems are utilized. There is also a known bug with JIPipe versions 4.0.0 and 4.1.0 where an error with the automatic artifact selection fails to find a replacement.

If you encounter issues with artifacts, please open the artifact settings by navigating to **Info settings → Settings → Plugins** and selecting the affected third-party artifact. Select another artifact via the **Configure ...** button.

[Here](user-interface/plugins-and-artifacts.md) you can learn more about artifacts.

## Cellpose/Omnipose: no images found

According to our tests, this can happen on Linux (and maybe macOS) if your project's path contains a *space*. This bug will be fixed in JIPipe 5.0.0. Until this software is released, please rename directories to ensure that the path to your project does not contain any spaces.

### Example

Rename directories so that the path

```
/data/projects/important collaborator/my project/
```

is

```
/data/projects/important-collaborator/my-project/
```

## Cache resets unexpectedly

!!! note

    This can also happen if your cached nodes are running in a loop, as loop iterations cannot access cached items. You can identify if the node is running in a loop by looking for `Looped partition` in the log viewer.

    In such a case, please deactivate loops for the [partition](user-interface/graph-partitions.md).

Usually, cached data stays within the memory until there is a change in a predecessor or the current node. Due to bugs with some nodes, the cache might fully reset.

Please report this on [the JIPipe GitHub](https://github.com/applied-systems-biology/jipipe/issues) if you can reproduce the issue. Do the following steps:

1. Update the cache to the point of failure
2. Click the **Cache** button at the top right and select **Clear outdated**
3. Open the **Logs** viewer (button at the top right) and export the newest log called **Clear outdated cache items**
4. Provide the exported file in the issue report

## Resetting the application settings { #resetting_app_settings }

!!! note

    If you broke default artifacts in older versions using the application settings (not recommended!), upgrade to a newer JIPipe version (4.1.0 or newer). Here you can just disable your custom configuration.

This might be needed if you accidentally misconfigured something and want to restore the default behavior.

!!! note

    Your node templates will not be deleted, as those are saved in separate files.

=== "Windows"

    1. Close all instances of JIPipe
    2. Press ++"Windows"+"R"++ and type into the run dialog:  
        ```
        %\appdata%\JIPipe\profiles
        ```
        and press ++"Enter"++
    3. Navigate to the directory that corresponds to your JIPipe version, e.g. `4.0.0`.
    4. Delete the file `settings.json`
    5. Start JIPipe. It will generate a new settings file.

=== "MacOS"

    1. Close all instances of JIPipe
    2. Open Finder and navigate to `Home/Library/Application Support/JIPipe/profiles`.
    3. Navigate to the directory that corresponds to your JIPipe version, e.g. `4.0.0`.
    4. Delete the file `settings.json`
    5. Start JIPipe. It will generate a new settings file.

=== "Linux"

    !!! note

        This assumes that XDG_DATA_HOME is `~/.local/share`

    1. Close all instances of JIPipe
    2. Open Finder and navigate to `~/.local/share/JIPipe/profiles`.
    3. Navigate to the directory that corresponds to your JIPipe version, e.g. `4.0.0`.
    4. Delete the file `settings.json`
    5. Start JIPipe. It will generate a new settings file.

## Linux: When JIPipe is started from a *.desktop file, it hangs during startup

This is a known issue caused by the Weka filter. It will be fixed in the next version after 4.0.0.

## JIPipe 6.0.0+: downloading artifacts throws 'denied' error

If the output of the ORAS download looks like the following:

```
Error response from registry: denied: denied
```

You may be logged in into ORAS. Open a console and type

```bash
oras logout ghcr.io
```

If this command does not work, try

```bash
oras logout
```
