# VISION · 动漫东京（Anime Tokyo）

> **Every agent (Claude, Gemini, anyone) must read this file first, and check every piece of work against it.**
> The owner's words were in Chinese; they are quoted below. If a task seems to conflict with this file, this file wins.
> Ask the owner (through the orchestrator) before doing anything this file does not cover.

## 1. 用户的原话（2026-12-13）

> 我现在想要你做的是一个东京，可是把东京的每一个建筑物、每一个角落、每一个部分、每一个细节都做出来……
> 然后把做出来的这个效果换成动漫世界里的，就好像《天气之子》，因为它是在东京拍的，所以我想要的是有那种《天气之子》的画风。
> 你不需要去做什么视频，因为那个不重要。画质，我想要是高清的。
> 你可以把它做成一个网站，就是可以在网站上开。其实我也是想做成一个游戏，我希望我可以跟它有互动：
> 假设我是一个旅游的人，我可以在东京走，我可以看到它每一个建筑、每一个角落、每一个细节都可以还原出东京，
> 然后可以有早上、晚上、下午跟下雪，四季都可以拥有。
> 如果你可以做到完全跟住东京的，比如说这个店铺里面有什么，我可以进去那个店看里面有什么，那么更好。
> 记得不要跑歪。我要的是动漫：把真正的城市变成一个动漫，好像《天气之子》这样子的画风。

## 2. What we are building (one sentence)

**A real, faithful Tokyo, built from real map data, drawn in the style of Makoto Shinkai's
*Weathering With You* (天気の子). It runs in a web browser as an HD, explorable game: you walk the streets as a
tourist, enter shops, and switch the time of day, the season and the weather.**

## 3. The five non-negotiables

1. **Real Tokyo, not an invented town.** Streets, buildings, stations, rivers and slopes must be where they really are, with
   the right size and shape (from PLATEAU / OpenStreetMap / GSI data). Invented detail is only for things no data
   records (facade details, clutter, shop interiors), and it must be *plausible for that exact place*.
2. **Weathering With You look.** It must look like an anime background painting of that place, not like a
   realistic 3D city and not like a flat cartoon. See `docs/04_STYLE_GUIDE.md`.
   *The owner rejected a test that made shadows lighter and the picture flatter ("有点扁了").*
   **Keep strong sunlight and deep, coloured shadows. Keep the 3D volume and depth.**
3. **Explorable, on foot.** First-person or close third-person, street level, collisions with buildings. Eye level is the
   main view. Flying and the map view are extras.
4. **HD.** Crisp at 1920×1080 and above on a desktop GPU. Never blurry, never low-res as the main experience.
   A lower-quality phone mode is allowed, but the PC experience comes first.
5. **Time, seasons and weather.** Morning, afternoon, dusk and night; spring (sakura), summer, autumn (ginkgo/maple) and
   winter (snow); clear, cloudy and rain (the signature *Weathering With You* rain and the light breaking through the clouds).

## 4. Nice to have (after the core works)

- **Shop interiors.** Walk into a shop and see what is inside: a konbini, a ramen shop, a bookstore, a café and so on.
  It uses the real shop name and type where open data has them (`docs/05_INTERIORS.md`).
- Station interiors (Shinjuku, Tokyo) from the government indoor-map open data.
- Trains on the real lines, traffic, people, cats, crows, sounds.
- Places from the film (Yoyogi, Shinjuku, Tabata, Koenji's weather shrine…) as points of interest. Learn the style; do not copy shots.

## 5. What we are NOT doing (do not drift)

- ❌ **No video or movie rendering.** The owner said it is not important. (The old Blender video work is stopped.)
- ❌ No invented cities or "Tokyo-like" towns. If it is not real, it does not belong on the street layout.
- ❌ No flat, washed-out cel look. No black, dead shadows either: shadows are deep **and** coloured (blue-violet).
- ❌ No copying of the film's frames, characters, logos or music. We learn the **style** only.
- ❌ No real brand logos or trademarked designs (konbini chains, etc.). Names in text from open data are fine. See `docs/08_LEGAL.md`.
- ❌ No giant rewrite of the base project for its own sake. Build on what works.
- ❌ Do not try to do all of Tokyo at once. **One area at a time, fully finished, then expand.** The first area is Shinjuku.

## 6. How we know we are on track

Every milestone ends with **HD screenshots from fixed street-level viewpoints**, sent to the owner for approval, and a
build that the owner can open in a browser. If the owner says something feels wrong, we stop and fix the direction
before adding anything new.
