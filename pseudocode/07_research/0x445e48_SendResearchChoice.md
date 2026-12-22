# 0x445e48 SendResearchChoice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445e48 |
| Name | SendResearchChoice |
| Range | 0x445e48-0x445e6d 37 sha256:3b2b3a0a30617de2a9b8b74d49dd2539ecf700ba8508fa6615b92b09acc6a1db |
| System | 7 |
| File | 07_research/0x445e48_SendResearchChoice.md |
| Status | written |
| Build order | 23 |
| Tracker | 1524 |
| Rules | F24.2 |
| Arguments | stdcall ret 8; player:u32@[ebp+8] (player number); technology:u32@[ebp+0xc] (technology number, 0 for none) |
| Returns | none (eax is left as 0x44dfc4 left it) |
| Reads | none |
| Writes | none (0x44dfc4 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x44dfc4 ResearchChoiceOfPlayerSet |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x4197d4 TechnologyMinisterResearchStart; 0x436b07 EventMessageHandlerTechnologyResults; 0x442b65 ResearchAutomaticChoice; 0x45ac91 ResearchDialogInitialize; 0x45af0f ResearchDialogCommand |
| Data | none |
| Tests |  |

## What it does

Chooses the technology a player researches (command 32): it sends the command with the player and technology through 0x446945 (which sends only in a network game), then stores the choice on this machine through 0x44dfc4.

## How it is used

Called by the automatic research choice 0x442b65 (F24.2, local player), the Research dialog 0x45ac91 and 0x45af0f (F37.5), the computer players' research start 0x4197d4 and opening script runner 0x417800 (F33), and 0x436b07.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x445e48-0x445e4c
u32 technology = argument 2                                      ; 0x445e4d
u32 player_number = argument 1                                   ; 0x445e50
SendCommand 0x446945(player_number, 0x20, technology, 0, 0)     # sends command 32 (only in a network game) ; 0x445e53-0x445e5b
call 0x44dfc4(player_number, technology)     # ResearchChoiceOfPlayerSet: applies it on this machine ; 0x445e60-0x445e62
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x445e67-0x445e6a
```
