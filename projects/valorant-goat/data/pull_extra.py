"""Extra events that the 17 Nov pull did not count (EWC, 2020 First Strike, Red Bull Home Ground).

    python -m data.pull_extra        # resumable; pages cached under $VG_RAW (default data/raw/)

Writes data/csv/extra/ with the same files as data.pull_all (events, stages, stage_stats,
standings, matches). scoring/score.py reads data/csv/ only, so nothing here changes a
ranking until ay picks a tier and a weight for these events.
"""
import pathlib

from data import pull_all

EWC, FS, RB = "ewc", "first_strike_2020", "invitational"
EXTRA = [
    # Esports World Cup (Valorant first appeared in 2025; vlr.gg has no 2024 event)
    (2449, 2025, EWC), (2952, 2026, EWC),
    # 2020 First Strike (Riot-run regional finals before VCT)
    (186, 2020, FS), (196, 2020, FS), (189, 2020, FS), (188, 2020, FS), (187, 2020, FS),
    (190, 2020, FS), (213, 2020, FS), (214, 2020, FS), (185, 2020, FS), (206, 2020, FS),
    # Red Bull Home Ground (third-party international LAN invitational)
    (289, 2020, RB), (698, 2021, RB), (1169, 2022, RB), (1752, 2023, RB), (2171, 2024, RB),
    (2602, 2025, RB), (3121, 2026, RB),
]


def main():
    pull_all.EVENTS = EXTRA
    pull_all.OUT = pathlib.Path(__file__).resolve().parent / "csv" / "extra"
    pull_all.OUT.mkdir(parents=True, exist_ok=True)
    pull_all.main()


if __name__ == "__main__":
    main()
