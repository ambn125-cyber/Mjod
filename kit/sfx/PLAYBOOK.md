# دليل المؤثرات الصوتية (SFX playbook)

Learned from the reference reels the user sent (Dec 2026). Each reel's voice/music was split with demucs
(`python3 -m demucs --two-stems=vocals -n htdemucs -d cpu`), then the hits in `no_vocals` were found and the frame
at each hit checked. Levels below are relative to the voice (voice ≈ 0 dB).

`kit/sfx/ref/` = the sounds cut from those reels (loudness-normalised to −16 LUFS), **for listening and for matching
only**. They come from other creators' videos, so in client ads use the free-licence equivalent from the right column
(`kit/sfx/es_*` earshot, `mk_*` Mixkit, `ov_*` Openverse) — mix with `kit/tools/sfx_real.py`.

| Sound (ref file) | Heard in | When to use it | Level under the voice | Our equivalent |
|---|---|---|---|---|
| soft music bed (no file) | almost every @iaz.199 reel (Othaim, Smasha, Pocodor, Wendy's, Cenomi…) | the whole video, under the talk; it carries the rhythm, there are almost no other sounds | −25 to −30 dB (very quiet) | a calm loop from Mixkit / Openverse, `volume` + sidechain ducking (see Chedi in CLAUDE.md) |
| `iaz_tick_icon.wav`, `iaz_tick_icon2.wav` — very short click (20–60 ms) | apartment tour reel | every time an emoji / icon / small sticker pops in (`emo()`, `ex()`, `burst()`, `tile()`) | −3 to −6 dB (clearly heard but tiny) | `es_tap.wav` / `es_pop.wav` |
| `iaz_hit_intro1/2.wav` — warm impact, 0.3–0.4 s | Six Flags reel intro | on the beat of the first 2–3 hook words / shot cuts of an event or place reel | 0 to −6 dB | `es_boom.wav` (lower) / `mk_boom.mp3` |
| `iaz_whoosh_cut.wav`, `iaz_whoosh_bright.wav` — whoosh 0.4–0.5 s | Six Flags reel | fast camera moves and shot cuts (`WHIP`), big words flying in | −6 to −10 dB | `es_whoosh.wav`, `mk_whoosh.mp3` |
| `iaz_open_impact.wav` | Abu Sultan insurance reel, 1st frame | the very first word of the hook | −10 dB | `es_boom.wav` −18 |
| `iaz_shield_pop.wav` | insurance reel, gold shield appears behind his head | a logo / badge / shield graphic appearing behind the person | −11 dB | `mk_shimmer.mp3` / `es_shimmer.wav` |
| `gold_shimmer.wav`, `gold_transition.wav` — bright shimmer + sweep | Hawl Al-Enaya «ذهب ذهب» reel | gold / prize / jewellery words and the light-leak transition | −4 to −8 dB | `mk_sparkle.mp3`, `es_shimmer.wav` |
| `reel17_swish.wav`, `reel17_swish2.wav` — short swish 0.1–0.2 s | «17 video effects» reel | each new title card / effect change in a list | −4 to −6 dB | `es_swipe.wav` |
| `reel17_thump.wav` — low thump 0.5 s | «17 video effects» reel | a hard cut to black / zoom-through | −3 dB | `es_boom.wav` |
| `iaz_keyword_slam.wav` — short punchy hit 0.3 s (new) | Frankel perfume reel, «يفوّت العقل» | the last big keyword of the ad lands in red | −10 dB | `es_boom.wav` −20 / `mk_boom.mp3` |
| `iaz_whip_blur.wav` — air whip 0.4 s (new) | winter mall reel (Riyadh Park) | the zoom-blur whip between two places (`WHIP`) | −8 dB | `es_whoosh.wav`, `mk_whoosh.mp3` |
| `iaz_cut_swish.wav` — soft swish (new) | Almaha real-estate reel | shot change inside an interview | −12 dB | `es_swipe.wav` |

Rules seen across the reels:
- Talking-head promos (most of iaz): **music bed only**, very low; no hit on every caption. That matches the user's own
  taste («بدون مؤثرات», «شيل المؤثرات على السعر»): offer SFX, don't add them by default.
- SFX appear in the **hook (first 3 s)** and on **graphics that pop** (icons, stickers, shields, gold words), not on
  plain caption words or prices.
- Event / place reels (Six Flags) use impacts + whooshes on beat cuts; food and shop reels don't.
- The loud sound at the very end of every reel is TikTok's own outro — not part of the edit.

### Last 6 reels (Dec 2026) — compared with the sounds already saved (spectral match ≥0.9 = same sound, not saved again)
- **Almaha real estate:** a tiny tick (= `iaz_tick_icon`) on every caption word and icon that pops (📍 pin, ⏱ clock) in the first 10 s, then a soft sweep (≈ `gold_transition`) on each new feature keyword («خدمات مكتملة», «حريق وفايبر», «34 دقيقة»). The music beat is cut to the shots.
- **Frankel perfume:** opening impact on the red hook line = same as `iaz_open_impact`; shimmer (= `gold_shimmer`) when he sprays; bright whoosh (= `iaz_whoosh_bright`) on each product-name pill; new `iaz_keyword_slam` on the final «يفوّت العقل».
- **Winter mall (Riyadh Park):** opening thump (= `reel17_thump`) on the first frame and on the 🧢 icon pop; impacts (= `iaz_hit_intro2`) + new `iaz_whip_blur` on the whip transitions between places; ticks on the 📅 calendar icon and the date pill.
- **Half Million café:** no SFX, only a soft music bed whose beat sits every 0.5 s (the hits found are the music).
- **Taamini insurance + Sukuk camel festival:** no SFX at all, voice + music only.
- So the rule holds: **ticks on icons, an impact on the hook, a whoosh on whip cuts, a shimmer on gold/spray moments; never on every word.**

## «خمس أساليب موشن» reel (TikTok, Dec 2026 — 51 s, dark motion explainer, music + SFX, no voice)
- 5.4 s fast whoosh (−17 LUFS, loud) when the «HYPERMOTION» title card lands → our `es_whoosh` on `section_card.py` cards, −24.
- 6.7 / 10.4 s airy swish / stick-swing on every punch-zoom and photo slide → `es_whoosh` −27 on ZOOM / WHIP.
- 35.6 s shutter-like digital clicks (4 onsets/s) under the GLITCH «79%» → `es_shutter` / `es_tick` −28 for 0.4 s on `glitch(slices=True)`.
- 47.2 s success chime on the TikTok end logo → `es_chime` −24 on the last card.
- Music bed is a steady lo-fi beat ≈ 76 bpm; every scene change sits on a beat. Reference cuts: `kit/sfx/ref/motion5/` (reference only).

## «إمبكبل» reel by @am_grx (Dec 2026, warm beige editorial explainer, 39 s)
- Bed: soft lo-fi beat ≈117 bpm, very low (≈ −25 dB under the voice), runs the whole clip.
- Soft UI clicks/ticks (≈ −25 dB) on each typed keyword landing and on the GitHub card pop (6.9 s) — `kit/sfx/ref/amgrx/card_pop.wav`, `type_tick.wav`.
- Rapid little pops on every icon tile of the 3×3 grid and the command list (26.5–28.3 s, one per tile, ≈ −20 dB) — `tile_pops.wav`.
- No whooshes, no booms: calm explainer = clicks + bed only. The loud jingle at 35 s is TikTok's own outro, not part of the edit.
- Our equivalents: `es_pop.wav` (−28) per tile, `es_tap`/click (−30) per typed word, `music_bed.py ... calm --level -26`.

## @iaz.199 — Sayyar Thermal reel (Dec 2026, «ثيرمال سيار» 68 s) — refs `kit/sfx/ref/iaz_sayyar2_*.mp3`
- 0–3.3 s: cold **wind howl** bed (≈ −25 dB) under the frozen screen (icicles + frosty edges, «هالبرد» on an ice block, thermometer + snowflakes); cuts dead when he walks into the warm store → `iaz_sayyar2_wind.mp3`. Ours: `mk_wind.mp3` −26, stop it on the cut.
- 7.0–9.2 s: long **whoosh** riding the whip-blur transition into the next shot (≈ −20 dB) → `whip.mp3`. Ours: `mk_whoosh.mp3` / `es_whoosh.wav` −24.
- 17–18 s: soft **pop/whoosh** as the orange keyword «الهينك» lands (−20) → `pop.mp3`.
- 21.5 s: punchy **hit** when the «THERMAL BOLD» level label slams in (−16, the loudest edit sound) → `label_hit.mp3`; again softer at 24–26 s on the 3rd label + logo spin. Ours: `es_pop.wav` + a low boom at −22.
- 45.5 / 47 s: quick **icon pops** on the shirt / moustache icons (−18) → `icon_pop*.mp3`. Ours: `es_pop.wav` −24, one per icon.
- 60 s: mouse **click** on the globe icon («ادخلوا الموقع») (−24) → `click.mp3`. Ours: real-sfx vendor `double-click.mp3` −26.
- 64–65.5 s: TikTok's own end jingle (not the editor's).
- Rule: long silences between — SFX only on the visual moves (frame, whip, labels, icons, click), never under plain talking.

