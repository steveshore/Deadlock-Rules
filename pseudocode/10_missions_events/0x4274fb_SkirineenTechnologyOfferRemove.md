# 0x4274fb SkirineenTechnologyOfferRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4274fb |
| Name | SkirineenTechnologyOfferRemove |
| Range | 0x4274fb-0x42753c 65 sha256:50bcde590c192332ce43728b8b2b8f5bed5bde8db7292ac4f8970c66bdbe637c |
| System | 10 |
| File | 10_missions_events/0x4274fb_SkirineenTechnologyOfferRemove.md |
| Status | written |
| Build order | 0 |
| Tracker | 879 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; offer:i32@[ebp+8] (place of the bought technology in the offer list, from 0) |
| Returns | none (eax holds what 0x45f2dc left) |
| Reads | 0x4bf7dc:u32 technology offer list (8-byte entries: technology, price; at most 16); 0x4bf85c:i32 technology offer count |
| Writes | 0x4bf7dc:u32 technology offer list (each entry from the offer on moves down one place); 0x4bf85c:i32 technology offer count (down by 1) |
| Random | none |
| Calls | 0x45f2dc |
| Called by | 0x427824 SkirineenTechnologyDialogCommand |
| Data | none |
| Tests |  |

## What it does

Removes a bought technology from the Skirineen technology offer list (spec .425031): each 8-byte entry after it is copied down one place (0x45f2dc memcpy) and the offer count goes down by 1.

## How it is used

Called by the technology dialog's Buy command 0x427824 after the purchase command 43 is sent and the dialog is closed.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4274fb-0x4274ff
ptr offers = 0x4bf7dc     # technology offer list: 8-byte entries (technology, price), at most 16 ; 0x427500
i32 index = argument 1     # the offer bought                    ; 0x427505
while index < i32[0x4bf85c] (signed)     # offer count; the jump at 0x427508 goes to the test first ; 0x427508, 0x427528-0x42752e
{
    call 0x45f2dc(offers + index * 8, offers + 8 + index * 8, 8)     # memcpy (destination, source, 8 bytes): the next offer moves down one place; cdecl ; 0x42750a-0x427524
    index = index + 1                                            ; 0x427527
}
i32[0x4bf85c] = i32[0x4bf85c] - 1     # one offer fewer          ; 0x427530
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x427536-0x427539
```
