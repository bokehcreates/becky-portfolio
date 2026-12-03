"""
Builds the site's generated pages from one template and the project data below.

    python3 tools/build_pages.py

Writes (and completely overwrites):
    film.html            Projects grid (order: GRID_ORDER)
    film1.html-film7.html  one page per film (data: `films`)
    dj.html              DJ / Bokeh page
    contact.html         Contact page

Does NOT touch index.html, about.html, style.css or script.js.

!! Don't hand-edit the files listed above: make the change here and re-run,
   or the next build will overwrite it.

To add a film: add an entry to `films` (next free fileN.html), put its photos in
Assets/Films/<folder>/ (first image in the list = thumbnail), add it to GRID_ORDER.

Requires macOS (uses the built-in `sips` tool to read image sizes).
"""
import html, os, sys, subprocess
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimise_images import variant_path, planned_widths   # WebP copies made by tools/optimise_images.py

# Project root: this script lives in <root>/tools/. An explicit path can be passed for testing.
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = "Assets/Films/"

def img_size(path):
    """(width, height) of an image (path relative to ROOT)."""
    out = subprocess.run(["sips","-g","pixelWidth","-g","pixelHeight",os.path.join(ROOT,path)],capture_output=True,text=True).stdout
    w,h = [int(l.split()[-1]) for l in out.splitlines()[1:3]]
    return w, h

def responsive(path, sizes):
    """src + srcset + sizes for a photo. Lists the small WebP copies (if tools/optimise_images.py has
    made them) plus the original, and `sizes` tells the browser how wide the photo displays, so it
    downloads the smallest copy that is still sharp. Without copies it falls back to the original."""
    w, _ = img_size(path)
    copies = [(variant_path(path, cw), cw) for cw in planned_widths(w)
              if os.path.exists(os.path.join(ROOT, variant_path(path, cw)))]
    if not copies:
        return f'src="{html.escape(path)}"'
    candidates = copies + [(path, w)]
    srcset = ", ".join(f"{quote(p)} {cw}w" for p, cw in candidates)
    default = next((p for p, cw in copies if cw == 960), copies[-1][0])
    return f'src="{quote(default)}" srcset="{html.escape(srcset)}" sizes="{sizes}"'

def img_ratio(path):
    """Width / height of an image (path relative to ROOT)."""
    out = subprocess.run(["sips","-g","pixelWidth","-g","pixelHeight",os.path.join(ROOT,path)],capture_output=True,text=True).stdout
    w,h = [int(l.split()[-1]) for l in out.splitlines()[1:3]]
    return round(w/h,3)

def nav(active):
    items = [("index.html","Showreel"),("about.html","About"),("film.html","Projects"),("dj.html","DJ"),("contact.html","Contact")]
    return "\n".join(
        f'                <a href="{h}"{" class=\"active\"" if h==active else ""}>{t}</a>' for h,t in items)

def page(title, active, body, body_class=""):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)} - Becky Johnson</title>
    <link rel="stylesheet" href="./style.css">
    <link rel="preload" href="Assets/inter/web/Inter_18pt-Medium.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="Assets/inter/web/Inter_18pt-Bold.woff2" as="font" type="font/woff2" crossorigin>
</head>
<body{f' class="{body_class}"' if body_class else ''}>
    <!-- Skip Navigation -->
    <a href="#main-content" class="skip-link">Skip to main content</a>

    <!-- Navigation Header -->
    <header class="page-header">
        <div class="header-content">
            <h1>Becky Johnson</h1>
            <nav class="page-nav" aria-label="Main navigation">
{nav(active)}
            </nav>
        </div>
    </header>

    <!-- Main Content -->
    <main id="main-content" class="page-content">
{body}
    </main>

    <!-- Footer -->
    <footer>
        <p>&copy; 2026 Becky Johnson</p>
    </footer>

    <script src="./script.js"></script>
</body>
</html>
'''

def ext(url, text):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{html.escape(text)}</a>'

def video(src, title, vertical=False):
    cls = "film-video film-video--vertical" if vertical else "film-video"
    return f'''                    <div class="{cls}">
                        <iframe src="{html.escape(src)}" title="{html.escape(title)}" frameborder="0" scrolling="no"
                            allow="autoplay; fullscreen; picture-in-picture; encrypted-media" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe>
                    </div>
