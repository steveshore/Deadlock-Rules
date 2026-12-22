# 0x423a76 StrengthOfNewUnitOfType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423a76 |
| Name | StrengthOfNewUnitOfType |
| Range | 0x423a76-0x423aa7 49 sha256:ff5e5b383bbb5704b26155bcf15f3a2a70ad9e3217b33d31cc2a659ea3d9ac61 |
| System | 9 |
| File | 09_battles/0x423a76_StrengthOfNewUnitOfType.md |
| Status | written |
| Build order | 4 |
| Tracker | 788 |
| Rules | F11.1 |
| Arguments | stdcall ret 8; owner:u8@[ebp+8] (player number); unit_type:u8@[ebp+0xc] (unit type) |
| Returns | i32@eax the strength of a new unit of that type for that player, as StrengthOfMapUnit 0x4239ff gives it |
| Reads | none |
| Writes | local 0x5c-byte map unit record on the stack: all set to 0, then + 0x6 (u8 unit type), + 0x8 (u8 owner) |
| Random | none |
| Calls | 0x45f34c; 0x4239ff StrengthOfMapUnit |
| Called by | 0x413bae ComputerPlayerExtraDefensesPlace; 0x41d20c ComputerTaskForceStrength; 0x41d281 ComputerTaskForceStrengthWithoutShips; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x41f603; 0x420190 ComputerPlayerSeenBuildingsCount; 0x420567 ComputerPlayerSeenColonistStrengthsCount; 0x427a34 SkirineenMercenaryPrice; 0x4305c6 |
| Data | none |
| Tests |  |

## What it does

Gives the strength of a new unit of a type for a player (spec F11.1 .441671): a 0x5c-byte map unit record on the stack is set to 0 (no experience, no damage, battle order 0 Attack Normal), takes the type and the owner, and is passed to StrengthOfMapUnit 0x4239ff.

## How it is used

The computer players' strength sums (F33.8, F33.15) use it for units they do not have yet: wanted task force types, fortification strength (fortification unit type = building type - 9), threat and defense strengths.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x5c     # room for a 0x5c-byte map unit record on the stack ; 0x423a76-0x423a79
ptr map_unit = address of local_0x5c     # the stack record, laid out as a unit record on the world map ; 0x423a80
call 0x45f34c(map_unit, 0, 0x5c)     # memset (cdecl): the whole record to 0, so experience 0 and battle order 0 (Attack Normal) ; 0x423a7c-0x423a7e, 0x423a83-0x423a89
u8 unit_type = u8 argument 2                                     ; 0x423a8c
u8[map_unit + 0x6] = unit_type     # unit type                   ; 0x423a8f
u8 owner = u8 argument 1                                         ; 0x423a92
u8[map_unit + 0x8] = owner     # owner: player number            ; 0x423a95
map_unit = address of local_0x5c                                 ; 0x423a98
i32 strength = StrengthOfMapUnit 0x4239ff(map_unit)     # returned as it is, in eax ; 0x423a9b-0x423a9c
return strength                                                  ; 0x423aa4
frame mov esp, ebp; pop ebp; ret 8     # returns strength        ; 0x423aa1-0x423aa4
```
