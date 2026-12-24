# Versions

The file name never changes: `artifacts/Pandoric-The-Vajra-Keystone.mp4`. Newest first.

## Version 2, 24 December 2026

Same story, same length, same sound. Only what looked weak in version 1 was changed.

- **Prongs shot (0:58 to 1:03.5) filmed again.** The camera now starts near the hinges, draws back while the four arms swing out, and leans in as they close on the crown. The light on the arms is stronger, so their joints and engraving read. In version 1 this was a wide, dark shot.
- **Cleaner outlines in every shot after the title.** Frames built between rendered ones had slightly ragged, speckled edges where one part passes in front of another. They are now smoothed along those edges only.
- **Torn frames fixed at 0:21 to 0:22.** During the quick camera move from the keystone to the latch, some built frames in version 1 were doubled or torn. Every frame of that move is now rendered. All other shots except the blurred title were then measured for the same fault and the largest mismatch was about 1 pixel, against 37 in that move.
- **Steadier light.** Built frames now carry the same brightness and glow as the rendered frames on either side, so the light no longer pulses faintly.
- **More real frames where parts move fastest.** 134 frames were rendered for this version: 61 for the new prongs shot, 29 for the quick camera move, and 44 added to the walls falling, the lotus opening and the start of the core shot. In all, 700 of the 2028 picture frames are now rendered in full, up from 627.

**Checks on this version**

- The clean-up was tested on a really rendered frame of the gimbal: the built frame came closer to it than before, 29.9 dB against 29.7, with visibly cleaner rims.
- Fine detail was measured again so it does not pulse between rendered and built frames. It stays within 1 percent in every shot from 0:08 to the end card. The faint brightness pulse, 0.3 to 0.7 percent in most shots of version 1, is now about 0.2 percent or less.
- The collision test was not run again, because the parts and their movements are the same as in version 1.
- The finished MP4 is 1:35.5 long and 74.5 MB. It decodes without errors, starts playing before it has fully loaded, is black only at the planned fades, and has the same loudness as before (-19 LUFS, peak -2 dB). The pictures numbered 01 to 16 in `images/` were taken again from this MP4.

**Known weak points**

- Lettering on the gimbal ring and lid is still very small. It reads as script, not as words, on a phone.
- A few stray bright specks remain beside the fastest moving rims in the built frames.
- For a moment at 1:00 the tip of one swinging arm touches the edge of the picture.
- Nobody has listened to the sound by ear yet.

## Version 1, 24 December 2026

First complete cut. 1:35.5, 1920x1080, 24 fps, H.264 High, stereo AAC, 74.4 MB, index at the front so it starts playing at once.

**How the pictures were made.** Cycles, 4 samples per pixel with denoising, on a rented 4-core processor with no graphics card. Of the 2028 picture frames, 627 were rendered in full: between one in two and one in four, more where parts move fast (the title card, which is blurred, uses one in six). The frames between them are built from exact motion data that the renderer writes for every pixel, not guessed by optical flow. The end card is drawn directly. There is no motion blur.

**Checks on this version**

- In the gear close-up, the hardest shot, frames built across a gap of four were compared with really rendered ones: 30.3 and 31.3 dB, against 31.0 and 31.9 dB across a gap of two, and about 19.7 dB for simply repeating the neighbouring frame.
- Fine detail was measured frame by frame so it does not pulse between rendered and built frames. An early version did, by about 8 percent. Now it stays within 1 percent in the shots measured.
- The collision test finds only pins inside their own hinges. It was run at steps through the film, not on every frame.
- The finished MP4 decodes without errors, is black only where planned, and every picture in `images/` was taken from the MP4 itself.
- Sound: overall loudness about -19 LUFS, peak about -2 dB. Clicks were timed from the same function that moves the parts and checked by measurement. Nobody has listened to it by ear yet.

**Corrected before release.** The Tibetan mantra on the gears, the lid and the gimbal ring had vowel signs drifting away from their letters. Every syllable is now set whole, and all shots were rendered again.

**Known weak points**

- Lettering on the gimbal ring and lid is very small. It reads as script, not as words, on a phone.
- The prongs shot is wide and rather dark behind, so it is the plainest one.