'''

films = [
 dict(file="film1.html", title="It's more than just bricks and mortar", folder="It_s more than just Bricks and mortar",
      images=["It's more than just bricks and mortar _main.jpeg"]+[f"It's more than just bricks and mortar _{i}.jpeg" for i in range(1,6)],
      video=("https://www.youtube.com/embed/TaT5QH5ivTE?rel=0&modestbranding=1","Trailer"),
      kind="Documentary Short (2025)",
      sections=[
        ("Synopsis","<p>An intimate peek into the vibrant dancing community of Walthamstow Trades Hall. The documentary serves as an anthropological exploration of connection, heritage and shared spaces.</p>"),
        ("About the project","<p>Director and filmmaker of the documentary short exploring Walthamstow Trades Hall's dancing community and its impact on working men's clubs today.</p>"),
        ("Festivals &amp; Screenings","<ul class=\"detail-list\"><li>Adra Screendance Festival</li><li>Frame Rush Film Festival</li><li>Off Beat Folk Film Festival</li><li>Women X Festival &ndash; Honours List</li></ul>"),
        ("Reviews","<p>"+ext("https://danceartjournal.com/2026/10/05/reflecting-on-frame-rush-2026/","Reflecting on Frame Rush 2026")+", Dance Art Journal</p>"),
        ("Links","<p>"+ext("https://youtu.be/TaT5QH5ivTE","Watch the trailer on YouTube")+"</p>"),
      ]),
 dict(file="film2.html", title="A local place for local people", folder="A local place for local",
      images=["A local place for local people_main.jpeg"]+[f"A local place for local people_{i}.jpeg" for i in range(1,5)],
      kind="Touring Exhibition Series (2025)",
      sections=[
        ("About the project","<p>Photographer and filmmaker of a touring exhibition series which explores themes of identity within rural communities.</p>"),
        ("Links","<p>"+ext("https://www.youtube.com/playlist?list=PLKdVuWgEbwWw","Watch the series on YouTube")+"</p>"),
      ]),
 dict(file="film3.html", title="The Big Night Out", folder="Big Night Out",
      images=["The Big Night Out_Main.jpeg"]+[f"The Big Night Out_{i}.jpeg" for i in range(1,7)],
      kind="Community Short Film (2026)",
      sections=[
        ("Synopsis","<p>'Big Night Out' is a short film about inclusion, acceptance and the joy of dancing with friends.</p>"),
        ("About the project","<p>Director of a community-led short film exploring disabled nightlife in rural Abergavenny.</p>"),
        ("Production","<ul class=\"detail-list\"><li>Produced by Happy Dragons Theatre</li><li>Release date TBC</li></ul>"),
        ("Articles","<p>"+ext("https://www.abergavennychronicle.com/news/entertainment/happy-dragons-theatre-calls-for-volunteers-for-new-film-dance-894993","Happy Dragons Theatre calls for volunteers for new film")+", Abergavenny Chronicle</p>"),
      ]),
 dict(file="film4.html", title="Paraorchestra R&D with Aisha Naamani & Oliver Vibrans", short_title="Paraorchestra R&D", folder="Aisha & Oli R&D",
      images=["Paraorchestra R&D with Aisha Naamani & Oliver Vibrans_Main.jpeg","Paraorchestra R&D with Aisha Naamani & Oliver Vibrans _1.jpeg"],
      video=("https://www.instagram.com/reel/Dd38-7pIfc_/embed","Paraorchestra R&D reel on Instagram",True),
      kind="Research &amp; Development Project (2026)",
      sections=[
        ("About the project","<p>Filmmaker for a Research and Development project with Oliver Vibrans and Aisha Naamani, funded by Paraorchestra.</p>"),
        ("Links","<p>"+ext("https://www.instagram.com/reel/Dd38-7pIfc_/","Watch on Instagram")+"</p>"),
      ]),
 dict(file="film5.html", title="ArtsCross 2026", folder="Arts Cross",
      images=[f"ArtsCross, The Place_{i}.jpeg" for i in range(1,8)],
      video=("https://player.vimeo.com/video/1212010317","ArtsCross 2026"),
      kind="International Collaboration (2026)",
      sections=[
        ("About the project","<p>Filmmaker for an international collaboration project with 8 choreographers and 28 dancers from Beijing, Hong Kong, Taipei and London.</p>"),
        ("Links","<ul class=\"detail-list\"><li>"+ext("https://vimeo.com/1212010317","Watch on Vimeo")+"</li><li>"+ext("https://rescen.net/blog10/","ArtsCross project page (ResCen)")+"</li></ul>"),
      ]),
 dict(file="film6.html", title="In case of emergency", folder="In case of emergency",
      images=["IMAGE CREDIT_ ARCHIE REDFORD.webp"], credit="Image credit: Archie Redford",
      kind="Promotional &amp; Archival Film",
      sections=[
        ("About the project","<p>Behind the scenes director of a promotional and archival video for The Empathy Museum's new show at the Southbank Centre.</p>"),
        ("Links","<p>"+ext("https://www.empathymuseum.com/project/in-case-of-emergency/","In case of emergency (Empathy Museum)")+"</p>"),
      ]),
 dict(file="film7.html", title="Hours", folder="Hours",
      images=["IMAGE CREDIT_ JACY KEDDIE.jpg"], credit="Image credit: Jacy Keddie",
      video=("https://www.youtube.com/embed/1UKoD1TEnxE?rel=0&modestbranding=1","Hours"),
      kind="Live Performance Capture (2026)",
      sections=[
        ("Synopsis","<p>HOURS explores the sensation of trying to move forward without knowing how.</p>"),
        ("About the project","<p>Filmmaker for the live performance of a dance work at The Place, London, as part of Resolutions festival 2026.</p>"),
        ("Credits","<p>Choreographed by Rachel Elderkin</p>"),
        ("Links","<p>"+ext("https://youtu.be/1UKoD1TEnxE","Watch on YouTube")+"</p>"),
      ]),
]

def src(folder, name):
    return html.escape(F+folder+"/"+name)

for f in films:
    alt = html.escape(f["title"])
    def ratio(name):
        return img_ratio(F+f["folder"]+"/"+name)
    n = len(f["images"])
    single = " film-gallery--single" if n==1 else ""
    # how wide a photo displays (cells crop, so allow for wide photos filling the cell height)
    gallery_sizes = "(max-width: 768px) 100vw, 630px" if n==1 else "(max-width: 768px) 66vw, 370px"
    imgs = "\n".join(f'                        <a href="{src(f["folder"],i)}" class="gallery-item{' gallery-item--poster' if 'main' in i.lower() and ratio(i) < 1 else ''}"><img {responsive(F+f["folder"]+"/"+i, gallery_sizes)} alt="{alt} photo {k} of {n}" loading="lazy"></a>' for k,i in enumerate(f["images"],1))
    credit = f'\n                    <p class="image-credit">{f["credit"]}</p>' if f.get("credit") else ""
    secs = "\n\n".join(f'''                    <div>
                        <h4>{h}</h4>
                        {c}
                    </div>''' for h,c in f["sections"])
    vid = video(*f["video"]) if f.get("video") else ""
    body = f'''        <section class="film-detail-section">
            <h2>{html.escape(f["title"])}</h2>

            <div class="film-detail-container">
                <!-- Left Column: Video + Images -->
                <div class="film-detail-left">
{vid}                    <div class="film-gallery{single}">
{imgs}
                    </div>{credit}
                </div>

                <!-- Right Column: Details -->
                <div class="film-detail-right">
                    <div>
                        <h3>{f["kind"]}</h3>
                    </div>

