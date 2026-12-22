/* ===== RAILWAY PYQ HUB settings ===== */
window.HUB_CONFIG = {
  brand: "THE SSC SCHOLARS OFFICIAL",
  year: "2025",

  /* data/index.js + data/chap/<code>.js are made by tools/build_data.py.
     Change dataVersion (1 -> 2 -> 3) whenever you rebuild the data, so browsers drop the old cached copy. */
  dataDir: "data",
  dataVersion: "1",

  /* Timing and marking come from the JSON itself. These are only fall-backs. */
  defaults: { correct: 1, negative: 0.33, sectionSeconds: 900 },

  sections: {
    MATH:      { name: "Math",      short: "Math",      letter: "M" },
    REASONING: { name: "Reasoning", short: "Reasoning", letter: "R" },
    GK:        { name: "GK",        short: "GK",        letter: "G" },
    SCIENCE:   { name: "Science",   short: "Science",   letter: "S" },
    COMPUTER:  { name: "Computer",  short: "Computer",  letter: "C" }
  },
  subjectOrder: ["MATH", "REASONING", "GK", "SCIENCE", "COMPUTER"],
  chapMarks: 1,            /* marks per question (from the JSON: +1 / -0.33) */
  years: ["2025"]
};
