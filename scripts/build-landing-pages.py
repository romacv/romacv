#!/usr/bin/env python3
"""Generate /ru (Russian copy of the home page) and the /hire, /ru/hire pages for resrom.com."""
import json, os, re, sys

ROOT = sys.argv[1]
SITE = "https://www.resrom.com"
PERSON = {"@id": f"{SITE}/#person"}


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"


def page(*, lang, path, title, desc, h1, sub, body, graph, alt_path, nav, footer_note):
    intro, sections = split_body(body)
    url = SITE + path
    alt_lang = "en" if lang == "ru" else "ru"
    en_url = url if lang == "en" else SITE + alt_path
    ru_url = url if lang == "ru" else SITE + alt_path
    locale = "ru_RU" if lang == "ru" else "en_US"
    prefix = "../" if path.count("/") > 1 else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
    <meta name="description" content="{desc}">
    <meta name="author" content="Roman Resenchuk">
    <meta name="theme-color" content="#f5f5f5">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
    <meta property="og:type" content="profile">
    <meta property="og:site_name" content="Roman Resenchuk">
    <meta property="og:locale" content="{locale}">
    <meta property="og:url" content="{url}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="{SITE}/img/avatar3.jpg">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="{SITE}/img/avatar3.jpg">
    <link rel="canonical" href="{url}">
    <link rel="alternate" hreflang="en" href="{en_url}">
    <link rel="alternate" hreflang="ru" href="{ru_url}">
    <link rel="alternate" hreflang="x-default" href="{en_url}">
    <link rel="icon" href="/favicon.ico" sizes="any">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <link rel="stylesheet" href="/css/style.css?v=20261215b">
    <link rel="stylesheet" href="/css/landing.css?v=20261215">
    <title>{title}</title>
    {ld({"@context": "https://schema.org", "@graph": graph})}
    <script type="module" src="/firebase-analytics.js"></script>
</head>

<body>
    <header>
        <div class="container">
            <div class="logo">
                <a href="{'/ru' if lang == 'ru' else '/'}">
                    <span class="logo-name">{'Роман Ресенчук' if lang == 'ru' else 'Roman Resenchuk'}<small> iOS/macOS &amp; Agentic AI Engineer</small></span>
                </a>
            </div>
            <div class="menu">
                <ul>
{nav}
                </ul>
            </div>
        </div>
    </header>

    <main>
        <div class="container landing">
            <section class="aboutme">
                <h1 class="page-title">{h1}</h1>
                <div class="row">
                    <div class="col-xl-4 col-md-5 photo">
                        <img src="/img/avatar3.jpg" class="img-fluid" alt="{'Роман Ресенчук' if lang == 'ru' else 'Roman Resenchuk'}">
                    </div>
                    <div class="col-xl-8 col-md-7">
                        <p><strong>{sub}</strong></p>
{intro}
                        <div class="links">
                            <a href="#contact" class="viewall">{'Связаться' if lang == 'ru' else 'Contact me'}</a>
                        </div>
                    </div>
                </div>
            </section>
{sections}
            <hr>
        </div>
    </main>

    <footer>{footer_note}<br>© <span id="current-year"></span></footer>
    <script>document.getElementById('current-year').textContent = new Date().getFullYear();</script>
</body>