{secs}
                </div>
            </div>

            <p class="back-link"><a href="film.html">&larr; All projects</a></p>
        </section>'''
    open(os.path.join(ROOT,f["file"]),"w").write(page(f["title"],"film.html",body))

# Projects grid — order as Becky listed the films
GRID_ORDER = ["film3.html","film4.html","film5.html","film6.html","film7.html","film2.html","film1.html"]
# Card shape is the image's aspect ratio, clamped: wide stills are centre-cropped down to 1.2,
# very tall images up to 0.7 (posters, ~0.71, stay uncropped).
CARD_MIN, CARD_MAX = 0.7, 1.2
def card_ratio(path):
    return min(max(img_ratio(path), CARD_MIN), CARD_MAX)

# Justified rows: 3 films per row; each card's flex-grow is its image's aspect ratio (--r),
# so every image in a row has the same height. Short last rows are padded with invisible spacers.
PER_ROW = 3
ordered = sorted(films, key=lambda f: GRID_ORDER.index(f["file"]))
def card(f, row_sum):
    path = F+f["folder"]+"/"+f["images"][0]
    cr, ir = card_ratio(path), img_ratio(path)
    # display width needed: card height x the wider of image/card shape (wide stills are cropped).
    # Desktop row height = (min(viewport,1200) - 72px of padding/gaps) / sum of the row's card ratios.
    sizes = (f"(max-width: 768px) calc((100vw - 40px) * {max(ir, cr)/cr:.2f}), "
             f"calc((min(100vw, 1200px) - 72px) * {max(ir, cr)/row_sum:.3f})")
    return f'''                    <a href="{f["file"]}" class="project" style="--r: {cr}">
                        <div class="project-image">
                            <img {responsive(path, sizes)} alt="{html.escape(f["title"])}" loading="lazy">
                        </div>
                        <h3 class="project-title" title="{html.escape(f["title"])}">{html.escape(f.get("short_title", f["title"]))}</h3>
                    </a>'''
rows = []
for i in range(0, len(ordered), PER_ROW):
    row = ordered[i:i+PER_ROW]
    row_sum = sum(card_ratio(F+f["folder"]+"/"+f["images"][0]) for f in row) + 1.2 * (PER_ROW - len(row))  # spacers are 1.2
    chunk = [card(f, row_sum) for f in row]
    chunk += ['                    <span class="project project--spacer" aria-hidden="true"></span>'] * (PER_ROW - len(chunk))
    rows.append('                <div class="projects-row">\n' + "\n".join(chunk) + '\n                </div>')
cards = "\n\n".join(rows)
open(os.path.join(ROOT,"film.html"),"w").write(page("Projects","film.html",f'''        <section class="film-section">
            <h2 class="visually-hidden">Projects</h2>
            <div class="projects">

