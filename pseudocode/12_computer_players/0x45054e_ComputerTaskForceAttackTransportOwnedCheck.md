# 0x45054e ComputerTaskForceAttackTransportOwnedCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45054e |
| Name | ComputerTaskForceAttackTransportOwnedCheck |
| Range | 0x45054e-0x450583 53 sha256:bd06f8bd8366560781eabea8992f5bc9f1b08f3a5b77d52cb5509d177a20d52e |
| System | 12 |
| File | 12_computer_players/0x45054e_ComputerTaskForceAttackTransportOwnedCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 1784 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax 1 when the player owns a Sea Transport (class 4) anywhere, else 0 |
| Reads | 0x56545e:unit record 0 (the address is used as a number; 560 records of 0x5c bytes); 0x571d9e:end of the unit records (the address is used as a number); unit + 7 (i8 class), + 8 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x450a29 ComputerTaskForceAttackFallbackDestinationSet |
| Data | none |
| Tests | T3-0x45054e-01 |

## What it does

Tells whether the player owns any Sea Transport: the first of the 560 unit records with class 4 and that owner gives 1, none gives 0 (free records are cleared, so their class is 0).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45054e-0x45054f
i32 player = argument 1     # player number                      ; 0x450551
ptr unit = 0x56545e     # unit record 0                          ; 0x450554
while unit < 0x571d9e (unsigned)     # the end of the 560 unit records of 0x5c bytes; tested first (jmp at 0x450559) ; 0x450559, 0x450576-0x45057b
{
    if sx8(i8[unit + 7]) == 4 and sx8(i8[unit + 8]) == player     # class 4 Sea Transport, owned by the player ; 0x45055b-0x45056a
        return 1                                                 ; 0x45056c-0x450571
    end
    unit = unit + 0x5c                                           ; 0x450573
}
return 0                                                         ; 0x45057d
frame pop ebp; ret 4                                             ; 0x45057f-0x450580
```
