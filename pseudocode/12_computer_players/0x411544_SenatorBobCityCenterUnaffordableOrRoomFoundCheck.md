# 0x411544 SenatorBobCityCenterUnaffordableOrRoomFoundCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411544 |
| Name | SenatorBobCityCenterUnaffordableOrRoomFoundCheck |
| Range | 0x411544-0x4115ba 118 sha256:53cadd6e2ce8f9a4147fa7385c6727d4a26b04b061d387daf42f52f51ccd9cf6 |
| System | 12 |
| File | 12_computer_players/0x411544_SenatorBobCityCenterUnaffordableOrRoomFoundCheck.md |
| Status | written |
| Build order | 3 |
| Tracker | 457 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring, 0x4b4d60 at the call site) |
| Returns | i32@eax 1 when the colony cannot pay for a City Center now, or when one of its territories has a square for a City Center; 0 when it can pay but no territory has room |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: the player record passed on); list entry + 0 (ptr territory), + 4 (ptr next entry); the 13-number price record at ebp-0x34 filled by PriceOfBuildingType 0x4295cd |
| Writes | the local price record at ebp-0x34 (through PriceOfBuildingType 0x4295cd) |
| Random | none |
| Calls | 0x4295cd PriceOfBuildingType; 0x4437dc BuildingOrUnitPaymentCheck; 0x428eba AutomaticBuildingSiteFind |
| Called by | 0x411652 SenatorBobTurn |
| Data | none |
| Tests |  |

## What it does

Senator Bob's war decision step 3 (spec F33.16 .349131): fills the price of a City Center (building type 33, terrain 1) for the player and returns 1 at once when the credits and technology check 0x4437dc gives non-zero; otherwise walks the colony's territory list ring from its first entry and returns 1 at the first territory where AutomaticBuildingSiteFind 0x428eba finds a square for a City Center, or 0 when none has one.

## How it is used

Senator Bob's turn 0x411652 (at 0x4116b1, with 0x4b4d60) declares war on the pick of 0x411459 only when this returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x411544-0x41154c
ptr entry = argument 2     # list: the colony's territory list 0x4b4d60, a ring of 10-byte entries (territory, next entry, 16-bit value) ; 0x41154d
i32 player_number = argument 1                                   ; 0x411550
ptr first_entry = entry                                          ; 0x411553
# price: 13 32-bit numbers at [ebp - 0x34]
PriceOfBuildingType 0x4295cd(0x4ed50c + player_number * 0x25e, 33, 1, address of price)     # 0x4ed50c player records, 0x25e bytes each (signed multiply, lower 32 bits kept); building type 33 City Center; terrain 1 (never read) ; 0x411555-0x41156a
u32 payment_bits = BuildingOrUnitPaymentCheck 0x4437dc(0x4ed50c + player_number * 0x25e, 0, address of price)     # 0 when payable ; 0x41156f-0x411582
if payment_bits != 0     # the colony cannot pay for a City Center now (credits short or technology not known) ; 0x411587-0x411589
    return 1                                                     ; 0x4115a8, 0x4115ad
end
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x4115a2-0x4115a4
    ptr territory = u32[entry + 0x0]                             ; 0x41158b
    i32 square = AutomaticBuildingSiteFind 0x428eba(territory, 33)     # -1 when no square can take a City Center ; 0x41158d-0x411590
    if square + 1 != 0     # a square was found ; 0x411595-0x411596
        return 1                                                 ; 0x411598, 0x41159d
    end
    entry = u32[entry + 0x4]     # next entry ; 0x41159f
end
return 0     # every territory was tried and none has room for a City Center ; 0x4115a6, 0x4115af
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8   ; 0x4115b1-0x4115b7
```
