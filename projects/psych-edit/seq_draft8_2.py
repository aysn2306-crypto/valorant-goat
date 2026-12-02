# Draft 8.2 cut (2 Dec evening, ay 21:23 "All recommended": morning summary Q1-Q14). Lines: draft-v8/lines-draft8-2.json; was 8.1: plan: psych-video/PLAN-CURRENT.md;
# notes: draft-v8/AY-NOTES-SCRIPT8.md + draft-v7/AY-NOTES-DRAFT7.md (+5, 6); shot list: draft-v8/SHOT-LIST-DRAFT8-1.md.
# Run with PSYCH_VO=draft-v8/vo. MS(): an approved PC download (ay 09:20) that hasn't landed yet; the stand-in is listed
# as missing, so this cut is INTERNAL ONLY (R3: never deliver an incomplete draft).
def GX(name, fb):
    if have_g(name + "-clean") or have_g(name): return G(name)
    MISSING_ASSETS.append("graphic " + name); return fb
def MS(what, fb):
    MISSING_ASSETS.append("download " + what); return fb
def X8(key, file, start, rate=1.0, dim=0):
    """a draft 8 download proxy (draft8-extras/proxy/KEY/FILE) from second `start` of that file"""
    return dict(type="video", src=f"_local/x8/proxy/{key}/{file}", start=start, rate=rate, dim=dim)
def X8P(page, n):
    return dict(type="image", src=f"_local/x8/pages/{page}/{page}_{n:02d}.png")

# cold open
talk("1", X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 49), X8("I01_KNIGHT_TROPHY", "I01_KNIGHT_TROPHY_12630.mp4", 37))  # ay n1: knight alone
kclip("K1", [(72.5, 92.5)], tag=("knight", "on stream, a day or two after the final"))  # ay d7 n2: "I feel" to "you can't do that in pro play" (VAD 72.7-92.4)
talk("2", (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=3), 5.0), (G("L02-chovy-cs-compare", 5.0), 15.77 - 5.0))  # L02 is blank for its first 5 s: Chovy farming on "farms like a robot"  # ay d6 n8 + d7 n3 (KT photo with the photo thread)
talk("3", MS("DL3 fan comments as cards", F(12520, 0.7)))
talk("4", (FP("K3", 10), 0.57), (RF("51:05"), 0.073), (X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 312), 0.076), (X8("I14_T1_LIFT_2023", "I14_T1_LIFT_2023_full.mp4", 20), 0.058), (X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 45), 0.224))  # Q7: each clip lands on its belief (nerves/pressure, nothing to lose, the draft, peaking, tilt), weights by character position  # shot list: Jxmy myths-hook montage, one clip per idea (BLG stream, DRX lift, a lock-in, T1 lift, Deft at the inhibitor); was the d7 suspects card

