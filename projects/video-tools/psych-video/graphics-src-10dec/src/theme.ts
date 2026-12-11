// Psych video look. Base and accents follow the League video's style sheet
// (lol-second-goat/refs/colour-study/STYLE-SHEET.md, ay 20 Nov: black base, graphs carry their own colour).
// Each graphic also borrows the type and colour of the Jxmy reference it is built from (see GRAPHICS-LIST.md).
import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

export const C = {
  bg: "#0F1012",
  ink: "#F2F2EE",
  cream: "#EDE6D3",
  mute: "#9BA3AE",
  dim: "#4A5058",
  gold: "#E8B04B",
  jxGold: "#F2C230", // Jxmy's yellow-gold (big-number, unit-chart titles)
  teal: "#3FD0B5",
  coral: "#E06A5A",
  green: "#3E7D4A", // Jxmy diverging bars, good side
  red: "#B3283F", // Jxmy diverging bars, bad side
  led: "#FF3B2F",
  ledLabel: "#F5A623",
  // MachineLoLing look (graphics v2: draft boards and champion stats), sampled from the reference frames
  mlBg: "#0D1112",
  mlPanel: "#151B1D",
  mlLine: "#2A3437",
  mlText: "#E6EBEC",
  mlMute: "#7E8C90",
  mlRed: "#E0506E",
  mlGreen: "#3DB98A",
  mlCyan: "#3BB3E3",
  mlGold: "#C8AA6E", // champ-select gold rule and frames
};

export const F = {
  serif: "Playfair Display",
  cond: "Bebas Neue",
  oswald: "Oswald",
  italic: "Barlow Condensed SBI",
  barlow: "Barlow Condensed",
  heavy: "Archivo Black",
  led: "Orbitron",
  body: "Inter",
  mono: "IBM Plex Mono",
};

export const FPS = 30;

let loaded = false;
export const loadFonts = () => {
  if (loaded) return;
  loaded = true;
  loadFont({ family: "Playfair Display", url: staticFile("fonts/PlayfairDisplay.ttf"), weight: "400 900" });
  loadFont({ family: "Bebas Neue", url: staticFile("fonts/BebasNeue-Regular.ttf") });
  loadFont({ family: "Oswald", url: staticFile("fonts/Oswald.ttf"), weight: "200 700" });
  loadFont({ family: "Barlow Condensed SBI", url: staticFile("fonts/BarlowCondensed-SBI.ttf") });
  loadFont({ family: "Barlow Condensed", url: staticFile("fonts/BarlowCondensed-Bold.ttf"), weight: "700" });
  loadFont({ family: "Archivo Black", url: staticFile("fonts/ArchivoBlack.ttf") });
  loadFont({ family: "Orbitron", url: staticFile("fonts/Orbitron.ttf"), weight: "400 900" });
  loadFont({ family: "Caveat", url: staticFile("fonts/Caveat.ttf"), weight: "400 700" }); // OFL, Google Fonts: the hand-written notes in Jxmy GPH4nK5sQ-8 g09
  loadFont({ family: "IBM Plex Mono", url: staticFile("fonts/IBMPlexMono-Medium.ttf"), weight: "500" });
  loadFont({ family: "IBM Plex Mono", url: staticFile("fonts/IBMPlexMono-SemiBold.ttf"), weight: "600" });
  loadFont({ family: "Inter", url: staticFile("fonts/Inter-Variable.ttf"), weight: "100 900" });
};
