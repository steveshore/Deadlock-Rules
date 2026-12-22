# 0x44fa8b FontSelect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fa8b |
| Name | FontSelect |
| Range | 0x44fa8b-0x44faf7 108 sha256:f73cd13b986ba4a4edf05b4e9118b9270a9ab741cce4fac41ff4ad8ed1eb1a1c |
| System | 14 |
| File | 14_graphics/0x44fa8b_FontSelect.md |
| Status | written |
| Build order | 0 |
| Tracker | 1768 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; slot:u32@[ebp+8] (font slot; only bit 0 is used, 0 or 1) |
| Returns | none |
| Reads | 0x4a1030:i32 selected font slot (-1 none); 0x57e174+0x190*slot:i32 slot cell width; 0x57e178+0x190*slot:i32 slot cell height; 0x57e17c+0x190*slot slot widths (its address is taken); 0x57e2fc+0x190*slot:i32 slot line height; 0x57e300+0x190*slot:ptr slot picture |
| Writes | 0x4a1030:i32 selected font slot; 0x4a1034:i32 selected font cell width; 0x4a1038:i32 selected font cell height; 0x57e168:ptr selected font widths; 0x57e16c:i32 selected font line height; 0x57e170:ptr selected font picture |
| Random | none |
| Calls | none |
| Called by | 0x4247b3 StatsBarProductionDraw; 0x43029d; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x43be88 SpriteSetGlobalAndFontsLoad; 0x43cb4e StartupIntroductionAndSettingsFileLoad; 0x44a0a7 SettlementViewBuildingDraw; 0x44faf7 TextDraw; 0x4536db VideoCaptionDraw; 0x453d2e VideoMovieOpen |
| Data | fonts.json#bitmap_fonts.selections |
| Tests |  |

## What it does

Makes font slot (argument and 1) the selected font for the text routines by copying its cell width, cell height, line height and picture and the address of its widths into the selected-font cells; nothing is done when that slot is already selected.

## How it is used

The text drawer 0x44faf7 selects slot 0 when no font is selected (0x4a1030 is -1); the other callers select font 0 and put the screen font 0x4dd8fc back after (UI U10.1 .257878).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44fa8b-0x44fa8c
u32 slot = argument 1 & 1     # font 0 or 1                      ; 0x44fa8e-0x44fa91
if slot != u32[0x4a1030] selected_font_slot     # else nothing is done ; 0x44fa94-0x44fa9a
    u32[0x4a1034] font_cell_width = u32[0x57e174 + slot * 0x190]     # slot * 0x32 * 8 ; 0x44fa9c-0x44faa6
    u32[0x4a1038] font_cell_height = u32[0x57e178 + slot * 0x190] ; 0x44faac-0x44fab6
    u32[0x57e168] font_widths = 0x57e17c + slot * 0x190     # the address of the slot's 96 widths ; 0x44fabc-0x44fac8
    u32[0x57e16c] font_line_height = u32[0x57e2fc + slot * 0x190] ; 0x44face-0x44fad8
    u32[0x57e170] font_picture = u32[0x57e300 + slot * 0x190]    ; 0x44fade-0x44fae8
    u32[0x4a1030] selected_font_slot = slot                      ; 0x44faee
end
frame pop ebp; ret 4                                             ; 0x44faf3-0x44faf4
```
