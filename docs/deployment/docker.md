# Docker

We provide Docker containers that allow to run the JIPipe CLI: [https://hub.docker.com/r/appsysbiohkijena/jipipe](https://hub.docker.com/r/appsysbiohkijena/jipipe) The related Dockerfiles can be found here: [https://github.com/applied-systems-biology/jipipe/-/tree/master/dist/docker](https://github.com/applied-systems-biology/jipipe/-/tree/master/dist/docker?ref_type=heads)

The latest tag always points to the latest version of JIPipe. Please note that starting with JIPipe 6.0.0, Java 21 is used. To use the CLI for processing data, you will need to mount one or multiple volumes.

```bash
docker run --rm -v $(pwd):/data appsysbiohkijena/jipipe:latest run --project /data/project.jip --output-folder /data/output
```
