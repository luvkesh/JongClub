// Narration lines written but not yet recorded in Mei's voice. Until a clip
// exists, the line shows as a caption only (voice.ts never stands in another
// voice for Mei, unless the player chose a device voice in Settings, which
// then reads it). Re-run scripts/record-narration.py, then remove the lines
// it recorded: test/narration.test.ts keeps this list exact.

export const PENDING_NARRATION: string[] = [
  // MCR's All Chows already includes No Honours (QA Dec 22): the example hand is twelve fan.
  "Same run in three suits, all chows, no calls, and you win on a discard. Mixed triple chow, eight. All chows, two. Concealed hand, two. All chows already means no honours, so that one isn’t added. Twelve fan. The discarder pays eight plus twelve, twenty, and the others pay eight each.",
  "Same run in three suits, all chows, no calls, and you win on a discard. Mixed triple chow, eight. All chows, two. Concealed hand, two. All chows already means no honours, so that one isn’t added. Twelve fan. The discarder pays eight plus twelve, twenty, and the other two pay eight each. That’s thirty-six for you.",
];
