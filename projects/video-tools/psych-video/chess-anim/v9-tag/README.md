# Chess knight tag v9 (ay 5 Dec P2)
ay on v8: the tag shakes, BLG much smaller than knight, not on one line. Wants the in-game name plate look, no health bar, steady.
- knight_tag_v9.py (PC, Constantia Bold like nameplate-v1): "BLG knight" one line, one size (20 px per 540p), cream with soft shadow like the real "BLG Viper" plate (nameplate-v1/np_ref.png), no box.
- Steady: head track smoothed per camera shot (moving average +-7 frames, cut = jump > 6% of frame), sub-pixel placement, off-frame heads clamped to the edge instead of the tag vanishing.
- Measured on knight_screen_v8.json: frame-to-frame jitter p95 7.2 px (v8 track) -> 1.4 px.
- Input: chess-anim/v7/chess-test-v7-half.mp4 (untagged), knight_screen_v8.json, t0 19.5.
