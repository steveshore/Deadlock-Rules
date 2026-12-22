# 0x44c7df ToolbarAllListsButtonsEnable
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c7df |
| Name | ToolbarAllListsButtonsEnable |
| Range | 0x44c7df-0x44c83a 91 sha256:2fea77bc059e6edeeadc04b018911bcdaf49c8cb9395cb19fff28da8c4bbfe77 |
| System | 13 |
| File | 13_interface/0x44c7df_ToolbarAllListsButtonsEnable.md |
| Status | written |
| Build order | 5 |
| Tracker | 1685 |
| Rules | F37.12 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as ToolbarLayoutAndDraw 0x44bf9e left it) |
| Reads | 0x480c84-0x4810a4 world toolbar list and 0x4810a4-0x4814f4 settlement toolbar list and 0x4814f4-0x4816d4 battle toolbar list (48-byte records; the routine uses each list's address as its start): toolbar record +0x8 (u16 kind, 0 ends the list) |
| Writes | toolbar record +0xc (u16 flags: 0x4000 disabled cleared) in all three lists |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44b09d ToolbarButtonsSetBySettlementViewSeenLevel; 0x44d018 SetupTutorialFixedGameApply; 0x44d0f5 TutorialEnd; 0x452e86 BattleReplayStart |
| Data | none |
| Tests |  |

## What it does

Clears the disabled flag 0x4000 on every item of the world (0x480c84), settlement (0x4810a4) and battle (0x4814f4) toolbar lists, then lays out and draws the current toolbar again.

## How it is used

0x44b09d calls it when the territory shown in the settlement view (0x577f7c) is seen by the local colony at level 4 (from AllPlayersOrdersGive 0x4362ca at 0x4362e8, each turn's orders, and from the settlement view's opening and size step 0x44b0d5 at 0x44b12e); SetupTutorialFixedGameApply 0x44d018 calls it at its end, the tutorial's end 0x44d0f5 calls it to give every button back, and BattleReplayStart 0x452e86 calls it before disabling Previous and Next Battle at the ends of the list (0x44c867).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c7df-0x44c7e0
ptr record = 0x480c84     # the world toolbar list               ; 0x44c7e2
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c7e7 enters at this test; kind 0 ends the list ; 0x44c7e7, 0x44c7f2-0x44c7fb
    u16[record + 0xc] = u16[record + 0xc] & 0xbfff     # flag 0x4000 cleared: enabled ; 0x44c7e9
    record = record + 0x30                                       ; 0x44c7ef
end
record = 0x4810a4     # the settlement toolbar list              ; 0x44c7fd
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c802 enters at this test ; 0x44c802, 0x44c80d-0x44c816
    u16[record + 0xc] = u16[record + 0xc] & 0xbfff               ; 0x44c804
    record = record + 0x30                                       ; 0x44c80a
end
record = 0x4814f4     # the battle toolbar list                  ; 0x44c818
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c81d enters at this test ; 0x44c81d, 0x44c828-0x44c831
    u16[record + 0xc] = u16[record + 0xc] & 0xbfff               ; 0x44c81f
    record = record + 0x30                                       ; 0x44c825
end
ToolbarLayoutAndDraw 0x44bf9e()     # lays out and draws the current list ; 0x44c833
frame pop ebp; ret                                               ; 0x44c838-0x44c839
```
