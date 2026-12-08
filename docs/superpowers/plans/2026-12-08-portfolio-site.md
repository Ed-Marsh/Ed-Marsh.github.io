# Portfolio Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A four-page static site at `https://ed-marsh.github.io` that gets MeshToys, FaceChan and the Anechoic Chamber Panel Planner found on Google.

**Architecture:** Hand-written HTML with one shared stylesheet in `site/`, no build step. A standard-library Python test checks every page, and a GitHub Actions workflow runs it before publishing `site/`.

**Tech Stack:** HTML, CSS, Python `unittest` (stdlib only), GitHub Actions, GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-12-08-portfolio-site-design.md`

## Global Constraints

- No build step, no dependencies, no external fonts or trackers, no JavaScript. JSON-LD blocks are the only `<script>` elements.
- `BASE` is `https://ed-marsh.github.io`. Links and assets inside the site are root-relative (`/meshtoys/`, `/assets/style.css`).
- No email address anywhere in `site/`.
- No claim that the project's own README does not support. Read the README before writing its page.
- Write in plain UK English. No keyword stuffing.
- Left out: Humaniser, private repositories, a list of SL Software products, blog, contact form, analytics.
- No placeholder boxes for missing pictures.
- Work on branch `feature/site`. Before committing: `git config user.name "Ed-Marsh"` and `git config user.email "eddy.marsh@slsoftware.co.uk"`.
- The repo is public: `CLAUDE.md` stays git-ignored.
- Nothing is created on GitHub until Ed has seen the site locally (end of Task 5).

## Review Focus

1. A 360px-wide phone: no page scrolls sideways, including code blocks, tables and screenshots (Task 5, step 3).
2. A link whose letter case differs from the file: works on Windows, 404s on GitHub Pages. The link check must compare case exactly (Task 1).
3. A reader in dark mode: text, links and screenshots stay readable (Task 5, step 3).
4. An outside link that is dead (renamed repo, missing release): every one answers (Task 5, step 2).
5. A slow connection: images have `width` and `height` so text does not jump, and none is over 400 KB (Task 1).

## File Structure

```
site/index.html                  Home
site/meshtoys/index.html         MeshToys page
site/chamber-planner/index.html  Chamber planner page
site/facechan/index.html         FaceChan page
site/assets/style.css            the only stylesheet
site/assets/og-default.png       share picture for pages without a screenshot
site/assets/<project>/*          screenshots
site/robots.txt, site/sitemap.xml
tools/og-card.html               source for og-default.png (not published)
tests/test_site.py               checks run locally and in CI
.github/workflows/pages.yml      test, then publish site/
```

---

### Task 1: Checks, stylesheet and home page

**Files:**
- Create: `tests/test_site.py`, `site/index.html`, `site/assets/style.css`, `site/assets/og-default.png`, `tools/og-card.html`

**Interfaces:**
- Produces: `PAGES: dict[str, tuple[str, str]]` in `tests/test_site.py`, mapping URL path to (title, description). Later tasks add one entry each.
- Produces: CSS classes `site-header`, `site-footer`, `cards`, `card`, `shots`, `note`. Every page uses the same header (name linking to `/`, links to the project pages that exist) and footer.

- [ ] **Step 1: Branch and write the failing checks**

`git checkout -b feature/site`. Then write `tests/test_site.py`, parsing pages with `html.parser`:

```python
SITE = Path(__file__).resolve().parent.parent / "site"
BASE = "https://ed-marsh.github.io"
PAGES = {
    "/": ("Ed Marsh | Software developer at SL Software",
          "Ed Marsh builds software at SL Software in the UK. MeshToys for Meshtastic, "
          "the FaceChan imageboard, an anechoic chamber planner and more."),
}
```

Each test loops over `PAGES` with `subTest`:

| Test | Asserts |
|---|---|
| `test_head` | file exists; `<html lang="en-GB">`; viewport meta; `<title>` and meta description equal the `PAGES` values; title <= 60 chars, description <= 160; canonical equals `BASE + path` |
| `test_open_graph` | `og:title`, `og:description`, `og:url` (equals canonical), `og:image` (starts with `BASE`, and the file exists under `site/`) |
| `test_json_ld` | exactly one `application/ld+json` block; it parses with `json.loads`; no other `<script>` |
| `test_one_h1` | exactly one `<h1>` |
| `test_internal_links` | every `href`/`src` starting `/` resolves to a file under `site/` (`/x/` means `x/index.html`), **matching letter case exactly**: compare each path part against `os.listdir`, not `Path.exists` |
| `test_images` | every `<img>` has non-empty `alt`, `width` and `height`; the file is <= 400 KB |
| `test_no_email` | no file in `site/` with suffix `.html`, `.txt` or `.xml` matches `[\w.+-]+@[\w-]+\.[a-z]{2,}` or contains `mailto:` |

