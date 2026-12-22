# 0x445fd6 ReceiveResourceSale
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445fd6 |
| Name | ReceiveResourceSale |
| Range | 0x445fd6-0x44604e 120 sha256:80a74ba4878fe20adfdf9c578c49a8c28c88fbabf02c777d30e7801ab8a572fa |
| System | 4 |
| File | 04_economy/0x445fd6_ReceiveResourceSale.md |
| Status | written |
| Build order | 21 |
| Tracker | 1531;130 |
| Rules | R7 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 40 record) |
| Returns | none (eax is left as the sale's result plus 1, or as 0x44540c left it) |
| Reads | command + 0x12 (u16 source territory number << 8 \| destination territory number), + 0x14 (u16 amount), + 0x16 (u16 resource << 8 \| price per unit); 0x4f241e territory records of 0x6ce bytes (the address is used as a number to form the record addresses, not read here) |
| Writes | none (0x443c1e writes) |
| Random | none |
| Calls | 0x443c1e ResourceSaleBetweenColonies; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 40, a completed sale between colonies (spec R7): it turns the two territory numbers into territory records and runs the sale 0x443c1e with the resource, amount and price from the record. A result of -1 would write 'Error in Net Transfer Materials.' to DEBUG.TXT (0x44540c), but the sale returns only 0 or 1, so that never happens.

## How it is used

Its only caller is the command receiver 0x44717a (command 40). The command is sent by 0x44604e.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x445fd6-0x445fde
ptr command = argument 1     # command 40 record ; 0x445fdf
ptr source = 0x4f241e + (zx16(u16[command + 0x12]) >> 8) * 0x6ce     # high byte: source territory number; territory records of 0x6ce bytes ; 0x445fe2-0x445fef
ptr destination = 0x4f241e + (u16[command + 0x12] & 0xff) * 0x6ce     # low byte: destination territory number ; 0x445ff5-0x446004
i32 amount = zx16(u16[command + 0x14])                           ; 0x44600a-0x44600e
i32 resource = zx16(u16[command + 0x16]) >> 8     # high byte ; 0x446011-0x446018
i32 price = u16[command + 0x16] & 0xff     # low byte: price per unit ; 0x44601b-0x446024
if ResourceSaleBetweenColonies 0x443c1e(source, destination, resource, amount, price) == -1     # inc gives 0; the sale returns only 0 or 1, so this never holds ; 0x446027-0x446038
    call 0x44540c(0x48048e, command)     # DEBUG.TXT line 'Error in Net Transfer Materials.' ; 0x44603a-0x446040
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x446045-0x44604b
```
