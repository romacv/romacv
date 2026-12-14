#!/usr/bin/env python3
"""Generate /ru and the four hire landing pages for resrom.com."""
import json, os, sys

ROOT = sys.argv[1]
SITE = "https://www.resrom.com"
PERSON = {"@id": f"{SITE}/#person"}


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"


def page(*, lang, path, title, desc, h1, sub, body, graph, alt_path, nav, footer_note):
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
    <link rel="stylesheet" href="/css/style.css?v=20261214">
    <link rel="stylesheet" href="/css/landing.css?v=20261214">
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
            <article>
                <h1>{h1}</h1>
                <p class="landing-sub">{sub}</p>
{body}
            </article>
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
GLOBE = '<svg class="globe" viewBox="0 0 24 24" width="13" height="13" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M2.5 12h19M12 2.5c2.6 2.8 3.9 6 3.9 9.5s-1.3 6.7-3.9 9.5c-2.6-2.8-3.9-6-3.9-9.5s1.3-6.7 3.9-9.5z" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
FOOT_EN = '<a href="/blog" class="footer-link">Blog</a> · <a href="{alt}" class="footer-link lang-link" hreflang="ru" lang="ru">' + GLOBE + 'Русский</a><br>Roman Resenchuk · Роман Ресенчук'
FOOT_RU = '<a href="/blog" class="footer-link">Блог</a> · <a href="{alt}" class="footer-link lang-link" hreflang="en" lang="en">' + GLOBE + 'English</a><br>Роман Ресенчук · Roman Resenchuk'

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

# ---------- EN: iOS/macOS developer ----------
p = "/ios-macos-developer"
faq = [
    ("Is Roman Resenchuk available for hire?", "Yes. He is actively looking for a full-time role as a Senior iOS/macOS &amp; Agentic AI Engineer, remote worldwide."),
    ("Which Apple frameworks does he work with?", "Swift, SwiftUI, UIKit, AppKit, Swift Concurrency, Core Data, CloudKit, StoreKit 2, Vision, Foundation Models, WidgetKit, HealthKit and ScreenCaptureKit."),
    ("Does he build macOS apps too?", "Yes. He builds Mac apps from menu bar utilities to large products, for example Better Monitor and the Mac app of CloudShots."),
    ("Where is he located?", "He works remotely and is open to teams anywhere in the world."),
]
desc = "Roman Resenchuk, Senior iOS/macOS developer on Apple platforms since 2011: Swift, SwiftUI, AppKit, AI features in apps. Actively looking for a full-time role, remote worldwide."
PAGES.append(dict(
    file="ios-macos-developer.html", lang="en", path=p, alt_path="/ru/ios-macos-developer",
    title="Senior iOS/macOS Developer for Hire, Remote | Roman Resenchuk", desc=desc,
    h1="Senior iOS and macOS developer for a full-time remote role",
    sub="Available now for a full-time role, remote worldwide.",
    body=f"""                <p>I am Roman Resenchuk, a Senior iOS/macOS &amp; Agentic AI Engineer. I have been building native apps for iPhone, iPad and Mac since 2011, today in Swift and SwiftUI.</p>
                <h2>What I do</h2>
                <ul>
                    <li>Native apps for iPhone, iPad, Apple Watch and Mac, from the first screen to App Store release.</li>
                    <li>Mac apps of any scale, from menu bar utilities to complex products, with AppKit and SwiftUI.</li>
                    <li>AI features in apps: Foundation Models, Vision and other on-device AI.</li>
                    <li>Architecture: SwiftUI with MVVM+C, feature modules, Swift Concurrency, CI/CD with Fastlane and Xcode Cloud.</li>
                    <li>Large refactors: I did Liquid Glass refactors of iOS and macOS apps ahead of the iOS 26 and macOS 26 launch.</li>
                </ul>
                <h2>Proof</h2>
                <ul>
                    <li><a href="/project?name=cloudshots">CloudShots</a>: my own screenshot manager for iPhone, iPad, Mac and Apple Watch with on-device text search, one shared Swift package for three apps and 2,800+ tests.</li>
                    <li><a href="/project?name=bettermonitor">Better Monitor</a>: a macOS menu bar app that makes an external monitor feel like the built-in display.</li>
                    <li>Paste, the clipboard manager for Mac, iPhone and iPad: on-device AI features, Power Search and the Paste 6 Liquid Glass redesign. Details in the <a href="/resume">resume</a>.</li>
                    <li>Led iOS teams of up to 7 and shipped 100+ iOS apps. <a href="/projects">All projects</a>.</li>
                </ul>
{faq_html(faq, "FAQ")}
                <h2>Hire me</h2>
                <p>If your team builds for Apple platforms, write to me.</p>
{CONTACT_EN}
                <p>Also: <a href="/ai-agent-engineer">Agentic AI engineer: Claude Code agents and MCP servers</a>.</p>""",
    graph=[webpage(p, "Senior iOS/macOS Developer for Hire", "en", desc),
           service(p, "service-apple", "iOS and macOS app development", "iOS developer, macOS developer",
                   "Native iPhone, iPad, Apple Watch and Mac apps in Swift and SwiftUI, from concept to App Store release."),
           faq_ld(faq, p, "en")],
))

