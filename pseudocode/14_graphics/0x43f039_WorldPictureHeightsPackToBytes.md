# 0x43f039 WorldPictureHeightsPackToBytes
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f039 |
| Name | WorldPictureHeightsPackToBytes |
| Range | 0x43f039-0x43f115 220 sha256:540f38aa4bca79ce2a43465a0bcb732dcec6f358e4ef43e2ba75eb998d4beabb |
| System | 14 |
| File | 14_graphics/0x43f039_WorldPictureHeightsPackToBytes.md |
| Status | written |
| Build order | 3 |
| Tracker | 1341 |
| Rules | UI U4.6 |
| Arguments | cdecl, none |
| Returns | none (eax holds 0x41f260's result) |
| Reads | 0x4dd880:ptr world picture height map block (N signed 16-bit heights; the cell's address is held in a register); 0x4dd88c:i32 world picture pixel count N; 0x4dd87c:ptr world picture color map block (N bytes) |
| Writes | 0x4dd87c:ptr world picture color map, set to the height block + N; height block bytes 0 to 2N-1 through 0x4dd880 (first each 16-bit value in place as the scaled height 0 to 31, then bytes 0 to N-1 the height bytes, bytes N to 2N-1 the colors) |
| Random | none |
| Calls | 0x45f2dc; 0x41f260 MemoryAllocationTableFree |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43f039-01 |

## What it does

Turns the world picture's signed 16-bit heights into bytes 0 to 31: each becomes the larger of 0 and (height x 127 / the larger of the highest height and 127, signed and rounded toward zero) >> 2 (signed shift), written back in place and then packed to the first N bytes of the height block; then copies the N-byte color map behind them, frees the old color map block (0x41f260) and points 0x4dd87c at the copy.

## How it is used

The last step of the world picture 0x43f115, skipped after Cancel (UI .148900); afterwards 0x4dd880 holds the height bytes and 0x4dd87c the colors, both in one block freed at program exit.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x43f039-0x43f041
ptr height_map_cell = 0x4dd880     # the cell that holds the height map block's address ; 0x43f042
ptr highest_cell = address of local_0x4     # i32 highest, the highest height ; 0x43f047
ptr scaled_cell = address of local_0xc     # i32 scaled, one pixel's scaled height ; 0x43f04a
i32 highest = 0                                              ; 0x43f04d-0x43f04f
i32 pixel = 0                                                ; 0x43f051
while pixel < i32[0x4dd88c] (signed)     # 0x4dd88c world picture pixel count N; tested first (jump to the test) ; 0x43f053, 0x43f068-0x43f06e
{
    if sx16(i16[u32[height_map_cell] + pixel * 2]) > highest (signed)     # 0x4dd880 height map, signed 16-bit values ; 0x43f055-0x43f05d
    {
        highest = sx16(i16[u32[height_map_cell] + pixel * 2])  ; 0x43f05f-0x43f065
    }
    pixel = pixel + 1                                        ; 0x43f067
}
i32 floor_127 = 0x7f     # local_0x8                         ; 0x43f070
if highest > floor_127 (signed)     # the larger of highest and 127, chosen through the two cells' addresses ; 0x43f077-0x43f07c
{
    highest = u32[highest_cell]     # keeps highest         ; 0x43f07e-0x43f080, 0x43f085-0x43f087
}
else
{
    highest = floor_127     # read through the address of local_0x8 ; 0x43f082-0x43f087
}
pixel = 0                                                    ; 0x43f089
while pixel < i32[0x4dd88c] (signed)     # tested first (jump to the test) ; 0x43f08b, 0x43f0bf-0x43f0c5
{
    i32 height = sx16(i16[u32[height_map_cell] + pixel * 2])  ; 0x43f08d-0x43f08f
    i32 scaled = height * 127     # (height << 7) - height, wraps (cannot overflow: height is 16-bit) ; 0x43f093-0x43f098
    scaled = scaled / highest     # signed 64 / 32 division (cdq, idiv), rounds toward zero; quotient kept ; 0x43f09a-0x43f09b
    scaled = scaled >> 2     # signed, rounds toward minus infinity ; 0x43f09d-0x43f0a0
    i32 zero = 0     # local_0x10                            ; 0x43f0a2-0x43f0a4
    if zero > scaled (signed)     # the larger of 0 and scaled, chosen through the two cells' addresses ; 0x43f0a7-0x43f0ac
    {
        scaled = zero     # read through the address of local_0x10 ; 0x43f0ae-0x43f0b1
    }
    else
    {
        scaled = u32[scaled_cell]     # scaled kept          ; 0x43f0b3
    }
    u16[u32[height_map_cell] + pixel * 2] = trunc16(scaled)     # the 16-bit value is written back in place, 0 to 31 ; 0x43f0b5-0x43f0ba
    pixel = pixel + 1                                        ; 0x43f0be
}
ptr byte_target = u32[height_map_cell]     # byte i of the block ; 0x43f0c7
ptr word_source = u32[height_map_cell]     # 16-bit value i of the block ; 0x43f0c9
pixel = 0                                                    ; 0x43f0cb
while pixel < i32[0x4dd88c] (signed)     # tested first (jump to the test) ; 0x43f0cd, 0x43f0d8-0x43f0de
{
    u8[byte_target] = u8[word_source]     # the low byte of 16-bit value i becomes byte i (packing forward, the target never passes the source) ; 0x43f0cf-0x43f0d1
    word_source = word_source + 2                            ; 0x43f0d3
    byte_target = byte_target + 1                            ; 0x43f0d6
    pixel = pixel + 1                                        ; 0x43f0d7
}
ptr colors_behind = u32[height_map_cell] + i32[0x4dd88c]     # the second half of the height block, after the N height bytes ; 0x43f0e0-0x43f0e2
call 0x45f2dc(colors_behind, u32[0x4dd87c], u32[0x4dd88c])     # C runtime memory copy: the N bytes of the color map (0x4dd87c) behind the height bytes; cdecl, caller removes 12 bytes ; 0x43f0e8-0x43f0fa
MemoryAllocationTableFree 0x41f260(u32[0x4dd87c])     # frees the old color map block through the allocation table (GlobalFree); stdcall ret 4 ; 0x43f0fd-0x43f103
u32[0x4dd87c] = colors_behind     # 0x4dd87c color map now points into the height block ; 0x43f108
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x43f10e-0x43f114
```
