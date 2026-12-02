# Draft 6 cut (script psych-video/script/DRAFT-6.md, ay's 38 notes in draft-v5/AY-NOTES-DRAFT5.md).
# No chapter cards (n3). Quotes and sources show the real page (PAGE, n16). Stream clips use the stream video (kclip, bg=None).
# Draft 6.1 = draft 6 + fact-check fixes (script/SOURCES-DRAFT6.md). Run with PSYCH_VO=draft-v6/vo after merging vo-fc.

# cold open
talk("1", (L("03_blg_trophy_lift", 0, 0.6), 1))
kclip("K1", [(72, 75.8), (82, 87.6), (88, 91.5)], tag=("knight", "on stream, a day or two after the final"))
talk("2", G("L02-two-chovys") if have_g("L02-two-chovys-clean") else (MISSING_ASSETS.append("graphic L02-two-chovys") or F(12520, 0.7)))
talk("2b", L("09_broll_knight_with_fans"), F(3160), F(214), F(230))
talk("3", F(12520, 0.7))
talk("4", G("L04-six-reasons"))

# the player
GG("L06-07-lane-table", ["6", "7"])
talk("7b", G("L07b-damage-stack"), music=False)
talk("8", F(3200))
kclip("K2", [(212, 225.5)], tag=("knight", "solo stream after the final"))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), FP("MSI24", 60), L("43_geng_msi2025_trophy_lift"))
talk("E1", G("LE1-elo-explainer"), music=False)
talk("8c", G("L08c-chovy-75-series"), music=False)
talk("8d", G("L08d-above-expected-line"), music=False)
talk("8e", G("L08e-chovy-25-losses"), music=False)
talk("8m", (PAGE("inkl-chovy-anxiety", FP("KT25", 2290)), 0.45), (FP("KT25", 2290), 0.55), music=False)  # the page, then Chovy vs KT 2025
talk("8gh", G("L08g-h-lane-trait"), music=False)
talk("8i", F(12520, 0.7))

# the pressure
GG("L08j-k-freeze-rings", ["8j", "8k"])
talk("10", PAGE("inven-chovy-cs", FP("DNS1", 1300)), music=False)
talk("11", PAGE("beilock-2002", F(10255)), music=False)
talk("13", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3), 0.5),
     (NUM("AUTOPILOT", "YOUR HANDS RUN IT · YOUR EYES ARE ON THE MAP", bg=dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=8)), 0.5))
talk("15", FP("K1", 82), F(3480))  # knight's own words only
talk("15b", (F(3733), 0.6), (F(1622), 0.4))  # verified wave moments: G2 5:17-6:18, G1 18:17-19:17 (SOURCES-DRAFT6.md)
talk("18", FP("KPOV", 200), FP("KPOV", 330))
kclip("K1", [(104, 114.5)], tag=("knight", "on laning against Chovy"))
talk("19", L("10_broll_blg_on_stage_crowd"))
kclip("K3", [(74, 78.5), (190, 194.5)], tag=("BLG", "Xia An's stream, the night of the final"))
talk("20", WORDS([(0.3, 6.0, "THREAT: all you can think about is what you could lose"), (6.1, 11.5, "CHALLENGE: you've got what it takes for what's in front of you")], bg=F(10255)), music=False)
talk("22", PAGE("beres-2021", F(10055)), music=False)
talk("23", F(240), F(260))
talk("23b", F(10100, 0.7))

# the expectations
talk("25", (RF("1:43"), 0.5), (NUM("4TH SEED", "DRX · KOREA'S LAST SPOT AT WORLDS 2022", bg=RF("2:10")), 0.5))
rclip("04:16", "04:33", tag=("DRX: The Rise", "2022"))
talk("26", RF("28:30"))
rclip("28:34", "28:48", tag=("Deft", "DRX AD carry"))
talk("28", RF("37:30"))
rclip("37:35", "37:50", tag=("T1", "before the 2022 final"))
talk("28b", G("L28b-drx-one-in-three"), music=False)
talk("29", PAGE("jordet-2008", RF("46:10")), music=False)
talk("30", G("L30-penalty-goal"), music=False)
talk("32", RF("46:50"))
rclip("47:03", "47:16", tag=("Ssong", "DRX coach, 2022"))
rclip("50:56.5", "51:04")
talk("34", FP("TRL", 67), FP("LRH", 2190))
GG("L35-36-ratones-calendar", ["35", "36"])
GG("L37-40-los-ratones", ["37", "38", "39", "40"])
talk("41c", G("L41c-worlds-path"), music=False)
talk("41d", (PAGE("seery-2010", F(10100, 0.7)), 0.45), (G("L41d-already-lost", start=9.5), 0.55), music=False)  # graphic is empty until "knockout" (~9.9 s)
talk("41b", FP("LRV", 2540))

# peaking at the right time
talk("P1", L("46_worlds2025_final_g5_t1_vs_kt"), FP("W23", 1500))
GG("LP2-3-peaking", ["P2", "P3"])
talk("P3b", G("LP3b-worlds-rank"), music=False)
talk("P4", FP("W23", 1200), L("46_worlds2025_final_g5_t1_vs_kt", 20))
talk("P5", (L("13_broll_trophy_closeup_night"), 0.40), (FP("T1G5", 4000), 0.60), music=False)  # no free Mujika copy: b-roll, two clips so nothing freezes

# momentum
talk("m50", RF("20:20"))
talk("m51", RF("21:30"))
talk("m53", FP("EDG5", 2395 + 30))
GG("Lm54-55-momentum-elo", ["m54", "m55"])
talk("m56", G("Lm56-hot-hand"), music=False)
talk("m58", NUM("81%", "CHANCE OF A 5-GAME LOSING STREAK IN 100 GAMES AT A 50% WIN RATE"))
talk("m59", RF("51:05"))

# the pick
talk("43", F(3300))
GG("L45-46-comfort-first-time", ["45", "46"])
talk("47", G("L47-lane-curve"), music=False)
talk("48", G("L48-comfort-options"), music=False)
talk("49", NUM("MEL", "KNIGHT'S FIRST PRO MEL · LPL 2025 PLAYOFFS VS JDG, GAME 5 · BLG CAME BACK FROM 0-2", bg=L("08_broll_knight_viper_walk_worlds_sign")))
talk("51", (NUM("CASSIOPEIA", "CHOVY'S LAST PICK INTO FAKER'S TF · LCK 2025 PLAYOFFS, GAME 4"), 0.55), (NUM("+1,040", "GOLD UP ON FAKER AT 15 MINUTES"), 0.45))
talk("53", L("09_broll_knight_with_fans", 2.5), F(3340), F(3360))
talk("54", WORDS([(0.3, 3.8, "AP Irelia"), (3.9, 6.2, "\"We don't want you getting banned\"")], bg=dict(type="video", src="_local/x6/clips/baus-face.mp4", start=0)))  # Baus's own AP Irelia video (BAUSIRELIA 0:00-0:04 gameplay, 0:06 face cam)

# the truth
GG("LV1-3b-ranking-list", ["V1", "V2", "V3", "V3b"])
talk("V4", F(240))
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
talk("69", dict(type="outro", lines=["HAVE A BLESSED DAY", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]))