# ---------- EN: AI agent engineer ----------
p = "/ai-agent-engineer"
faq = [
    ("Is Roman Resenchuk available for hire?", "Yes. He is actively looking for a full-time role as a Senior iOS/macOS &amp; Agentic AI Engineer, remote worldwide."),
    ("Does he build MCP servers and Claude Code agents?", "Yes. He builds remote MCP servers with OAuth on Cloudflare Workers, custom Claude Code agents and agent harnesses with rules, skills, subagents and hooks."),
    ("Has he brought coding agents into a team?", "Yes. He brought custom Claude Code agents and an engineering wiki kept up by agents into a product team's daily workflow, and helped launch an app's built-in MCP server."),
    ("Where is he located?", "He works remotely and is open to teams anywhere in the world."),
]
desc = "Roman Resenchuk, agentic AI engineer: Claude Code agents, agent harnesses and MCP servers, plus native iOS/macOS apps. Actively looking for a full-time role, remote worldwide."
PAGES.append(dict(
    file="ai-agent-engineer.html", lang="en", path=p, alt_path="/ru/ai-agent-engineer",
    title="Agentic AI Engineer: Claude Code, MCP Servers, AI Agents | Roman Resenchuk", desc=desc,
    h1="Agentic AI engineer: Claude Code agents, agent harnesses and MCP servers",
    sub="Available now for a full-time role, remote worldwide.",
    body=f"""                <p>I am Roman Resenchuk, a Senior iOS/macOS &amp; Agentic AI Engineer. Besides native Apple apps, I build the tooling that lets a team work with coding agents every day.</p>
                <h2>What I do</h2>
                <ul>
                    <li>Custom Claude Code agents and agent harnesses: rules, skills, subagents and hooks.</li>
                    <li>Remote MCP servers with OAuth on Cloudflare Workers, and MCP servers built into apps.</li>
                    <li>Long-running autonomous agents and multi-agent orchestration with code review and checks.</li>
                    <li>LLM API integrations and AI features inside iOS and macOS apps.</li>
                </ul>
                <h2>Proof</h2>
                <ul>
                    <li><a href="https://github.com/romacv/marcus-source-code">Marcus: Second Brain</a>: an open-source remote MCP memory server with OAuth on Cloudflare Workers and 120+ tests.</li>
                    <li><a href="https://github.com/romacv/claude-usage-guard">Claude Usage Guard</a> and <a href="https://github.com/romacv/claude-plan-usage-statusline">Claude Code Plan Usage Statusline</a>: open-source tools for Claude Code.</li>
                    <li>Paste: brought custom Claude Code agents into the team's workflow and helped launch Paste MCP, the app's built-in MCP server. Details in the <a href="/resume">resume</a>.</li>
                    <li>Posts on this work in the <a href="/blog">blog</a>.</li>
                </ul>
{faq_html(faq, "FAQ")}
                <h2>Hire me</h2>
                <p>If your team wants coding agents in its daily work, write to me.</p>
{CONTACT_EN}
                <p>Also: <a href="/ios-macos-developer">Senior iOS and macOS developer</a>.</p>""",
    graph=[webpage(p, "Agentic AI Engineer: Claude Code, MCP Servers, AI Agents", "en", desc),
           service(p, "service-agents", "Agentic AI development", "Agentic AI engineer, AI agent harness development, MCP server development",
                   "Custom Claude Code agents, agent harnesses, MCP servers and LLM API integrations."),
           faq_ld(faq, p, "en")],
))

