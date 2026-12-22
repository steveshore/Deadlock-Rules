# 0x451cfc SpriteFacingOfStepMask
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451cfc |
| Name | SpriteFacingOfStepMask |
| Range | 0x451cfc-0x451d7e 130 sha256:4823c86af342b2c36280207a612cf773d1f5a16e13510ffa4f4b65496c4aed3b |
| System | 14 |
| File | 14_graphics/0x451cfc_SpriteFacingOfStepMask.md |
| Status | written |
| Build order | 0 |
| Tracker | 1807 |
| Rules | UI U9.3; W4 |
| Arguments | stdcall ret 4; mask:u32@[ebp+8] (road-link or step mask, bits 1, 2, 4, 8) |
| Returns | i32@eax the facing 0 to 7 (mask 1 gives 0, 3 gives 1, 2 gives 2, 6 gives 3, 4 gives 4, 12 gives 5, 8 gives 6, 9 gives 7), or -1 for any other mask |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x451f44 SettlementRoadTrafficSpritePlace; 0x4521dc BattleViewWarriorSpritePlace; 0x45232f SoundEffectBattleUnitFire |
| Data | none |
| Tests |  |

## What it does

Turns a road-link or step mask into one of the eight sprite facings: 1 gives 0, 3 gives 1, 2 gives 2, 6 gives 3, 4 gives 4, 12 gives 5, 8 gives 6, 9 gives 7; every other mask (0, 5, 7, 10, 11 and anything above 12, compared unsigned) gives -1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x451cfc-0x451cfd
u32 mask = argument 1                                            ; 0x451cff
if mask > 12 (unsigned)                                          ; 0x451d02-0x451d05
    return -1     # jumps to 0x451d77                             ; 0x451d77
end
switch mask (jump table 0x451d0e)                                ; 0x451d07
# table 0x451d0e, 52 bytes (jump)
    case 1: return 0                                             ; 0x451d42-0x451d44
    case 3: return 1                                             ; 0x451d46-0x451d4b
    case 2: return 2                                             ; 0x451d4d-0x451d52
    case 6: return 3                                             ; 0x451d54-0x451d59
    case 4: return 4                                             ; 0x451d5b-0x451d60
    case 12: return 5                                            ; 0x451d62-0x451d67
    case 8: return 6                                             ; 0x451d69-0x451d6e
    case 9: return 7                                             ; 0x451d70-0x451d75
    cases 0, 5, 7, 10, 11: return -1                             ; 0x451d77
end
frame pop ebp; ret 4     # returns the facing in eax              ; 0x451d7a-0x451d7b
```
