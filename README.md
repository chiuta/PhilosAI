# PhilosAI — CARTA-Colibri: your local library with A.I. and tools

[Română](README.ro.md) · **English** · [Français](README.fr.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Magyar](README.hu.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [Български](README.bg.md) · [Српски](README.sr.md) · [Македонски](README.mk.md) · [Polski](README.pl.md) · [Čeština](README.cs.md) · [Slovenčina](README.sk.md) · [Hrvatski](README.hr.md) · [Shqip](README.sq.md) · [Ελληνικά](README.el.md) · [Հայերեն](README.hy.md) · [Türkçe](README.tr.md) · [Qırımtatarca](README.crh.md) · [Romani čhib](README.rmy.md) · [Русиньскый язык](README.rue.md) · [ייִדיש](README.yi.md) · [Esperanto](README.eo.md) · [Latina](README.la.md)

From a photo or a scan to an OCR'd, searchable, structured document — on your own computer, without sending your documents to external clouds.

**https://philosai.net**

## Six apps, one workflow

- **CartaColibri** — Library & interface. [Website](https://cartacolibri.philosai.net) · [GitHub](https://github.com/chiuta/CartaColibri) · [Releases](https://github.com/chiuta/CartaColibri/releases) · Licence: Apache-2.0
- **Colibri Companion** — Local-first orchestration. [Website](https://colibri-companion.philosai.net) · [GitHub](https://github.com/chiuta/colibri-companion) · [Releases](https://github.com/chiuta/colibri-companion/releases) · Licence: Apache-2.0
- **LegatorOCR** — OCR add-on. [Website](https://legatorocr.philosai.net) · [GitHub](https://github.com/chiuta/LegatorOCR) · [Releases](https://github.com/chiuta/LegatorOCR/releases) · Licence: Apache-2.0
- **PORUMBEL** — Capture from your phone. [Website](https://porumbel.philosai.net) · [GitHub](https://github.com/chiuta/PORUMBEL) · [Releases](https://github.com/chiuta/PORUMBEL/releases) · Licence: Apache-2.0
- **MindStorm** — Meeting notes. [Website](https://mindstorm.philosai.net) · [GitHub](https://github.com/chiuta/MindStorm) · [Releases](https://github.com/chiuta/MindStorm/releases) · Licence: Apache-2.0
- **TEZAUR** — Research assistant. [Website](https://tezaur.philosai.net) · [GitHub](https://github.com/chiuta/TEZAUR) · [Releases](https://github.com/chiuta/TEZAUR/releases) · Licence: Apache-2.0

## Downloads, variants and licences

Third-party components keep their own licences. Language and speech models you download have their own licences too.

## Editing and translations

The page is a single static file, `index.html`, with no cookies and no external requests. Each language's texts are also in `i18n/<code>.json`; make any correction in both places.

The translations in crh, rmy, rue, yi, la and eo are provisional and await review by native speakers.

## Quality and security

- The site ships a strict `Content-Security-Policy` (`default-src 'none'`, scripts and styles only from the site itself or by SHA-256 hash, `connect-src 'self'`, `form-action 'none'`, `base-uri 'none'`).
- No cookies, no analytics, no third-party scripts or fonts. The only thing stored in the browser is the chosen language (`localStorage`, key `philosai-lang`).
- Vulnerability reports: see [SECURITY.md](SECURITY.md).
