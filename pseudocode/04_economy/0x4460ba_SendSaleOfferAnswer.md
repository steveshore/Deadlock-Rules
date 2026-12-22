# 0x4460ba SendSaleOfferAnswer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4460ba |
| Name | SendSaleOfferAnswer |
| Range | 0x4460ba-0x4460d7 29 sha256:5de63597fd57f985bbbc135b5500b2d99dcd664b9111862d769cf51e1e5e5ee7 |
| System | 4 |
| File | 04_economy/0x4460ba_SendSaleOfferAnswer.md |
| Status | written |
| Build order | 22 |
| Tracker | 1534 |
| Rules | R7; Diplomacy |
| Arguments | stdcall ret 0xc; answer:i32@[ebp+8] (1 declined, 2 accepted, 3 offer withdrawn, 4 sale completed); seller:i32@[ebp+0xc] (player number whose answer cell is set); other:i32@[ebp+0x10] (player number of the other side, sent but not used by the receiver 0x4460a1) |
| Returns | none (eax is left as 0x446945 left it) |
| Reads | 0x4dd920:u32 local player |
| Writes | none |
| Random | none |
| Calls | 0x446945 SendCommand |
| Called by | 0x4460d7 ReceiveSaleOffer; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Sends command 39 from the local player with the answer, the seller's number and the other player's number (spec R7). The receiver 0x4460a1 stores the answer in the seller's answer cell (0x57e9a0 + 4 x seller).

## How it is used

Called by the buyer's offer box 0x45541a (2 accept, 1 decline, with the seller and the local player), by the seller's waiting box 0x4551f4 (3 withdraw, 4 completed, with the local player and the buyer), and by 0x4460d7 on the host for a computer buyer (1, declined).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4460ba-0x4460bb
SendCommand 0x446945(u32[0x4dd920], 0x27, argument 1, argument 2, argument 3)     # sends command 39 from the local player: answer, seller, other player ; 0x4460bd-0x4460ce
frame pop ebp; ret 0xc                                           ; 0x4460d3-0x4460d4
```
