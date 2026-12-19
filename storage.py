import json
from pathlib import Path
from typing import Any

from models import Deck


BASE_DIR = Path(__file__).resolve().parent
DECKS_FILE = BASE_DIR / "decks.json"
PROGRESS_FILE = BASE_DIR / "progress.json"


def load_decks(path: Path = DECKS_FILE) -> dict[str, Deck]:
    with path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    decks: dict[str, Deck] = {}
    for deck_id, deck_data in raw_data.items():
        decks[deck_id] = Deck.from_dict(deck_id, deck_data)
    return decks


def load_progress(path: Path = PROGRESS_FILE) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}


def save_progress(progress: dict[str, Any], path: Path = PROGRESS_FILE) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)


def record_player_result(
    progress: dict[str, Any],
    player_name: str,
    result: dict[str, Any],
) -> dict[str, Any]:
    player_key = player_name.strip()
    deck_id = result["deck"]
    score = result["score"]
    total = result["total"]

    player_data = progress.setdefault(player_key, {"decks": {}})
    decks_stats = player_data.setdefault("decks", {})

    deck_stats = decks_stats.setdefault(
        deck_id,
        {
            "attempts": 0,
            "best_score": 0,
            "best_total": total,
            "history": [],
        },
    )

    deck_stats["attempts"] += 1
    if score > deck_stats["best_score"] or (
        score == deck_stats["best_score"] and total > deck_stats.get("best_total", 0)
    ):
        deck_stats["best_score"] = score
        deck_stats["best_total"] = total

    deck_stats["history"].append(result)
    return progress