## prompts.chat reel by @3bdalr7man_ai (Dec 2026, dark-teal screen explainer, 46 s) — refs `kit/sfx/ref/prompts_chat/`
- No music worth hearing: the bed sits ≈ −51 dB, voice ≈ −14 dB; the effects carry the rhythm.
- 1.6 s low **thud** when the shelf of cards is full and the title pill is up (−18 dB, the loudest edit sound) → `title_thud.wav`. Ours: `es_pop` + low boom −22, once, on the hook.
- 11.3 / 12.6 / 25+ s soft **pop** as each pill lands («مجاني», «ترجمة») (≈ −28) → `pill_pop.wav`. Ours: `es_pop` −28 on every `link()` pill.
- 15.6–16.5 s quick **ticks** while the search word is typed (≈ −32) → `type_ticks.wav`. Ours: `es_tick` −32 under `search()` / `typer()`.
- 31.4 / 35.5 / 39.6 s dull **card-in** hit when a new window lands (≈ −28) → `card_in.wav`. Ours: soft whoosh −30 on `site()`.
- 46.2 s loud jingle = TikTok's own outro.

## Two «Volt» plugin reels, @mohmedi157 (70 s) + @islam.media.ae (58 s) (Dec 2026) — refs `kit/sfx/ref/volt/`
- Both: practically no music, SFX only on the big moves, quiet under the voice (voice ≈ −21 dB average).
- 0.1 s **the loudest edit sound** (−15.6 dB): whoosh + landing as the 3D photo ring drops in → `ring_drop.mp3`. Ours: `es_whoosh` −22 + soft `es_boom` −26 when `ring` lands (≈ 0.6 s after t0).
- 6.2 s (−28) a window slides in → `window_in.mp3`; 11.7–12.2 s (−28 → −22) a wall of cards flies in → `cards_in.mp3`. Ours: soft whoosh −30.
- 16.5 / 35.3 s (−26) his shot shrinks into the circle → `face_circle.mp3`. Ours: `es_swipe` −28 at the start of `pip`.
- 48.8 s (−24) the background vanishes on «إزالة الخلفية» → `bg_remove.mp3`.
- Second reel: 6.2 s (−24) the big «2 ساعتين» number + clock land → `hero_number.mp3`; 16.7 s (−27) window in; between them nothing.
- 66 / 53.7 s = TikTok's own outro.
- **Cleaning ads (Rahhala, ours, Jan 2027):** foam fills the screen = rising water spray + bubbles, squeegee = broom/wipe swish with a hint of rubber squeak exactly on the wipe, steam hiss on «بالبخار», short aerosol on «رش حشرات», one soft bubble per cleaned item, soft thud per room that drops in. About 12–20 dB under the voice, quieter in the silent end card. Ready files + times: `kit/brands/rahhala/sfx/`.
- **Pressure-washer writing (Al-Meshal, ours, Jan 2027):** the jet hiss (tap + spray + waterfall, −33 RMS, ≈17 dB under the voice) plays exactly while each word is being washed in, soft thud −19 peak when a price is complete, splash on water cuts −21, `es_whoosh` −21 on whips and −23 on zooms, `es_pop` when the map card lands. `mix.py` reads every time from `comp.py`.
