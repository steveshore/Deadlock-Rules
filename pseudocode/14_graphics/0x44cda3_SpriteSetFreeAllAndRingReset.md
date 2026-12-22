# 0x44cda3 SpriteSetFreeAllAndRingReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44cda3 |
| Name | SpriteSetFreeAllAndRingReset |
| Range | 0x44cda3-0x44cdb9 22 sha256:15f4dd535246563d27661e8e50f25f5d85932c80918ec8a13bea1c4750239e10 |
| System | 14 |
| File | 14_graphics/0x44cda3_SpriteSetFreeAllAndRingReset.md |
| Status | written |
| Build order | 6 |
| Tracker | 1698 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none (eax 0) |
| Reads | none |
| Writes | 0x497774:u32 sprite set ring next index to write (set 0); 0x497770:u32 sprite set ring oldest index (set 0) |
| Random | none |
| Calls | 0x44ce34 SpriteSetGlobalAndPhaseSetsFree |
| Called by | 0x43be88 SpriteSetGlobalAndFontsLoad |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

Frees every phase sprite set and the global sprite set (0x44ce34), then sets both indexes of the sprite set ring 0x5780c8 to 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44cda3-0x44cda4
SpriteSetGlobalAndPhaseSetsFree 0x44ce34()                       ; 0x44cda6
u32 zero = 0                                                     ; 0x44cdab
u32[0x497774] = zero     # sprite set ring next index to write   ; 0x44cdad
u32[0x497770] = zero     # sprite set ring oldest index          ; 0x44cdb2
frame pop ebp; ret                                               ; 0x44cdb7-0x44cdb8
```
