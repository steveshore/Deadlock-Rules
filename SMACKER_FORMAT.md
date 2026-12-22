# The Smacker video format, as Deadlock's .SMK files use it

All 1,413 videos of the game are Smacker files with the signature `SMK2`. DEADLOCK.exe leaves decoding to SMACKW32.DLL, so the rules spec does not describe the format. This page does. `tools\smacker.py` is the same description as running code (Python standard library only).

All numbers are little-endian. Bit streams are read from the lowest bit of the first byte upward; a number of n bits has its lowest bit first.

## File header (104 bytes)

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 4 | Signature `SMK2` |
| 4 | 4 | Width in pixels |
| 8 | 4 | Height in pixels |
| 12 | 4 | Number of frames, the ring frame not counted |
| 16 | 4, signed | Frame time: above 0, milliseconds; below 0, hundredths of a millisecond (-6,666 is 66.66 ms); 0, 100 ms |
| 20 | 4 | Flags: bit 0, a ring frame follows the last frame (the step from the last frame back to the first) |
| 24 | 7 x 4 | Per sound track: the size of its largest unpacked piece |
| 52 | 4 | Size in bytes of the packed trees |
| 56 | 4 x 4 | Memory sizes of the four unpacked trees (not needed) |
| 72 | 7 x 4 | Per sound track: bits 0-23 samples a second, bit 28 stereo, bit 29 16-bit samples, bit 30 the track exists, bit 31 packed |
| 100 | 4 | Not used |

After the header:
1. one 32-bit size per frame (the ring frame included). The size in bytes is the value with its two lowest bits cleared; bit 0 marks a key frame;
2. one type byte per frame: bit 0, the frame has a palette; bits 1 to 7, it has sound for tracks 0 to 6;
3. the packed trees;
4. the frames, one after another.

## A frame

In this order: the palette (when bit 0 of the type is set), the sound of each track whose bit is set, the picture.

### Palette

The first byte times 4 is the size of the palette part, that byte included. The rest is read until 256 colors are set, starting from the palette of the frame before (all black before the first frame):

| Byte | Meaning |
| --- | --- |
| 0x80 to 0xff | Keep the next (byte & 127) + 1 colors as they are |
| 0x40 to 0x7f | Copy (byte & 63) + 1 colors of the old palette; the next byte is the first color to copy |
| 0x00 to 0x3f | One color: this byte is red, the next two are green and blue, each 0 to 63 |

The game multiplies each value by 4 (routine 0x45374c), so the brightest is 252, and copies only a range of the palette into its own: entries 80 to 143 normally, 10 to 245 for the intro, victory and defeat movies (rules in `data\palette.csv`, "Movies"). Other converters often scale 63 to 255, so their colors are slightly brighter than the game's.

### Sound

A 32-bit size (its own 4 bytes included), then the data. When the track is packed, the data is a 32-bit unpacked size in bytes and a bit stream:
1. one bit: 0, nothing follows. One bit: stereo. One bit: 16-bit;
2. the small trees: 1 for 8-bit mono, 2 for 8-bit stereo or 16-bit mono, 4 for 16-bit stereo;
3. the first sample of each channel, the right channel first: 8 bits, or 16 bits with the high byte first;
4. for every further sample, channels in turn (left first), a step read from the channel's tree and added to the channel's last sample. 16-bit samples read a low byte from the channel's first tree and a high byte from its second; the sum is cut to 16 bits. 8-bit sums are cut to 8 bits.

8-bit samples are unsigned, 16-bit samples signed.

### Picture

The picture is made of 4 x 4 blocks, left to right, top to bottom. It starts as the picture of the frame before (color 0 before the first). The bit stream is read until all blocks are done:
1. read a 16-bit code from the *type* tree. Bits 0-1 are the kind, bits 2-7 an index into the run lengths 1, 2, 3 ... 59, 128, 256, 512, 1024, 2048, bits 8-15 a color;
2. do that many blocks of the kind:

| Kind | Meaning |
| --- | --- |
| 0 | Two colors: a 16-bit value from the *two colors* tree (low byte = color for 0, high byte = color for 1), then a 16-bit value from the *map* tree, one bit per pixel, lowest bit top left, row by row |
| 1 | Sixteen colors: for each of the 4 rows two 16-bit values from the *full* tree; the first holds pixels 2 and 3 (low byte, high byte), the second pixels 0 and 1 |
| 2 | Unchanged |
| 3 | All 16 pixels in the color of bits 8-15 |

A run stops at the last block of the picture.

## Trees

### Small tree (8-bit values)

One bit: 0, no tree; every read gives 0 and uses no bits. Otherwise the tree, then one closing bit. The tree: bit 1 is a branch, followed by its 0 side and its 1 side; bit 0 is a leaf, followed by its 8-bit value. To read a value, take one bit per branch until a leaf.

### Large tree (16-bit values)

The packed trees hold four large trees in this order: map, two colors, full, type. Each is:
1. one bit: 0, no tree (every read gives 0);
2. a small tree for low bytes and a small tree for high bytes;
3. three 16-bit marker values;
4. the tree: bit 1 is a branch (0 side, then 1 side); bit 0 is a leaf, whose value is a low byte read through the first small tree and a high byte read through the second;
5. one closing bit.

A leaf whose value equals marker 1, 2 or 3 is not an ordinary leaf: it holds the last, second last or third last value read. A marker that no leaf uses still has its place in memory.

These three leaves are set to 0 at the start of every frame. After each read from the tree, when the value differs from the first marker leaf's value: the third takes the second's, the second takes the first's, the first takes the value.

## Playing

The game shows frame after frame at the frame time (SmackWait) with the sound played by the Miles library. How it scales, places, repeats and closes a video is in `data\audio_video.json` (video_rules) and `systems\15_sound_video.md`.

## How this was checked

On 2026-12-18 `tools\smacker.py` and a copy of the game's own SMACKW32.DLL decoded all 1,413 videos: every pixel of every frame and every palette were equal. The sound was not compared with the DLL sample by sample. Its unpacked size equals the size stated in the file for every one of the 1,364 videos with sound; the other 49 are silent in the original.
