"""Jämför skrapan mot direkt-Supabase för några spelare. Ändrar inget i appen.

Kör från repots rot:
    set SUPABASE_ANON_KEY=...        (samma nyckel som i Streamlit-secrets)
    python scripts/compare_wallii_direct.py bob:EU anna:NA

Varje argument är namn:region. Skriptet jämför antal snapshots, första/sista
tidpunkt, sista rating och regioner, och skriver OK/DIFF per spelare.
"""

import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wa2_player_data import (  # noqa: E402
    _fetch_snapshots_scrape,
    _wallii_fetch_snapshots_direct,
)

BASE = "https://xtivasurpzvcbomieuba.supabase.co"


def main(args):
    key = os.environ.get("SUPABASE_ANON_KEY")
    if not key:
        sys.exit("Sätt SUPABASE_ANON_KEY först.")
    services = SimpleNamespace(
        supabase_base=BASE,
        supabase_headers_for_leaderboard=lambda: {
            "apikey": key,
            "authorization": f"Bearer {key}",
            "accept": "application/json",
        },
    )
    for arg in args:
        name, _, region = arg.partition(":")
        region = region or "EU"
        try:
            direct, direct_regions = _wallii_fetch_snapshots_direct(services, name, region)
        except Exception as error:  # noqa: BLE001
            print(f"{name}:{region}  DIREKT FEL  {error} | orsak: {error.__cause__!r}")
            continue
        try:
            scraped, scraped_regions = _fetch_snapshots_scrape(name, region, None)
        except Exception as error:  # noqa: BLE001
            print(f"{name}:{region}  direkt OK ({len(direct)} rader), skrapan FEL: {error} | orsak: {error.__cause__!r}")
            continue
        scraped = sorted(scraped, key=lambda s: s["snapshot_time"])
        direct = sorted(direct, key=lambda s: s["snapshot_time"])

        def summary(rows):
            if not rows:
                return (0, None, None, None)
            return (len(rows), rows[0]["snapshot_time"], rows[-1]["snapshot_time"], rows[-1]["rating"])

        a, b = summary(scraped), summary(direct)
        status = "OK  " if a == b else "DIFF"
        print(f"{name}:{region}  {status}")
        print(f"   skrapa : antal={a[0]} första={a[1]} sista={a[2]} rating={a[3]} regioner={sorted(scraped_regions)}")
        print(f"   direkt : antal={b[0]} första={b[1]} sista={b[2]} rating={b[3]} regioner={sorted(direct_regions)}")


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit("Ange minst en spelare, t.ex. bob:EU"))