# ---------- RU: iOS/macOS ----------
p = "/ru/ios-macos-developer"
faq = [
    ("Роман Ресенчук сейчас ищет работу?", "Да. Он в активном поиске работы на позицию Senior iOS/macOS &amp; Agentic AI Engineer: полная занятость, только удалённо, по всему миру."),
    ("С какими технологиями Apple он работает?", "Swift, SwiftUI, UIKit, AppKit, Swift Concurrency, Core Data, CloudKit, StoreKit 2, Vision, Foundation Models, WidgetKit, HealthKit."),
    ("Делает ли он приложения для macOS?", "Да, от утилит в строке меню до больших продуктов, например Better Monitor и Mac-версия CloudShots."),
    ("Где он находится?", "Работает удалённо и рассматривает команды из любой страны."),
]
desc = "Роман Ресенчук, Senior iOS/macOS-разработчик с 2011 года: Swift, SwiftUI, AppKit, AI-функции в приложениях. В активном поиске работы: полная занятость, удалённо, по всему миру."
PAGES.append(dict(
    file="ru/ios-macos-developer.html", lang="ru", path=p, alt_path="/ios-macos-developer",
    title="iOS/macOS-разработчик, Senior, удалённо | Роман Ресенчук", desc=desc,
    h1="Senior iOS/macOS-разработчик: Swift и SwiftUI, удалённо",
    sub="Ищу работу: полная занятость, только удалённо, по всему миру.",
    body=f"""                <p>Меня зовут Роман Ресенчук, я Senior iOS/macOS &amp; Agentic AI Engineer. С 2011 года делаю нативные приложения для iPhone, iPad и Mac, сейчас на Swift и SwiftUI.</p>
                <h2>Что делаю</h2>
                <ul>
                    <li>Нативные приложения для iPhone, iPad, Apple Watch и Mac, от первого экрана до App Store.</li>
                    <li>Приложения для macOS любого масштаба на AppKit и SwiftUI.</li>
                    <li>AI-функции в приложениях: Foundation Models, Vision и другие on-device модели.</li>
                    <li>Архитектура: SwiftUI с MVVM+C, фиче-модули, Swift Concurrency, CI/CD на Fastlane и Xcode Cloud.</li>
                    <li>Большие рефакторинги: до выхода iOS 26 и macOS 26 переводил приложения на Liquid Glass.</li>
                </ul>
                <h2>Проекты</h2>
                <ul>
                    <li><a href="/project?name=cloudshots">CloudShots</a>: мой менеджер скриншотов для iPhone, iPad, Mac и Apple Watch с поиском по тексту, один Swift-пакет на три приложения и 2 800+ тестов.</li>
                    <li><a href="/project?name=bettermonitor">Better Monitor</a>: приложение для строки меню macOS, которое делает внешний монитор похожим на встроенный экран.</li>
                    <li>Paste, менеджер буфера обмена для Mac, iPhone и iPad: on-device AI-функции, Power Search и редизайн Paste 6 под Liquid Glass. Подробнее в <a href="/resume">резюме</a>.</li>
                    <li>Руководил iOS-командами до 7 человек, выпустил 100+ iOS-приложений. <a href="/projects">Все проекты</a>.</li>
                </ul>
{faq_html(faq, "Вопросы")}
                <h2>Связаться</h2>
{CONTACT_RU}
                <p>Ещё: <a href="/ru/ai-agent-engineer">разработчик ИИ-агентов: Claude Code и MCP-серверы</a>.</p>""",
    graph=[webpage(p, "iOS/macOS-разработчик, Senior, удалённо", "ru", desc), faq_ld(faq, p, "ru")],
))

