"""Champion played by every player in every game we score (v16 test, 29 Nov 2026): Leaguepedia ScoreboardPlayers.
Used to compare a support's game with other games on the same champion (a Pyke game against Pyke games), so champion
type does not decide who looks good. Writes data/csv/game_champions.csv.gz (Page, GameId, Link, Role, Team, Champion, Side)."""
import csv, gzip, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cargo
HERE = os.path.dirname(__file__)
FIELDS = "SP.OverviewPage=Page,SP.GameId,SP.Link,SP.Role,SP.Team,SP.Champion,SP.Side"


def main():
    s = list(csv.DictReader(open(os.path.join(HERE, "csv", "player_event_stats.csv"))))
    pages = sorted({r["Page"] for r in s})
    out = []
    for i in range(0, len(pages), 4):
        chunk = pages[i:i + 4]
        where = "SP.OverviewPage IN (%s)" % ",".join('"%s"' % p.replace('"', '\\"') for p in chunk)
        out += cargo.query("ScoreboardPlayers=SP", FIELDS, where=where, order_by="SP.GameId,SP.Link")
        print(i + len(chunk), len(pages), len(out), flush=True)
    with gzip.open(os.path.join(HERE, "csv", "game_champions.csv.gz"), "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)


if __name__ == "__main__":
    main()
