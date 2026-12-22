# 0x44572c ReceiveUnitDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44572c |
| Name | ReceiveUnitDisband |
| Range | 0x44572c-0x44575c 48 sha256:b9455ae6614888ecf2940c10764744224b26c5ea696bdc2b5b65b43633fce17c |
| System | 8 |
| File | 08_units_movement/0x44572c_ReceiveUnitDisband.md |
| Status | written |
| Build order | 8 |
| Tracker | 1501;113 |
| Rules | U6 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 20 record) |
| Returns | none (eax is left as 0x4227a4 or 0x44540c left it) |
| Reads | 0x4802cb:text DEBUG.TXT line 'NULL army in NetDisbandUnit'; command + 0x12 (i16 unit number, sign-extended) |
| Writes | the unit and its territory through 0x4227a4; DEBUG.TXT through 0x4454cd and 0x44540c |
| Random | none |
| Calls | 0x4454cd UnitFindByNumber; 0x44540c CommandFailureDebugLineWrite; 0x4227a4 UnitDisband |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 20, disband a unit (spec U6, command table .176709): it finds the unit by its number (0x4454cd) and disbands it with UnitDisband 0x4227a4. With no such unit it writes 'NULL army in NetDisbandUnit' with the command's fields to DEBUG.TXT (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 20); the sender 0x44575c sends the command and disbands the unit on its own machine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44572c-0x44572f
ptr command = argument 1     # command 20 record                 ; 0x445730
i32 unit_number = sx16(i16[command + 0x12])     # sign-extended, unlike 0x446356 and 0x4463b1 ; 0x445733-0x445737
ptr unit = call 0x4454cd(unit_number)     # unit record with this number; 0 (and a DEBUG.TXT line) when none has it ; 0x44573a-0x44573b
if unit == 0                                                     ; 0x445740-0x445742
    call 0x44540c(0x4802cb, command)     # DEBUG.TXT line 'NULL army in NetDisbandUnit' with the command's fields ; 0x445744-0x44574a
    return     # jumps to the frame exit                         ; 0x44574f
else
    call 0x4227a4(unit)     # disbands the unit on this machine  ; 0x445751-0x445752
end
frame pop ebx; pop ebp; ret 4                                    ; 0x445757-0x445759
```
