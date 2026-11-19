## Environment variables

<a id="Environment-variables"></a>

!!! note

    This information is only applicable to JIPipe 6.0.0 and newer

JIPipe reads the following environment variables that can be used to control certain functionalities:

| Variable | Function | Example |
| --- | --- | --- |
| **`JIPIPE_OVERRIDE_SYSTEM_ARTIFACTS_DIR`** | Redirects the system artifact repository. Can be readonly to prevent the removal of packages. Defaults to `[ImageJDir]/jipipe/artifacts` | `/data/jipipe-system-artifacts` |
| **`JIPIPE_OVERRIDE_USER_ARTIFACTS_DIR`** | Redirects the user's local artifact repository. Must be writable, because JIPipe may install additional artifacts when needed. | `/data/jipipe-user-artifacts` |
| **`JIPIPE_OVERRIDE_SHARED_DIR`** | Allows to override a version-independent shared directory where JIPipe can install various tools (for example ORAS or CEF). Must be writable. | `/data/jipipe-shared` |
| **`JIPIPE_OVERRIDE_USER_DIR_BASE`** | Allows to override where JIPipe puts its profiles. This directory will contain the versioned user profiles, e.g., `$JIPIPE_OVERRIDE_USER_DIR_BASE/6.0.0` . Must be writable. | `/data/jipipe-shared` |
| **`java.io.tmpdir`** | Allows to override the Java-internal temporary directory. Must be writable. Please note that JIPipe usually puts temporary directories next to the project. | `/data/jipipe-tmp` |
