# 0x4460d7 ReceiveSaleOffer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4460d7 |
| Name | ReceiveSaleOffer |
| Range | 0x4460d7-0x4461a4 205 sha256:d0534bbb921cfe146c352e70c982b2dabcdbd1ac07ecb802ffbeb82f3e78c208 |
| System | 4 |
| File | 04_economy/0x4460d7_ReceiveSaleOffer.md |
| Status | written |
| Build order | 22 |
| Tracker | 1535;128 |
| Rules | R7 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 38 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | command + 0x12 (u16 source territory number << 8 \| target territory number); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x20, 0x6ce bytes each); 0x4dd920:u32 local player; 0x57e9a0:i32 seller answer cells (one per player); 0x4a1a10:u32 pointer to 'Sale Completed.'; 0x4a1a14:u32 pointer to 'You have made the purchase!'; 0x4a1a18:u32 pointer to 'Offer Withdrawn.'; 0x4a1a1c:u32 pointer to 'The other player has withdrawn their offer.'; 0x47fab8:u32 host player; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more is a computer player); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5; 0x45a5fc MessageBoxShow; 0x4460ba SendSaleOfferAnswer |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 38, an offer to sell (spec R7): when the local player owns the target territory it opens the buyer's offer box (dialog 10400, procedure 0x45541a, parameter the command record) and, once it has closed, shows 'Offer Withdrawn.' when the seller's answer cell is 3 or 'Sale Completed.' when it is 4. Otherwise, on the host machine, a computer buyer (player type 3 or more) declines at once with command 39 answer 1 (0x4460ba).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4460d7-0x4460da
ptr command = argument 1     # command 38 record ; 0x4460db
i32 seller = sx8(i8[0x4f243e + (zx16(u16[command + 0x12]) >> 8) * 0x6ce])     # owner of the source territory (high byte) ; 0x4460de-0x4460eb
i32 buyer = sx8(i8[0x4f243e + (u16[command + 0x12] & 0xff) * 0x6ce])     # owner of the target territory (low byte) ; 0x4460f3-0x446102
if buyer == i32[0x4dd920]     # the local player is the buyer ; 0x44610a-0x446110
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x28a0, u32[0x4dd8c4], 0x45541a, command)     # the buyer's offer box, dialog 10400; returns when it closes ; 0x446112-0x446129
    i32 answer = i32[0x57e9a0 + seller * 4]     # the seller's answer cell ; 0x44612e
    # the code places the answer 4 block before the answer 3 block
    if answer == 3     # sub 3 gives 0 ; 0x446135-0x446138
        MessageBoxShow 0x45a5fc(u32[0x4a1a18], u32[0x4a1a1c], 4, 0, 0x481bec)     # message box 'Offer Withdrawn.' ; 0x446159-0x446173
    else if answer == 4     # then dec gives 0 ; 0x44613a-0x44613b
        MessageBoxShow 0x45a5fc(u32[0x4a1a10], u32[0x4a1a14], 4, 0, 0x481bec)     # message box 'Sale Completed.' ; 0x44613d-0x446157
    end
else if i32[0x47fab8] == i32[0x4dd920] and sx8(i8[0x4ed50d + buyer * 0x25e]) >= 3 (signed)     # this machine is the host and the buyer is a computer player ; 0x446175-0x446194
    SendSaleOfferAnswer 0x4460ba(1, seller, buyer)     # answer 1: declined ; 0x446196-0x44619a
end
frame pop ebx; pop ebp; ret 4                                    ; 0x44619f-0x4461a1
```