</html>
"""


NAV_EN = """                    <li><a href="/projects">All projects</a></li>
                    <li><a href="/resume">Resume</a></li>
                    <li><a href="/#contact">Contact me</a></li>"""
NAV_RU = """                    <li><a href="/projects">Проекты</a></li>
                    <li><a href="/resume">Резюме</a></li>
                    <li><a href="/ru#contact">Контакты</a></li>"""
GLOBE = '<svg class="globe" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>'


def lang_switch(lang, en_url, ru_url):
    if lang == "en":
        return f'<a href="{ru_url}" class="footer-link lang-link" hreflang="ru" lang="ru" aria-label="Русская версия">{GLOBE}RU</a>'
    return f'<a href="{en_url}" class="footer-link lang-link" hreflang="en" lang="en" aria-label="English version">{GLOBE}EN</a>'


def footer(lang, en_url, ru_url):
    if lang == "ru":
        links = '<a href="/blog" class="footer-link">Блог</a> · <a href="/ru/hire" class="footer-link">Связаться</a>'
        names = "Роман Ресенчук · Roman Resenchuk"
    else:
        links = '<a href="/blog" class="footer-link">Blog</a> · <a href="/hire" class="footer-link">Work with me</a>'
        names = "Roman Resenchuk · Роман Ресенчук"
    return f"{links} · {lang_switch(lang, en_url, ru_url)}<br>{names}"


def split_body(body):
    """First block (before the first h2) is the intro next to the photo; each h2 starts a home-style section."""
    parts = re.split(r"\n(?=\s*<h2)", body)
    intro = "\n".join("        " + l for l in parts[0].split("\n"))
    out = []
    for part in parts[1:]:
        anchor = '            <a id="contact"></a>\n' if part is parts[-1] else ""
        out.append(f"{anchor}            <hr>\n            <section class=\"landing-sec\">\n{part}\n            </section>")
    return intro, "\n".join(out)


CONTACT_EN = """                <div class="contact-links">
                    <a href="/projects/contact"><img src="/img/envelope.svg" alt="">Contact form</a>
                    <a href="https://t.me/romacv" target="_blank" rel="noopener"><img src="/img/telegram.svg" alt="">@romacv</a>
                    <a href="https://www.linkedin.com/in/romanres" target="_blank" rel="noopener"><img src="/img/if_linkedin_386655.svg" alt="">LinkedIn</a>
                    <a href="/resume"><img src="/img/resume.svg" alt="">Resume</a>
                </div>"""
CONTACT_RU = CONTACT_EN.replace(">Contact form<", ">Форма связи<").replace(">Resume<", ">Резюме (англ.)<")


def faq_ld(pairs, path, lang):
    return {
        "@type": "FAQPage", "@id": f"{SITE}{path}#faq", "inLanguage": lang,
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs],
    }


def faq_html(pairs, heading):
    out = [f"                <h2>{heading}</h2>"]
    for q, a in pairs:
        out.append(f"                <h3>{q}</h3>\n                <p>{a}</p>")
    return "\n".join(out)


def webpage(path, name, lang, desc):
    return {"@type": "WebPage", "@id": f"{SITE}{path}#webpage", "url": SITE + path, "name": name,
            "description": desc, "inLanguage": lang, "about": PERSON, "dateModified": "2026-12-14",
            "isPartOf": {"@id": f"{SITE}/#website"}}


def service(path, sid, name, stype, desc):
    return {"@type": "Service", "@id": f"{SITE}/#{sid}", "name": name, "serviceType": stype,
            "description": desc, "provider": PERSON, "areaServed": "Worldwide", "url": SITE + path}


PAGES = []


# ---------- EN: /hire ----------
p = "/hire"
faq = [
    ("Are you available for hire?", "Yes. I am open to new roles and opportunities as a Senior iOS/macOS &amp; Agentic AI Engineer, full-time or contract, remote worldwide."),
    ("Which Apple frameworks do you work with?", "Swift, SwiftUI, UIKit, AppKit, Swift Concurrency, Core Data, CloudKit, StoreKit 2, Vision, Foundation Models, WidgetKit, HealthKit and ScreenCaptureKit."),
    ("Do you build MCP servers and Claude Code agents?", "Yes. I build remote MCP servers with OAuth on Cloudflare Workers, custom Claude Code agents and agent harnesses with rules, skills, subagents and hooks."),
    ("Where are you located?", "I am a digital nomad: I work remotely and am open to teams anywhere in the world."),
]
desc = "Roman Resenchuk, Senior iOS/macOS & Agentic AI Engineer: native Swift and SwiftUI apps, AI features, Claude Code agents and MCP servers. Open to new roles and opportunities, full-time or contract, remote worldwide."
PAGES.append(dict(
    file="hire.html", lang="en", path=p, alt_path="/ru/hire",
    title="Senior iOS/macOS &amp; Agentic AI Engineer for Hire | Roman Resenchuk", desc=desc.replace("&", "&amp;"),
    h1="Senior iOS/macOS &amp; Agentic AI Engineer, remote worldwide",
    sub="Open to new roles and opportunities, full-time or contract, remote worldwide.",
    body=f"""                <p>I am Roman Resenchuk. I have been building native apps for iPhone, iPad and Mac since 2011, today in Swift and SwiftUI, and I build the tooling that lets a team work with coding agents every day.</p>
                <h2 id="apple">iOS and macOS apps</h2>
                <ul>
                    <li>Native apps for iPhone, iPad, Apple Watch and Mac, from the first screen to App Store release.</li>
                    <li>Mac apps of any scale, from menu bar utilities to complex products, with AppKit and SwiftUI.</li>
                    <li>AI features in apps: Foundation Models, Vision and other on-device AI.</li>
                    <li>Architecture: SwiftUI with MVVM+C, feature modules, Swift Concurrency, CI/CD with Fastlane and Xcode Cloud.</li>
                    <li>Liquid Glass refactors of iOS and macOS apps ahead of the iOS 26 and macOS 26 launch.</li>
                </ul>
                <p>Proof: <a href="/project?name=cloudshots">CloudShots</a>, my screenshot manager for iPhone, iPad, Mac and Apple Watch with one shared Swift package for three apps and 2,800+ tests; <a href="/project?name=bettermonitor">Better Monitor</a>, a macOS menu bar app; Paste, the clipboard manager for Mac, iPhone and iPad, where I shipped on-device AI features, Power Search and the Paste 6 Liquid Glass redesign. Led iOS teams of up to 7 and shipped 100+ iOS apps.</p>
                <h2 id="agents">AI agents and MCP servers</h2>
                <ul>
                    <li>Custom Claude Code agents and agent harnesses: rules, skills, subagents and hooks.</li>
                    <li>Remote MCP servers with OAuth on Cloudflare Workers, and MCP servers built into apps.</li>
                    <li>Long-running autonomous agents and multi-agent orchestration with code review and checks.</li>
                    <li>LLM API integrations.</li>
                </ul>
                <p>Proof: <a href="https://github.com/romacv/marcus-source-code">Marcus</a>, an open-source remote MCP memory server with 120+ tests; open-source tools for Claude Code (<a href="https://github.com/romacv/claude-usage-guard">Claude Usage Guard</a>, <a href="https://github.com/romacv/claude-plan-usage-statusline">Plan Usage Statusline</a>); at Paste I brought custom Claude Code agents into the team's workflow and helped launch Paste MCP, the app's built-in MCP server. Details in the <a href="/resume">resume</a>.</p>
                <h2>Working with me, you'll get</h2>
                <ul>
                    <li>responsible attitude</li>
                    <li>polite, clear communication</li>
                    <li>efficiency and compliance</li>
                </ul>
{faq_html(faq, "FAQ")}
                <h2>Work with me</h2>
{CONTACT_EN}""",
    graph=[webpage(p, "Senior iOS/macOS & Agentic AI Engineer for Hire", "en", desc),
           service(p, "service-apple", "iOS and macOS app development", "iOS developer, macOS developer",
                   "Native iPhone, iPad, Apple Watch and Mac apps in Swift and SwiftUI, from concept to App Store release."),
           service(p, "service-agents", "Agentic AI development", "Agentic AI engineer, AI agent harness development, MCP server development",
                   "Custom Claude Code agents, agent harnesses, MCP servers and LLM API integrations."),
           faq_ld(faq, p, "en")],
))

# ---------- RU: /ru/hire ----------
p = "/ru/hire"
faq = [
    ("Вы открыты к новым предложениям?", "Да. Открыт к новым ролям и проектам как Senior iOS/macOS &amp; Agentic AI Engineer: полная занятость или контракт, удалённо, по всему миру."),
    ("С какими технологиями Apple вы работаете?", "Swift, SwiftUI, UIKit, AppKit, Swift Concurrency, Core Data, CloudKit, StoreKit 2, Vision, Foundation Models, WidgetKit, HealthKit."),
    ("Вы делаете MCP-серверы и агентов для Claude Code?", "Да: удалённые MCP-серверы с OAuth на Cloudflare Workers, собственные агенты Claude Code и обвязку для них с правилами, скиллами, сабагентами и хуками."),
    ("Где вы находитесь?", "Я digital nomad: работаю удалённо и рассматриваю команды из любой страны."),
]
desc = "Роман Ресенчук, Senior iOS/macOS & Agentic AI Engineer: приложения на Swift и SwiftUI, AI-функции, агенты Claude Code и MCP-серверы. Открыт к новым ролям и проектам: полная занятость или контракт, удалённо, по всему миру."
PAGES.append(dict(
    file="ru/hire.html", lang="ru", path=p, alt_path="/hire",
    title="Senior iOS/macOS-разработчик и разработчик ИИ-агентов, удалённо | Роман Ресенчук", desc=desc.replace("&", "&amp;"),
    h1="Senior iOS/macOS &amp; Agentic AI Engineer, удалённо по всему миру",
    sub="Открыт к новым ролям и проектам: полная занятость или контракт, удалённо.",
    body=f"""                <p>Меня зовут Роман Ресенчук. С 2011 года делаю нативные приложения для iPhone, iPad и Mac, сейчас на Swift и SwiftUI, и инструменты, с которыми команда каждый день работает с ИИ-агентами.</p>
                <h2 id="apple">Приложения для iOS и macOS</h2>
                <ul>
                    <li>Нативные приложения для iPhone, iPad, Apple Watch и Mac, от первого экрана до App Store.</li>
                    <li>Приложения для macOS любого масштаба на AppKit и SwiftUI.</li>
                    <li>AI-функции в приложениях: Foundation Models, Vision и другие on-device модели.</li>
                    <li>Архитектура: SwiftUI с MVVM+C, фиче-модули, Swift Concurrency, CI/CD на Fastlane и Xcode Cloud.</li>
                    <li>До выхода iOS 26 и macOS 26 переводил приложения на Liquid Glass.</li>
                </ul>
                <p>Проекты: <a href="/project?name=cloudshots">CloudShots</a>, мой менеджер скриншотов для iPhone, iPad, Mac и Apple Watch, один Swift-пакет на три приложения и 2 800+ тестов; <a href="/project?name=bettermonitor">Better Monitor</a> для строки меню macOS; Paste, менеджер буфера обмена для Mac, iPhone и iPad: on-device AI-функции, Power Search и редизайн Paste 6 под Liquid Glass. Руководил iOS-командами до 7 человек, выпустил 100+ iOS-приложений.</p>
                <h2 id="agents">ИИ-агенты и MCP-серверы</h2>
                <ul>
                    <li>Собственные агенты Claude Code и обвязка для них: правила, скиллы, сабагенты, хуки.</li>
                    <li>Удалённые MCP-серверы с OAuth на Cloudflare Workers и MCP-серверы внутри приложений.</li>
                    <li>Долгоживущие автономные агенты и связки из нескольких агентов с ревью и проверками.</li>
                    <li>Интеграции с LLM API.</li>
                </ul>
                <p>Проекты: <a href="https://github.com/romacv/marcus-source-code">Marcus</a>, open source MCP-сервер памяти, 120+ тестов; open source инструменты для Claude Code (<a href="https://github.com/romacv/claude-usage-guard">Claude Usage Guard</a>, <a href="https://github.com/romacv/claude-plan-usage-statusline">Plan Usage Statusline</a>); в Paste встроил агентов Claude Code в работу команды и участвовал в запуске Paste MCP. Подробнее в <a href="/resume">резюме</a>.</p>
                <h2>Работая со мной, вы получаете</h2>
                <ul>
                    <li>ответственное отношение к задаче</li>
                    <li>понимание и вежливость</li>
                    <li>эффективность работы и соблюдение договорённостей</li>
                </ul>
{faq_html(faq, "Вопросы")}
                <h2>Связаться</h2>
{CONTACT_RU}""",
    graph=[webpage(p, "Senior iOS/macOS & Agentic AI Engineer: открыт к новым ролям и проектам", "ru", desc), faq_ld(faq, p, "ru")],
))

for d in PAGES:
    nav = (NAV_RU if d["lang"] == "ru" else NAV_EN).replace("{alt}", d["alt_path"])
    en_url = d["path"] if d["lang"] == "en" else d["alt_path"]
    ru_url = d["path"] if d["lang"] == "ru" else d["alt_path"]
    foot = footer(d["lang"], en_url, ru_url)
    html = page(lang=d["lang"], path=d["path"], title=d["title"], desc=d["desc"], h1=d["h1"], sub=d["sub"],
                body=d["body"], graph=d["graph"], alt_path=d["alt_path"], nav=nav, footer_note=foot)
    out = os.path.join(ROOT, d["file"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)
    print("wrote", d["file"])


# ---------- /ru: Russian copy of the home page, same design ----------
RU_DESC = "Роман Ресенчук (Roman Resenchuk), Senior iOS/macOS &amp; Agentic AI Engineer. Открыт к новым ролям и проектам: полная занятость или контракт, удалённо, по всему миру. Платформы Apple с 2011 года: Swift, SwiftUI, AI-функции, MCP-серверы, ИИ-агенты."
EN_DESC = "Roman Resenchuk, Senior iOS/macOS &amp; Agentic AI Engineer, open to new roles and opportunities, full-time or contract, remote worldwide. On Apple platforms since 2011: Swift, SwiftUI, AI features, MCP servers, coding agents."
RU_TITLE = "Роман Ресенчук | Senior iOS/macOS &amp; Agentic AI Engineer"
EN_TITLE = "Roman Resenchuk | Senior iOS/macOS &amp; Agentic AI Engineer"
RU_HOME = [
    ('<html lang="en">', '<html lang="ru">'),
    ('content="senior iOS engineer, senior iOS developer, macOS engineer, iOS developer resume, remote iOS engineer, Apple Intelligence developer, agentic AI developer, coding agents, Claude Code, Codex, Cursor, MCP server, Model Context Protocol, Foundation Models, Core ML, Swift, SwiftUI, Swift Concurrency, AppKit"',
     'content="Роман Ресенчук, iOS-разработчик, senior iOS-разработчик, macOS-разработчик, удалённая работа iOS, разработчик ИИ-агентов, агентная разработка, Claude Code, Codex, MCP-сервер, Swift, SwiftUI, AppKit"'),
    (EN_DESC, RU_DESC),
    ('<meta property="og:site_name" content="Roman Resenchuk">', '<meta property="og:site_name" content="Роман Ресенчук">'),
    ('content="en_US"', 'content="ru_RU"'),
    ('<meta property="og:url" content="https://www.resrom.com/">', '<meta property="og:url" content="https://www.resrom.com/ru">'),
    ('<meta name="twitter:url" content="https://www.resrom.com/">', '<meta name="twitter:url" content="https://www.resrom.com/ru">'),
    ('<link rel="canonical" href="https://www.resrom.com/">', '<link rel="canonical" href="https://www.resrom.com/ru">'),
    (EN_TITLE, RU_TITLE),
    ('<meta property="og:image:alt" content="Roman Resenchuk">', '<meta property="og:image:alt" content="Роман Ресенчук">'),
    ('<a href="/">\n                    <h1>Roman Resenchuk<small>', '<a href="/ru">\n                    <h1>Роман Ресенчук<small>'),
    ('<li><a href="/projects">All projects</a></li>', '<li><a href="/projects">Проекты</a></li>'),
    ('<li><a href="/resume">Resume</a></li>', '<li><a href="/resume">Резюме</a></li>'),
    ('<li><a href="/#about">About me</a></li>', '<li><a href="/ru#about">Обо мне</a></li>'),
    ('<li><a href="/#contact">Contact me</a></li>', '<li><a href="/ru#contact">Контакты</a></li>'),
    ('<h2>About me</h2>', '<h2>Обо мне</h2>'),
    ('class="img-fluid" alt="Roman Resenchuk"', 'class="img-fluid" alt="Роман Ресенчук"'),
    ("""<p><strong>Senior iOS/macOS engineer and agentic AI developer.</strong> I have been building native
                            apps for iPhone, iPad and Mac since 2011, today in Swift and SwiftUI. I am open to new roles and
                            opportunities, full-time or contract, remote worldwide.</p>""",
     """<p><strong>Senior iOS/macOS-инженер и разработчик ИИ-агентов.</strong> С 2011 года делаю нативные
                            приложения для iPhone, iPad и Mac, сейчас на Swift и SwiftUI. Открыт к новым ролям
                            и проектам: полная занятость или контракт, удалённо, по всему миру.</p>"""),
    ("""<p>Lately I have focused on AI features and agentic development. I build AI features into iOS and
                            macOS apps, and agent tooling: custom Claude Code agents, harnesses and MCP servers. Ahead of the
                            iOS 26 and macOS 26 launch I did large Liquid Glass refactors of iOS and macOS apps. I have
                            brought custom agents into a team's daily workflow and helped launch an app's built-in MCP
                            server. Some of my tools are open source, and I write about this work in the
                            <a href="/blog">blog</a>.</p>""",
     """<p>Последнее время занимаюсь AI-функциями и агентной разработкой. Встраиваю AI-функции в приложения
                            для iOS и macOS и делаю инструменты для агентов: собственные агенты Claude Code, обвязку для них
                            и MCP-серверы. До выхода iOS 26 и macOS 26 делал большой рефакторинг приложений для iOS
                            и macOS под Liquid Glass. Встроил собственных агентов в ежедневную работу команды и участвовал в
                            запуске MCP-сервера внутри приложения. Часть моих инструментов в open source, а о работе пишу в
                            <a href="/blog">блоге</a>.</p>"""),
    ("""<p>Earlier I led iOS teams of up to 7, moved a large app to SwiftUI with MVVM+C and feature
                            modules, set up CI/CD and shipped 100+ iOS apps. I also ship my own apps, such as CloudShots
                            and Better Monitor, from design to the App Store.</p>""",
     """<p>Раньше руководил iOS-командами до 7 человек, перевёл большое приложение на SwiftUI с MVVM+C и
                            фиче-модулями, настроил CI/CD и выпустил 100+ iOS-приложений. Ещё выпускаю свои приложения,
                            например CloudShots и Better Monitor, от дизайна до App Store.</p>"""),
    ('<a href="#contact" class="viewall">Work with me</a>', '<a href="#contact" class="viewall">Связаться</a>'),
    ('<h2>What I build</h2>', '<h2>Что я делаю</h2>'),
    ("""<p>My main expertise is native iOS and macOS development: apps for iPhone, iPad, Mac and Apple
                    Watch, from concept to App Store release, with AI features. I also build the rest of a product: Android apps, web frontends,
                    backends on Firebase and Cloudflare Workers, serverless functions and databases. And I do
                    agentic AI development: agent harnesses, custom coding agents, MCP servers and LLM API
                    integrations.</p>""",
     """<p>Моя основная экспертиза: нативная разработка под iOS и macOS, приложения для iPhone, iPad, Mac и
                    Apple Watch от идеи до релиза в App Store, с AI-функциями. Делаю и остальные части продукта:
                    Android-приложения, веб-фронтенд, бэкенд на Firebase и Cloudflare Workers, serverless-функции и базы
                    данных. И занимаюсь агентной разработкой: обвязка для агентов, собственные агенты для разработки,
                    MCP-серверы и интеграции с LLM API.</p>"""),
    ('<a href="/hire#apple" class="build-card-link">Mobile apps</a>', '<a href="/ru/hire#apple" class="build-card-link">Мобильные приложения</a>'),
    ('<p>iPhone, iPad and Apple Watch apps, widgets and subscriptions.</p>', '<p>Приложения для iPhone, iPad и Apple Watch, виджеты и подписки.</p>'),
    ('<a href="/hire#apple" class="build-card-link">macOS apps</a>', '<a href="/ru/hire#apple" class="build-card-link">Приложения для macOS</a>'),
    ('<p>macOS apps of any scale, from utilities to complex products.</p>', '<p>Приложения для macOS любого масштаба, от утилит до сложных продуктов.</p>'),
    ('<a href="/hire#agents" class="build-card-link">AI agents</a>', '<a href="/ru/hire#agents" class="build-card-link">ИИ-агенты</a>'),
    ('<p>Agent harnesses, custom coding agents and MCP servers.</p>', '<p>Обвязка для агентов, собственные агенты для разработки и MCP-серверы.</p>'),
    ('aria-label="Previous"', 'aria-label="Назад"'),
    ('aria-label="Next"', 'aria-label="Вперёд"'),
    ('aria-label="What I build slides"', 'aria-label="Слайды: что я делаю"'),
    ('aria-label="Show Mobile apps"', 'aria-label="Показать: мобильные приложения"'),
    ('aria-label="Show macOS apps"', 'aria-label="Показать: приложения для macOS"'),
    ('aria-label="Show AI agents"', 'aria-label="Показать: ИИ-агенты"'),
    ('<h2>Top projects</h2>', '<h2>Лучшие проекты</h2>'),
    ('href="project?name=', 'href="/project?name='),
    ('<a href="projects" class="viewall">SHOW ALL PROJECTS</a>', '<a href="/projects" class="viewall">ВСЕ ПРОЕКТЫ</a>'),
    ('<h2>Skills</h2>', '<h2>Навыки</h2>'),
    ('<h3>Platforms</h3>', '<h3>Платформы</h3>'),
    ('<h3>Languages</h3>', '<h3>Языки</h3>'),
    ('<h3>Backend</h3>', '<h3>Бэкенд</h3>'),
    ('<h3>Frameworks</h3>', '<h3>Фреймворки</h3>'),
    ('<h3>Tools</h3>', '<h3>Инструменты</h3>'),
    ('<h3>AI tools</h3>', '<h3>AI-инструменты</h3>'),
    ('<span>Web</span>', '<span>Веб</span>'),
    ('<span>Serverless functions</span>', '<span>Serverless-функции</span>'),
    ('<span>Databases</span>', '<span>Базы данных</span>'),
    ('<span>AI agents</span>', '<span>ИИ-агенты</span>'),
    ('<span>Local LLMs</span>', '<span>Локальные LLM</span>'),
    ('<h2 style="text-align: center;">CONTACT ME</h2>', '<h2 style="text-align: center;">КОНТАКТЫ</h2>'),
    ('<p>I am open to new roles and opportunities:</p>', '<p>Открыт к новым ролям и проектам:</p>'),
    ('<li>· A Senior iOS/macOS &amp; Agentic AI Engineer role</li>', '<li>· Позиция Senior iOS/macOS &amp; Agentic AI Engineer</li>'),
    ('<li>· Full-time or contract, remote worldwide</li>', '<li>· Полная занятость или контракт, удалённо, по всему миру</li>'),
    ('<li>· Native apps for iPhone, iPad and Mac</li>', '<li>· Работа над нативными приложениями для iPhone, iPad и Mac</li>'),
    ('<li>· AI features in apps, MCP and coding agents</li>', '<li>· Работа с AI-функциями в приложениях, MCP и агентами</li>'),
    ("""<p style="text-align: center;">If your team builds for Apple platforms, let's talk.</p>""",
     """<p style="text-align: center;">Если ваша команда делает продукты для платформ Apple, давайте поговорим.</p>"""),
    ('<img src="img/envelope.svg" alt="Contact form">\n                                Contact form',
     '<img src="img/envelope.svg" alt="Форма связи">\n                                Форма связи'),
    ('<img src="img/resume.svg" alt="resume">\n                                My Resume',
     '<img src="img/resume.svg" alt="Резюме">\n                                Резюме (англ.)'),
]


