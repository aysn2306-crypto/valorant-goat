# Draft 7 cut (lines: psych-scratch-vo/lines-draft7.json; notes: draft-v6/AY-NOTES-DRAFT6.md + draft-v5/AY-NOTES-DRAFT5.md).
# Clip ends snap to the end of detected speech (speech_end, Silero VAD), never mid-sentence (ay n1).
# GX(name, fallback): a draft-7 graphic if it exists, else the fallback, listed as missing. Run with PSYCH_VO=draft-v7/vo.
def GX(name, fb):
    if have_g(name + "-clean") or have_g(name): return G(name)
    MISSING_ASSETS.append("graphic " + name); return fb

# cold open
talk("1", (L("03_blg_trophy_lift", 0, 0.6), 1))
kclip("K1", [(50.2, 63.9), (70.7, 92.5)], tag=("knight", "on stream, a day or two after the final"))  # ay n2: from "you can't be influenced by your team" through "you can't do that in pro play"
talk("2", GX("L02-chovy-cs-compare", G("L02-two-chovys")))  # ay n8: the old board, new photos
talk("2b", L("09_broll_knight_with_fans"), F(3160), F(214), F(230))
talk("3", F(12520, 0.7))
talk("4", GX("L04-suspects-d7", F(12520, 0.7)))  # ay n10: fresh look, never the League video's cards

# the player
GG("L06-07-lane-table", ["6", "7"])
talk("7b", G("L07b-damage-stack"), music=False)
talk("8", F(3200))
kclip("K2", [(212, 225.5)], tag=("knight", "solo stream after the final"))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), FP("MSI24", 60), L("43_geng_msi2025_trophy_lift"), FP("MSI24", 90))
talk("E1", G("LE1-elo-explainer"), music=False)
talk("8c", G("L08c-chovy-75-series"), music=False)
talk("8d", G("L08d-above-expected-line"), music=False)
talk("8e", G("L08e-chovy-25-losses"), music=False)
talk("8m", G("L08m-page-anxiety"), music=False)  # real page, quote highlighted (ay n12-13)
talk("8n", GX("L08n-comeback-rate", FP("KT25", 2290)), music=False)  # REPORT-2 N1
talk("8gh", GX("L08gh-who-holds", G("L08g-h-lane-trait")), music=False)  # REPORT-2 N2
talk("8i", F(12520, 0.7))

# the pressure
GG("L08j-k-freeze-rings", ["8j", "8k"])
talk("10", G("L10-page-cs"), music=False)
talk("11", PAGE("beilock-2002", GX("L11-beilock-cite", F(10255))), music=False)
talk("13", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3), 0.5),
     (NUM("AUTOPILOT", "YOUR HANDS RUN IT · YOUR EYES ARE ON THE MAP", bg=dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=8)), 0.5))
talk("15", GX("L15-knight-callback", FP("K1", 76)))  # ay n3-4: knight's stream bit, his words highlighted
talk("15b", (F(3733), 0.6), (F(1622), 0.4))  # verified wave moments: G2 5:17-6:18, G1 18:17-19:17 (SOURCES-DRAFT6.md)
talk("18", FP("KPOV", 200), FP("KPOV", 330))
kclip("K1", [(104, 114.5)], tag=("knight", "on laning against Chovy"))
talk("19", L("10_broll_blg_on_stage_crowd"))
kclip("K3", [(6.7, 19.0), (48.5, 81.85)], tag=("BLG", "Xia An's stream, the night of the final"))  # ay n5: let them explain
kclip("K3", [(180.7, 195.45)])
talk("19b", F(10100, 0.7))
talk("20", WORDS([(0.3, 6.0, "THREAT: all you can think about is what you could lose"), (6.1, 11.5, "CHALLENGE: you've got what it takes for what's in front of you")], bg=F(10255)), music=False)
talk("29", PAGE("jordet-2008", GX("L29-jordet-cite", RF("46:10"))), music=False)  # ay n16: penalties here, not golf
talk("30", G("L30-penalty-goal"), music=False)
talk("22", PAGE("beres-2021", GX("L22-beres-cite", F(10055))), music=False)
talk("23", F(240), F(260))
talk("23b", F(10100, 0.7))

