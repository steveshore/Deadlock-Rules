# 0x445e95 SendColonyTaxLevel
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445e95 |
| Name | SendColonyTaxLevel |
| Range | 0x445e95-0x445eba 37 sha256:c9aba7b8cda0e983a39a2064d82f15f7da8a904d04c54b2c9f4b36b60b8ef2b6 |
| System | 12 |
| File | 12_computer_players/0x445e95_SendColonyTaxLevel.md |
| Status | written |
| Build order | 23 |
| Tracker | 1526 |
| Rules | F33.13 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); level:u32@[ebp+0xc] (colony-wide tax level 0 to 5) |
| Returns | none (eax is left as ColonyTaxLevelApply 0x435d3e left it) |
| Reads | none |
| Writes | none (ColonyTaxLevelApply 0x435d3e writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x435d3e ColonyTaxLevelApply |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x41956e LaborMinisterScore; 0x435d61 ColonyTaxLevelSetCommand; 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sets a colony-wide tax level (command 33): it sends the command with the player and the level through 0x446945 (which sends only in a network game), then applies it on this machine with ColonyTaxLevelApply 0x435d3e.

## How it is used

Called by the computer players (opening script runner 0x417800; 0x41956e, which sets light taxes every turn, F33 .308724) and by 0x435d61 and 0x45e517; the other machines apply it through ReceiveColonyTaxLevel 0x445e6d.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi               ; 0x445e95-0x445e99
u32 level = argument 2     # colony-wide tax level 0 to 5 ; 0x445e9a
u32 player_number = argument 1                                   ; 0x445e9d
SendCommand 0x446945(player_number, 0x21, level, 0, 0)     # sends command 33 (only in a network game) ; 0x445ea0-0x445ea8
ColonyTaxLevelApply 0x435d3e(player_number, level)     # applies it on this machine ; 0x445ead-0x445eaf
frame pop esi; pop ebx; pop ebp; ret 8                         ; 0x445eb4-0x445eb7
```
