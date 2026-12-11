# Chess v10: knight hat fix (ay 5 Dec 02:02Z)
Base: v7 (chess-test-v7-half.mp4, 34.0 s, 960x540, 30 fps, NO floating "BLG knight" tag; BLG badges on the piece kept).

Problem: in the hat close-up (24.4-27.3 s) a small blue bit of the knight's head showed through the brim just under
the gold band, left of the fan ornament (see before_after_26s_zoom.jpg).

Fix (tf_hat.py, see tf_hat_v10.diff): the crown's bottom ring is wider and a little lower, so it covers the head where it
pokes through the brim: (0.128, -0.02),(0.134, 0.03) -> (0.145, -0.025),(0.140, 0.03). Same look otherwise.
- Tried first: down to -0.07 plus a dark filler disc - that poked out UNDER the brim as dark blobs on the head, so dropped.
- Applied to chess_v7.blend with hatfix_v10.py -> chess_v10.blend (only tf_crown's mesh changed).

Proof: stills/ at 25.0, 25.5, 26.0, 26.5, 27.0, 30.0 s (half size) - each checked zoomed in: no blue at the hat.
Also checked 24.5, 28, 29, 31, 33 s and check-v10-0.5s-24-34s.jpg (every 0.5 s of the new part).

Video: chess-test-v10-hatfix-half.mp4 (1021 frames, 960x540, 30 fps, H.264 crf 18 medium, same as v7; no audio, like v7).
- Frames 1-723 (0-24.07 s) are v7's own packets stream-copied (v7 has a keyframe at the 24.1 s cut): decoded frames
  checked identical with framemd5 (723/723). Frames 721-723 are before the cut to the hat shot, so no hat there.
- Frames 724-1021 (24.1-34.0 s) re-rendered from chess_v10.blend; cut frames 724 and 820 without motion blur, as in v7.
- splice_v10.py does the splice.