def build_ru_home():
    src = open(os.path.join(ROOT, "index.html")).read()
    for en, ru in RU_HOME:
        assert en in src, f"index.html changed, update RU_HOME: {en[:70]!r}"
        src = src.replace(en, ru)
    # structured data: Russian profile page about the same person
    graph = [{"@type": "ProfilePage", "@id": f"{SITE}/ru#profile", "url": f"{SITE}/ru", "inLanguage": "ru",
              "dateModified": "2026-12-15", "isPartOf": {"@id": f"{SITE}/#website"},
              "mainEntity": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Роман Ресенчук",
                             "alternateName": "Roman Resenchuk", "jobTitle": "Senior iOS/macOS & Agentic AI Engineer",
                             "url": SITE + "/ru", "image": f"{SITE}/img/avatar3.jpg"}}]
    src = re.sub(r'<script type="application/ld\+json">.*?</script>',
                 lambda m: ld({"@context": "https://schema.org", "@graph": graph}), src, count=1, flags=re.S)
    src = re.sub(r"<footer>.*?<br>Roman Resenchuk · Роман Ресенчук<br>",
                 lambda m: "<footer>" + footer("ru", "/", "/ru") + "<br>", src, count=1, flags=re.S)
    assert "Roman Resenchuk · Роман Ресенчук" not in src and "lang-link" in src
    open(os.path.join(ROOT, "ru.html"), "w").write(src)
    print("wrote ru.html")


build_ru_home()
