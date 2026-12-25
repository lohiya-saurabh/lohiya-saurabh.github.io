# Portfolio

Plain HTML, CSS and JavaScript. No build step and nothing to install.

Run it, then open http://localhost:4322:

```bash
python3 -m http.server 4322 --bind 127.0.0.1
```

- **Pages:** `index.html`, `work/cve-triagent/index.html`, `work/tenderpulse/index.html`
- **Colours, type and motion:** `css/site.css`. The colours are at the top.
- **The stretching letters and the two calculators:** `js/site.js`
- **Fonts:** Anybody and Schibsted Grotesk, SIL Open Font License 1.1. The licences are in `fonts/`.
- **Blog:** `blogs/` is the index and `blog/` holds the posts. They are a build of saurabh-log, so do not edit them here. To update them, build the blog with `NEXT_PUBLIC_SITE_URL=https://lohiya-saurabh.github.io npm run export`, then run `python3 tools/add-blog.py PATH/TO/saurabh-log/out`.
