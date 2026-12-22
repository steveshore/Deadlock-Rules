# 0x4275ed SkirineenTechnologyPurchaseApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4275ed |
| Name | SkirineenTechnologyPurchaseApply |
| Range | 0x4275ed-0x427695 168 sha256:11ccfe7997f3916046f4300f87eb7549bb27e388aa0a6d2b281ceeecdfeac94d |
| System | 10 |
| File | 10_missions_events/0x4275ed_SkirineenTechnologyPurchaseApply.md |
| Status | written |
| Build order | 6 |
| Tracker | 882 |
| Rules | Formulas 14; Assets: Videos |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (the buyer's player record); technology:i32@[ebp+0xc] (technology number) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x498c02:i16 technology table + 0x1e research cost (40-byte records, technology t at 0x498be4 + 40 x t); 0x498be4:technology table (40-byte records; the address is used as a number to form the record passed to TechnologyLearn); 0x47fa78:ptr local player record; 0x4dd8c4:u32 main window; 0x4dd8bc:u32 program handle; player + 0 (i8 player number), + 0x6 (i16 home territory number), + 0xc (i32 treasury), + 0x3a (i8 technology being researched) |
| Writes | player + 0xc (i32 treasury, less the price); the technology's known and visible bits through TechnologyLearn 0x44de3b; the deal log through SkirineenDealLogAdd 0x448491 |
| Random | none |
| Calls | 0x44de3b TechnologyLearn; 0x448491 SkirineenDealLogAdd; 0x43b9d9 HelpDialogOpenAtEntry; 0x44ddb9 ResearchAutomaticPick; 0x465ab5; 0x430287 DebugLogMessageWrite |
| Called by | 0x4462bc ReceiveSkirineenTechnologyPurchase; 0x4462e1 SendSkirineenTechnologyPurchase |
| Data | technologies.csv |
| Tests |  |

## What it does

Carries out a Skirineen technology purchase, command 43 (spec Formulas 14, .425031, .79735): the price is 5 x the research cost; when it is more than the treasury (signed) only a DEBUG.TXT line is written. Otherwise the player learns the technology, pays, and the deal is logged as kind 2 in the buyer's home territory for the scandal roll; for the local player the technology's help entry opens (0x43b9d9 topic 3, entry technology - 1), and when it was the current research and another technology is open (0x44ddb9), the research dialog 10250 opens with race situation 17.

## How it is used

Called directly by the sender 0x4462e1 (from the technology dialog's Buy command 0x427824) after it sends command 43, and by the receiver ReceiveSkirineenTechnologyPurchase 0x4462bc for a received command 43.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4275ed-0x4275f2
i32 technology = argument 2     # technology number             ; 0x4275f3
ptr player = argument 1     # the buyer's player record         ; 0x4275f6
i32 price = sx16(i16[0x498c02 + technology * 40]) * 5     # technology table + 0x1e research cost, x 5 ; 0x4275f9-0x427604
if price <= i32[player + 0xc] (signed)     # the treasury covers it (jg skips to the else) ; 0x427607-0x42760a
    TechnologyLearn 0x44de3b(sx8(i8[player + 0]), 0x498be4 + technology * 40)     # player number; technology record ; 0x42760c-0x42761f
    i32[player + 0xc] = i32[player + 0xc] - price     # treasury ; 0x427624
    SkirineenDealLogAdd 0x448491(sx8(i8[player + 0]), sx16(i16[player + 0x6]), 2, price)     # logged in the buyer's home territory, kind 2 technology ; 0x427627-0x427633
    if player == u32[0x47fa78]     # the local player's record  ; 0x427638-0x42763e
        HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4], 3, technology - 1)     # help dialog 10300 over the main window: topic 3, the technology's entry ; 0x427640-0x42764c
        if technology == sx8(i8[player + 0x3a])     # the bought technology was the current research ; 0x427651-0x427657
            if ResearchAutomaticPick 0x44ddb9(player, 0) != 0     # another technology is open ; 0x427659-0x427663
                DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x280a, u32[0x4dd8c4], 0x45b091, 17)     # research dialog 10250 'Assign Research Project', race situation 17; then jumps to the frame exit ; 0x427665-0x427682
            end
        end
    end
else
    DebugLogMessageWrite 0x430287(0x478240)     # DEBUG.TXT line 'Not enough money in _SkirBlackTech'; nothing else happens ; 0x427684-0x427689
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8     # returns nothing; eax is left as the last call left it ; 0x42768e-0x427692
```