# 1. Chovy
talk("6", dict(G("L06-07-lane-gold-15", 22.165 - VO["6"]), span=VO["6"] + 0.25), music=False)  # Q11: the KDA clause is cut from the front, so the chart starts that much later and every reveal keeps its word
talk("7", dict(G("L06-07-lane-gold-15", 22.165 + 0.25), span=VO["7"] + 0.25), music=False)  # restored (REGRESSIONS-DRAFT7)
talk("7b", G("L07b-damage-share"), music=False)  # restored
GG("L08-41c-gold-by-game", ["8", "41c"])  # ay n5 + data c2b
talk("E1", G("LE1-elo-explainer"), music=False)  # ay n7: right before 8c
talk("8c", G("L08c-chovy-75-series"), music=False)
talk("8d", G("L08d-above-expected"), music=False)  # restored, Chovy then Faker (ay d7 n6)
talk("8m", dict(FP("KT25", 2290), tag=("Chovy", "to Chaofun, after losing to KT at Worlds 2025"), quote=["\u201cI tend to get anxious when we lack late-game value or when the game is not going our way.", "This anxiety gets to me, I think, and I start making misplays.\u201d"]), music=False)  # DL9 NOT FOUND on the PC (only Doublelift reading the post): the real page, quote lit, as in draft 7
GG("L08n-own-vs-mates", ["8n", "8n2"])  # ay n8, data c1
talk("8i", G("L08i-geng-vs-chovy"), music=False)  # ay n9
talk("10", dict(type="video", src="_local/x6/chovy_lck2026/CHOVY_LCK2026_PO_walkout_2732-2742.mp4", start=1.0, rate=0.8, tag=("Chovy", "after an LCK game, April 2026"), quote="\u201cI think in the current mid-lane meta, it\u2019s fine to fall a bit behind in CS if you can leverage your team composition\u2019s strengths.\u201d"), music=False)  # ay rule: quotes on footage of the player, not article pages
talk("11", GX("L11-cones-study", G("L11-beilock-cite")), music=False)  # ay n10: short
talk("13", (GX("L13-wave-to-map", F(3700)), 8.5), (X8("I15_F26_3730", "I15_F26_3730_3730.mp4", 0), 16.192 - 8.5))  # graphics thread: L13 ends just after "But"  # ay n11: wave, then map
talk("15", X8("I18_F26_LONG", "I18_F26_LONG_7200.mp4", 1262))  # ay n12: knight's Annie example
kclip("K2", [(216.6, 227.2)], tag=("knight", "solo stream after the final"))  # ay d7 n4: "I think" to "poorly"
talk("18", (FP("KPOV", 300), 9.8), (G("L18-knight-board", 9.8), 21.781 - 9.8))  # the board is clocked to the whole line, so it joins at the same second  # ay n13
talk("V0", F(12520, 0.7))
talk("8b", L("51_spare_geng_msi2024_trophy_lift"), L("43_geng_msi2025_trophy_lift"))  # Q1 on the wording

# 2. Pressure
talk("19", L("10_broll_blg_on_stage_crowd"))
kclip("K3", [(6.7, 19.0), (54.0, 65.2)], tag=("BLG", "Xia An's stream, the night of the final"))  # Q5: about 30 s, "scared", "the 2nd game was the most stressful"
kclip("K3", [(186.0, 195.45)])  # "one game at a time"
talk("19b", (F(10100, 0.7), 8.5), (G("L19b-next-game", 8.5), 17.963 - 8.5), music=False)  # clocked to the whole line; first number lands ~9.5 s  # first number lands ~9.5 s
talk("8j", G("L08j-k-favourites-pressure"), music=False)  # restored
talk("22", PAGE("beres-2021", G("L22-beres-cite")), music=False)
talk("23", GX("L23-azir-promo", F(240)))  # ay n14-15

# 3. Nothing to lose
talk("25", RF("1:43"), RF("2:10"))
rclip("04:16", "04:33", tag=("DRX: The Rise", "2022"))
talk("26", RF("28:30"))
rclip("28:34", "28:48", tag=("Deft", "DRX AD carry"))
talk("28", RF("37:30"))
rclip("37:35", "37:52", tag=("T1", "before the 2022 final"))  # ay n16: Gumayusi whole (speech_end snaps past the pause)
talk("29", G("L29-jordet-cite"), G("L30-penalty-goal"), music=False)  # ay n13; DL10 PDF NOT FOUND (host gone), the cite clip stays
talk("28b", G("L28b-drx-odds"), music=False)  # restored, ay n17
talk("32", RF("46:50"))
rclip("47:03.5", "47:16.9", tag=("Ssong", "DRX coach, 2022"))
rclip("50:57", "51:04", fade=1.2)  # ay n18: "He had been doubted" to "DRX are your World Champions"
talk("U1", G("LU1-underdog-counter"), music=False)
talk("U2", (FP("LRV", 2480), 4.8), (G("LU2-ahead-columns", 4.8), 14.656 - 4.8), music=False)  # LU2 is blank for ~5 s
talk("34", FP("TRL", 67), FP("LRH", 2190))
GG("L35-40-los-ratones", ["35", "36", "37", "38", "39", "40"])  # ay n19-20: no calendar, win chance row
talk("41b", FP("LRV", 2540))
# 8k cut (Q2: the pressure chapter already says it)
talk("S1", F(3160))
talk("S2", (F(3175), 4.8), (G("LS2-debut-count", 4.8), 18.325 - 4.8), music=False)  # LS2 is blank for ~5 s
talk("S3", G("LS3-host-spikes"), music=False)
talk("S4", G("LS4-pace-tracks"), music=False)

