# 0x445a88 SendPutIdleColonistsToWork
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445a88 |
| Name | SendPutIdleColonistsToWork |
| Range | 0x445a88-0x445af8 112 sha256:a7431a13de3c55a7134f3e13bcfd4a5b7df4e85b8b8444f38105e2637ab3f6a8 |
| System | 6 |
| File | 06_buildings/0x445a88_SendPutIdleColonistsToWork.md |
| Status | written |
| Build order | 23 |
| Tracker | 1512 |
| Rules | B13; F33.16 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); count:i32@[ebp+0xc] (idle colonists to put to work, -1 for all); building:ptr@[ebp+0x10] (the building to staff, 0 for none); fill_passes:u32@[ebp+0x14] (not 0: pass 3, and pass 2 with marked_pass); marked_pass:u32@[ebp+0x18] (not 0 together with fill_passes: pass 2) |
| Returns | none (eax is left as 0x42879b left it) |
| Reads | territory + 0x1a (i16 territory number), + 0x20 (i8 owner); building + 0 (u16 building identifier) |
| Writes | none (0x42879b writes through its callees) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x42879b IdleColonistsPutToWork |
| Called by | 0x416b34 ComputerPlayerLastStaffingRun |
| Data | none |
| Tests |  |

## What it does

Sends command 31, putting idle colonists to work (spec B13), with the owner, the territory number, the building's identifier (-1, sent as 0xffff, for none) and one 16-bit value holding the low 8 bits of the count, bit 0x4000 when fill_passes is not 0 and bit 0x8000 when marked_pass is not 0 (0x446945, which sends only in a network game); then applies it on this machine with 0x42879b and the full count. Only the low 8 bits of the count travel, so a count of 255 or more would differ between this machine and the others (the only caller passes -1, which travels as 0xff and is read back as -1).

## How it is used

Its only caller is the computer players' last staffing 0x416b34, as (territory, -1, 0, 1, 1) for every territory the colony owns (F33.16).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445a88-0x445a8d
ptr building = argument 3     # the building to staff, 0 for none ; 0x445a8e
i32 count = argument 2     # idle colonists to put to work, -1 for all ; 0x445a91
ptr territory = argument 1     # territory record                ; 0x445a94
u32 packed = count & 0xff     # only the low 8 bits travel: -1 becomes 0xff ; 0x445a97-0x445a99
u32 flag = 0x4000                                                ; 0x445a9e
if argument 4 == 0, flag = 0     # adds 0xffffc000 ; 0x445aa3-0x445aa9
packed = packed | flag     # bit 14: fill passes                 ; 0x445aaf
flag = 0x8000                                                    ; 0x445ab1
if argument 5 == 0, flag = 0     # adds 0xffff8000 ; 0x445ab6-0x445abc
packed = packed | flag     # bit 15: marked pass                 ; 0x445ac2
if building != 0                                                 ; 0x445ac4-0x445ac6
    i32 building_identifier = zx16(u16[building])                ; 0x445ac8-0x445acb
else
    building_identifier = -1     # no building; travels as 0xffff ; 0x445acd
end
SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x1f, sx16(i16[territory + 0x1a]), building_identifier, packed)     # sends command 31: owner, territory number, building identifier, packed 16-bit value ; 0x445ad0-0x445ade
IdleColonistsPutToWork 0x42879b(territory, count, building, argument 4, argument 5)     # then applies it on this machine, with the full count ; 0x445ae3-0x445aec
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14               ; 0x445af1-0x445af5
```
