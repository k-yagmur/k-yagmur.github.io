"""Proje listesi ve proje detay sayfalarını üretir (build.py tarafından çağrılır).

TR:  projeler/index.html            projeler/<slug>/index.html
EN:  en/projects/index.html         en/projects/<slug>/index.html
"""
import html, json

e = lambda s: html.escape(s, quote=True)

L = {
    "tr": dict(dir="projeler", skip="İçeriğe geç", navlabel="Ana gezinme", nav_home="ANA SAYFA", nav_projects="PROJELER",
               nav_contact="İLETİŞİM", home="Ana Sayfa", projects="Projeler", kicker="PROJE ARŞİVİ",
               list_title="Seçili projeler", list_lead="Her proje bir problem, bir yöntem ve ölçülebilir bir sonuç. Öne çıkan projelerin ayrıntılı vaka sayfası var.",
               all="Tümü", featured="Öne çıkan", others="Diğer projeler", academic="Akademik temel — ders çalışmaları",
               read="VAKA ÇALIŞMASINI OKU →", github="GITHUB DEPOSU", type="TİP", year="YIL", role="ROL", data="VERİ",
               source="KAYNAK", tech="TEKNOLOJİLER", overview="Genel bakış", problem="Problem", pipeline="Yöntem ve veri hattı",
               why="Neden önemli", result="Sonuç", highlights="Öne çıkanlar", stack="Teknik yapı", learned="Ne öğrendim",
               next="SIRADAKİ PROJE", related="İlgili çalışmalar", private="Gizli depo (tez yayın süreci)"),
    "en": dict(dir="projects", skip="Skip to content", navlabel="Main navigation", nav_home="HOME", nav_projects="PROJECTS",
               nav_contact="CONTACT", home="Home", projects="Projects", kicker="PROJECT ARCHIVE",
               list_title="Selected projects", list_lead="Each project is a problem, a method and a measurable result. Featured projects have a full case-study page.",
               all="All", featured="Featured", others="More projects", academic="Academic foundation — coursework",
               read="READ THE CASE STUDY →", github="GITHUB REPOSITORY", type="TYPE", year="YEAR", role="ROLE", data="DATA",
               source="SOURCE", tech="TECH STACK", overview="Overview", problem="Problem", pipeline="Method and data pipeline",
               why="Why it matters", result="Result", highlights="Highlights", stack="Technical structure", learned="What I learned",
               next="NEXT PROJECT", related="Related work", private="Private repository (thesis in publication)"),
}



def up(s, lang):
    """Türkçe uyumlu büyük harf (i→İ, ı→I)."""
    return (s.replace("i", "İ") if lang == "tr" else s).upper()


def t(v, lang):
    return v.get(lang, v.get("tr", "")) if isinstance(v, dict) else (v or "")


def page_paths(lang, slug=None):
    """(çıktı yolu, kök göreli önek)"""
    base = ("" if lang == "tr" else "en/") + L[lang]["dir"] + "/"
    if slug:
        return base + slug + "/index.html", "../../" if lang == "tr" else "../../../"
    return base + "index.html", "../" if lang == "tr" else "../../"


def detail_href_from_home(lang, slug):
    return f'./{L[lang]["dir"]}/{slug}/'


def render(template, lang, root, title, desc, body, email, github, current=False, other_href=None):
    l = L[lang]
    home = root if lang == "tr" else root + "en/"
    vals = {
        "lang": lang, "root": root, "title": e(title), "description": e(desc), "body": body,
        "skip": l["skip"], "navlabel": l["navlabel"], "nav_home": l["nav_home"], "nav_projects": l["nav_projects"],
        "nav_contact": l["nav_contact"], "home": home, "projects_href": f'{home}{l["dir"]}/',
        "projects_current": ' aria-current="page"' if current else "",
        "other_lang": "en" if lang == "tr" else "tr", "other_lang_label": "EN" if lang == "tr" else "TR",
        "other_lang_href": other_href, "email": e(email), "github": e(github),
    }
    out = template
    for k, v in vals.items():
        out = out.replace("{{" + k + "}}", v)
    assert "{{" not in out, out[out.index("{{"):out.index("{{") + 40]
    return out


