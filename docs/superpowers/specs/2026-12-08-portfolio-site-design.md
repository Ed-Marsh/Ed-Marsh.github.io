# Portfolio site: design

Date: 2026-12-08. Status: approved 2026-12-08.

Items marked **(my call)** were not discussed and can be changed.

## Why

Get Google exposure for MeshToys, FaceChan and the Anechoic Chamber Panel
Planner. Someone searching for what one of these does should be able to find
its page, then find Ed and SL Software.

## Goals

- A site about Ed Marsh at `https://ed-marsh.github.io`.
- One indexable page for each of the three featured projects.
- Smaller personal projects listed on the home page.
- SL Software as one section that links out to slsoftware.co.uk.

## Non-goals

- Repeating the SL Software product list.
- A blog, contact form, analytics or CMS.
- Humaniser (defunct) and private repositories.

## Anti-goals

- Copy stuffed with keywords.
- Claims the project's own README does not support.
- Anything private ending up on the site or in the public repo.

## Approaches

| Approach | Trade-off |
|---|---|
| Plain HTML and CSS **(picked)** | No build or dependencies. Header, footer and sitemap are maintained by hand. |
| Astro | Removes the repetition, but adds a tool to learn. Worth it at about ten pages. |
| React and Vite, pre-rendered | Familiar, but needs extra setup to be good for search. |

Plain HTML was picked because the site is four pages of text and screenshots.

## Pages

```
/                   Home
/meshtoys/          MeshToys
/facechan/          FaceChan
/chamber-planner/   Anechoic Chamber Panel Planner
```

**Home**, in this order:

1. Name and one or two lines: full-stack developer at SL Software, UK.
2. A card for each featured project: picture, one sentence, link to its page.
3. SL Software: a short paragraph naming Tinkari and TelosGym, linking to
   slsoftware.co.uk. Also pq-stack-check and sl-deskline, the open-source
   company projects **(my call)**.
4. Other work, one line each with a GitHub link: PixelWatch,
   django-react-jwt-starter, AdSkipper, and the B4X projects (SunCalc,
   ColourThief, MagneticFieldCalculator, Mandelbrot, Langtons-Ant, Slider,
   NumberToWords). Ports (SunCalc, ColourThief) are described as ports and
   name the original author.
5. Footer: GitHub, SL Software website and its contact page. No email address
   on the site **(my call)**.

**Project page**, same shape for all three: heading in searchable words, what
it is and who it is for, screenshots, features, how to get it, link to the
code, licence.

| Page | Main search words **(my call)** | Pictures | Get it |
|---|---|---|---|
| MeshToys | Meshtastic bot, LoRa text games, offline Wikipedia, Raspberry Pi | `docs/images/` in its repo | Clone and run |
| FaceChan | self-hosted anonymous imageboard, ActivityPub, Tor | Ed to take from a test instance | Docker |
| Chamber planner | anechoic chamber design, panel cut list, bill of materials, DXF | `docs/gui.png`, `docs/chamber_3d.png` | Latest release (Windows) or source |

The chamber planner page keeps the README's disclaimer and its warning that
the executables are unsigned.

## Search basics

- Unique title, meta description and canonical URL on every page.
- Open Graph tags, so shared links show a title and picture.
- Structured data (JSON-LD): the person on Home, the software on project pages.
- `sitemap.xml`, `robots.txt`, descriptive image alt text.

## Look

Left to the builder: one shared stylesheet, readable on a phone, light and
dark, little or no JavaScript, no external fonts or trackers. Ed reviews it
locally before anything is published.

## Repository and publishing (my call)

- Public repo `Ed-Marsh/Ed-Marsh.github.io`.
- Published files live in `site/`, deployed by a GitHub Actions workflow, so
  documents and working files are not served as web pages.
- `CLAUDE.md` is git-ignored because the repo is public.

## Constraints

- FaceChan screenshots must show only test content made for the purpose.
- The FaceChan page can go live without screenshots and gain them later. No
  placeholder boxes are published.
- Nothing is created on GitHub until Ed has seen the site locally.

## After it goes live

- Set each project repo's website field to its page.
- Add topics to the FaceChan and chamber planner repos.
- Ed registers the site in Google Search Console and submits the sitemap
  (needs Ed's Google sign-in).
- Optional, separate change: link to the site from slsoftware.co.uk.

## Done when

- All four pages work on a phone and a desktop, with no broken links.
- Each page has its own title and description, and the sitemap lists all four.
- The site is live and submitted to Search Console.
