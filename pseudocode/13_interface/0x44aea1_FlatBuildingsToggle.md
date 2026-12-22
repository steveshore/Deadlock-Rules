# 0x44aea1 FlatBuildingsToggle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44aea1 |
| Name | FlatBuildingsToggle |
| Range | 0x44aea1-0x44aed7 54 sha256:9ce75696cb3540889c2a2103e338a6ab66ea866f5f2ae49bd18278a717b16c31 |
| System | 13 |
| File | 13_interface/0x44aea1_FlatBuildingsToggle.md |
| Status | written |
| Build order | 10 |
| Tracker | 1648 |
| Rules | F37.1; UI U3.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x480b10:u32 Show Flat Buildings option |
| Writes | 0x480b10:u32 Show Flat Buildings option |
| Random | none |
| Calls | 0x44ac60 SettlementViewSpritesCreate; 0x425168 MapAreaRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Show Flat Buildings (F, command 412): in the settlement view flips 0x480b10, remakes the settlement sprites (0x44ac60) and redraws the map; in the battle view flips it and redraws without remaking the sprites; in the world view it does nothing.

## How it is used

Called only by the menu command switch 0x444b09 for command 412 at 0x445054.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44aea1-0x44aea2
if u32[0x47fa9c] == 1     # view: the settlement view           ; 0x44aea4-0x44aeab
    u32[0x480b10] = u32[0x480b10] ^ 1     # Show Flat Buildings option ; 0x44aead
    SettlementViewSpritesCreate 0x44ac60()     # remakes the colonist figure and road traffic sprites ; 0x44aeb4
    MapAreaRedraw 0x425168()                                     ; 0x44aeb9
    frame pop ebp; ret                                           ; 0x44aebe-0x44aebf
end
if u32[0x47fa9c] == 2     # the battle view                     ; 0x44aec0-0x44aec7
    u32[0x480b10] = u32[0x480b10] ^ 1                            ; 0x44aec9
    MapAreaRedraw 0x425168()                                     ; 0x44aed0
end
# the world view: nothing
frame pop ebp; ret                                               ; 0x44aed5-0x44aed6
```
