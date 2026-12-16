# Building the F2AX showcase

The project page is generated from the root Chinese and English READMEs. Each translation supplies its own text and images. Keep their heading levels and order aligned so readers can switch language within a section.

The runtime and offline demo do not depend on the documentation build tools. To rebuild the committed page after editing the READMEs, run these commands in a Python 3.9+ environment from the repository root.

```sh
python3 -m pip install -r site/requirements.txt
python3 site/build.py
python3 site/build.py --check
python3 site/test_build.py
python3 -m http.server 8000 --directory docs
```

Open [the local preview](http://localhost:8000/). Use `?lang=en` for English and `?lang=zh` for Chinese. With JavaScript disabled the two articles remain readable on the same page.

GitHub Pages serves the checked-in `docs/` directory from `main`. Commit `docs/index.html` together with any README or template changes. No website build dependency is installed with the skill.