# ---------- RU: AI agents ----------
p = "/ru/ai-agent-engineer"
faq = [
    ("Роман Ресенчук сейчас ищет работу?", "Да. Он в активном поиске работы на позицию Senior iOS/macOS &amp; Agentic AI Engineer: полная занятость, только удалённо, по всему миру."),
    ("Делает ли он MCP-серверы и агентов для Claude Code?", "Да: удалённые MCP-серверы с OAuth на Cloudflare Workers, собственные агенты Claude Code и обвязку для них с правилами, скиллами, сабагентами и хуками."),
    ("Внедрял ли он агентов в команду?", "Да. Встраивал собственных агентов Claude Code и инженерную вики, которую ведут агенты, в ежедневную работу продуктовой команды, участвовал в запуске встроенного MCP-сервера приложения."),
    ("Где он находится?", "Работает удалённо и рассматривает команды из любой страны."),
]
desc = "Роман Ресенчук, разработчик ИИ-агентов: агенты Claude Code, обвязка для агентов, MCP-серверы, а также iOS/macOS. В активном поиске работы: полная занятость, удалённо, по всему миру."
PAGES.append(dict(
    file="ru/ai-agent-engineer.html", lang="ru", path=p, alt_path="/ai-agent-engineer",
    title="Разработчик ИИ-агентов: Claude Code, MCP-серверы | Роман Ресенчук", desc=desc,
    h1="Разработчик ИИ-агентов: Claude Code, обвязка для агентов и MCP-серверы",
    sub="Ищу работу: полная занятость, только удалённо, по всему миру.",
    body=f"""                <p>Меня зовут Роман Ресенчук, я Senior iOS/macOS &amp; Agentic AI Engineer. Кроме нативных приложений Apple, делаю инструменты, с которыми команда каждый день работает с ИИ-агентами.</p>
                <h2>Что делаю</h2>
                <ul>
                    <li>Собственные агенты Claude Code и обвязка для них: правила, скиллы, сабагенты, хуки.</li>
                    <li>Удалённые MCP-серверы с OAuth на Cloudflare Workers и MCP-серверы внутри приложений.</li>
                    <li>Долгоживущие автономные агенты и связки из нескольких агентов с ревью и проверками.</li>
                    <li>Интеграции с LLM API и AI-функции в приложениях для iOS и macOS.</li>
                </ul>
                <h2>Проекты</h2>
                <ul>
                    <li><a href="https://github.com/romacv/marcus-source-code">Marcus: Second Brain</a>: open source MCP-сервер памяти с OAuth на Cloudflare Workers, 120+ тестов.</li>
                    <li><a href="https://github.com/romacv/claude-usage-guard">Claude Usage Guard</a> и <a href="https://github.com/romacv/claude-plan-usage-statusline">Claude Code Plan Usage Statusline</a>: open source инструменты для Claude Code.</li>
                    <li>Paste: встроил агентов Claude Code в работу команды и участвовал в запуске Paste MCP, встроенного MCP-сервера приложения. Подробнее в <a href="/resume">резюме</a>.</li>
                </ul>
{faq_html(faq, "Вопросы")}
                <h2>Связаться</h2>
{CONTACT_RU}
                <p>Ещё: <a href="/ru/ios-macos-developer">Senior iOS/macOS-разработчик</a>.</p>""",
    graph=[webpage(p, "Разработчик ИИ-агентов: Claude Code, MCP-серверы", "ru", desc), faq_ld(faq, p, "ru")],
))

