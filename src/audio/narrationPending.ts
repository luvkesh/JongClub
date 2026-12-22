// Narration lines written but not yet recorded in Mei's voice. Until a clip
// exists, the line shows as a caption only (voice.ts never stands in another
// voice for Mei, unless the player chose a device voice in Settings, which
// then reads it). Re-run scripts/record-narration.py, then remove the lines
// it recorded: test/narration.test.ts keeps this list exact.

export const PENDING_NARRATION: string[] = [
  // MCR's All Chows already includes No Honours (QA Dec 22): the example hand is twelve fan.
  "Same run in three suits, all chows, no calls, and you win on a discard. Mixed triple chow, eight. All chows, two. Concealed hand, two. All chows already means no honours, so that one isn’t added. Twelve fan. The discarder pays eight plus twelve, twenty, and the others pay eight each.",
  "Same run in three suits, all chows, no calls, and you win on a discard. Mixed triple chow, eight. All chows, two. Concealed hand, two. All chows already means no honours, so that one isn’t added. Twelve fan. The discarder pays eight plus twelve, twenty, and the other two pay eight each. That’s thirty-six for you.",
  // Zung Jung (QA Dec 22 round 2): dragon and seat-wind pungs always add 10, no prevailing wind, listed limit hands score above 320.
  "In Zung Jung, patterns are worth points, and the points are simply added up. They never double. The total stops at three hundred and twenty, the limit, though a few rare patterns are worth even more on their own. Any complete hand wins. A hand with no pattern at all is a chicken hand, worth just one point.",
  "The smallest patterns are worth five each. All sequences, four chows and a pair. A concealed hand, with nothing claimed before your winning tile. And no terminals, with no ones, nines or honours at all. Each dragon pung is ten, and so is a pung of your seat wind. The prevailing wind scores nothing in Zung Jung.",
  "One golden rule. A bigger pattern replaces a smaller one of the same kind. Big three dragons replaces small three dragons, so you count only the big one. But each dragon pung still adds its ten, and different patterns simply add together.",
  "Where does adding up the patterns stop?",
  "Not quite. Yes. Each dragon pung always adds ten, so big three dragons is worth at least one hundred and sixty. Have another go!",
];
