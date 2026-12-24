// Headlines and crop boxes for deck.html.
// HEADLINES[lang][panel] = [setup in the sans, payoff in the italic serif]. Two lines, four words at most.
// Replace these placeholder lines with the strip you wrote as sentences first (SKILL.md, section 2).
const HEADLINES = {
  en: {
    1: ['One line for', 'the product'],
    2: ['The first', 'reason'],
    3: ['The second', 'reason'],
    4: ['What only', 'you do'],
    5: ['Proof, not', 'a screen name'],
    6: ['Close on', 'the brand'],
  },
};

// Crop boxes "x,y,w,h" in capture pixels (a 1320 x 2868 capture). Measure them on the real captures:
// open a capture in any image viewer, read the card's corners, write them here.
// The four boxes below match the placeholder cards in captures/en/.
const CROPS = {
  card1: '80,620,1160,420',
  card2: '80,1120,1160,360',
  card3: '80,1560,1160,520',
  card4: '80,2160,1160,400',
};

// Per-language overrides, when a translated layout moves a card.
const CROPS_LANG = {
  // de: { card2: '80,1140,1160,380' },
};
