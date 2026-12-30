---
name: mg-styles-15
description: 15 motion-graphics styles, each with its full prompt and source (flat vector, line art, isometric city, puffy 3D, hand-drawn boil, paper collage, liquid, shape morph, Bauhaus, 80s neon / VHS, aurora glass, variety-show captions, sticker explainer, pixel art, HUD radar). Use when the user asks for a موشن / motion style by number or name, a motion intro, title, end card, cut-away or a full motion ad.
---
# ١٥ ستايل موشن (mg-styles-15)
From github.com/Vincentwei1021/mg-styles-15 (MIT, see LICENSE). Scanned Dec 2026: no network calls, the renderer only starts Chrome + ffmpeg. Their films, fonts, photos and sound samples are NOT copied here.

The user picks by the number in the preview video (Arabic names; tell them the Arabic name only):
| # | الاسم | prompt file | use for |
|---|---|---|---|
| 1 | رسوم مسطحة | `prompts/01-flat-vector.md` | apps, services |
| 2 | خط واحد يرسم | `prompts/02-line-art.md` | real estate, clinics |
| 3 | مدينة تنبني | `prompts/03-isometric.md` | real estate, malls |
| 4 | ثلاثي أبعاد منفوخ | `prompts/04-3d-render.md` | kids, sweets (Blender, slowest) |
| 5 | رسم يدوي يتحرك | `prompts/05-cel-boil.md` | restaurants, burgers |
| 6 | كولاج ورق | `prompts/06-collage.md` | stories, campaigns |
| 7 | سائل | `prompts/07-liquid.md` | perfumes, juices |
| 8 | شكل يتحوّل لشكل | `prompts/08-morph.md` | logos, openings |
| 9 | أشكال هندسية | `prompts/09-bauhaus.md` | exhibitions, events |
| 10 | نيون الثمانينات | `prompts/10-synthwave.md` | cars, games |
| 11 | زجاج وأضواء | `prompts/12-aurora-glass.md` | apps, tech |
| 12 | كلمات برامج المنوعات | `prompts/18-hanazi.md` | reactions, tasting (already 9:16) |
| 13 | شرح بالملصقات | `prompts/19-paperclip.md` | what is inside a product |
| 14 | بكسل ألعاب | `prompts/20-pixel.md` | games, offers |
| 15 | شاشة رادار | `prompts/22-hud.md` | cars, devices |

## How to make one for a client
1. Read the style's prompt. Keep `Signature features`; replace `Creative seed` with the client: name, offer, brand colours (CLAUDE.md row), prices exactly as given. Never keep their invented brands or any Chinese text.
2. Overrides that always win: **1080×1920, 30 fps, 2–6 s** (an intro, a cut-away or an end card inside the user's video; a full 10 s only if asked), Arabic text only (kit/fonts: Lalezar, Tajawal…), text between y 330 and 1550, straight, `direction='rtl'`, no SFX or music unless asked, no food cut-out stickers.
3. Write one HTML page exposing `window.renderAt(t)` (pure function of t, seeded randomness) and optionally `window.ready`. Working Arabic example: `examples/neon_ar.html` → `examples/neon_ar.mp4`. Technique references: `source/<style>/` (their films' code; it needs their npm packages and fonts, so read it, don't run it).
4. Stills first, look at them, then the film (≈ 0.15 s per frame):
   `node render_vertical.mjs page.html still 3.6 --at 0.3,1,2.6` · `node render_vertical.mjs page.html out.mp4 3.6`
5. Splice into the video (his voice keeps running underneath), QC, deliver. `rubric.md` = their review checklist.
