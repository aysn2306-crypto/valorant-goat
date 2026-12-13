import { Config } from "@remotion/cli/config";

// Studio and plain `npx remotion render` only. Drafts and finals go through tools/scene_render.mjs, which sets its own
// settings (the cache key includes them). Concurrency 1: Chromium can paint a tiled "mosaic" frame at 2+.
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setOverwriteOutput(true);
Config.setConcurrency(1);
