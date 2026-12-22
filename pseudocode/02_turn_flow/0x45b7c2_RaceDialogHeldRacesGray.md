# 0x45b7c2 RaceDialogHeldRacesGray
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b7c2 |
| Name | RaceDialogHeldRacesGray |
| Range | 0x45b7c2-0x45b834 114 sha256:43b0c45a3aeb08043cc51d962daa6706ea3d5f6ed936a0fa06e2f648b5977e7f |
| System | 2 |
| File | 02_turn_flow/0x45b7c2_RaceDialogHeldRacesGray.md |
| Status | written |
| Build order | 0 |
| Tracker | 1984 |
| Rules | T4 |
| Arguments | none |
| Returns | none |
| Reads | 0x57f2f0:u32 Select Your Race dialog window handle (set by 0x45ba81, never cleared); 0x47fb48:i32 player count; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) |
| Writes | none |
| Random | none |
| Calls | 0x465a61; 0x4659ad |
| Called by | 0x45b8cb RaceDialogPickerAdvance; 0x45ba81 RaceDialogInitialize |
| Data | dialogs.json |
| Tests |  |

## What it does

When the Select Your Race dialog handle is set, enables the seven race buttons (controls 10 to 16, races 0 to 6) and then grays the button 10 + race of every slot below the player count whose race is not -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45b7c2-0x45b7c5
if u32[0x57f2f0] race_dialog != 0     # the Select Your Race dialog is open ; 0x45b7c6-0x45b7cd
    i32 control = 10     # race buttons 10 to 16, one per race 0 to 6 ; 0x45b7cf
    while control <= 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45b7e9-0x45b7ec
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(race_dialog, control), 1)     # enable the race button ; 0x45b7d4-0x45b7e3
        control = control + 1                                    ; 0x45b7e8
    end
    i32 slot = 0                                                 ; 0x45b7ee
    while slot < i32[0x47fb48] player_count (signed)     # tested before each pass: the jump goes to the test ; 0x45b7f0, 0x45b829-0x45b82f
        i32 race = sx8(i8[0x4ed50e + slot * 0x25e])     # player record + 2: race (0 to 6, -1 none yet) ; 0x45b7f2-0x45b7f8
        if race + 1 != 0     # the slot holds a race ; 0x45b800-0x45b801
            race = sx8(i8[0x4ed50e + slot * 0x25e])     # read again ; 0x45b805-0x45b80b
            EnableWindow 0x4659ad(GetDlgItem 0x465a61(race_dialog, race + 10), 0)     # gray that race's button ; 0x45b803, 0x45b813-0x45b823
        end
        slot = slot + 1                                          ; 0x45b828
    end
end
frame pop ebx; pop ebp; ret                                      ; 0x45b831-0x45b833
```
