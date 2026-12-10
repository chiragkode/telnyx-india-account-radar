"""Turn accounts + triggers into a ranked, explainable list for the India pod."""
from __future__ import annotations

from datetime import date

from . import config


def decay(days_old: int) -> float:
    return 0.5 ** (max(days_old, 0) / config.HALF_LIFE_DAYS)


def account_triggers(acc: dict, triggers: list[dict], sector: list[dict], today: date) -> list[dict]:
    mine = [t for t in triggers if t["account"] == acc["id"]]
    mine += [{**s, "account": acc["id"], "sector": True} for s in sector if acc["segment"] in s["segments"]]
    out = []
    for t in mine:
        age = (today - date.fromisoformat(t["date"])).days
        if age < 0:
            continue
        v = config.TRIGGER_WEIGHT.get(t["type"], 0.3) * decay(age)
        out.append({k: t[k] for k in ("date", "type", "title", "source")} |
                   {"days_old": age, "points": round(v, 3), "sector": bool(t.get("sector")),
                    "origin": t.get("origin", "verified_seed")})
    return sorted(out, key=lambda t: t["date"], reverse=True)


def usage_arr(band: int, rate: float, share: float) -> float:
    return config.MINUTES_BY_BAND[band] * 12 * share * rate


def score_account(acc: dict, trig: list[dict]) -> dict:
    inc = config.INCUMBENTS.get(acc.get("incumbent", "unknown"), config.INCUMBENTS["unknown"])
    pts = sum(t["points"] for t in trig)
    f = {
        "workload_fit": config.SEGMENT_FIT[acc["segment"]],
        "voice_volume": acc["volume_band"] / 5,
        "timing": round(max(0.0, min(pts / config.TIMING_CAP, 1.0)), 3),
        "displacement": inc["open"],
        "ai_maturity": config.AI_MATURITY[acc.get("ai_status", "unknown")],
        "cycle_speed": config.CYCLE_SPEED[acc.get("cycle", "medium")],
        "reference_value": acc.get("reference_value", 0.5),
    }
    parts = {k: f[k] * w for k, w in config.WEIGHTS.items()}
    top = max((t for t in trig if not t["sector"]), key=lambda t: t["points"], default=None) \
        or max(trig, key=lambda t: t["points"], default=None)
    first = usage_arr(acc["volume_band"], config.DEFAULT_RATE_PER_MIN_USD, config.DEFAULT_FIRST_WORKLOAD_SHARE)
    wl = config.WORKLOADS[acc["segment"]]
    return {
        **acc,
        "segment_label": config.SEGMENT_LABEL[acc["segment"]],
        "city_label": config.CITY_LABEL[acc["city"]],
        "score": round(sum(parts.values()), 1),
        "parts": {k: round(v, 1) for k, v in parts.items()},
        "factors": f,
        "route": config.route_for(acc["segment"], acc["volume_band"]),
        "incumbent_label": inc["label"],
        "battlecard": inc["card"],
        "workload": wl["name"],
        "ae_move": wl["ae"],
        "fde_move": wl["fde"],
        "personas": config.PERSONAS[acc["segment"]],
        "angle": config.TRIGGER_ANGLE[top["type"]] if top else "No dated trigger yet. Open with a resilience question and re-check monthly.",
        "triggers": trig,
        "monthly_minutes": config.MINUTES_BY_BAND[acc["volume_band"]],
        "first_workload_arr": round(first),
        "mature_arr": round(first * config.DEFAULT_WORKLOADS_AT_MATURITY),
    }


def rank(accounts, triggers, sector, today: date) -> list[dict]:
    rows = [score_account(a, account_triggers(a, triggers, sector, today)) for a in accounts]
    rows.sort(key=lambda r: r["score"], reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        r["attention"] = next(label for cut, label in config.ATTENTION_LEVELS if i <= cut)
    return rows