def build_pages(ROOT, DATA, DETAILS, lang):
    template = (ROOT / "src/page.html").read_text(encoding="utf-8")
    l = L[lang]
    m = DATA["meta"]
    projects = DATA["projects"]
    vit = [p for p in projects if p["tier"] == "vitrin" and p["id"] in DETAILS]
    soon = [p for p in projects if p["tier"] == "vitrin" and p.get("placeholder")]
    arc = [p for p in projects if p["tier"] == "arsiv"]
    areas = {a["id"]: t(a["label"], lang) for a in DATA["areas"]}
    other = "tr" if lang == "en" else "en"
    written = []

    def chips(items):
        return "".join(f"<li>{e(t(x, lang))}</li>" for x in items)

    def card(p, linked, prefix, prefix_root="../" if lang == "tr" else "../../"):
        cat = " · ".join(areas[a] for a in p["areas"] if a in areas)
        tags = "".join(f"<li>{e(x)}</li>" for x in p.get("tools", [])[:6])
        ctx = f'<span class="ctx mono">{e(t(p.get("context", ""), lang))}</span>' if p.get("context") else ""
        thumb = f'<img class="thumb" src="{prefix_root}{e(t(p["thumb"], lang))}" alt="" loading="lazy">' if p.get("thumb") else ""
        inner = (thumb + f'<span class="cat mono">{up(e(cat), lang)}</span><h3>{e(t(p["title"], lang))}</h3>{ctx}'
                 f'<p>{e(t(p["summary"], lang))}</p>' + (f"<ul class='mono'>{tags}</ul>" if tags else ""))
        if linked:
            return f'<a class="pl-card" href="{prefix}{DETAILS[p["id"]]["slug"]}/" data-areas="{" ".join(p["areas"])}">{inner}<span class="more">{l["read"]}</span></a>'
        links = "".join(f' <a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["label"])} ↗</a>' for x in p.get("links", []))
        return f'<article class="pl-card" data-areas="{" ".join(p["areas"])}">{inner.replace("</p>", links + "</p>", 1)}</article>'

    # ---------- liste sayfası
    path, root = page_paths(lang)
    counts = {a: sum(a in p["areas"] for p in vit + arc) for a in areas}
    filters = f'<a href="#" data-f="all">{l["all"]} <b>{len(vit) + len(arc)}</b></a>' + "".join(
        f'<a href="#" data-f="{a}">{e(lbl)} <b>{counts[a]}</b></a>' for a, lbl in areas.items() if counts[a])
    aka = "".join(f"<li>{e(t(i, lang))}</li>" for p in projects if p["tier"] == "akademik" for i in p["items"])
    body = f'''<nav class="crumbs mono" aria-label="breadcrumb"><a href="{root if lang == "tr" else root + "en/"}">{l["home"]}</a><span>›</span><span aria-current="page">{l["projects"]}</span></nav>
<header class="pl-head"><span class="pl-kicker mono">{l["kicker"]}</span><h1 class="pp-title">{l["list_title"]}</h1><p class="pp-lead">{l["list_lead"]}</p></header>
<div class="pl-filters mono" role="group">{filters}</div>
<section class="pl-group"><h2 id="one-cikan">{up(l["featured"], lang)} · {len(vit) + len(soon)}</h2><div class="pl-grid">{"".join(card(p, True, "") for p in vit)}{"".join(card(p, False, "") for p in soon)}</div></section>
<section class="pl-group"><h2 id="diger">{up(l["others"], lang)} · {len(arc)}</h2><div class="pl-grid">{"".join(card(p, False, "") for p in arc)}</div></section>
<section class="pl-group"><h2>{up(l["academic"], lang)}</h2><ul class="ticks" style="margin-top:18px">{aka}</ul></section>
<script>
document.querySelectorAll('[data-f]').forEach(b => b.addEventListener('click', ev => {{
  ev.preventDefault(); const f = b.dataset.f;
  document.querySelectorAll('[data-f]').forEach(x => x.toggleAttribute('aria-current', x === b));
  document.querySelectorAll('.pl-card').forEach(c => c.hidden = f !== 'all' && !c.dataset.areas.split(' ').includes(f));
}}));
</script>'''
    other_path, _ = page_paths(other)
    other_href = root + other_path.replace("index.html", "")
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    title = f'{l["list_title"]} — Yağmur Koca'
    (ROOT / path).write_text(render(template, lang, root, title, l["list_lead"], body, m["email"], m["github"], True, other_href), encoding="utf-8")
    written.append(path)

    # ---------- detay sayfaları
    for i, p in enumerate(vit):
        d = DETAILS[p["id"]]
        path, root = page_paths(lang, d["slug"])
        home = root if lang == "tr" else root + "en/"
        nxt = vit[(i + 1) % len(vit)]
        badges = "".join(f"<li>{up(e(t(b, lang)), lang)}</li>" for b in d.get("badges", []))
        btns = "".join(f'<a class="pp-btn" href="{e(x["url"])}" target="_blank" rel="noopener">{l["github"]} ↗</a>' for x in p.get("links", []) if "github" in x["url"])
        src_val = (f'<a href="{e(p["links"][0]["url"])}" target="_blank" rel="noopener">GitHub ↗</a>' if p.get("links") else e(l["private"]))
        if d.get("sections"):
            btns = ""
            src_val = f'<a href="{e(p["links"][0]["url"])}" target="_blank" rel="noopener">{e(p["links"][0]["label"])} ↗</a>'
        elif p["id"] == "ocr":
            src_val = e(t({"tr": "Kişisel çalışma", "en": "Personal work"}, lang))
        elif p["id"] == "yolo":
            src_val = f'<a href="{e(p["links"][0]["url"])}" target="_blank" rel="noopener">Project AgML ↗</a>'
        meta = (f'<div><dt class="mono">{l["type"]}</dt><dd>{e(t(d["meta"]["type"], lang))}</dd></div>'
                f'<div><dt class="mono">{l["year"]}</dt><dd>{e(p["year"])}</dd></div>'
                f'<div><dt class="mono">{l["role"]}</dt><dd>{e(t(d["meta"]["role"], lang))}</dd></div>'
                f'<div><dt class="mono">{l["data"]}</dt><dd>{e(t(d["meta"]["data"], lang))}</dd></div>'
                f'<div><dt class="mono">{l["source"]}</dt><dd>{src_val}</dd></div>')
        metrics = "".join(f'<div><b>{e(t(x["value"], lang))}</b><span>{e(t(x["label"], lang))}</span></div>' for x in p.get("metrics", []))
        figs = d.get("figures", [])
        fig = "".join(f'<figure class="figure"><img src="{root}{e(t(f["src"], lang))}" alt="{e(t(f["caption"], lang))}" loading="lazy"><figcaption>{e(t(f["caption"], lang))}</figcaption></figure>' for f in figs)
        if d.get("figure_note"):
            fig += f'<p class="figure-note mono">{e(t(d["figure_note"], lang))}</p>'
        stack = "".join(f'<div><h3>{up(e(t(s["layer"], lang)), lang)}</h3><ul>{chips(s["items"])}</ul></div>' for s in d.get("stack", []))
        rel = ""
        if p.get("related"):
            byid = {q["id"]: q for q in projects}
            rel = "<p><b>" + l["related"] + ":</b> " + ", ".join(e(t(byid[r]["title"], lang)) for r in p["related"] if r in byid) + "</p>"
        if d.get("sections"):
            secs = []
            for part in d["sections"]:
                content = f'<p>{e(t(part["text"], lang))}</p>'
                content += "".join(f"<p>{e(t(line, lang))}</p>" for line in part.get("paragraphs", []))
                if part.get("distribution"):
                    fmt = lambda n: f"{n:,}".replace(",", ".") if lang == "tr" else f"{n:,}"
                    col, amount, total = ("Veri etiketi", "Görüntü sayısı", "Toplam") if lang == "tr" else ("Dataset label", "Images", "Total")
                    entries = part["distribution"]
                    body_rows = "".join(f'<tr><th scope="row">{e(t(row["label"], lang))}</th><td>{fmt(row["count"])}</td></tr>' for row in entries)
                    content += (f'<table class="label-counts"><thead><tr><th scope="col">{col}</th><th scope="col">{amount}</th></tr></thead>'
                                f'<tbody>{body_rows}</tbody><tfoot><tr><th scope="row">{total}</th><td>{fmt(sum(row["count"] for row in entries))}</td></tr></tfoot></table>')
                items = chips(part.get("questions", []))
                for note in part.get("notes", []):
                    items += (f'<li><div class="step-note"><h4>{e(t(note["title"], lang))}</h4>'
                              f'<p>{e(t(note["body"], lang))}</p></div></li>')
                if items:
                    content += f'<ol class="steps">{items}</ol>'
                secs.append((e(t(part["title"], lang)), content))
        else:
            secs = [
                (l["overview"], f'<p>{e(t(d["overview"], lang))}</p>'),
                (l["problem"], f'<p>{e(t(d["problem"], lang))}</p>'),
                (l["pipeline"], f'<ol class="steps">{chips(d["pipeline"])}</ol>'),
                (l["why"], f'<p>{e(t(d["why"], lang))}</p>'),
                (l["result"], f'<p>{e(t(d["result"], lang))}</p>{rel}'),
                (l["highlights"], f'<ul class="ticks">{chips(d["highlights"])}</ul>'),
                (l["stack"], f'<div class="layers">{stack}</div>'),
                (l["learned"], f'<p class="reflection">{e(t(p["reflection"], lang))}</p>'),
            ]
        if p["id"] == "yolo":
            for pos, title in [(2, ("Deney planı", "Experiment plan")), (4, ("Projenin durumu", "Project status")), (7, ("Veri sızıntısı riski", "Data leakage risk"))]:
                secs[pos] = (title[lang == "en"], secs[pos][1])
        tech_label = l["data"] if d.get("sections") else l["tech"]
        heading = "h3" if d.get("brief") else "h2"
        sec_html = "".join(f'<section class="sec"><span class="sec-no">{n:02d}</span><div><{heading}>{h}</{heading}>{c}</div></section>' for n, (h, c) in enumerate(secs, 1))
        if d.get("brief"):
            label = "Proje künyesi" if lang == "tr" else "Project brief"
            rows = "".join(f'<div><dt>{e(t(r["label"], lang))}</dt><dd>{e(t(r["value"], lang))}</dd></div>' for r in d["brief"])
            dataset = "Çalışmada kullanılan açık veri" if lang == "tr" else "Public dataset"
            info = (f'<div class="project-brief"><h2>{label}</h2><dl>{rows}'
                    f'<div><dt>{dataset}</dt><dd><a href="{e(p["source"])}">{e(p["links"][0]["label"])} · {e(p["tools"][0])} ↗</a></dd></div></dl></div>')
            sec_html = f'<h2 class="approach-heading">{e(t(d["approach"], lang))}</h2>' + sec_html
        else:
            info = f"""<dl class="meta">{meta}</dl>
<div class="tech mono"><span>{tech_label}</span><ul class="tech" style="margin:0">{"".join(f"<li>{up(e(x), lang)}</li>" for x in p.get("tools", []))}</ul></div>
<div class="pp-metrics">{metrics}</div>"""
        body = f'''<nav class="crumbs mono" aria-label="breadcrumb"><a href="{home}">{l["home"]}</a><span>›</span><a href="{home}{l["dir"]}/">{l["projects"]}</a><span>›</span><span aria-current="page">{e(t(p["title"], lang))}</span></nav>
<article>
<header><h1 class="pp-title">{e(t(p["title"], lang))}</h1><p class="pp-lead">{e(t(p["summary"], lang))}</p>
<ul class="badges mono">{badges}</ul>
{f'<div class="pp-buttons">{btns}</div>' if btns else ""}
{info}
</header>
{fig}
{sec_html}
</article>
<a class="next" href="../{DETAILS[nxt["id"]]["slug"]}/"><span>{l["next"]}</span><b>{e(t(nxt["title"], lang))} →</b><p>{e(t(nxt["summary"], lang))}</p></a>'''
        other_path, _ = page_paths(other, d["slug"])
        other_href = root + other_path.replace("index.html", "")
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        title = f'{t(p["title"], lang)} — Yağmur Koca'
        (ROOT / path).write_text(render(template, lang, root, title, t(p["summary"], lang), body, m["email"], m["github"], False, other_href), encoding="utf-8")
        written.append(path)
    return written
