# 0x445a07 ReceivePutIdleColonistsToWork
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445a07 |
| Name | ReceivePutIdleColonistsToWork |
| Range | 0x445a07-0x445a88 129 sha256:88a54b39dcebf0a269be298e8c2b773bffc1a862f700d3259aa66e6c4c4dce3b |
| System | 6 |
| File | 06_buildings/0x445a07_ReceivePutIdleColonistsToWork.md |
| Status | written |
| Build order | 3 |
| Tracker | 1511;123 |
| Rules | B13 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 31 record) |
| Returns | none (eax is left as 0x42879b left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); command + 0x12 (u16 territory number), + 0x14 (u16 building identifier, 0xffff for none), + 0x16 (u16: bits 0-7 count, 0xff for all; bit 14 fill passes; bit 15 marked pass) |
| Writes | none (0x42879b writes through its callees) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x42879b IdleColonistsPutToWork |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 31, putting idle colonists to work (spec B13): it finds the building by its identifier (0x445487) unless the identifier is 0xffff, takes the territory record of the territory number, unpacks the count (low byte, 0xff meaning -1, all) and the two pass switches (bits 0x4000 and 0x8000), and runs 0x42879b with them. A building identifier that no building has gives a DEBUG.TXT line and then runs as if no building were chosen.

## How it is used

Its only caller is the command receiver 0x44717a (command 31). The command is sent by 0x445a88.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445a07-0x445a0c
ptr command = argument 1     # command 31 record                 ; 0x445a0d
ptr building = 0     # no building chosen                        ; 0x445a10
u32 building_identifier = zx16(u16[command + 0x14])              ; 0x445a12
if (building_identifier & 0xffff) != 0xffff     # 0xffff: no building chosen ; 0x445a16-0x445a24
    building = call 0x445487(building_identifier)     # building record with this identifier; 0 (and a DEBUG.TXT line) when none has it ; 0x445a26-0x445a2c
end
ptr territory = 0x4f241e + zx16(u16[command + 0x12]) * 0x6ce     # territory records of 0x6ce bytes; signed multiply, low 32 bits ; 0x445a2e-0x445a38
u32 packed = zx16(u16[command + 0x16])     # bits 0-7 count, bit 14 fill passes, bit 15 marked pass ; 0x445a3e
u32 fill_passes = 1                                              ; 0x445a42
if (packed & 0x4000) == 0, fill_passes = 0     # tests bit 6 of the high byte ; 0x445a47-0x445a4c
u32 marked_pass = 1                                              ; 0x445a4d
if (packed & 0x8000) == 0, marked_pass = 0     # tests bit 7 of the high byte ; 0x445a52-0x445a57
i32 count = packed & 0xff                                        ; 0x445a58-0x445a5a
if count == 0xff                                                 ; 0x445a60-0x445a66
    count = -1     # 0xff means all idle colonists               ; 0x445a68-0x445a6b
else
    count = packed & 0xff     # the same value again, 0 to 254   ; 0x445a6d-0x445a6f
end
IdleColonistsPutToWork 0x42879b(territory, count, building, fill_passes, marked_pass) ; 0x445a75-0x445a7c
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x445a81-0x445a85
```
