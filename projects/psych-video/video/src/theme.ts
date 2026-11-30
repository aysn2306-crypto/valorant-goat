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
  loadFont({ family: "Inter", url: staticFile("fonts/Inter-Variable.ttf"), weight: "100 900" });
};
