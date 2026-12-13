# Appendix: browser-based projects (reference only)

> Appendix to `../PLAN.md`. The owner chose **Blender** for modelling and lighting. These web projects matter only for
> Phase 6 (the walkable website). Most have few stars: we read them for ideas and do not depend on them.

Researched 2026-12-13 (web and GitHub). Star counts were taken on that day. All the code projects we plan to reuse are
**MIT licensed**: we may copy and modify them, but we must keep their copyright notices.

## The two halves of our project already exist separately

| Need | Best existing project | License / stars | What it gives us |
|---|---|---|---|
| **Real Tokyo** in a browser | [jeantimex/tokyo](https://github.com/jeantimex/tokyo) "Procedural Tokyo" ([live](https://jeantimex.github.io/tokyo/)) | MIT · 170★ · pinned `1984760653e4800adeadcb3505b1e92347415dc3` | Data pipeline PLATEAU + OSM + GSI → binary tiles; streaming client (three.js 0.186, Vite); real buildings with facades, roads with markings, poles and wires, vending machines, signals, traffic on the real road graph, trains on real lines, day/night, clouds, water mirror. **Areas already defined: Tokyo Station, Shiba, Shibuya, Shinjuku, Chiyoda (Akihabara), Chuo, Fujinomiya.** |
| **Anime look + walkable + enterable shops** | [Kenton-GMI/sakuragaoka-station](https://github.com/Kenton-GMI/sakuragaoka-station) | MIT · 121★ · pinned `4112f57208b7e29998344ca71fef74202c2b2bdd` | Plain three.js, first-person player and physics, toon ramp materials, colour-aware screen-space outlines, **blue-violet shadows**, bloom, grading, light leaks, painted sky with wind-stretched clouds. **Enterable, furnished shops**: konbini, café, flower shop, bookstore, wagashi, ramen, general store, bicycle shop, and a station interior. Static batching (~4M triangles at 60+ fps). |
| Anime look (more documentation) | [Kenton-GMI/sakura-crossing](https://github.com/Kenton-GMI/sakura-crossing) | MIT · 577★ · pinned `de01898e89c7f6ab3fad93fa802f0f5ac66fbd81` | Its README explains the 3D-to-2D look: hue-shifted shadows, a second difference of depth for lines that fade with distance, inverted-hull outlines on hero props, a two-light anime setup, and rendering at 1.5–2× then resolving down. |

## Someone already combined the two halves (for another city)

[ss251/kesenmemento-v2](https://github.com/ss251/kesenmemento-v2) (MIT, pinned `8b2346c2d575bc572cbc786b7099e7b10a20cd68`,
[live demo](https://kesennuma-living-city-production.up.railway.app/)) shows the real city of **Kesennuma** (Miyagi) as an
anime-style 3D world in the browser:
- it uses GSI and OSM data;
- its renderer is ported from sakuragaoka-station;
- you can walk, drive and fly;
- it has real shop names, an interior, POI search and a phone UI;
- it streams 100 m tiles and runs an automated accuracy audit against the aerial photo.

**This is the proof that our plan works. Read its README and code for how the port was done.**

## Other references

| Project | Why it matters |
|---|---|
| [StarKnightt/summer-cycle](https://github.com/StarKnightt/summer-cycle) (80★) | A Ghibli and Shinkai background-painting look in three.js, with the time of day switched with T (afternoon / golden hour / sunset / dusk), a painted leaf atlas and code-generated clouds. |
| [mkturkcan/boundless-nyc](https://github.com/mkturkcan/boundless-nyc) | The architecture that jeantimex/tokyo follows (an offline compiler, binary tiles and a streaming client). |
| [takram three-geospatial](https://github.com/takram-design-engineering/three-geospatial) | The atmosphere and volumetric clouds jeantimex/tokyo uses (physically based: it will need anime grading on top). |
| [Synesthesias/PLATEAU-SDK-for-Unity](https://github.com/Synesthesias/PLATEAU-SDK-for-Unity) (120★) | The official Unity route. Not chosen: the owner's PC has no dedicated graphics card. |
| [pixelx-jp/plateau-creative-mcp](https://github.com/pixelx-jp/plateau-creative-mcp) | An MCP server that exports PLATEAU blocks as `.glb` files, useful for hand-modelling landmarks in Blender. |
| [MLIT PLATEAU × three.js tutorial](https://www.mlit.go.jp/plateau/learning/tpc12-1/) | The official tutorial. Watch out for the CESIUM_RTC offset in PLATEAU 3D Tiles. |
| [ahujasid blender-mcp](https://github.com/ahujasid/mcp-for-blender) (38k★) | Lets an agent drive a running Blender. Optional, for hero-asset modelling at home. |

## What the owner has already approved

The owner liked the **Blender alley and level-crossing renders** in `../blender/previews/`:
- `alley_day.jpg`, `alley_dusk.jpg`, `alley_rain.jpg`;
- `crossing_day.jpg`, `crossing_dusk.jpg`.

They are the colour, light and density target. The owner **disliked** a later "flat" test with lifted shadows and less contrast.
`../blender/HANDOFF.md` §6 lists the aesthetic rules learned so far.
