# 0x457fdd StatisticsDialogRaceBoxesTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457fdd |
| Name | StatisticsDialogRaceBoxesTick |
| Range | 0x457fdd-0x45803b 94 sha256:d5c2875f0c87191ef3a7306582b437e959c5edd2349b7a3422405cdedaa05f0b |
| System | 13 |
| File | 13_interface/0x457fdd_StatisticsDialogRaceBoxesTick.md |
| Status | written |
| Build order | 1 |
| Tracker | 1935 |
| Rules | UI U7 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Statistics, template 13400) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af04c:u32 Statistics race filter (bit n = race n) |
| Writes | none |
| Random | none |
| Calls | 0x45cebe ColonyOfRaceFind; 0x4659e3; 0x465a61; 0x4659ad |
| Called by | 0x45845d StatisticsDialogInitialize; 0x45858f StatisticsDialogCommand |
| Data | dialogs.json#dialogs.13400 |
| Tests |  |

## What it does

For races 0 to 7 of the Statistics dialog (13400), disables box 10 + race when that race has no colony in the game (0x45cebe gives -1), and otherwise ticks or clears the box from bit race of the race filter 0x4af04c.

## How it is used

Called by the dialog's initialization (0x45845d) and again by the command routine (0x45858f, at 0x458634) after a race box flips its filter bit, before the tree is rebuilt (0x45803b).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x457fdd-0x457fe1
ptr dialog = argument 1                                          ; 0x457fe2
i32 race = 0     # 0 to 7: check boxes 10 to 17                  ; 0x457fe5
while race < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x458030-0x458033
    i32 colony = ColonyOfRaceFind 0x45cebe(race)     # the first used player slot of that race, or -1 ; 0x457fe7-0x457fe8
    if colony != -1     # tested as colony + 1 != 0              ; 0x457fed-0x457fee
        if ((1 << race) & u32[0x4af04c] race_filter) != 0        ; 0x457ff0-0x457fff
            CheckDlgButton 0x4659e3(dialog, race + 10, 1)     # ticks the box ; 0x458001-0x45800d
        else
            CheckDlgButton 0x4659e3(dialog, race + 10, 0)     # clears the box ; 0x45800f-0x45801b
        end
    else
        ptr box = GetDlgItem 0x465a61(dialog, race + 10)         ; 0x45801f-0x458024
        EnableWindow 0x4659ad(box, 0)     # grays the box; its tick is not changed. The template has no control 17, so box is 0 for race 7 ; 0x45801d, 0x458029-0x45802a
    end
    race = race + 1                                              ; 0x45802f
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x458035-0x458038
```
