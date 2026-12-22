#!/usr/bin/env python3
"""Siteyi data/profile.json'dan üretir.

Kullanım (repo kökünden):  python3 src/build.py
Çıktı: index.html (Türkçe) ve en/index.html (İngilizce)
"""
import json, re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
TEMPLATE = (ROOT / "src/template.html").read_text(encoding="utf-8")
DETAILS = json.loads((ROOT / "data/details.json").read_text(encoding="utf-8"))
import sys; sys.path.insert(0, str(ROOT / "src"))
from pages import build_pages, detail_href_from_home

UI = {
    "tr": dict(
        skip="İçeriğe geç", pretag="VERİ PORTFOLYOSU — 2026", feed0="22.000.000 KAYIT · 285.106 TEMİZ · 74 YENİ ADAY",
        menu="MENÜ +", menu_close="KAPAT −", navlabel="Ana gezinme",
        nav_about="HAKKIMDA", nav_work="PROJELER", nav_transfer="UYGULAMALAR", nav_stack="ARAÇLAR", nav_soft="SOSYAL BECERİLER", sec_soft="KİŞİSEL YETKİNLİKLER", nav_contact="İLETİŞİM",
        status="İŞ&nbsp;TEKLİFLERİNE&nbsp;AÇIK", cta_work="PROJELERİ GÖR", cta_transfer="İŞ DÜNYASINDAKİ UYGULAMALAR",
        specimen="ŞEK. 001 / KÜRE", specimen_caption="GÜRÜLTÜDEN SİNYALE.<br>ETKİLEŞİM İÇİN İMLECİ GEZDİR.",
        shape_label="Parçacık biçimi", shape_title="PERSPEKTİF DEĞİŞTİR", shape_sphere="KÜRE", shape_galaxy="GALAKSİ", shape_spiral="SARMAL",
        scroll="KAYDIR", open_to="UZAKTAN ÇALIŞMA", open_to_value="UYGUN",
        sec_about="HAKKIMDA", photo_alt="Yağmur Koca portre fotoğrafı",
        sec_work="ÖNE ÇIKAN PROJELER", work_title="Projelerim",
        work_intro="Kredi kartı işlemlerinde dolandırıcılık riskini, uydu görüntülerinde kentleşmeyi ve büyük veri kümelerinde nadir olayları inceledim.",
        filter_label="Projeleri filtrele", all="TÜMÜ", details="AYRINTILAR", problem="Problem", method="Yöntem", learned="Ne öğrendim",
        related="İlgili çalışmalar", case="VAKA ÇALIŞMASI →", all_projects="TÜM PROJELER →",
        sec_archive="DİĞER PROJELER", academic="AKADEMİK TEMEL — DERS ÇALIŞMALARI",
        sec_transfer="UYGULAMALAR", proof="ÖRNEK",
        sec_stack="ARAÇLAR", stack_title="ARAÇ&nbsp;KUTUSU",
        sec_xp="DENEYİM", xp_title="YOLCULUK", now="ŞİMDİ", sec_edu="EĞİTİM",
        sec_contact="İLETİŞİM", contact1="Yeni fırsatlara ve", contact2="iş birliklerine açığım.", contact_full="Yeni fırsatlara ve iş birliklerine açığım.", contact_text="Fikirlerinizi, projelerinizi veya birlikte çalışabileceğimiz fırsatları konuşmak için benimle iletişime geçebilirsiniz.", email_label="E-POSTA", sec_certs="SERTİFİKALAR VE EĞİTİMLER", langs_label="DİLLER",
        cursor_mail="YAZ →", copy="E-POSTAYI KOPYALA", copied="E-POSTA KOPYALANDI", top="BAŞA DÖN ↑",
        title="Yağmur Koca — Junior Veri Analisti · Data Scientist · Araştırmacı",
        description="Yağmur Koca: astrofizikten veri bilimine. SQL, Python ve makine öğrenmesiyle 22 milyon kayıttan nadir olay tespitine kadar projeler.",
    ),
    "en": dict(
        skip="Skip to content", pretag="DATA PORTFOLIO — 2026", feed0="22,000,000 RECORDS · 285,106 CLEAN · 74 NEW CANDIDATES",
        menu="MENU +", menu_close="CLOSE −", navlabel="Main navigation",
        nav_about="ABOUT", nav_work="PROJECTS", nav_transfer="SKILL MAP", nav_stack="TOOLS", nav_soft="SOFT SKILLS", sec_soft="INTERPERSONAL SKILLS", nav_contact="CONTACT",
        status="OPEN&nbsp;TO&nbsp;WORK", cta_work="SEE PROJECTS", cta_transfer="MY SKILLS IN BUSINESS TERMS",
        specimen="FIG. 001 / SPHERE", specimen_caption="FROM NOISE TO SIGNAL.<br>MOVE THE CURSOR TO INTERACT.",
        shape_label="Particle shape", shape_title="CHANGE PERSPECTIVE", shape_sphere="SPHERE", shape_galaxy="GALAXY", shape_spiral="SPIRAL",
        scroll="SCROLL", open_to="REMOTE WORK", open_to_value="AVAILABLE",
        sec_about="ABOUT", photo_alt="Portrait of Yağmur Koca",
        sec_work="FEATURED PROJECTS", work_title="My projects",
        work_intro="Explore how I analyzed fraud risk in credit card transactions, urban growth in satellite imagery and rare events in large datasets.",
        filter_label="Filter projects", all="ALL", details="DETAILS", problem="Problem", method="Method", learned="What I learned",
        related="Related work", case="CASE STUDY →", all_projects="ALL PROJECTS →",
        sec_archive="MORE PROJECTS", academic="ACADEMIC FOUNDATION — COURSEWORK",
        sec_transfer="SKILL MAP", proof="EXAMPLE",
        sec_stack="TOOLS", stack_title="TOOLKIT",
        sec_xp="EXPERIENCE", xp_title="JOURNEY", now="NOW", sec_edu="EDUCATION",
        sec_contact="CONTACT", contact1="Open to new", contact2="opportunities and collaborations.", contact_full="Open to new opportunities and collaborations.", contact_text="Feel free to reach out to talk about your ideas, your projects or opportunities to work together.", email_label="EMAIL", sec_certs="CERTIFICATES AND TRAINING", langs_label="LANGUAGES",
        cursor_mail="WRITE →", copy="COPY EMAIL", copied="EMAIL COPIED", top="BACK TO TOP ↑",
        title="Yağmur Koca — Junior Data Analyst · Data Scientist · Researcher",
        description="Yağmur Koca: from astrophysics to data science. Projects in SQL, Python and machine learning, from 22 million records to rare-event detection.",
    ),
}