# the expectations
talk("25", (RF("1:43"), 0.5), (NUM("4TH SEED", "DRX · KOREA'S LAST SPOT AT WORLDS 2022", bg=RF("2:10")), 0.5))
rclip("04:16", "04:33", tag=("DRX: The Rise", "2022"))
talk("26", RF("28:30"))
rclip("28:34", "28:48", tag=("Deft", "DRX AD carry"))
talk("28", RF("37:30"))
rclip("37:35", "37:49.45", tag=("T1", "before the 2022 final"))
talk("28b", G("L28b-drx-one-in-three"), music=False)
talk("32", RF("46:50"))
rclip("47:03.5", "47:16.9", tag=("Ssong", "DRX coach, 2022"))
rclip("50:46", "51:10.3", fade=1.2)  # ay n6-7: fade into the win, let the caster finish
talk("34", FP("TRL", 67), FP("LRH", 2190))
GG("L35-36-ratones-calendar", ["35", "36"])
GG("L37-40-los-ratones", ["37", "38", "39", "40"])
talk("41c", G("L41c-worlds-path"), music=False)
talk("41d", (PAGE("seery-2010", F(10100, 0.7)), 0.45), (G("L41d-already-lost", start=9.5), 0.55), music=False)  # graphic is empty until "knockout" (~9.9 s)
talk("41b", FP("LRV", 2540))

# peaking at the right time
talk("P1", L("46_worlds2025_final_g5_t1_vs_kt"), FP("W23", 1500))
GG("LP-peaking-lines", ["P2", "P3", "P3c"]) if have_g("LP-peaking-lines-clean") else (MISSING_ASSETS.append("graphic LP-peaking-lines") or GG("LP2-3-peaking", ["P2", "P3"]) or talk("P3c", F(12520, 0.7)))
talk("P3b", G("LP3b-worlds-rank"), music=False)
talk("P4", PAGE("faker-promo-comment", FP("W23", 1200)), L("46_worlds2025_final_g5_t1_vs_kt", 20))  # ay n26: the comment on screen, Karina advert, Rengar (PC)

# momentum
talk("m50", RF("20:20"))
talk("m51", (RF("20:30"), 0.7), (RF("20:45"), 0.3))  # ay n29: Deft on the Nexus, the inhibitor back (broadcast inside the doc)
talk("m53", FP("EDG5", 2395 + 30))
GG("Lm54-55-momentum-elo", ["m54", "m55"])
talk("m56", G("Lm56-hot-hand"), music=False)
talk("m59", RF("51:05"))

# the pick
talk("43", F(3300))
GG("L45-46-comfort-first-time", ["45", "46"])
talk("46b", GX("L46b-simpsons", F(3300)), music=False)  # REPORT-2 N4
talk("47", GX("L47-lane-d7", G("L47-lane-curve")), music=False)  # ay n31
talk("48", F(3340), F(3360))
talk("48b", GX("L48b-spread-early-late", F(3300)), music=False)
talk("49", (L("08_broll_knight_viper_walk_worlds_sign"), 0.45), (F(3300), 0.55))  # ay n35: no Mel/Cass cards
talk("51", F(12520, 0.7))
talk("53", L("09_broll_knight_with_fans", 2.3), F(3340), F(3360))
talk("54", WORDS([(0.3, 3.8, "AP Irelia"), (4.0, 7.0, "Vi top · LEC 2026"), (7.2, 9.5, "\"We don't want you getting banned\"")], bg=dict(type="video", src="_local/x6/clips/baus-face.mp4", start=0)))  # Baus's own AP Irelia video (BAUSIRELIA 0:00-0:04 gameplay, 0:06 face cam)

# the truth
GG("LV1-3b-ranking-d7", ["V1", "V2", "V3", "V3b"]) if have_g("LV1-3b-ranking-d7-clean") else (MISSING_ASSETS.append("graphic LV1-3b-ranking-d7") or GG("LV1-3b-ranking-jx", ["V1", "V2", "V3", "V3b"]))
talk("V4", F(240))
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
talk("69", dict(type="outro", lines=["HAVE A BLESSED DAY", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]))
