"""Apply only the four recommendation sections of a POLARIS public snapshot."""
import json
import re
import sys
from pathlib import Path

FIELDS = {"weekly_picks", "en_weekly_picks", "recommendation_candidates",
          "en_recommendation_candidates"}
SERVICES = {"onlyfans", "fansly"}
SLOTS = ("s", "a", "bc")


def merge(legacy, weekly):
    if type(legacy) is not dict or type(weekly) is not dict or set(weekly) != FIELDS | {"schema", "week"}:
        raise ValueError("invalid weekly snapshot")
    if weekly["schema"] != "polaris-weekly-v1" or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", weekly["week"]):
        raise ValueError("invalid weekly version")
    english = weekly["en_weekly_picks"]
    if set(english) != SERVICES:
        raise ValueError("invalid English services")
    for draw in (weekly["weekly_picks"], *english.values()):
        if set(draw) != {*SLOTS, "drawn_at"} or not draw["drawn_at"]:
            raise ValueError("invalid draw")
        ids = [str(draw[key]["video_id"]) for key in SLOTS if draw[key] is not None]
        if len(ids) != len(set(ids)) or not ids:
            raise ValueError("invalid weekly IDs")
    for field in ("recommendation_candidates", "en_recommendation_candidates"):
        if type(weekly[field]) is not list or not weekly[field]:
            raise ValueError("missing candidates")
    return {**legacy, **{field: weekly[field] for field in FIELDS}}


def main():
    base, owned = map(Path, sys.argv[1:])
    document = merge(json.loads(base.read_bytes()), json.loads(owned.read_bytes()))
    temp = base.with_suffix(".weekly.tmp")
    temp.write_text(json.dumps(document, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n", encoding="utf-8")
    temp.replace(base)


if __name__ == "__main__":
    main()
