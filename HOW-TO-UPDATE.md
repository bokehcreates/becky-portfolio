# How to update the website

> **Status: draft — developer notes only.**
> This file will become a super-simple guide for Becky. For now it records how the page
> builder works so the site can be maintained. The Becky-facing version comes later
> (planned outline at the bottom).

---

## The short version

Most pages are **generated**. Change the data in `tools/build_pages.py`, then run:

```
python3 tools/optimise_images.py   # only needed if photos were added or replaced
python3 tools/build_pages.py
```

The first makes small, fast-loading copies of any new photos; the second prints
`Built: film.html, film1-7.html, dj.html, contact.html` and the pages are updated.
Open them in a browser (or run `python3 -m http.server` and visit http://localhost:8000) to check.

---

## Which files are generated, and which aren't

| File | How to change it |
|---|---|
| `film.html` (Projects grid) | **Generated** — edit the script |
| `film1.html` … `film7.html` (one per film) | **Generated** — edit the script |
| `dj.html` | **Generated** — edit the script |
| `contact.html` | **Generated** — edit the script |
| `index.html` (Showreel) | Edit by hand |
| `about.html` | Edit by hand |
| `style.css` | Edit by hand (all the look & layout) |
| `script.js` | Edit by hand (photo viewer) |
| `Assets/resized/` | **Generated** by `tools/optimise_images.py` — don't edit; commit it |

**Never hand-edit a generated file** — the next build overwrites it completely.

---

## What's inside `tools/build_pages.py`

Read top to bottom, the script has these parts:

### 1. `nav()` and `page()` — the shared template
- `nav(active)` — the menu (Showreel, About, Projects, DJ, Contact). Change the menu here
  **and** by hand in `index.html` and `about.html` (those two aren't generated).
- `page(title, active, body, body_class="")` — wraps every generated page in the same
  `<head>` (title, `style.css`, Inter font preloads), header, footer and `script.js`.

### 2. `films` — one entry per film page
Each film is a `dict` with these keys:

| Key | What it is | Example |
|---|---|---|
| `file` | The page it creates | `"film3.html"` |
| `title` | Page title + grid card title | `"The Big Night Out"` |
| `short_title` *(optional)* | Shorter title for the Projects grid card only (full title still shows on hover) | `"Paraorchestra R&D"` |
| `folder` | Folder inside `Assets/Films/` | `"Big Night Out"` |
| `images` | Photo filenames, **in display order**. The **first one is the thumbnail** on the Projects grid | `["The Big Night Out_Main.jpeg", …]` |
| `video` *(optional)* | `(embed_url, title)` — or `(embed_url, title, True)` for a portrait embed like an Instagram reel | YouTube: `https://www.youtube.com/embed/ID` · Vimeo: `https://player.vimeo.com/video/ID` · Instagram: `https://www.instagram.com/reel/ID/embed` |
| `credit` *(optional)* | Small caption under the photos | `"Image credit: Jacy Keddie"` |
| `kind` | Subtitle line | `"Community Short Film (2026)"` |
| `sections` | List of `(heading, html)` blocks shown in the right-hand column, in order | see below |

`sections` content is raw HTML. Helpers/patterns used:
- Paragraph: `"<p>Text.</p>"` (two paragraphs = two `<p>`s)
- List of separate lines (festivals, links): `'<ul class="detail-list"><li>One</li><li>Two</li></ul>'`
- External link: `ext("https://…", "Link text")` — opens in a new tab
- Escape `&` as `&amp;` in headings/HTML (e.g. `"Festivals &amp; Screenings"`)

Headings in use: *Synopsis* (what the film is about), *About the project* (Becky's role),
*Production*, *Festivals & Screenings*, *Reviews*, *Articles*, *Credits*, *Links*.

### 3. The film page builder (the `for f in films:` loop)
Turns each entry into a page: video (if any) on top of a 2-column photo grid on the left,
text on the right, "← All projects" link at the bottom. Automatic behaviour:
- **Posters shown whole:** a photo whose filename contains `main` and is portrait gets
  black side bars instead of being cropped.
- **One photo only:** spans the full width.
- Alt text is generated as "Title photo N of M".

### 4. The Projects grid (`GRID_ORDER`, `PER_ROW`, `CARD_MIN`/`CARD_MAX`)
- `GRID_ORDER` — the order films appear in (Becky's chosen order). **A new film must be added here.**
- `PER_ROW = 3` — films per row. Rows are "justified": every image in a row is the same
  height and the row fills the width.
- `CARD_MIN, CARD_MAX = 0.7, 1.2` — card shape limits (width ÷ height). Wider stills are
  centre-cropped to 1.2; posters (~0.71) stay whole. Image sizes are measured with macOS
  `sips`, which is why the script is **macOS-only**.
- A short last row is padded with invisible spacers so its card isn't oversized.

### 5. The DJ page
- Photos: every `.jpeg` in `Assets/DJ/`, sorted by filename, with the **3rd moved to first**
  (Becky's request). ⚠️ Adding a photo whose name sorts early will change which one is "3rd".
- The strip repeats the photos twice for a seamless loop (copies are hidden from screen readers).
- `genres` — the floating words under "Bokeh".
- Mixes section — contains an HTML comment showing where to paste a Mixcloud embed.
- The "Bokeh" title font is a tiny subset (letters B-o-k-e-h only) in `Assets/fonts/unbounded/`.
  Changing the title text needs a new font file (see the README there).
- Hero background photo is set in `style.css` (`.bokeh-hero::before`), not in the script.

### 6. The Contact page
Email, Instagram and YouTube links with inline SVG icons, written directly in the script.

### 7. Photos: `responsive()` and `tools/optimise_images.py`
Photos are served as small WebP copies instead of the full-size originals (~60–70% less data
per visit, which matters for Netlify's bandwidth credits).
- `tools/optimise_images.py` makes WebP copies (quality 80) 480, 960 and 1440px wide of every
  photo in `Assets/Films/`, `Assets/DJ/` and `Assets/Becky.jpeg`, into `Assets/resized/`
  with URL-safe names (e.g. `films-big-night-out-the-big-night-out-4-960.webp`). Only new or
  changed photos are processed; copies of deleted photos are removed. Needs `cwebp`
  (`brew install webp`).
- In `build_pages.py`, `responsive(path, sizes)` writes each `<img>`'s `src`/`srcset`/`sizes`:
  the copies plus the original, and how wide the photo displays, so the browser picks the
  smallest copy that is still sharp (also on retina screens). No copies yet → plain original.
- **Originals are never changed.** The photo viewer (clicking a photo) still opens the original.
- Hand-written spots that use a copy: the DJ hero background in `style.css` (480px copy — it's
  blurred) and the portrait in `about.html`.

---

## Common jobs (developer view)

**Add a new film**
1. Make a folder in `Assets/Films/` and add the photos (poster/thumbnail first, ideally with `main` in its name).
2. Copy an existing entry in `films`, give it the next free `file` (e.g. `"film8.html"`), fill in the fields.
3. Add `"film8.html"` to `GRID_ORDER` where it should appear.
4. Run `python3 tools/optimise_images.py`, then `python3 tools/build_pages.py`, and check the pages.

**Change a film's text / video** — edit its entry, re-run `build_pages.py`.

**Add or replace photos** — put them in the folder, update the entry's `images` if needed,
run `optimise_images.py` then `build_pages.py`.

**Reorder the Projects grid** — reorder `GRID_ORDER`, re-run.

**Change the look** (colours, spacing, fonts) — `style.css`, no rebuild needed.

---

## Planned outline for Becky's guide (to write later)

1. What the website is made of (in plain words: pages, photos, one "recipe" file)
2. The one-time setup (opening the folder, how to run the build command)
3. Recipes — each as numbered steps with screenshots:
   - Add a new project
   - Change words on a project page
   - Add or swap photos
   - Add a video
   - Change the order on the Projects page
   - Add DJ photos / a mix
4. How to see changes before publishing
5. How to publish (push to GitHub → Netlify updates the live site automatically)
6. "Help, something looks broken" — undo / ask for help
