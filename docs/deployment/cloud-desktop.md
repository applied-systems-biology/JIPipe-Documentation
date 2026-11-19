## Cloud desktop

<a id="Cloud-desktop"></a>

!!! note

    This information is only applicable to JIPipe 6.0.0 and newer

JIPipe can be deployed on cloud desktop environments, although certain environment variables may need to be set and additional tools need to be run depending on the intended setup. This page will handle common cases regarding the deployment.

### General notes { #general-notes }

While ImageJ/Fiji is intended to be an application where users are expected to install plugins, JIPipe is designed to be a monolithic software that comes pre-installed with all features (except for third-party tools).

This allows system administrators to fully deploy JIPipe into cloud desktops with great flexibility.

The basis of the deployment is the [pre-compiled package](https://jipipe.org/download) for the target operating system which contains a full installation of Fiji, together with all required plugins, dependencies, as well as a [Jaunch](https://github.com/apposed/jaunch) launcher for JIPipe that acts as entry point for the GUI and CLI.

### User profiles { #user-data }

JIPipe stores settings, backups, and other user data into profile directories that are named after the current version (e.g., `6.0.0`) and are rooted at a platform-dependent directory:

| Windows | `%APPDATA%/JIPipe/profiles` |
| --- | --- |
| Linux | `$XDG_DATA_HOME/JIPipe/profiles` or `~/.local/share/JIPipe/profiles` |
| macOS | `~/Library/Application Support/JIPipe/profiles` |
| Environment variable | `JIPIPE_OVERRIDE_USER_DIR_BASE` |

You can overwrite the profile directory using the environment variable `JIPIPE_OVERRIDE_USER_DIR_BASE`.

!!! note

    JIPipe will create subdirectories automatically and requires the permissions to do so!

### User shared data { #shared-data }

JIPipe uses a writable version-independent directory to store various shared libraries and tools:

| Windows | `%APPDATA%/JIPipe/shared` |
| --- | --- |
| Linux | `$XDG_DATA_HOME/JIPipe/shared` or `~/.local/share/JIPipe/shared` |
| macOS | `~/Library/Application Support/JIPipe/shared` |
| Environment variable | `JIPIPE_OVERRIDE_SHARED_DIR` |

You can overwrite the shared directory using the environment variable `JIPIPE_OVERRIDE_SHARED_DIR`.

### Artifacts { #artifacts }

JIPipe does not provide third-party tools (e.g., Cellpose, R, Python, ...) in its standard distribution to save space. Instead, artifact packages are downloaded from an [online repository](https://applied-systems-biology.github.io/jipipe-artifacts/) on demand. The extracted artifacts packages are stored inside the following directory:

| Windows | `%APPDATA%/JIPipe/artifacts` |
| --- | --- |
| Linux | `$XDG_DATA_HOME/JIPipe/artifacts` or `~/.local/share/JIPipe/artifacts` |
| macOS | `~/Library/Application Support/JIPipe/artifacts` |
| Environment variable | `JIPIPE_OVERRIDE_USER_ARTIFACTS_DIR` |

You can overwrite the artifacts directory using the environment variable `JIPIPE_OVERRIDE_USER_ARTIFACTS_DIR`. JIPipe needs permissions to create a hierarchy of directories, set the executable bit (Linux/macOS), and execute applications from within the directory.

#### System artifacts { #system-artifacts }

Most artifacts can be pre-deployed into a read-only directory to avoid re-downloading packages with an extracted size of up to 5-10GB per package for each user. JIPipe will look for *system artifacts* within a specific directory and mark them internally as read-only:

| All operating systems | `[ImageJ directory]/jipipe/artifacts` |
| --- | --- |
| Environment variable | `JIPIPE_OVERRIDE_SYSTEM_ARTIFACTS_DIR` |

If the directory does not exist, JIPipe will not create it due to the read-only nature of this feature.

#### Pre-deploy artifacts { #cli-install-artifacts }

The JIPipe CLI since version 6.0.0 allows the headless download and deployment of artifacts using the `install-artifacts` subcommand:

```Bash
./jipipe-linux-x64 install-artifacts --deploy [all|none|readonly] --query [query1] --query [query2] --query [...]
```

By default, the CLI will download all compatible artifacts for the current system (implicit `*` query) and extract them into the user's artifacts directory. If you provide at least one query, the downloader will limit itself to the query and if required dependencies like ORAS.

For the pre-deployment of a system artifacts repository, redirect the repository directory using `JIPIPE_OVERRIDE_USER_ARTIFACTS_DIR` and deploy with the `readonly` mode:

```Bash
export JIPIPE_OVERRIDE_USER_ARTIFACTS_DIR=/usr/share/jipipe-artifacts
./jipipe-linux-x64 install-artifacts --deploy readonly
```

The `readonly` mode will automatically skip all artifacts that *must* be installed by the user.