# ---------- RU: /ru profile ----------
p = "/ru"
desc = "Роман Ресенчук (Roman Resenchuk), Senior iOS/macOS & Agentic AI Engineer. В активном поиске работы: полная занятость, только удалённо, по всему миру. Платформы Apple с 2011 года: Swift, SwiftUI, AI-функции, MCP-серверы, ИИ-агенты."
person_ru = {
    "@type": "Person", "@id": f"{SITE}/#person", "name": "Роман Ресенчук", "alternateName": "Roman Resenchuk",
    "jobTitle": "Senior iOS/macOS & Agentic AI Engineer", "url": SITE + "/", "image": f"{SITE}/img/avatar3.jpg",
}
PAGES.append(dict(
    file="ru.html", lang="ru", path=p, alt_path="/",
    title="Роман Ресенчук | Senior iOS/macOS &amp; Agentic AI Engineer", desc=desc.replace("&", "&amp;"),
    h1="Роман Ресенчук",
    sub="Senior iOS/macOS &amp; Agentic AI Engineer · Remote (worldwide)",
    body=f"""                <p><strong>Я в активном поиске работы: полная занятость, только удалённо, по всему миру.</strong></p>
                <p>Разрабатываю нативные приложения для iPhone, iPad и Mac с 2011 года, сейчас на Swift и SwiftUI. Последнее время занимаюсь AI-функциями в приложениях и агентной разработкой: собственные агенты Claude Code, обвязка для агентов и MCP-серверы. До выхода iOS 26 и macOS 26 делал большой рефакторинг приложений для iOS и macOS под Liquid Glass.</p>
                <h2>Опыт</h2>
                <ul>
                    <li>Paste, Senior iOS/macOS Developer, Agentic AI (2025–2026): on-device AI-функции, Power Search, агенты Claude Code в работе команды, Paste MCP, редизайн Paste 6 под Liquid Glass.</li>
                    <li>X-Chess &amp; X-Checkers, Senior iOS Developer (2024–2025).</li>
                    <li>585 Gold, Lead iOS Developer (2023–2024): команда до 7 человек, переход на SwiftUI и фиче-модули.</li>
                    <li>ONDOC, Lead iOS Developer (2022–2023): 30+ white-label приложений.</li>
                    <li>Tapcentive, Flyp, Ready for Sky, FreshOffice (2011–2021).</li>
                </ul>
                <p><a href="/resume">Полное резюме (на английском)</a></p>
                <h2>Проекты</h2>
                <ul>
                    <li><a href="/project?name=cloudshots">CloudShots</a>: менеджер скриншотов для iPhone, iPad, Mac и Apple Watch с поиском по тексту.</li>
                    <li><a href="/project?name=bettermonitor">Better Monitor</a>: внешний монитор как встроенный экран Mac.</li>
                    <li><a href="https://github.com/romacv/marcus-source-code">Marcus</a>: open source MCP-сервер памяти.</li>
                    <li><a href="/projects">Все проекты</a></li>
                </ul>
                <h2>Чем могу быть полезен</h2>
                <ul>
                    <li><a href="/ru/ios-macos-developer">Senior iOS/macOS-разработка</a></li>
                    <li><a href="/ru/ai-agent-engineer">ИИ-агенты, Claude Code и MCP-серверы</a></li>
                </ul>
                <a id="contact"></a>
                <h2>Контакты</h2>
{CONTACT_RU}""",
    graph=[{"@type": "ProfilePage", "@id": f"{SITE}/ru#profile", "url": f"{SITE}/ru", "inLanguage": "ru",
            "dateModified": "2026-12-14", "isPartOf": {"@id": f"{SITE}/#website"}, "mainEntity": person_ru}],
))

for d in PAGES:
    nav = (NAV_RU if d["lang"] == "ru" else NAV_EN).replace("{alt}", d["alt_path"])
    foot = FOOT_RU if d["lang"] == "ru" else FOOT_EN
    foot = foot.replace("{alt}", d["alt_path"])
    html = page(lang=d["lang"], path=d["path"], title=d["title"], desc=d["desc"], h1=d["h1"], sub=d["sub"],
                body=d["body"], graph=d["graph"], alt_path=d["alt_path"], nav=nav, footer_note=foot)
    out = os.path.join(ROOT, d["file"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)
    print("wrote", d["file"])
