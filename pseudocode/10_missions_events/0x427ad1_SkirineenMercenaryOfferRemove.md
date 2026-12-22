# 0x427ad1 SkirineenMercenaryOfferRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427ad1 |
| Name | SkirineenMercenaryOfferRemove |
| Range | 0x427ad1-0x427b12 65 sha256:52ece6d06850dc1bb848a157534ba1846b8a8b511151186a86059365c4f9f8a0 |
| System | 10 |
| File | 10_missions_events/0x427ad1_SkirineenMercenaryOfferRemove.md |
| Status | written |
| Build order | 0 |
| Tracker | 890 |
| Rules |  + F14.1 |
| Arguments | stdcall ret 4; offer:i32@[ebp+8] (place of the bought mercenary in the open offer list, from 0) |
| Returns | none (eax holds what 0x45f2dc left) |
| Reads | 0x4bf890:u32 open mercenary offer list (8-byte entries, room for 16); 0x4bf910:i32 open mercenary offer count |
| Writes | 0x4bf890:u32 open mercenary offer list (each entry from the offer on moves down one place); 0x4bf910:i32 open mercenary offer count (down by 1) |
| Random | none |
| Calls | 0x45f2dc |
| Called by | 0x427d5b SkirineenMercenaryDialogCommand |
| Data | none |
| Tests |  |

## What it does

Removes a bought mercenary from the open mercenary offer list (spec F14.1): each 8-byte entry after it is copied down one place (0x45f2dc memcpy) and the offer count goes down by 1.

## How it is used

Called by the mercenary dialog's Buy command 0x427d5b after the landing territory is chosen and the purchase is sent (0x44628f).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x427ad1-0x427ad5
ptr offers = 0x4bf890     # open mercenary offer list: 8-byte entries, at most 16 ; 0x427ad6
i32 index = argument 1     # the offer bought                    ; 0x427adb
while index < i32[0x4bf910] (signed)     # offer count; the jump at 0x427ade goes to the test first ; 0x427ade, 0x427afe-0x427b04
{
    call 0x45f2dc(offers + index * 8, offers + 8 + index * 8, 8)     # memcpy (destination, source, 8 bytes): the next offer moves down one place; cdecl ; 0x427ae0-0x427afa
    index = index + 1                                            ; 0x427afd
}
i32[0x4bf910] = i32[0x4bf910] - 1     # one offer fewer          ; 0x427b06
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x427b0c-0x427b0f
```