{cards}

            </div>
        </section>'''))

# DJ page — third photo first, per design notes
dj = sorted(x for x in os.listdir(os.path.join(ROOT,"Assets/DJ")) if x.endswith(".jpeg"))
dj = [dj[2]] + dj[:2] + dj[3:]
def reel_item(k, x, clone=False):
    src_ = html.escape("Assets/DJ/"+x)
    extra = f' data-clone data-index="{k-1}" tabindex="-1" aria-hidden="true"' if clone else ""
    alt = "" if clone else f"Bokeh DJing &ndash; photo {k} of {len(dj)}"
    path = "Assets/DJ/"+x
    sizes = f"calc(clamp(253px, 44.275vh, 506px) * {img_ratio(path)})"   # strip height x photo shape
    return f'                    <a href="{src_}"{extra}><img {responsive(path, sizes)} alt="{alt}" loading="lazy"></a>'
# the strip is the photo set twice, so the loop is seamless; the copies are hidden from screen readers
reel = "\n".join([reel_item(k,x) for k,x in enumerate(dj,1)] + [reel_item(k,x,True) for k,x in enumerate(dj,1)])
genres = ["broken beat","house","afrobeat","disco","jazzy bops","hip-hop"]
tags = "\n".join(f'                <li>{g}</li>' for g in genres)
open(os.path.join(ROOT,"dj.html"),"w").write(page("DJ","dj.html",f'''        <section class="bokeh-hero">
            <h2 class="bokeh-title">Bokeh</h2>
            <ul class="genre-tags" aria-label="Genres">
{tags}
            </ul>
            <p class="dj-bookings">For bookings / enquiries please contact <a href="mailto:bjohnsoncreative@outlook.com">bjohnsoncreative@outlook.com</a></p>
        </section>

        <section class="dj-reel" aria-label="Photos of Bokeh DJing">
            <div class="dj-reel-track">
{reel}
            </div>
        </section>

        <section class="dj-mixes">
            <h2>Mixes</h2>
            <!-- To embed a mix: on Mixcloud open the mix &rarr; Share &rarr; Embed, and paste the iframe here,
                 inside <div class="mix-embed"> ... </div> -->
            <a class="mixcloud-link" href="https://www.mixcloud.com/b0keh/" target="_blank" rel="noopener noreferrer">Check out my mixes on Mixcloud &rarr;</a>
        </section>''', body_class="dj-page"))

# Contact page
open(os.path.join(ROOT,"contact.html"),"w").write(page("Contact","contact.html",'''        <section class="contact-section">
            <h2>Get in Touch</h2>
            <p class="contact-subtitle">For commissions, collaborations and bookings.</p>

            <ul class="contact-links">
                <li>
                    <a href="mailto:bjohnsoncreative@outlook.com" aria-label="Email: bjohnsoncreative@outlook.com">
                        <svg class="contact-icon" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true" focusable="false"><rect x="2.75" y="5.25" width="18.5" height="13.5"/><path d="M3 5.5l9 7 9-7"/></svg>
                        <span>bjohnsoncreative@outlook.com</span>
                    </a>
                </li>
                <li>
                    <a href="https://www.instagram.com/bjohnsoncreative" target="_blank" rel="noopener noreferrer" aria-label="Instagram: @bjohnsoncreative">
                        <svg class="contact-icon" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18"/><circle cx="12" cy="12" r="4.25"/><path d="M17.25 6.75h.01" stroke-width="2"/></svg>
                        <span>@bjohnsoncreative</span>
                    </a>
                </li>
                <li>
                    <a href="https://youtube.com/@b.johnsoncreative" target="_blank" rel="noopener noreferrer" aria-label="YouTube: @b.johnsoncreative">
                        <svg class="contact-icon" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14"/><path d="M10 9v6l5-3z" fill="currentColor"/></svg>
                        <span>@b.johnsoncreative</span>
                    </a>
                </li>
            </ul>
        </section>'''))

print("Built: film.html, film1-%d.html, dj.html, contact.html" % len(films))
