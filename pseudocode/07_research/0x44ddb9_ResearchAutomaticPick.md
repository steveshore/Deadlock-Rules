# 0x44ddb9 ResearchAutomaticPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ddb9 |
| Name | ResearchAutomaticPick |
| Range | 0x44ddb9-0x44de3b 130 sha256:77fa810442787e4fe846fee2f9b0c5b968365823de1aa5a0240b7e56be000ae2 |
| System | 7 |
| File | 07_research/0x44ddb9_ResearchAutomaticPick.md |
| Status | written |
| Build order | 0 |
| Tracker | 1716 |
| Rules | F24.2 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record); unused:u32@[ebp+0xc] (read and never used; every caller passes 0) |
| Returns | i32@eax the technology picked, 1 to 35, or 0 for none |
| Reads | 0x498be6:i16 technology table + 2 visible-to-player bits (40-byte records, technologies 1 to 35); 0x498c00:i16 technology table + 0x1c level (40-byte records); 0x49915c:i16 Time Dilation known-by bits (technology 35); 0x479338:u32 version limits routine (called with key 3, the technology level cap); player + 0 (u8 player number), + 1 (i8 player type, 3 or more a computer player) |
| Writes | none |
| Random | none |
| Calls | indirect@0x44ddf4; indirect@0x44de15 |
| Called by | 0x4275ed SkirineenTechnologyPurchaseApply; 0x43561d ResearchReportCommand; 0x436b07 EventMessageHandlerTechnologyResults; 0x436c04 EventMessageHandlerArtifactTechnology; 0x436c85 EventMessageHandlerDefectorTechnology; 0x442b65 ResearchAutomaticChoice; 0x444853 ResearchCompleteCheat; 0x44df27 ResearchProgressOfPlayerAdvance; 0x45af0f ResearchDialogCommand |
| Data | technologies.csv; setup.json#tables.version_limits |
| Tests | T3-0x44ddb9-01 |

## What it does

Returns the first technology, in table order 1 to 35, whose visible-to-player bit (+ 2) has the player's bit; for a human player (type below 3) the technology's level (+ 0x1c) must also be below the version's level cap (0x479338 key 3: 10 in the full game, so all levels, at most 8, pass). With none, it returns 35 (Time Dilation) when the cap is 10 (the full game) and the player does not know Time Dilation, else 0.

## How it is used

Its result is also used as a yes or no test of whether any technology is open (0x43561d, 0x436b07, 0x436c04, 0x436c85; the research step 0x44df27 for message 47), and the GHOTI code 0x444853 and the Research dialog 0x45af0f store or send it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                           ; 0x44ddb9-0x44ddbe
u32 unused = argument 2     # read into eax and overwritten at 0x44ddce; every caller passes 0  ; 0x44ddbf
ptr player = argument 1                                                    ; 0x44ddc2
i32 player_bit = 1 << (u8[player + 0] & 31)     # player + 0: player number  ; 0x44ddc5-0x44ddcc
i32 technology = 1                                                         ; 0x44ddce-0x44ddd3
while technology < 0x24 (signed)     # technologies 1 to 35; tested before the first pass (always true) and after each pass  ; 0x44ddd5-0x44ddd8, 0x44de0e-0x44de11
    if sx16(i16[0x498be6 + technology * 40]) & player_bit != 0     # technology + 2 visible-to-player bits: open to research  ; 0x44ddda-0x44dde7
        if sx8(i8[player + 1]) >= 3 (signed) or call through u32[0x479338] version_limits_routine(3) > sx16(i16[0x498c00 + technology * 40]) (signed)     # a computer player (type 3 or more) takes it at once; a human player only when the version's level cap (key 3: 10 in the full game) is above the technology's level (+ 0x1c); the cap is read only for a human player  ; 0x44dde9-0x44de07
            return technology     # jumps to the frame exit                ; 0x44de09-0x44de0b
        end
    end
    technology = technology + 1                                            ; 0x44de0d
end
if call through u32[0x479338] version_limits_routine(3) == 10 and sx16(i16[0x49915c]) & player_bit == 0     # the full game's level cap, and Time Dilation (technology 35, known-by bits) not known to the player  ; 0x44de13-0x44de29
    return 0x23     # Time Dilation; jumps to the frame exit               ; 0x44de2b-0x44de30
end
return 0                                                                   ; 0x44de32
frame pop edi, esi, ebx; pop ebp; ret 8                                    ; 0x44de34-0x44de38
```