e = lambda s: html.escape(s, quote=True)



def up(s, lang):
    """Türkçe uyumlu büyük harf (i→İ, ı→I)."""
    return (s.replace("i", "İ") if lang == "tr" else s).upper()


def t(v, lang):
    """{tr,en} sözlüğünden dil seçer; düz metni olduğu gibi döndürür."""
    return v.get(lang, v.get("tr", "")) if isinstance(v, dict) else (v or "")


def month(ym, lang, now):
    if not ym:
        return ""
    y, m = ym.split("-")
    return f"{m}/{y}"


def build(lang):
    ui = UI[lang]
    d = DATA
    projects = {p["id"]: p for p in d["projects"]}
    root = "./" if lang == "tr" else "../"
    title_of = lambda pid: t(projects[pid]["title"], lang) if pid in projects else pid

    def proof_links(ids):
        return "".join(f'<a href="#p-{i}" data-scroll>{e(title_of(i))}</a>' for i in ids if i in projects)

    # --- Hero
    h = d["hero"]
    proof = "".join(f'<div class="proof-item"><b>{e(t(m["value"], lang))}</b><span class="proof-label">{e(t(m["label"], lang))}</span><span class="proof-sub">{e(t(m.get("sub", ""), lang))}</span></div>' for m in d["about"]["proof"])
    titles = "".join(f"<li>{e(x)}</li>" for x in t(h["titles"], lang))
    hedu = "".join(f"<li>{e(t(x, lang))}</li>" for x in h["education"])
    m_ = d["meta"]
    hlinks = "".join(f'<a href="{root}{e(c["href"])}" class="primary-link mono" target="_blank" rel="noopener" download>{e(c["label"])} <span>↓</span></a>' for c in h["cv"][lang])
    if m_.get("linkedin"):
        hlinks += f'<a href="{e(m_["linkedin"])}" class="text-link mono" target="_blank" rel="noopener">LINKEDIN <span>↗</span></a>'
    hlinks += f'<a href="{e(m_["github"])}" class="text-link mono" target="_blank" rel="noopener">GITHUB <span>↗</span></a>'


    # --- Filtreler
    filters = f'<button data-filter="all" aria-pressed="true">{ui["all"]}</button>' + "".join(
        f'<button data-filter="{a["id"]}" aria-pressed="false">{up(e(t(a["label"], lang)), lang)}</button>' for a in d["areas"])

    # --- Vitrin kartları
    vit = []
    for n, p in enumerate([p for p in d["projects"] if p["tier"] == "vitrin"], 1):
        if p.get("placeholder"):
            vit.append(f'''    <article class="card card-soon" id="p-{p["id"]}" data-areas="{" ".join(p["areas"])}">
      <div class="card-info">
        <div class="card-top mono"><span>{up(e(t(p.get("context", ""), lang)), lang)}</span><span>{e(p["year"])}</span></div>
        <h3 class="card-title">{e(t(p["title"], lang))}</h3>
        <p class="card-desc mono soon">{up(e(t(p["summary"], lang)), lang)}</p>
      </div>
      <div class="card-art"><canvas data-art="{p.get("art", "wave")}"></canvas></div>
      <span class="card-num" aria-hidden="true">{n:02d}</span>
    </article>''')
            continue
        metrics = "".join(f'<div class="metric"><b>{e(t(m["value"], lang))}</b><span>{e(t(m["label"], lang))}</span></div>' for m in p.get("metrics", []))
        links = "".join(f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])} ↗</a>' for l in p.get("links", []))
        note = f'<p class="card-note mono">{e(t(p["note"], lang))}</p>' if p.get("note") else ""
        rel = ""
        if p.get("related"):
            rel = f'<p><b>{ui["related"]}:</b> {proof_links(p["related"])}</p>'
        extra = "\n          ".join(f'<p><b>{ui[label]}:</b> {e(t(p[field], lang))}</p>' for field, label in (("method", "method"), ("reflection", "learned")) if p.get(field))
        vit.append(f'''    <article class="card" id="p-{p["id"]}" data-areas="{" ".join(p["areas"])}">
      <div class="card-info">
        <div class="card-top mono"><span>{up(e(t(p.get("context", ""), lang)), lang)}</span><span>{e(p["year"])}</span></div>
        <h3 class="card-title">{f'<a href="{detail_href_from_home(lang, DETAILS[p["id"]]["slug"])}">' if p["id"] in DETAILS else ""}{e(t(p["title"], lang))}{"</a>" if p["id"] in DETAILS else ""}</h3>
        <p class="card-desc">{e(t(p["summary"], lang))}</p>
        <div class="card-metrics">{metrics}</div>
        <ul class="card-tags mono">{"".join(f"<li>{up(e(x), lang)}</li>" for x in p.get("tools", []))}</ul>
        {f'<a class="card-case mono" href="{detail_href_from_home(lang, DETAILS[p["id"]]["slug"])}">{ui["case"]}</a>' if p["id"] in DETAILS else ""}
        <details class="card-details"><summary>{ui["details"]}</summary>
          <p><b>{ui["problem"]}:</b> {e(t(p["problem"], lang))}</p>
          {extra}
          {rel}
          <p class="card-links">{links}</p>
          {note}
        </details>
      </div>
      <div class="card-art"><canvas data-art="{p.get("art", "scatter")}"></canvas><span class="card-art-tag mono">{up(e(t(p.get("context", ""), lang)), lang)}</span></div>
      <span class="card-num" aria-hidden="true">{n:02d}</span>
    </article>''')

    # --- Arşiv
    arc = []
    for p in [p for p in d["projects"] if p["tier"] == "arsiv"]:
        links = "".join(f' <a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])} ↗</a>' for l in p.get("links", []))
        arc.append(f'''      <article class="mini" id="p-{p["id"]}" data-areas="{" ".join(p["areas"])}">
        <span class="mini-top mono">{up(e(t(p.get("context", ""), lang)), lang)} · {e(p["year"])}</span>
        <h4>{e(t(p["title"], lang))}</h4>
        <p>{e(t(p["summary"], lang))}{links}</p>
      </article>''')
    aka = "".join(f"<li>{e(t(i, lang))}</li>" for p in d["projects"] if p["tier"] == "akademik" for i in p["items"])

    # --- Beceri çevirisi
    tr_ = d["transfer"]
    rows = "\n".join(f'''    <li class="tmap-row" data-reveal>
      <span class="tmap-from">{e(t(r["from"], lang))}</span>
      <span class="tmap-arrow" aria-hidden="true">→</span>
      <span class="tmap-to">{e(t(r["to"], lang))}</span>
      <span class="tmap-proof mono">{ui["proof"]}: {proof_links(r["proof"])}</span>
    </li>''' for r in tr_["rows"])

    # --- Beceriler
    skills = "\n".join(f'''    <div class="cap" data-reveal><span class="cap-idx mono">C—{i:02d}</span><h3 data-scramble>{up(e(t(s["group"], lang)), lang)}</h3><p class="mono">{" · ".join(up(e(t(x, lang)), lang) for x in s["items"])}</p>{f'<p class="cap-proof mono">{ui["proof"]}: {proof_links(s["proof"])}</p>' if s["proof"] else ""}</div>'''
                       for i, s in enumerate(d["skills"], 1))

    # --- Deneyim
    xp = []
    for x in d["experience"]:
        if x.get("start"):
            end = ui["now"] if x["end"] >= d["meta"]["updated"][:7] and False else month(x["end"], lang, ui["now"])
            date = f'{month(x["start"], lang, ui["now"])} — {end}'
        else:
            date = "—"
        xp.append(f'''    <li class="xp-row" data-reveal>
      <span class="xp-date mono">{date}</span>
      <div class="xp-body"><h3>{e(t(x["role"], lang))}</h3><span class="xp-org mono">{up(e(t(x["org"], lang)), lang)}</span>
      <p>{e(t(x["desc"], lang))}</p></div>
    </li>''')
    edu = "".join(f'<li><b>{e(t(x["degree"], lang))}</b> — {e(t(x["school"], lang))} · {e(x["years"])}{" · " + e(t(x["note"], lang)) if x.get("note") else ""}</li>' for x in d["education"])
    certs = "".join(f"<li>{e(t(c, lang))}</li>" for c in d["certificates"])
    langs = " · ".join(e(t(c, lang)) for c in d["languages"])

    m = d["meta"]
    socials = f'<li><a href="mailto:{e(m["email"])}" data-magnetic data-scramble>{ui["email_label"]} ↗</a></li>'
    if m.get("linkedin"):
        socials += f'<li><a href="{e(m["linkedin"])}" target="_blank" rel="noopener" data-magnetic data-scramble>LINKEDIN ↗</a></li>'
    socials += f'<li><a href="{e(m["github"])}" target="_blank" rel="noopener" data-magnetic data-scramble>GITHUB ↗</a></li>'

    ui_js = {k: ui[k] for k in ("menu", "menu_close", "copy", "copied")}
    values = {
        "lang": lang, "root": root, "title": e(ui["title"]), "description": e(ui["description"]),
        "ui_json": e(json.dumps(ui_js, ensure_ascii=False)),
        "other_lang": "en" if lang == "tr" else "tr",
        "other_lang_href": f"{root}en/" if lang == "tr" else root,
        "other_lang_label": "EN" if lang == "tr" else "TR",
        "github": e(m["github"]), "email": e(m["email"]),
        "hero.eyebrow": e(t(h["eyebrow"], lang)), "hero.titles": titles, "hero.education": hedu,
        "hero.links": hlinks, "hero.role": up(e(t(h["role"], lang)), lang),
        "hero.sub": e(t(h["sub"], lang)), "about.proof": proof,
        "marquee": " ✦ ".join(d["keywords"]) + " ✦",
        "about.statement": e(t(d["about"]["statement"], lang)),
        "about.story": "".join(f'<p class="about-p">{e(t(s, lang))}</p>' for s in d["about"]["story"]),
        "filters": filters, "all_projects_href": f"./{'projeler' if lang == 'tr' else 'projects'}/", "vitrin": "\n".join(vit), "arsiv": "\n".join(arc), "akademik": aka,
        "transfer.t1": e(t(tr_["title"], lang)[0]), "transfer.t2": e(t(tr_["title"], lang)[1]),
        "transfer.intro": e(t(tr_["intro"], lang)), "transfer.rows": rows,
        "soft.t1": e(t(d["softskills"]["title"], lang)[0]), "soft.t2": e(t(d["softskills"]["title"], lang)[1]),
        "soft.intro": e(t(d["softskills"]["intro"], lang)),
        "soft.items": "\n".join(f'''    <article class="soft-card" data-reveal><span class="soft-no mono">{i:02d}</span><h3>{e(t(x["skill"], lang))}</h3><p>{e(t(x["example"], lang))}</p><p class="soft-proof mono">{ui["proof"]}: {proof_links(x["proof"])}{"".join(f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(t(l["label"], lang))} ↗</a>' for l in x.get("links", []))}</p></article>''' for i, x in enumerate(d["softskills"]["items"], 1)),
        "skills": skills, "keywords": " — ".join(d["keywords"]),
        "experience": "\n".join(xp), "education": edu, "certificates": certs, "languages": langs,
        "socials": socials,
    }
    out = TEMPLATE
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    out = re.sub(r"\{\{ui\.(\w+)\}\}", lambda mm: ui[mm.group(1)], out)
    missing = re.findall(r"\{\{[^}]+\}\}", out)
    if missing:
        raise SystemExit(f"Doldurulmamış alanlar: {missing}")
    return out


(ROOT / "index.html").write_text(build("tr"), encoding="utf-8")
(ROOT / "en").mkdir(exist_ok=True)
(ROOT / "en/index.html").write_text(build("en"), encoding="utf-8")
extra = build_pages(ROOT, DATA, DETAILS, "tr") + build_pages(ROOT, DATA, DETAILS, "en")
print("Üretildi: index.html, en/index.html,", ", ".join(extra))
