# 0x4267b6 SkirineenResourceTradeAmountCut
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4267b6 |
| Name | SkirineenResourceTradeAmountCut |
| Range | 0x4267b6-0x42697a 452 sha256:953eb18d87c52b2698e17531188e89b46729ffbef6abba6315f7cb3c8dbb2195 |
| System | 10 |
| File | 10_missions_events/0x4267b6_SkirineenResourceTradeAmountCut.md |
| Status | written |
| Build order | 0 |
| Tracker | 863 |
| Rules | Skirineen prices (.79735) |
| Arguments | stdcall ret 0xc; amount:i32@[ebp+8] (units of the resource asked); buying:u32@[ebp+0xc] (1 a purchase, 0 a sale; the callers pass 0x4bf750 or a constant); cost:ptr@[ebp+0x10] (receives the credits the trade costs or brings) |
| Returns | i32@eax the amount allowed, 0 or more |
| Reads | 0x4bf724:i32 working table of the trade dialog, 11 entries (entry 0 credits, entries 1 to 10 the territory's stock of resources 1 to 10, as changed in the dialog); 0x4bf6f8:i32 the same table as it was when the dialog opened; 0x4bf754:u32 resource being traded (1 to 10); 0x4781bc:i32 Skirineen sale price by resource (11 entries); 0x4781e8:i32 Skirineen purchase price by resource (11 entries) |
| Writes | cost + 0 (i32 credits: spent by a purchase, received for a sale) |
| Random | none |
| Calls | none |
| Called by | 0x42697a SkirineenResourceTradeDialogCommand; 0x426de8 SkirineenResourceTradeAmountDialogCommand |
| Data | formula_tables.json#tables.skirineen_sale_price; formula_tables.json#tables.skirineen_purchase_price |
| Tests |  |

## What it does

Cuts an amount chosen in the Skirineen resource trade dialog (spec .79735): a negative amount becomes 0. A purchase first buys back what was sold earlier in the dialog (original stock minus working stock) at the sale price, then buys the rest at the purchase price, each part only as far as the working credits go (credits divided by the price, signed, rounding toward zero); a sale first sells back what was bought earlier in the dialog at the purchase price, then sells the rest at the sale price, never more than the working stock in all.

## How it is used

The credits are written through cost; the callers add them to or take them from the working credits and move the amount in the working stock: Buy 0x426ace and Sell 0x426b42 in the trade dialog 0x42697a with the amount from the amount dialog, and that dialog's commands 0x426de8 (the minus and plus buttons and the edit box) with buying from 0x4bf750.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx; push esi ; 0x4267b6-0x4267bd
i32 credits = i32[0x4bf724]     # working credits: entry 0 of the dialog's working table ; 0x4267be
i32 zero = 0     # local_0x4                                     ; 0x4267c4-0x4267c6
i32 amount = argument 1     # the amount asked                   ; 0x4267cc
if zero > amount (signed), amount = zero     # a negative amount becomes 0 ; 0x4267c9-0x4267db
# u32[0x4bf754] is the resource being traded (1 to 10), read again at each use
if argument 2 != 0     # a purchase                              ; 0x4267de-0x4267e2
{
    i32 buy_back = 0     # local_0x8                             ; 0x4267e8-0x4267ea
    if i32[0x4bf724 + u32[0x4bf754] * 4] < i32[0x4bf6f8 + u32[0x4bf754] * 4] (signed)     # working stock below the stock when the dialog opened: some was sold in this dialog ; 0x4267ed-0x426806
    {
        i32 sold_earlier = i32[0x4bf6f8 + u32[0x4bf754] * 4] - i32[0x4bf724 + u32[0x4bf754] * 4]     # local_0x10 ; 0x426808-0x426821
        buy_back = sold_earlier if sold_earlier < amount (signed), else amount     # the smaller ; 0x426824-0x426836
    }
    i32 rest = amount - buy_back     # local_0xc                 ; 0x426839-0x42683f
    i32 affordable_back = credits / i32[0x4781bc + u32[0x4bf754] * 4]     # sale price; signed, quotient kept, rounds toward zero; local_0x14 ; 0x426842-0x426856
    i32 bought_back = buy_back if buy_back < affordable_back (signed), else affordable_back     # the smaller ; 0x426859-0x426869
    credits = credits - lower32(i32[0x4781bc + u32[0x4bf754] * 4] * bought_back)     # bought back at the sale price; signed product ; 0x42686b-0x426879
    i32 affordable_new = credits / i32[0x4781e8 + u32[0x4bf754] * 4]     # purchase price; signed, quotient kept, rounds toward zero; local_0x18 ; 0x42687b-0x42688f
    i32 bought_new = rest if rest < affordable_new (signed), else affordable_new     # the smaller ; 0x426892-0x4268a2
    credits = credits - i32[0x4781e8 + u32[0x4bf754] * 4] * bought_new     # bought at the purchase price; signed, lower 32 bits kept ; 0x4268a4-0x4268b4
    amount = bought_back + bought_new                            ; 0x4268b6-0x4268b8
    i32[argument 3] = i32[0x4bf724] - credits     # the credits the purchase costs; then to the return ; 0x4268bb-0x4268c7
}
else
{
    i32 sell_back = 0                                            ; 0x4268cc
    if i32[0x4bf724 + u32[0x4bf754] * 4] > i32[0x4bf6f8 + u32[0x4bf754] * 4] (signed)     # working stock above the stock when the dialog opened: some was bought in this dialog ; 0x4268ce-0x4268e8
    {
        i32 bought_earlier = i32[0x4bf724 + u32[0x4bf754] * 4] - i32[0x4bf6f8 + u32[0x4bf754] * 4]     # local_0x1c ; 0x4268ea-0x426903
        sell_back = amount if amount < bought_earlier (signed), else bought_earlier     # the smaller ; 0x426906-0x426916
    }
    i32 stock_left = i32[0x4bf724 + u32[0x4bf754] * 4] - sell_back     # local_0x20 ; 0x426918-0x426927
    i32 rest = amount - sell_back     # local_0x24               ; 0x42692a-0x42692f
    i32 sold_new = rest if rest < stock_left (signed), else stock_left     # the smaller ; 0x426932-0x426942
    amount = sell_back + sold_new                                ; 0x426944-0x426947
    i32[argument 3] = i32[0x4781e8 + u32[0x4bf754] * 4] * sell_back + lower32(i32[0x4781bc + u32[0x4bf754] * 4] * sold_new)     # the credits the sale brings: sold back at the purchase price, the rest at the sale price; signed products, lower 32 bits kept ; 0x42694a-0x42696d
}
return amount                                                    ; 0x42696f
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc           ; 0x426972-0x426977
```
