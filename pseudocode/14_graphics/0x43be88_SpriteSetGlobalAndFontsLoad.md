# 0x43be88 SpriteSetGlobalAndFontsLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43be88 |
| Name | SpriteSetGlobalAndFontsLoad |
| Range | 0x43be88-0x43bf01 121 sha256:9853b0a9b2a2f042fce67b3ac473e7ba997ffd3a91dd854c64aed57dcf923dd7 |
| System | 14 |
| File | 14_graphics/0x43be88_SpriteSetGlobalAndFontsLoad.md |
| Status | written |
| Build order | 7 |
| Tracker | 1282;162;169 |
| Rules | UI U10.1; Appendix: Developer labels |
| Arguments | cdecl; none |
| Returns | none (eax holds what FontSelect 0x44fa8b left) |
| Reads | 0x577f8c:u32 toolbar height (32 or 40); 0x4842e4:ptr picture of sprite group 6 frame 0 (frame record 0x4842dc + 8); 0x484214:ptr picture of sprite group 7 frame 0 (frame record 0x48420c + 8); 0x4dd8ec:i32 screen width; 0x4dd8fc:u32 screen font (read back for FontSelect) |
| Writes | 0x47f140:u32 first entry of the global sprite group list (21 entries 0x47f140-0x47f194): toolbar group 4 when the toolbar is 32 high, else 5; 0x4dd8fc:u32 screen font (0, or 1 when the screen is at least 1000 wide) |
| Random | none |
| Calls | 0x44cda3 SpriteSetFreeAllAndRingReset; 0x44ce6c SpriteSetGlobalLoad; 0x430287 DebugLogMessageWrite; 0x44f977 FontSlotBuildFromPicture; 0x44fa8b FontSelect |
| Called by | 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop |
| Data | sprite_groups.json#loading; fonts.json |
| Tests |  |

## What it does

Frees every sprite set and resets the set ring (0x44cda3), sets the first group of the global list 0x47f140 to the toolbar group (4 for a 32-high toolbar, else 5) and loads the 21 groups of that list into one block (0x44ce6c), only logging 'Could not load global sprites.' to DEBUG.TXT when that fails. Then it cuts font 0 (11 x 11 cells) from group 6 frame 0 and font 1 (13 x 13 cells) from group 7 frame 0, and selects font 1 as the screen font when the screen is at least 1000 pixels wide, else font 0.

## How it is used

Developer labels PreloadSprites1 and PreloadSprite2 name the start-up calls from the main routine; also run after a saved game whose world settings differ is loaded (0x438579, after 0x440fac(0)).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43be88-0x43be89
SpriteSetFreeAllAndRingReset 0x44cda3()     # every phase set and the global set freed, ring indexes 0 ; 0x43be8b
u32 toolbar_group = 4                                            ; 0x43be90
if u32[0x577f8c] != 0x20     # 0x577f8c toolbar height: 32 gives group 4, else (40) group 5 ; 0x43be95-0x43be9c
    toolbar_group = toolbar_group + 1                            ; 0x43be9e
end
u32[0x47f140] = toolbar_group     # first entry of the global sprite group list 0x47f140 (21 groups) ; 0x43be9f
i32 loaded = SpriteSetGlobalLoad 0x44ce6c(0x47f140, 0x15)     # 21 groups into the block 'G Sprite' ; 0x43bea4-0x43beab
if loaded == 0                                                   ; 0x43beb0-0x43beb2
    DebugLogMessageWrite 0x430287(0x47f254)     # 'Could not load global sprites.' written to DEBUG.TXT only; start-up goes on ; 0x43beb4-0x43beb9
end
FontSlotBuildFromPicture 0x44f977(u32[0x4842e4], 0xb, 0xb, 0)     # font 0: picture of group 6 frame 0 (record 0x4842dc + 8), 11 x 11 cells ; 0x43bebe-0x43beca
FontSlotBuildFromPicture 0x44f977(u32[0x484214], 0xd, 0xd, 1)     # font 1: picture of group 7 frame 0 (record 0x48420c + 8), 13 x 13 cells ; 0x43becf-0x43bedb
u32 screen_font = 0                                              ; 0x43bee0
if i32[0x4dd8ec] >= 0x3e8 (signed)     # 0x4dd8ec screen width: 1000 or more gives font 1 ; 0x43bee2-0x43beec
    screen_font = screen_font + 1                                ; 0x43beee
end
u32[0x4dd8fc] = screen_font     # 0x4dd8fc screen font           ; 0x43beef
FontSelect 0x44fa8b(u32[0x4dd8fc])                               ; 0x43bef4-0x43befa
frame pop ebp; ret                                               ; 0x43beff-0x43bf00
```
