import csv, sys, os
sys.path.insert(0, "/tmp/claude-0/lol/projects/lol-second-goat/data")
import cargo
S = sys.argv[1]
pages = open(S + "/pages.txt").read().split("\n")
out = []
for i in range(0, len(pages), 4):
    chunk = pages[i:i+4]
    where = "SP.OverviewPage IN (%s)" % ",".join('"%s"' % p.replace('"', '\\"') for p in chunk)
    out += cargo.query("ScoreboardPlayers=SP", "SP.OverviewPage=Page,SP.Link,SP.GameId,SP.Champion,SP.Role", where=where)
    print(i+len(chunk), len(pages), len(out), flush=True)
with open("/mnt/project-files/lol-second-goat/research/champpool/champions_per_game.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
