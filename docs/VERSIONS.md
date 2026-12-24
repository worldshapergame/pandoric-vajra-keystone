# Versions

The file name never changes: `artifacts/Pandoric-The-Vajra-Keystone.mp4`. Newest first.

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