# 4. Draft mind games
talk("D1", X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 36), X8("I12_T1_HLE_G2_HL", "I12_T1_HLE_G2_HL_full.mp4", 130))
talk("D2", G("D2-t1-hle-series"), music=False)
talk("D3", G("D3-surprise-picks"), music=False)
talk("D4", G("D4-blue-side"), music=False)
talk("43", GX("L43-draft-head", F(3300)), music=False)
GG("L45-46b-first-time-flip", ["45", "46b"])
talk("48", (F(3340), 0.6), (dict(X8("I16_MACHINE_BLINDABILITY", "I16_MACHINE_BLINDABILITY_full.mp4", 52), tag=("MachineLoLing", "\"What is Blindability?\" on YouTube")), 0.15), (dict(X8("I16_MACHINE_BLINDABILITY", "I16_MACHINE_BLINDABILITY_full.mp4", 425), tag=("MachineLoLing", "\"What is Blindability?\" on YouTube")), 0.25))  # MachineLoLing: blindability definition, then Ahri vs Yasuo spread; credit tag to add
talk("EX1", X8("I05_DRX_EDG_G5_DRAFT", "I05_DRX_EDG_G5_DRAFT_120.mp4", 312))
talk("EX2", *((X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 395), X8("I20_ONER_SYLAS_T1_DK_G4", "I20_ONER_SYLAS_T1_DK_G4_12525.mp4", 1405)) if os.path.exists(PV + "/draft8-extras/proxy/I20_ONER_SYLAS_T1_DK_G4/I20_ONER_SYLAS_T1_DK_G4_12525.mp4") else (MS("DL20 Oner Sylas vs DK (on the PC, copy pending)", F(3300)),)))
talk("53", G("L45-46b-first-time-flip", 20), music=False)
talk("54", X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 8), X8("I07_BAUS_VI_LR_KC_HL", "I07_BAUS_VI_LR_KC_HL_full.mp4", 64))  # ay n31: no AP Irelia

# 5. Peaking
talk("P1", X8("I14_T1_LIFT_2023", "I14_T1_LIFT_2023_full.mp4", 20), X8("I14_T1_LIFT_2024", "I14_T1_LIFT_2024_full.mp4", 19), X8("I14_T1_LIFT_2025", "I14_T1_LIFT_2025_full.mp4", 10))
GG("LP2-3-peaking-one", ["P2", "P3"])  # restored + Gen.G (ay n23-24)
talk("P3b", G("LP3b-worlds-rank"), music=False)
talk("P3c", GX("LP3c-year-to-year", F(12520, 0.7)), music=False)
talk("P4", PAGE("faker-promo-comment", FP("W23", 1200)), X8("I02_FAKER_KARINA_SPOT", "I02_FAKER_KARINA_SPOT_full.mp4", 3), X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 160))

# 6. Tilt
talk("m50", RF("20:20"))
talk("m51", X8("I05_DRX_EDG_G2_END", "I05_DRX_EDG_G2_LAST3MIN_5645-5952.mp4", 38))  # ay n27
talk("m52", G("Lm52-drx-series"), music=False)
GG("Lm54-55-tilt-bars", ["m54", "m55"])
talk("m55b", G("Lm55b-streak-line"), music=False)
talk("m56", RF("51:05"))
talk("m58", G("Lm58-streak-grid"), music=False)
talk("m60", X8P("I17_deng2024_streaks_hkbu", 0))

# ending
talk("V1", G("LV1-recap-grid"))  # re-clocked to the new V1 line; opens on the Chovy chart
talk("V4", (X8("I04_FAKER_RENGAR_NA_BOOTCAMP", "I04_FAKER_RENGAR_NA_BOOTCAMP_0.mp4", 330), 9.0), (dict(type="video", src="_local/lg/clips-2009/chovy2_lane-spacing-zoomed.mp4", start=9), 13.952 - 9.0))  # shot list: a solo queue game, then the autopilot (farming) shot on "autopilot"
talk("68", RF("50:24"))
rclip("50:29", "50:45", tag=("Deft", "DRX AD carry"))
talk("69", dict(type="outro", lines=["HAVE A BLESSED DAY", "Not endorsed by Riot Games. League of Legends footage © Riot Games."]))
