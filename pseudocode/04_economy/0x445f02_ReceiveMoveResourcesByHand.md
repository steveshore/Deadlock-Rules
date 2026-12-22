# 0x445f02 ReceiveMoveResourcesByHand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445f02 |
| Name | ReceiveMoveResourcesByHand |
| Range | 0x445f02-0x445f7b 121 sha256:4d1d7e0726e4d24c2019868a5cc46eefa9dd06b2df004bb800dd1aefb39d5d7d |
| System | 4 |
| File | 04_economy/0x445f02_ReceiveMoveResourcesByHand.md |
| Status | written |
| Build order | 4 |
| Tracker | 1529;127 |
| Rules | R6 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 37 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); command + 0x12 (u16: high byte source territory number, low byte destination territory number), + 0x14 (u16, low byte resource), + 0x16 (u16 amount) |
| Writes | none (0x443bb7 writes) |
| Random | none |
| Calls | 0x45f34c; 0x443bb7 MoveResourcesByHandApply; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Carries out command 37, moving resources by hand (spec R6): it builds an amounts array of 11 zeros with the command's amount at the command's resource and calls 0x443bb7(source, destination, amounts); when that refuses (-1) it logs 'Error in Net Transfer Materials.' with the command (0x44540c). The resource byte is not range-checked (0 to 255 index a 44-byte array on the stack).

## How it is used

Called by the command dispatcher 0x44717a for command 37 (0x447479).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x445f02-0x445f0a
ptr command = argument 1     # command 37 record                 ; 0x445f0b
i32 amounts[11] at [ebp - 0x2c]     # amounts of resources 0 to 10 ; 0x445f12
call 0x45f34c(address of amounts, 0, 0x2c)     # fill the 44 bytes with 0 (memset); cdecl ; 0x445f0e-0x445f10, 0x445f15-0x445f1b
ptr source = 0x4f241e + (zx16(u16[command + 0x12]) >> 8) * 0x6ce     # high byte: source territory number ; 0x445f1e-0x445f2b
ptr destination = 0x4f241e + (u16[command + 0x12] & 0xff) * 0x6ce     # low byte: destination territory number ; 0x445f31-0x445f40
i32 resource = sx16(u16[command + 0x14] & 0xff)     # low byte: resource, 0 to 255 ; 0x445f46-0x445f4a, 0x445f52
amounts[resource] = zx16(u16[command + 0x16])     # amount       ; 0x445f4e, 0x445f55
if MoveResourcesByHandApply 0x443bb7(source, destination, address of amounts) + 1 == 0     # refused (-1) ; 0x445f59-0x445f65
    call 0x44540c(0x48048e, command)     # log 'Error in Net Transfer Materials.' to DEBUG.TXT ; 0x445f67-0x445f6d
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x445f72-0x445f78
```
