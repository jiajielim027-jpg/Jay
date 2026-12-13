"""Join every plan document into one file: PLAN_ALL_IN_ONE.md (repo root).

    python anime-tokyo/scripts/build_all_in_one.py

Run it again after editing any of the source files; the separate files stay the
source of truth.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "PLAN_ALL_IN_ONE.md")

PARTS = [
    ("总计划", ["PLAN.md"]),
    ("说明书（怎么做）", [
        "anime-tokyo/guides/01_T3_ORCHESTRATION.md",
        "anime-tokyo/guides/02_LOOK_GUIDE.md",
        "anime-tokyo/guides/03_CPU_RENDERING.md",
        "anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md",
        "anime-tokyo/guides/05_GODOT_PIPELINE.md",
        "anime-tokyo/guides/06_INTERIORS.md",
        "anime-tokyo/guides/07_TOUR_360.md",
        "anime-tokyo/guides/08_TIME_SEASON_WEATHER.md",
    ]),
    ("任务卡（派给 Gemini）", [
        "anime-tokyo/tasks/README.md",
        "anime-tokyo/tasks/P0_setup.md",
        "anime-tokyo/tasks/P1A_research_youtube.md",
        "anime-tokyo/tasks/P1B_mailbox_light.md",
        "anime-tokyo/tasks/P1C_plateau_shinjuku.md",
        "anime-tokyo/tasks/P2_hero_shot.md",
        "anime-tokyo/tasks/P3_shinjuku_streets.md",
        "anime-tokyo/tasks/P4_time_season_weather.md",
        "anime-tokyo/tasks/P5_interiors.md",
        "anime-tokyo/tasks/P6A_tour_360.md",
        "anime-tokyo/tasks/P6B_godot_walk.md",
    ]),
    ("附录（资料）", [
        "anime-tokyo/DATA_SOURCES.md",
        "anime-tokyo/PRIOR_ART_WEB.md",
        "blender/HANDOFF.md",
        "blender/README.md",
    ]),
]


def anchor(path):
    return "file-" + path.replace("/", "-").replace(".", "-").replace("_", "-").lower()


def main():
    out = []
    out.append("# 动漫东京 · 全部计划合在一个文件（PLAN_ALL_IN_ONE.md）\n")
    out.append("> 这个文件由 `anime-tokyo/scripts/build_all_in_one.py` 自动合并生成，内容和仓库里的分开的文件完全一样。")
    out.append("> 文中提到的路径（例如 `anime-tokyo/guides/05_GODOT_PIPELINE.md`）就是下面某一节的标题，可以在目录里点过去。")
    out.append("> **给 T3 Code 里的 Claude 和 Gemini：先读第一节「PLAN.md」的 §0、§1、§2，再按任务卡做。**")
    out.append("> 修改时改分开的文件，然后重新运行脚本生成这一份。\n")
    out.append("## 目录\n")
    for title, files in PARTS:
        out.append(f"**{title}**\n")
        for f in files:
            out.append(f"- [{f}](#{anchor(f)})")
        out.append("")
    for title, files in PARTS:
        for f in files:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                text = fh.read().rstrip() + "\n"
            out.append("\n\n---\n---\n")
            out.append(f'<a id="{anchor(f)}"></a>\n')
            out.append(f"# 📄 文件：`{f}`（{title}）\n")
            out.append(text)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
