# JIPipe documentation

Documentation for [JIPipe](https://www.jipipe.org/), a graphical batch processing
language for image analysis. The site is built with
[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and published at
<https://jipipe.hki-jena.de/docs/>.

Zoltán Cseresnyés, Ruman Gerst, Marc Thilo Figge

Research Group Applied Systems Biology - Head: Prof. Dr. Marc Thilo Figge\
https://www.leibniz-hki.de/en/applied-systems-biology.html \
HKI-Center for Systems Biology of Infection\
Leibniz Institute for Natural Product Research and Infection Biology - Hans Knöll Institute (HKI)\
Adolf-Reichwein-Straße 23, 07745 Jena, Germany

The project code is licensed under MIT.\
See the LICENSE file provided with the code for the full license.

## Preview locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/mkdocs serve
```

Then open <http://127.0.0.1:8000>. The preview rebuilds on every save.

## Build

```bash
.venv/bin/mkdocs build --strict
```

`--strict` turns every build warning into an error, so a build only succeeds when
there are no broken internal links, no missing images or resources, and no invalid
`nav:` entries. Strict mode is enforced for local builds, and it will be enforced
in CI once the hosting pipeline lands (phase 2).

The `optimize` plugin (image compression) is gated on the environment: it is
enabled when `CI=true`, and local builds skip it. Gotcha: with mkdocs 1.6 the
`!ENV` gate treats a *set-but-empty* `CI=""` as present, resolves it to null,
and the plugin falls back to its default — so `CI=""` *enables* optimization.
Leave `CI` unset entirely (or set `CI=false`) to skip it locally.

## Where content lives

All pages are Markdown files under `docs/`. The folder layout mirrors the
navigation: `docs/installation/`, `docs/deployment/`, `docs/concepts/`,
`docs/user-interface/`, `docs/features/`, and `docs/references/` correspond to the
top-level sections, and `docs/index.md`, `docs/faq.md`, and
`docs/troubleshooting.md` are the standalone pages.

## Adding a page

1. Create the Markdown file in the matching `docs/` folder.
2. **Add it to `nav:` in `mkdocs.yml`** — pages that are not listed there are not
   part of the site navigation.
3. Preview locally and run a strict build before opening a merge request.

## Images

Screenshots live in `docs/assets/images/`. Use PNG format. Commit the light-theme
screenshot; only add an additional `*_dark` variant when the light image is hard
to read in dark mode (then reference both — the theme picks the variant
automatically). Resource files that pages link for download (example projects,
ZIP archives) go to `docs/assets/resources/`.

## Videos

Embed videos with a plain HTML element so the theme does not scale them like
images, and always provide a poster image:

```html
<video controls preload="metadata" poster="../assets/images/my-video-poster.png">
  <source src="../assets/images/my-video.webm" type="video/webm">
</video>
```

## Redirect stub

`stub/index.html` is a static redirect page deployed to GitHub Pages by
`.github/workflows/deploy-stub.yml`. It sends visitors from the old documentation
URL to <https://jipipe.hki-jena.de/docs/>. Change both files together if the
publication URL ever moves.

## License

The project code is licensed under the [MIT license](LICENSE); the full license
text is provided in the [LICENSE](LICENSE) file.