- [ ] **Step 2: Run** `python -m unittest discover -s tests -v`. Expected: FAIL, `site/index.html` missing.

- [ ] **Step 3: Write `site/assets/style.css`**

System font stack, colours as custom properties with a `prefers-color-scheme: dark` override, readable line length (about 70ch), `img { max-width: 100%; height: auto }`, `pre` and tables scroll inside their own box, `.cards` is a grid that collapses to one column on a phone. Use the `frontend-design:frontend-design` skill for the look.

- [ ] **Step 4: Make the share picture**

`tools/og-card.html` is a 1200x630 card reading "Ed Marsh" and "Software developer at SL Software", using the site colours. Render it with headless Edge (`--headless --screenshot=<absolute path to site/assets/og-default.png> --window-size=1200,630 <file URL>`). Open the PNG and check it.

- [ ] **Step 5: Write `site/index.html`**

JSON-LD `Person`: name `Ed Marsh`, url `BASE + "/"`, jobTitle `Software developer`, worksFor Organization `SL Software` (`https://www.slsoftware.co.uk`), sameAs `https://github.com/Ed-Marsh`. `h1` is `Ed Marsh`.

Sections in this order (the project cards come in Tasks 2 to 4, in an empty-for-now position under the intro):

1. Intro: full-stack developer at SL Software, UK.
2. SL Software: builds Tinkari (workshops and tradespeople) and TelosGym (gyms and studios); link `https://www.slsoftware.co.uk`. Open source: [pq-stack-check](https://www.slsoftware.co.uk/pq-stack-check/) (post-quantum readiness and common security faults) and [sl-deskline](https://github.com/SLSoftware-UK/sl-deskline) (self-hosted knowledge base and ticket desk).
3. Other work, one line each, linking to `https://github.com/Ed-Marsh/<repo>`: PixelWatch, django-react-jwt-starter, AdSkipper, SunCalc, ColourThief, MagneticFieldCalculator, Mandelbrot, Langtons-Ant, Slider, NumberToWords. Take each line from the repo description (`gh repo view`). SunCalc is "a B4X port of suncalc.js by Vladimir Agafonkin"; ColourThief is "a B4X port of Color Thief by Lokesh Dhakar".
4. Footer: `https://github.com/Ed-Marsh`, `https://www.slsoftware.co.uk`, `https://www.slsoftware.co.uk/contact/`.

- [ ] **Step 6: Run the checks.** Expected: PASS.

- [ ] **Step 7: Commit** `feat: add home page, stylesheet and site checks`.

---

### Tasks 2 to 4: the three project pages

Each follows the same steps, with the values in its own section.

Page shape: `h1`, what it is and who it is for, screenshots (`.shots`), features, how to get it, link to the code, "MIT licensed".

JSON-LD `SoftwareSourceCode`: name, description (as in `PAGES`), codeRepository, programmingLanguage, license `https://opensource.org/license/mit`, author Person `Ed Marsh` with url `BASE + "/"`.

Steps:

- [ ] **Step 1:** Add the page's entry to `PAGES`.
- [ ] **Step 2:** Run the checks. Expected: FAIL, the new page is missing.
- [ ] **Step 3:** Read the project README (`gh api repos/Ed-Marsh/<repo>/readme -H "Accept: application/vnd.github.raw"`), download its pictures into `site/assets/<folder>/`, shrinking any over 400 KB, and write the page.
- [ ] **Step 4:** Add its card (picture if there is one, one sentence, link) to the home page and its link to the header of every page.
- [ ] **Step 5:** Run the checks. Expected: PASS.
- [ ] **Step 6:** Commit `feat: add <project> page`.

### Task 2: MeshToys

**Files:** Create `site/meshtoys/index.html`, `site/assets/meshtoys/`. Modify `site/index.html`, `tests/test_site.py`.

- Path `/meshtoys/`, repo `MeshToys`, language `Python`
- Title: `MeshToys: Meshtastic bot with LoRa games and tools`
- Description: `Run weather, mail, offline Wikipedia and text games like Zork over Meshtastic LoRa radio, from a PC or Raspberry Pi at home. Free and MIT licensed.`
- `h1`: `MeshToys: games and tools over Meshtastic LoRa radio`
- Pictures: all six in `docs/images/`; `og:image` is `help.jpg`
- Cover: the four groups (tools, mail, Wikipedia, games), what hardware is needed, the quick start commands, which parts need internet, links to the bridge reference and Raspberry Pi guide on GitHub

### Task 3: Anechoic Chamber Panel Planner

**Files:** Create `site/chamber-planner/index.html`, `site/assets/chamber-planner/`. Modify the header of existing pages, `site/index.html`, `tests/test_site.py`.

- Path `/chamber-planner/`, repo `Anechoic-Chamber-Panel-Planner`, language `Python`
- Title: `Anechoic Chamber Panel Planner: cut lists, BOM and DXF`
- Description: `Free tool to plan an anechoic chamber: enter the dimensions and get a panel cut list, hat and flat cut list, bill of materials and DXF drawings.`
- `h1`: `Anechoic Chamber Panel Planner`
- Pictures: `docs/gui.png` (also `og:image`), `docs/chamber_3d.png`
- Say early that it is for chambers built from steel-clad hardboard panels joined with hat and flat metalwork, in millimetres
- Get it: `https://github.com/Ed-Marsh/Anechoic-Chamber-Panel-Planner/releases/latest` (Windows GUI and command line), or from source
- In `.note` boxes, copied word for word from the README: the disclaimer, and the unsigned-executable warning

### Task 4: FaceChan

**Files:** Create `site/facechan/index.html`. Modify the header of existing pages, `site/index.html`, `tests/test_site.py`.

- Path `/facechan/`, repo `FaceChan`, language `["Python", "JavaScript"]`
- Title: `FaceChan: self-hosted anonymous imageboard (ActivityPub)`
- Description: `A free, MIT licensed anonymous imageboard you host yourself, over Tor or clearnet, with ActivityPub federation between instances. Runs with Docker.`
- `h1`: `FaceChan: a self-hosted anonymous imageboard`
- No screenshots yet: no `<img>`, no card picture, `og:image` is `og-default.png`
- Cover: a short chosen list of features (not the whole README), the stack, Docker quick start, links to the deployment guides (clearnet, onion, federation) and `COMPLIANCE.md` on GitHub, and that operators are responsible for their own instance
- Screenshots come later from Ed's test instance, showing only test content made for the purpose

---

### Task 5: Search files, workflow and local review

**Files:** Create `site/robots.txt`, `site/sitemap.xml`, `.github/workflows/pages.yml`. Modify `tests/test_site.py`.

- [ ] **Step 1: Test, then search files**

Add `test_sitemap`: the `<loc>` values equal `{BASE + p for p in PAGES}`. Add `test_robots`: contains `Sitemap: https://ed-marsh.github.io/sitemap.xml` and no `Disallow: /`. Run (FAIL), write both files with `User-agent: *` and `Allow: /`, run (PASS).

- [ ] **Step 2: Check outside links**

Request every `http` link in `site/` with a throwaway script in a temporary folder, skipping `BASE`. Expected: all 200. Fix any that are not.

- [ ] **Step 3: Look at it**

`python -m http.server 8000 -d site`. In a browser, view all four pages at 360px and desktop width, in light and dark. Expected: no sideways scrolling, everything readable, no console errors. Fix what fails. If no browser tool is connected, say so and leave this to Ed.

- [ ] **Step 4: Write the workflow**

`pages.yml`: on push to `main` and `workflow_dispatch`; permissions `contents: read`, `pages: write`, `id-token: write`; concurrency group `pages`. Job `test` runs `python -m unittest discover -s tests -v`. Job `deploy` needs `test`, environment `github-pages`, uploads `path: site`. Actions: `actions/checkout@v7`, `actions/setup-python@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/deploy-pages@v5`.

- [ ] **Step 5: Commit** `feat: add sitemap, robots and Pages workflow`.

- [ ] **Step 6: Stop for Ed.** Give Ed the local address and ask for changes or the go-ahead to publish.

---

### Task 6: Publish (only after Ed's go-ahead)

- [ ] **Step 1:** Merge `feature/site` into `main`.
- [ ] **Step 2:** `gh repo create Ed-Marsh/Ed-Marsh.github.io --public --source . --remote origin`. Then set Pages to build from Actions before the first deploy: `gh api -X POST repos/Ed-Marsh/Ed-Marsh.github.io/pages -f build_type=workflow`. Then `git push -u origin main`.
- [ ] **Step 3:** `gh run watch`. Expected: both jobs succeed. If the deploy ran before Pages was enabled, rerun it.
- [ ] **Step 4:** Request all four pages, `sitemap.xml` and `robots.txt` on the live site. Expected: 200.
- [ ] **Step 5:** Set each project repo's website to its page (`gh repo edit Ed-Marsh/<repo> --homepage <url>`).
- [ ] **Step 6:** Add topics. FaceChan: `imageboard`, `anonymous`, `self-hosted`, `activitypub`, `tor`, `django`, `react`. Chamber planner: `anechoic-chamber`, `cut-list`, `bill-of-materials`, `dxf`, `python`.
- [ ] **Step 7:** Give Ed the Search Console steps: add `https://ed-marsh.github.io/` as a URL-prefix property, choose the HTML tag check, and send back the tag. Add it to the home page `<head>`, push, then Ed presses Verify and submits `sitemap.xml`.
- [ ] **Step 8:** Mention the optional link from slsoftware.co.uk as a separate change.
