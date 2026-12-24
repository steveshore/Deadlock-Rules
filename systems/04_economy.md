# 4 Economy (output, shipping, taxes, trade, upkeep)

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/04_economy/README.md](../pseudocode/04_economy/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Twelve resources (Resources and transport table): credits, a colony-wide treasury, labor (the colonists themselves), and food, wood, energy, iron, steel, endurium, triidium, electronic parts, anti-matter pods and art objects, which are stored per territory. Iron, steel, endurium and triidium are all metal: a metal cost is paid by metal value, iron 1, steel 5, endurium 5, triidium 10 (R1; tables 0x47ff78 and 0x47ff88, `formula_tables.json` metal_order and metal_value).

Output (Formulas 2): each production bar of a building yields E x S x R x B / 1,000,000, where E is the worker efficiency from the 11 x 11 table 0x4977ac (`formula_tables.json` building_efficiency), S the bar's share, R the race modifier (Formulas 8, system 1) and B the building's rate; food, wood, energy, iron and endurium are then scaled by the squares the building covers and their bonus squares (square values are Formulas 1 in system 3). Fast Production doubles every result. Code: one square 0x429c1e, all bars of a building 0x429d62, applied by bar kind in 0x42a312. What each output then does is Formulas 31: trade adds credits, steel and triidium convert iron and endurium one for one, an Art Complex makes an art object with a chance equal to its art output; construction, research and units are systems 6, 7 and 8.

Food and energy (Formulas 5): each territory eats 1 food per 100 colonists from its own stock; a starvation counter of 0 to 7 sets a morale penalty (table 0x47f98c; the morale side is system 5). Energy demand is the energy upkeep of the working buildings; short of energy they run at stock / demand, never below 50% (B6 in system 6).

Taxes (Formulas 7, F7.1): every owned territory pays its owner each turn, before production (L-3, 0x440405; one territory 0x43f5dc): the whole square root of its population times the rate of its tax level (0, 40, 75, 100, 125, 150%, table 0x47f974, `formula_tables.json` tax_rate), times the race tax %, doubled by a finished City Center and again by Fast Production. The level is the colony's (command 33) plus the territory's adjustment of -1 to +1 (command 34); how taxes move morale is P10 and Formulas 6 in system 5.

Shipping (R2, R3, R5, Formulas 22): a move is charged per unit by the route tier between the two territories (route search 0x443d36, tier 0x443e2a): 2 credits over own land (1 with Hoverway), 3 through neutral land, 4 across ocean, 5 with no route; a colony whose working race table row 47 is −1 pays 1 less (the Humans with Standard racial abilities; 0x443f0b) and Transporters make it free (price 0x443e91). Materials a building or unit needs are shipped in automatically from the owner's other territories by Collect Material 0x4440a0, which also moves food and energy at L-6; the economy step's shipments are reported as message 48 at the start of the next turn (0x443536), while those made in paying for orders are cleared unreported at the next economy step (0x443516). The player moves resources by hand with command 37 (R6).

Trade between colonies (R7, commands 38 to 40, sale 0x443c1e): the seller names a price per unit for a stock dropped on another colony's territory; if the buyer accepts, the buyer pays (price + shipping) x amount, cut to what it can afford, the seller gets price x amount and the shipping fee goes to no one. Computer players never offer and always decline. Selling to and buying from the Skirineen trader is system 10.

Upkeep (Formulas 32): at the unit upkeep step (0x43fa10) each unit's upkeep is taken from the treasury, which never goes below 0; if it cannot pay, the colony is flagged unpaid (message 1) and its units fight at half attack and defense in the next turn's battles (U5, system 8). Buildings' upkeep is energy (Formulas 5). Time Dilation (Formulas 16, 0x44dc78) gives every settled territory 100 of each stockpiled resource and the colony 500 credits each turn.

The order of these economy steps in the turn (L-3 to L-14) is F23 in system 2; the Transfer Materials dialog 14100 and the sale offer boxes are in system 13; the computer players' Commerce minister is in system 12. Read in this order: Rules (the Resources table and R1 to R7), then Formulas 2, 5, 7, 22, 31 and 32, then See also.

## Rules (spec catalog)

### [.21470] Resources and transport

[.21494] Resources other than credits are stored per territory (territory record +0x3a) and shipped between territories for a fee in credits per unit (0x443bb7, 0x443e91). The fee is 0 for a colony that knows Transporters (0x443e98-0x443eaf). Credits are one treasury for the whole colony (player record +0xc).

<!-- table .21583 rows .21584 .21623 .21739 .21815 .21897 .21940 .22036 .22100 .22159 .22226 .22302 .22383 .22465 -->
| Resource | Made by | Needs tech | Notes |
| --- | --- | --- | --- |
| Credits | Taxes; trade at City Centers, factories, shipyards, airports; selling resources (0x440405, 0x42a791, 0x4979a4, 0x443c1e, 0x426620) | — | Colony-wide treasury |
| Labor | Colonists | — | Every building and unit has a labor cost; technologies cost research points (Formulas 24) |
| Food | Farms (also Hydroponic Farm, Food Replicator) (0x4979a4) | — | Starvation in any turn in which the stock is less than the colonists eat; the stock then becomes 0 and never goes below it (0x43fb62-0x43fb9b) |
| Wood | Farms (best on or near trees) (0x4979a4, 0x43c768) | — |  |
| Energy | Power plants (best in swamps, cracked earth) (0x4979a4, 0x43c7ca, 0x43fa9a) | — | Many buildings use energy every turn |
| Iron | Mines (best in mountains, rocky soil) (0x4979a4, 0x47f274, 0x47ff88) | — | Metal value 1 |
| Steel | Factories convert iron (0x429bab, 0x42a8d7, 0x47ff88) | Metallurgy | Metal value 5 |
| Endurium | Mines (mostly forests) (0x429b8d, 0x47f274, 0x47ff88) | Endurium Mining | Metal value 5 |
| Triidium | Factories convert endurium (0x429bba, 0x42a8eb, 0x47ff88) | Triidium Processing | Metal value 10 |
| Electronic parts | Universities, Tech Labs, Collective Tech Labs (0x429b9c, 0x4979a4) | Electronics |  |
| Anti-matter pods | Power plants (0x429bc9, 0x4979a4, 0x498798) | Anti-Matter Containment | Needed for top weapons |
| Art objects | Art Complex: each turn one object is made when a random number 0 to 99 is below the output of the art bar, so 50% with a fully working building, times the art % of row 8 of the working race table 0x4b8600 (0x429ea5): 75% for the Humans with Standard racial abilities, doubled by Fast Production (0x42a490-0x42a4a6, 0x429f18) | — | +2 morale per turn each; only the first 5 in a territory count (+10), more can be stored (0x43fe48-0x43fe69) |

<!-- table .156923 rows .156924 .156939 .157539 .157807 .158054 .158175 .158373 .158645 -->
| # | Rule | Tag |
| --- | --- | --- |
| R1 | Iron, steel, endurium and triidium are all metal. "Metal" costs are paid by metal value: iron 1, steel 5, endurium 5, triidium 10, so 100 metal = 100 iron, 20 steel, 20 endurium or 10 triidium (code 0x443896, and 0x443684 for the value already paid, both with these values as constants; the same values are the table 0x47ff88). Paying a metal cost (0x443935, metal branch 0x443a31; order table 0x47ff78 = codes 7, 6, 5, 4, values 0x47ff88 = 10, 5, 5, 1): owed = the cost less the value already paid (0x443684). If owed is more than the territory's metal value (0x443896), metal is shipped in first (0x4438bd): for triidium, endurium, steel, iron in turn, while r (starting at owed) is above 0, n = ceil(r ÷ value) of that metal is collected (0x4440a0, as for other materials) and r drops by value × the smaller of n and the stock. Then the territory pays one unit at a time: triidium while any is left and something is owed, then endurium, then steel, then iron. A unit is taken even when it is worth more than what is owed, so the last unit can overpay (owed 3 with 1 triidium and 5 iron in stock takes the triidium); the extra value is lost. The code has a test meant to use cheaper metal instead when it covers the rest (0x443a87), but on a no its loop subtracts the metal's stock value again and takes the unit on a later pass, so it never changes the outcome (checked against plain one-at-a-time payment for every stock up to 3/2/2/11 and owed 1–39, session 66). Metal still owed after that marks the request short (bit 0x10); any other material still owed marks it with 1 shifted left by the resource number (food 0x2, energy 0x4, wood 0x8, electronic parts 0x100, anti-matter pods 0x200; 0x443a1f-0x443a29). | Exe |
| R2 | Resources a building or unit needs are taken from its territory's stockpile when it is ordered; when the stockpile does not cover a resource, the whole amount owed of it is shipped in automatically from your other territories, not only the part missing, so after a full shipment the territory keeps the stock it held (0x4439c5-0x4439d8; metal, by value, 0x443a49-0x443a51), and the shipping fee is paid at once (G12, B8). You can also move resources by hand (R6). | Exe |
| R3 | Shipping is charged per unit of resource moved, at a price set by the route (Formulas 22). A move by hand is refused if the treasury can't pay the whole fee (R6); an automatic shipment is instead cut to what the treasury can pay, at a price of 0 to no more units in one batch than the treasury holds credits; the batches repeat until the amount is there (0x44424c), so this stops only a colony with 0 credits, which gets nothing even with Transporters (0x444164-0x4441ed). The value of row 47 of the working race table 0x4b8600 is added to the per-unit price (−1 for the Humans with Standard racial abilities; the price never goes below 0; 0x443f0b-0x443f2b); Hoverway lowers only the price through your own land territories, from 2 to 1 (0x443ec1, R5); Transporters make shipping free. | Exe |
| R4 | The game's code has no road-strike event (the random events are those of F15.1). | Exe |
| R5 | Price per unit by route: 2 credits through your own land territories (1 with Hoverway), 3 if the route needs neutral land, 4 if it crosses ocean, 5 if there is no route. See Formulas 22. | Exe |
| R6 | Moving resources by hand (command 37, code 0x443bb7): an amount of one resource moves from one of your territories to another territory. The fee is the per-unit route price (Formulas 22) × amount, paid at once; the move is refused (0x443bb7 returns -1 and takes nothing) if the treasury of the source's owner can't pay it (signed compare), if the source has no owner, or if the source holds less than the amount (0x443b45); the fee is taken from the source's owner, whoever sent the command. Dropping a resource on another of your territories (0x434904) opens the amount dialog, then sends the move (0x445f7b): only when the move on the sender's machine was not refused, as one command 37 for each resource 1 to 10, also those with an amount of 0. The drop does not read the move's result (0x434a44-0x434a4f), so a refused move (the owner can't pay the fee) shows no message: only the readouts are refreshed and the map redrawn, as after every drop that gets past the first tests (0x434b2c-0x434b37). The receiver (0x445f02) takes the resource number from the command's low byte without a range check, and a refused move there is only written to DEBUG.TXT. | Exe |
| R7 | Selling to another colony (commands 38–40, code 0x443c1e): the seller drags resources onto a territory another colony owns and names a price per unit. That colony's player is shown the offer and accepts or declines; the buyer's box stays open after accepting, so a decline sent after the acceptance replaces it when both reach the seller's answer cell before the seller's box reads it (every 500 ms), and the offer then ends declined (0x455633, 0x45564d, 0x4553b8); the answers travel as command 39, which only stores a number in the seller's answer cell (0x57e9a0; 0x4460a1): 1 declined, 2 accepted, then from the seller 3 offer withdrawn or 4 sale completed. Only the two offer boxes and the offer's receiver read that cell, so there is no standing answer. On acceptance the buyer pays (price + shipping per unit) × amount and the seller receives price × amount. If the buyer can't pay for the whole amount, the amount is cut to what the buyer can afford (0x443c1e: amount = treasury ÷ (price + shipping), rounded toward zero, with no test that the treasury is 0 or more; when price + shipping is 0 or less the amount is the whole treasury; every treasury writer read so far keeps treasuries at 0 or more). Command 40 (0x44604e) carries the amount offered, not the cut amount: every other machine runs the sale again from its own data (0x445fd6), so the machines agree only while their treasuries and stocks agree, and a sale that fails there is not reported (0x443c1e returns only 0 or 1). The offer, command 38 (0x4461a4), is sent from the local player; commands 37 and 40 are sent from the source territory's owner. Computer players never make offers and always decline them (0x4461a4, 0x446196; Diplomacy): on the host, and so in every single-player game, the drop itself takes an offer to a colony of player type 3 or more as declined and shows the declined message at once, sending no command 38 and opening no waiting box (0x434a64-0x434aa8); from another machine the offer is sent and the host declines it (0x4460d7, 0x4460ba). The seller's dialog (0x44fd5f, 0x44fc4d; between two of the seller's own territories the same dialog shows only the total shipping cost, the amount times the shipping price per unit: the per-unit price is written into the price edit and the edit and its label are then removed at once, 0x44fe1e-0x44fe59) cuts the amount to the source territory's stock, and a price above 200 credits per unit is refused with an offer to make it 200 (no cancels the sale). The drop (0x434904) on a neutral territory, or on one the seller has never seen (seen level 0), is refused ("You can only ship resources to territories that another colony owns"); on the source territory itself it does nothing. After the amount dialog closes, the drop compares the owners again and repeats the owner and seen-level tests (0x434a3c-0x434a62): a destination now owned by the source's owner gets the move of R6 (0x445f7b), and one now neutral or never seen gets nothing, with no message (only the readouts and the map are refreshed). The seller is then told the outcome: accepted, declined, or, when the sale moves nothing because the source no longer holds the amount (0x443b45), the message that the buyer can't pay. The buyer, once the offer box has closed, is told "Offer Withdrawn." when the seller canceled, or "Sale Completed." when the seller's computer confirmed the sale (0x4460d7; UI U6.2). | Exe |

## Code behavior (spec Formulas)

### [.48270] 2. Building yield

[.48288] A building's output for one production bar:

<!-- code .48332 -->
```
\text{output} = \frac{E(w, W) \times S \times R \times B}{1{,}000{,}000}
```

[.48406] - E = worker efficiency in %, from the number of workers w and the building's worker limit W: 10% with no workers, otherwise the table at 0x4977ac (11 × 11 dwords; row = limit, column = workers, both capped at 10). For limits 1–5 and 8–10 it is w × 100 ÷ W rounded down (1, 2, 3 of 4 workers = 25%, 50%, 75%; limit 9: 11, 22, 33, 44, 55, 66, 77, 88, 100%). Only limits 6 and 7 run ahead of that ratio: limit 6 gives 18, 36, 54, 72, 90, 100% and limit 7 gives 15, 30, 45, 60, 75, 90, 100%. Limit 0 has only the 10% entry, and a worker count above the limit reads 0.

[.48588] - S = the bar's slider setting in %. For buildings that use energy, S is multiplied by the territory's energy supply % (see 5) (0x429e1a, 0x429e52).

[.48715] - R = race modifier for that resource in % (see 8) (0x429e9e, 0x429eb3).

[.48766] - B = the building's rate for that bar (Farm 100, Hydroponic Farm 125 food / 150 wood, Food Replicator 150 / 200; mines 100 / 125 / 150; power plants 100, 150, 300 energy and 5, 10, 20 anti-matter pods; see the catalog rates below) (0x429ec2, 0x4979a4).

[.48967] For food, wood, energy, iron and endurium, the output is then applied to the squares the building covers (0x429ed3, 0x429eec):

<!-- code .49073 -->
```
\text{yield} = \text{output} \times \frac{\text{average square value}}{10{,}000} \times \frac{2 + \text{bonus squares covered}}{2}
```

[.49204] So one matching bonus square gives 150%, two give 200% (0x429c32, 0x429d40-0x429d57). A full Farm on the plains example above makes 100 × 3,300 / 10,000 = 33 food per turn for a race with a food modifier of 100%. Fast Production doubles every result; for output that depends on squares it doubles before the division, so the result can be one more than twice the normal one (0x429d2f-0x429d57). Other outputs (trade, research, culture, steel, units) use the output directly (0x429f18-0x429f2d).

[.578986] Exe (0x429c1e, per building and bar): the code works the yield in whole numbers as output × (2 + bonus squares covered) × (sum of the values of the squares covered) ÷ (size × size × 20,000), where size is 1 or 2 (building table byte 9). Each product is 32-bit signed and the one division at the end rounds toward zero. Fast Production doubles the output before that division, so the result can be one more than twice the result without it. A square is a bonus square for the bar when its bonus byte (square +4) is that resource's: food 1, energy 2, wood 3, iron 4, endurium 6.

[.583686] Exe (0x429d62, the five bars of one building; potential mode when its last argument is not 0): with no building on the square nothing is written; in actual mode a switched-off building (+2 bit 0x4 clear) gets 0 for all five bars. The bar codes are the building's (+0x1e) or, in potential mode, the building table's (+0x18); code 0 gives 0. Actual mode: w = building +0x18, S = building +0x19 + bar, and S = S × territory energy % (+0x35) ÷ 100, rounded toward zero, when the building table's energy-upkeep low byte (+0xc) is not 0 and the building is finished (+0x14 = 0). Potential mode: w = the smaller of the table's worker limit (+8) and the territory's housing room (0x43f788), S = 100. E = table 0x4977ac at row min(current worker limit 0x4280c8, 10), column min(w, 10); output = E × S × race-table word of the bar code (0x4b8600) × building rate (+0xe + 2 × bar) ÷ 1,000,000, each product kept to 32 bits signed and the division rounded toward zero. Bar codes 3, 4, 12, 13 and 15 then go through the yield 0x429c1e above; the other bars are doubled under Fast Production (0x47fb54).

[.49465] Other bar rates: Factory / Automated / Robotic / Replication: trade 20/40/60/80, steel 10/15/20/25, triidium 10/15/25/40, units 20/50/100/200. University / Tech Lab / Collective: research 25/50/100, electronics 5/10/15. Culture Center 10 and Museum 20 culture, Art Complex 50 art. Shipyard trade 80, units 25; Hydroport 60, 75. Airport trade 60, units 25; Military Airbase 30, 75. Missile Base units 50, Assault Silo 100. City Center trade 50, culture 15, units 25. Native Shrine culture 20, research 30 (0x4979a4).

### [.51525] 5. Food and energy

[.51545] - Each territory eats 1 food per 100 colonists per turn from its own stockpile (0x43fb03, 0x43fb13, 0x43fb62).

[.51624] - A starvation counter goes up 1 (max 7) each turn food runs out and down 1 each fed turn. Morale penalty per turn by counter: 0, −1, −1, −3, −5, −10, −15, −20 (table 0x47f98c, counter terr +0x29; 0x43fe07). The owner is told on the first starving turn only (message 43, 0x43fbdd).

[.51784] - Energy demand is the sum of the energy upkeep of the working buildings: those that are finished and switched on, with or without workers (0x43fab4-0x43faf4). If short, energy-using buildings run at stock ÷ demand, but never below 50%. The owner is told every short turn (message 44, 0x43fca3). Exe (0x43fb62 food, 0x43fc2b energy): the amount taken is the smaller of stock and need (32-bit signed compare), of which only the low 16 bits, signed, are subtracted from the stock (0x43fb93, 0x43fc55); no effect while the need is below 32,768. The energy supply % is the amount used × 100 ÷ need, rounded toward zero, at least 50, kept in territory +0x35; message 44 carries 100 minus it. A negative energy stock with a need of 0 would divide by zero (0x43fc63); nothing guards it.

### [.52929] 7. Taxes

<!-- code .52938 -->
```
\text{tax income} = \lfloor\sqrt{\text{pop}}\rfloor \times \text{rate} \times R_{\text{tax}}
```

[.53032] - Rate: none 0%, minimal 40%, light 75%, moderate 100%, heavy 125%, oppressive 150%. A territory's tax level is the colony level plus its own adjustment of −1, 0 or +1 (command 34, P10), kept within these six (0x47f974, 0x43f579).

[.53208] - Doubled in a territory with a finished City Center (0x43f635-0x43f642); doubled again by Fast Production (0x43f644-0x43f651).

[.53286] - Example: 400 colonists at moderate tax = 20 credits per turn for a race whose tax rate is 100% (Maug, Re'Lu, Tarth with Standard racial abilities); Human 25, ChCh-t 14, Cyth 15, Uva Mosk 16, before any City Center or Fast Production doubling (0x43f60c, 0x43f631, 0x4992c4).

[.216044] F7.1 Tax as the code computes it (Exe, L-3 0x440405, per territory 0x43f5dc). Every territory that has an owner pays that owner each turn, before production (economy step L-3). Tax = whole square root of the territory's population (0x43f2bc: rounded down, except that a population of 2 gives 2) × the rate %, divided by 100 and rounded down; then × the race's tax %, divided by 100 and rounded down; then × 2 if the territory has a finished City Center (a building of family 9 with no labor left, 0x428d9a); then × 2 under Fast Production (0x47fb54). The tax level is the colony's level (player +0xb) plus the territory's adjustment (+0x26), held within 0–5; the rates are 0, 40, 75, 100, 125 and 150% (table 0x47f974). The race tax % is row 20 of the working race table 0x4b8600 (0x43f621); with Standard racial abilities ChCh-t 70, Cyth 75, Human 125, Maug 100, Re'Lu 100, Tarth 100, Uva Mosk 80. A City Center still under construction does not double the tax. The square-root routine returns 2 for a population of 2 (and 1 for 1 and for 3). Only the low 16 bits of each territory's tax are added to the treasury, as a signed 16-bit number (0x44042f); a tax stays far below 32,768.

### [.60194] 16. Time Dilation

[.60212] Every turn, each settled territory of the owner gains 100 of every stockpiled resource (food, energy, wood, iron, steel, endurium, triidium, electronic parts, anti-matter pods and art objects), and the colony gets +500 credits. It only becomes researchable after the rest of the tree (0x44dc78, 0x44dd05, 0x44def2, 0x44df17).

[.579563] Exe (0x44dc78, run by the territory refresh from turn 2 on, F23.4): a territory counts when it is in use (has cells), is land, has colonists, is not flagged unused (+0x1c bit 0x100) and is owned by the colony; only colonies still in the game are paid. No stock limit is applied here.

### [.71796] 22. Shipping costs (answers R5)

[.71828] Shipping is charged per unit of resource moved: total = sum over resources of amount × price per unit (0x443b8f). The price is the cheapest route tier that exists between the two territories (tier 0x443e2a, price 0x443e91-0x443f31):

<!-- table .72009 rows .72010 .72036 .72098 .72169 .72194 -->
| Route | Credits per unit |
| --- | --- |
| Only through your own land territories | 2 (1 with Hoverway) |
| Route needs neutral land, or the destination is not yours (F22.2) | 3 |
| Route crosses ocean | 4 |
| No route | 5 |

[.72209] - Humans pay 1 less per unit, never below 0 (race table row 47, 0x4b8892, read at 0x443efd-0x443f2b). This is with the Standard racial abilities; with None nobody gets it, with All have best every colony does, and with one race for all only when that race is Human (Formulas 29, 0x41f02c). Knowing Transporters makes every price 0 (0x443e9b-0x443eb1).

[.72287] - A shipment by hand is refused if the treasury can't pay for it (R6); an automatic shipment is cut to what the treasury can pay, the treasury ÷ the price per unit rounded down, or at a price of 0 the treasury’s credits; this is the limit of one batch, the batches repeat until the amount is there (0x44424c) and stop when one is 0 units, so a colony with 0 credits gets nothing even when shipping is free (0x444164-0x4441ed, F22.1).

[.72344] - Selling to another colony: the buyer pays (price + shipping) × amount (0x443c4e-0x443cf6).

[.72416] - When the territory’s stock does not cover a building or unit material, the whole amount owed of it is shipped in automatically from the owner’s other territories, not only the part missing (0x443935 at 0x4439c5-0x4439d8, 0x4440a0; R2) at these prices for a route of tier 0 to 2; a territory with no route never supplies, so the price of 5 does not occur here (0x443fa9-0x444066). A supplier kept from an earlier call is paid at the price of that time (0x4440e7-0x444107, F22.1).

[.217570] F22.1 Shipping in code (Exe). Price per unit (0x443e91, route tier and player): 0 if the player knows Transporters; otherwise tier 0 costs 2 (1 if the player knows Hoverway), tier 1 costs 3, tier 2 costs 4, tier 3 (no route) costs 5; then the race modifier (race-table row 47: Human −1, every other race 0) is added, and the price never goes below 0. This matches the table above. Every automatic shipment goes through "Collect Material" (0x4440a0): the supplier is the first of the owner's own territories, in map order, with stock above its wanted level and a route of tier 0–2 (0x443f96), searched tier by tier: once a candidate is found, later territories are searched only for a route of a lower tier, and the first candidate whose price per unit (at its tier) the treasury of the destination's owner covers (signed compare, 0x444055) is the supplier; a candidate must have the destination's owner (the owner bytes are compared, 0x443fc5). Automatic shipping (L-6, 0x44427c) asks for up to 10 units at a time, while a payment (0x443935, 0x4438bd) or production pass 2 (0x42a312) asks for the whole amount still missing in one call, which Collect Material moves batch by batch with no 10-unit limit; each batch shrinks to what the treasury can pay (also at a price of 0, so a colony with 0 credits gets nothing, 0x444199), and no stock goes above 10,000. Each shipment is written to a log of up to 100 entries (0x44346c): a shipment with the same source, destination and resource as an entry is added to that entry, even when the log is full; once the log is full, every other shipment posts message 97 to the local player (0x4dd920). The log is emptied at the start of each economy step (L-1, 0x443516 called at 0x4404c9) and reported at the start of the next turn, before the orders (0x443536 called at 0x443207): each entry is reported as message 48 to the owner of the receiving territory, with the text "<units> <resource name>". So the economy step’s shipments are reported, but those made during the orders (paying for a building or unit, 0x443aec) are erased by the next L-1 without a message. Paying for a building or unit (0x443aec) first checks the technology and credits (0x4437dc, a check only; refused only for a missing technology or too few credits) and takes the credits itself, then gathers materials ("Collect Req. Res", 0x443935, F23.5). If the credits are short at the moment of paying, it only writes "Not enough money in PayForItem" to DEBUG.TXT: nothing is taken and the materials are still gathered. Likewise a sale between colonies (0x443c1e, R7) that finds the buyer short writes "Not enough money in _SellMaterials", charges the buyer nothing and still pays the seller. The PayForItem branch never runs: 0x4437dc flags too few credits with the same compare that 0x443aec repeats, and 0x443aec stops on that flag before paying (0x443b04-0x443b0a, 0x443b0c-0x443b12). The _SellMaterials branch runs only for a buyer whose treasury is below 0 when the sale runs: for a treasury of 0 or more the amount cut (0x443c72-0x443cb1) leaves a charge no larger than the treasury.

[.841188] Collect Material keeps a current supplier for each receiving territory (+0x6c8) with its price per unit (+0x6cc, a 16-bit word, both set by the search 0x443f96 at 0x44405d and 0x444066). Each call first takes that supplier again while its stock of the resource is above its own wanted level, with no new search, no owner test and no new price (0x4440e7-0x444107); it searches only when there is no current supplier or it has no surplus, and it drops a supplier whose price per unit the owner’s treasury no longer covers (0x444244). Only automatic shipping clears every territory’s supplier and price, once before each resource (0x443f61 at 0x44428a), so a payment (0x443935, 0x4438bd) or production pass 2 (0x42a312) can reuse a supplier left by an earlier call, also one from the economy step of an earlier turn, at the price of that time. The shipping estimate of Select Building and Build Unit (0x444316, Collect Material with move 0) puts the current supplier back when it ends (0x444256-0x44425f) but not its price: when the estimate’s search found another supplier, the territory keeps the old supplier with the price per unit of the supplier last found, and the next real shipment into that territory that reuses the old supplier pays that price. The wanted levels the estimate raises change nothing, because every reader of the wanted levels clears them first (a payment 0x443935 at 0x44394d, the territory summary 0x43f3b8) or runs after L-2 of the economy step (L-6 0x44427c, production pass 2).

[.225940] F22.2 Route tiers (Exe; tier 0x443e2a, route search 0x443d36). The tier is the lowest of 0, 1, 2 for which a route exists from the source to the destination; if none, the tier is 3. The search walks neighboring territories in use, starting from the source (whoever owns it), and may step into a territory when:

[.226253] - it belongs to the shipping colony: any tier (0x443dd6-0x443ddd);

[.226299] - it is neutral, or it is the destination itself (whoever owns it): tier 1 or more (0x443ddf-0x443df5);

[.226382] - it is ocean: tier 2 or more (and its owner must also pass the rules above) (0x443dcb-0x443dd4);

[.226459] - it belongs to another colony and is not the destination: never (0x443deb-0x443dee, 0x443e83).

[.226524] So tier 0 is a route over your own land to a destination you own. Tier 1 adds neutral land, and is also the lowest tier whenever the destination is not yours (a sale to another colony): that is what "or the destination is not yours" means in the table above. Tier 2 adds ocean. Another colony's territories block every route unless they are the destination (0x443dcb-0x443df5, 0x443e2a-0x443e8e).

[.579847] The search (0x443d36) is depth first: from each territory it tries the neighbors in order of territory number and steps into one only if this search has not reached it yet. Each territory it reaches is marked as visited by the shipping colony (+0x1c bit 0x1000 shifted left by the player number) and gets its step count from the source in the colony's word at +0x662 (a depth-first count, not the shortest distance). Once the destination is found, each remaining neighbor the walk would step into is still marked and given a step count, but nothing beyond it.

[.227099] For a sale between colonies (0x443c1e, run by the trade commands at 0x446032 and 0x446065) the route and the shipping price are worked out for the seller: the route starts at the seller's territory and the price uses the seller's Transporters, Hoverway and race (0x443f34). The buyer pays (unit price + shipping) × amount; if the buyer can't afford it all, the amount is cut to what the buyer's credits cover. The seller receives unit price × amount; the shipping fee goes to no one.

### [.84036] 31. Construction, upgrades, research and unit building

[.84091] Every building's workers produce outputs through its production bars (Formulas 2). What each output does when it is applied, in production pass 1 of the economy step (L-4; steel and triidium in pass 2, L-9; .207058):

[.85592] - Trade adds its whole output to the treasury (0x42a830). Steel and triidium are made in the second production pass (0x42a7a1-0x42a7ba): each unit uses up one iron or one endurium of the territory (0x42a8d7-0x42a8fc). If the territory has too little, the shortage is first shipped in from the colony’s other territories, for the normal shipping fee and only as far as their stock and the treasury allow (0x42a85f-0x42a89c, 0x4440a0). The output is then limited to the iron or endurium in stock (0x42a8a1-0x42a8d4); nothing is bought from outside the colony.

[.85727] - Art: each turn an Art Complex makes an art object with a chance (%) equal to its art output (message 49). Each art bar of a building that is switched on and has its materials draws once a turn (one that is not makes no draw, 0x42a37f-0x42a38d), in pass 1 of the turn's production only, a random number below 100 (0x42a497, second generator), and makes one object when the draw is below its output, compared unsigned with the whole output (0x42a49c), so an output of 100 or more always makes one. The draw is also made in the turn the Art Complex is finished or repaired, with output 0 (Construction): it never makes an object there but still moves the second generator.

### [.85821] 32. Upkeep and capturing territories

[.85858] Unit upkeep (step 5 of the turn): each unit's upkeep is taken from the treasury. The treasury never goes below 0. If it would, the colony is flagged unpaid and told so once (message 1, 0x43fa83). During the next turn's battles, every unit of an unpaid colony fights at half attack and half defense (U5). The flag clears at the next upkeep step.

## See also

Blocks of other systems that name this system's rules or code:

- [.147573] system 1, Game setup: Fast production / Doubles production, population growth and tax income (Formulas 2, 4, 7). ... (names Formulas 2)
- [.150327] system 2, Turn structure: T7 / Leaving the game: a colony that surrenders, or whose player quits, is ... (names treasury)
- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names Formulas 32)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names 0x42a312, Formulas 22, R3, R5)
- [.20092] system 3, Settlement grid and placement: Position matters for food, wood, iron, endurium and energy only (0x429ed3-0x429f0b): a building adds ... (names 0x429c1e)
- [.154608] system 3, Settlement grid and placement: G5 / Bonus squares carry a resource icon. Each matching bonus square a building ... (names Formulas 2)
- [.155671] system 3, Settlement grid and placement: G9 / Demolishing a building whose materials are all in (building +2 bit 0x2, ... (names treasury)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names R2)
- [.159765] system 5, Colonists: population, labor, morale, taxes: P4 / Housing adds room for colonists, and spare room raises growth: growth falls ... (names Formulas 2, Formulas 31)
- [.161327] system 5, Colonists: population, labor, morale, taxes: P10 / Tax levels: none, minimal, light, moderate, heavy, oppressive. The colony-wide level is ... (names 0x4335f3, 0x435d3e, Formulas 7)
- [.24660] system 6, Buildings: There are 33 buildable buildings, from Housing to the City Center, plus the Native ... (names Formulas 5)
- [.162508] system 6, Buildings: B3 / Every working building has up to five production bars, for example a ... (names 0x429d62)
- [.162898] system 6, Buildings: B4 / Five bar kinds need a technology the colony knows (0x429ad6, switch 0x429b64): ... (names Formulas 31)
- [.163286] system 6, Buildings: B5 / A building can be shut down and turned on again (command 26, ... (names Formulas 5)
- [.163490] system 6, Buildings: B6 / Short of energy, energy-using buildings run at stock ÷ demand of their ... (names Formulas 5)
- [.163619] system 6, Buildings: B7 / A City Center does not change trade income: trade output goes straight ... (names 0x429d62, Formulas 7, treasury)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names 0x4437dc)
- [.165133] system 6, Buildings: B9 / Roads are never placed by the player: the game lays them inside ... (names F22.1, R3)
- [.165243] system 6, Buildings: B10 / Labor is not a fixed amount per worker: a construction site has ... (names 0x4977ac, Formulas 2)
- [.30128] system 7, Technologies: 2 / Hoverway / 100 / Metallurgy / Shipping through your own land territories ... (names R3, R5)
- [.46433] system 7, Technologies: 8 / Time Dilation / 5,000 / All 34 other technologies (Formulas 24) / ... (names Formulas 16)
- [.167599] system 8, Military units: U5 / If the treasury can't pay unit upkeep, every unit of the colony ... (names Formulas 32, treasury)
- [.168207] system 8, Military units: U8 / Every Militia killed in a battle, or gone off the field after ... (names Formulas 32)
- [.41124] system 10, Diplomacy, black market and random events: There are no treaties: diplomacy is messages, trading resources and giving away units (0x447296, ... (names 0x4460d7)
- [.41211] system 10, Diplomacy, black market and random events: Diplomacy (Exe: messages are commands 14–16; a canned message (a clip message, command 14) ... (names R7)
- [.41312] system 10, Diplomacy, black market and random events: - Sell resources to another colony at a price you set; if they accept, ... (names 0x4461a4)
- [.42128] system 10, Diplomacy, black market and random events: - Art objects have no set price between colonies: the seller names the price ... (names 0x443c1e, 0x4460d7)
- [.52354] system 5, 6. Morale (answers P11): - F, food: the starvation penalty of Formulas 5 (0x47f98c, 0x43fe03). (names 0x47f98c, Formulas 5)
- [.52538] system 5, 6. Morale (answers P11): - C: the territory's culture output this turn (the sum of its culture bars, ... (names Formulas 2)
- [.55496] system 7, 10. Corrections and additions to the catalog: - Time Dilation (not "Distillation"): level 8, 5,000 research points, has no parent: it ... (names Formulas 16)
- [.79735] system 10, 14. Black-market scandals: Skirineen prices (code). Information on a territory costs 25 credits (picked in the Skirineen ... (names treasury)
- [.425031] system 10, 14. Black-market scandals: Skirineen technology offers (code; dialog init 0x42777d, commands 0x427824, list 0x4273be). The list is ... (names treasury)
- [.80120] system 10, 14. Black-market scandals: A unit costs 10 × √(strength), the root rounded down to a whole number ... (names treasury)
- [.470621] system 3, 19. Water: - Choosing a building (Start Construction, Select Building dialog 12800, 0x45c074, list 0x45bfc7): the ... (names 0x4437dc)
- [.205492] system 2, 23. End-of-turn order (answers T6): - L-1 (0x443516): clear the shipment log: last turn's economy shipments, already reported at ... (names 0x443536)
- [.205699] system 2, 23. End-of-turn order (answers T6): - L-3 (0x440405): taxes, every territory (Formulas 7). (names 0x440405, Formulas 7)
- [.205905] system 2, 23. End-of-turn order (answers T6): - L-5 (0x43fb19): record each territory's food need and energy need (Formulas 5). The ... (names 0x43fa9a, 0x43fb19, Formulas 5)
- [.206071] system 2, 23. End-of-turn order (answers T6): - L-7 (0x43fb62): food eaten and starvation (Formulas 5). (names 0x43fb62, Formulas 5)
- [.206128] system 2, 23. End-of-turn order (answers T6): - L-8 (0x43fc2b): energy used and energy shortage (Formulas 5). (names 0x43fc2b, Formulas 5)
- [.206555] system 2, 23. End-of-turn order (answers T6): - L-14 (0x44df27): research, each player (Formulas 31, F23.5). (names Formulas 31)
- [.73179] system 2, 23. End-of-turn order (answers T6): - Captures and territory refresh (F23.4): after-battle clean-up and captures (Formulas 32), aircraft out ... (names Formulas 16, Formulas 32)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x443536)
- [.200012] system 2, 23. End-of-turn order (answers T6): - From turn 2 on, Time Dilation pays out (0x44dc78, Formulas 16): each territory ... (names 0x44dc78, Formulas 16)
- [.200254] system 2, 23. End-of-turn order (answers T6): After-battle clean-up, per territory (0x4232da). Units on missions 1–6 (Spy to Mechanical Sabotage) are ... (names Formulas 32)
- [.207058] system 2, 23. End-of-turn order (answers T6): Production, L-4 and L-9 (0x42a92f, per territory 0x42a312). Only owned territories produce. Workers are ... (names 0x429d62, 0x42a312, Formulas 31, Formulas 5)
- [.800764] system 2, 23. End-of-turn order (answers T6): Widths in production (0x42a312). In pass 1 each bar's output enters its sum as ... (names 0x42a312, 0x4440a0, treasury)
- [.208341] system 2, 23. End-of-turn order (answers T6): Automatic shipping, L-6 (0x44427c, 0x4440a0 "Collect Material"). It runs over resources 1 to 10 ... (names 0x43fb19, 0x443536, 0x443d36, 0x443f96)
- [.209066] system 2, 23. End-of-turn order (answers T6): Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken ... (names 0x4437dc, R1)
- [.80858] system 6, 24. Technology visibility and the Maug bonus: - Automation and Metal Replication have no hidden effect in the code: they only ... (names Formulas 2)
- [.216969] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.2 What the victory check counts (Exe, 0x453109, run by the victory check 0x453338 ... (names 0x428d9a)
- [.438872] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.3 The victory check, in order (Exe, 0x453338, step 22 of every turn; skipped ... (names treasury)
- [.84229] system 6, 31. Construction, upgrades, research and unit building: - Construction: a site's remaining labor goes down by the construction output (25 labor ... (names 0x429d62, 0x42a312)
- [.84466] system 6, 31. Construction, upgrades, research and unit building: - Upgrade: a building can upgrade to the next building of the same family ... (names 0x429c1e)
- [.298676] system 12, 33. How the original computer players work: - Every personality's turn routine except William the Cool's also takes its units' upkeep ... (names 0x43f9c8)
- [.312915] system 12, 33. How the original computer players work: - Square score (0x412f75): every free square, in a fixed order (0x478418), gets the ... (names 0x429c1e)
- [.304937] system 12, 33. How the original computer players work: - Orders: units are queued first, from the same money (0x41baf9 calls 0x41a430); then ... (names 0x428d9a)
- [.306077] system 12, 33. How the original computer players work: - Forecast (0x418055; bar code to resource table 0x476958): the colony's credits and stocks, ... (names 0x429d62, Formulas 2)
- [.307060] system 12, 33. How the original computer players work: - Orders: it places every building on its list (F33.8); a mine is wanted ... (names R1)
- [.308724] system 12, 33. How the original computer players work: - Score: every turn it sets the colony-wide tax level to light (command 33, ... (names Formulas 2)
- [.308995] system 12, 33. How the original computer players work: - Territory step (0x418b83), for each territory: D = the morale change from overpopulation, ... (names 0x429d62, Formulas 2)
- [.310175] system 12, 33. How the original computer players work: - Staffing (0x418f43, in orders and follow-up): first farms: while its farms' food output ... (names 0x42a312)
- [.319461] system 12, 33. How the original computer players work: - Bars (0x41afa1, command 25), per War building, from 100% to share: construction 100% ... (names 0x429d62)
- [.323992] system 12, 33. How the original computer players work: - Attack and Ghosts target (0x4506ff): the destination stays while it is the enemy's, ... (names 0x443d36)
- [.336404] system 12, 33. How the original computer players work: - OwnSeas (kind 13, phase 2, 0x41eaf4): +0x18 = 0; the enemy is re-chosen ... (names 0x443d36)
- [.341202] system 12, 33. How the original computer players work: - Warhead launch site (0x41a076(p, target); from 0x41aad4 and wanted building 0x41b55b): R = ... (names 0x428d9a)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x42a312, 0x43f2bc, 0x43f5dc, 0x43f9c8)
- [.458763] system 12, 33. How the original computer players work: - Region records (0x41f9a0, then 0x41f7ee; in the same counts, after the land groups ... (names 0x42a312)
- [.346601] system 12, 33. How the original computer players work: - Placing one: when short, every unfinished defense in T with more than 10 ... (names 0x4437dc)
- [.347449] system 12, 33. How the original computer players work: F33.16 Senator Bob's turn (Exe, 0x411652). Each turn, in this order: drop departed enemies ... (names 0x43f9c8)
- [.349131] system 12, 33. How the original computer players work: - War decision (Bob only; the first step that returns non-zero ends it): (1) ... (names 0x4437dc)
- [.355010] system 12, 33. How the original computer players work: - Build-up script (0x41483c picks, 0x4163b4 runs; Bob, after the allocation): a script is ... (names 0x429d62, Formulas 2)
- [.361019] system 12, 33. How the original computer players work: - William's colonizers (0x411849): for each of William's regions (records 0x4bb938) with unowned land ... (names 0x4437dc)
- [.376168] system 12, 33. How the original computer players work: - Message reactions (Exe; personality-table slot 6: Psycho Psusie 0x415138, the other four 0x4153dd). ... (names 0x43fb62, 0x43fc2b, 0x443536)
- [.90461] system 11, 34. Turn order and ties between players: City Center tie rule. Each turn, for players in slot order (0x453338, called at ... (names 0x428d9a)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 14100, Transfer Materials)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x435d3e, 0x445ed8, F7.1)
- [.411938] system 13, 37. Menus, keys and dialogs (answers GAP-20): Balloon help (0x4263d3, run on the ticks of the game timers, F37.6; window XenoBalloonWnd ... (names treasury)
- [.466646] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, ... (names R6, R7)
- [.101594] system 14, Effects: 104–110 / World-map settlement markers (one group per race, race order; entry 0x479950 + ... (names 0x428d9a)
- [.177391] system 2, All actions are commands: 32 / Choose the technology to research / 0x445e2f → 0x44dfc4 / Formulas 31 (names Formulas 31)
- [.177465] system 2, All actions are commands: 33 / Set the colony-wide tax level / 0x445e6d → 0x435d3e / P10 (names 0x435d3e, 0x445e6d)
- [.177527] system 2, All actions are commands: 34 / Set a territory's tax adjustment (−1, 0 or +1) / 0x445eba → ... (names 0x4335f3, 0x445eba)
- [.177606] system 2, All actions are commands: 37 / Move resources by hand / 0x445f02 → 0x443bb7 / R6 (names 0x443bb7, 0x445f02, R6)
- [.177660] system 2, All actions are commands: 38 / Offer resources for sale to another colony / 0x4460d7 / R7 (names 0x4460d7, R7)
- [.177723] system 2, All actions are commands: 39 / Answer a sale offer (1 declined, 2 accepted, 3 withdrawn, 4 completed) ... (names 0x4460a1, R7, sale offer)
- [.177780] system 2, All actions are commands: 40 / Complete a sale / 0x445fd6 → 0x443c1e / R7 (names 0x443c1e, 0x445fd6, R7)
- [.119505] system 0, Data tables in the exe: 0x4979a4 / Building table, 40-byte records, building 0–34. Bytes 0–3 name; 4–5 settlement sprite ... (names 0x429d62, Formulas 31)
- [.120534] system 0, Data tables in the exe: 0x4977ac / Building efficiency table, 11×11 (Formulas 2, 35) (names 0x4977ac, Formulas 2)
- [.531617] system 0, Data tables in the exe: 0x47f934–0x47f9ab / Five dword tables in a row: 0x47f934 morale by tax level (6, ... (names 0x43f579, 0x47f974, 0x47f98c, F7.1)
- [.532018] system 0, Data tables in the exe: 0x47ff78, 0x47ff88 / Metal order, 4 dwords each: resource codes 7, 6, 5, 4 ... (names 0x47ff78, R1)
- [.121379] system 0, Key code locations: 0x429c1e / Output of a building square (Formulas 2, 35) (names 0x429c1e, Formulas 2)
- [.204330] system 0, Developer labels in the code: Paying for things (0x430296) / Collect Req. Res (0x443935), Collect Material (0x4440a0) / Gathering ... (names 0x4440a0)
- [.507502] system 16, Game header (block 2): 0x14 / 4 / 0x47fb54 / Fast Production / 0 or 1 (F7.1) (names F7.1)
- [.510211] system 16, Player records (block 4): 0x09 / 1 / Unpaid / Bit 0 = upkeep could not be paid; ... (names 0x43fa10, Formulas 32)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x1 the selected territory of the world view ... (names 0x443d36)
- [.513521] system 16, Territories (block 11): 0x29 / 1 / Starvation / Index into 0x47f98c (morale) (names 0x47f98c)
- [.569611] system 16, Territories (block 11): 0x2A / 2 / Trade income / This turn's trade output, the sum of ... (names 0x42a312, treasury)
- [.516570] system 16, Buildings (block 9): 0x02 / 2 / Flags / 0x2 all materials received (construction site paid; labor ... (names Formulas 31)
- [.516903] system 16, Buildings (block 9): 0x04 / 1 / Type / Building type 1–34; 0 = record free; +1 ... (names Formulas 31)
- [.518078] system 16, Buildings (block 9): 0x16 / 2 / Upgrade progress / Labor put into a running upgrade, compared ... (names Formulas 31)
- [.573715] system 16, Territory squares: 0x06 / 2 / Energy value / The square's value of Formulas 1, set ... (names 0x429c1e, Formulas 2)
- [mghqw6rscwp.48370] system 13, U2 Main window: - Every item's stored rectangle (used for clicks) is H − 6 high, at ... (names treasury)
- [mghqw6rscwp.48713] system 13, U2 Main window: - A readout: a sunken box (0x44bcce) with its text (0x44fb7e). The box (x, ... (names treasury)
- [mghqw6rscwp.62664] system 13, U4 World map view: - Building icons (0x4318af, units mode, territory seen at level 2 or more): sprite ... (names 0x428d9a)
- [mghqw6rscwp.67479] system 13, U5 Settlement view: - Shift + press (not in the tutorial): the square information box (0x433d96: a ... (names 0x429c1e)
- [mghqw6rscwp.243564] system 13, U6 Dialogs: Keys in dialogs (session 89; menus_keys.json dialog_keys). None of the 63 dialog procedures (60 ... (names 14100)
- [mghqw6rscwp.16394] system 13, U6.2 In-game dialogs: 10400 3 Button Dialog (message box with three buttons, 0x45a5fc, proc 0x45a575, U8.1; uses ... (names 0x4460d7, 0x4461a4, sale offer)
- [mghqw6rscwp.227602] system 13, U6.2 In-game dialogs: Sale offer box of the buyer (template 10400, proc 0x45541a, opened at 0x446129 by ... (names 0x443f34, 0x4460a1, 0x4460ba, 0x4460d7)
- [mghqw6rscwp.228979] system 13, U6.2 In-game dialogs: Sale offer box of the seller (template 10400, proc 0x4551f4, opened at 0x4461f9 by ... (names 0x4461a4, R7)
- [mghqw6rscwp.72946] system 13, U6.3 Colony management dialogs: Behavior of 12500 and 12600 (proc 0x457aaa; opened by 0x433f8f: 12500 for a building ... (names 0x429d62, R1)
- [mghqw6rscwp.164106] system 13, U6.3 Colony management dialogs: Bars, readouts and queue of 12500/12600 (session 53; the share rules are B3). At ... (names 0x429d62)
- [mghqw6rscwp.74308] system 13, U6.3 Colony management dialogs: Behavior (0x45c497; list 0x45bfc7, details 0x45bd3c, commands 0x45c074; rules in the rules spec's section ... (names 0x4440a0)
- [mghqw6rscwp.185686] system 13, U6.3 Colony management dialogs: Behavior, Skirineen technology (template 10250, proc 0x4279cc; session 56): WM_ERASEBKGND 0x43b1e0, init 0x42777d, commands ... (names treasury)
- [mghqw6rscwp.76292] system 13, U6.3 Colony management dialogs: Behavior (0x426b88; init 0x42670a, commands 0x42697a): for the current territory only, and only the ... (names treasury)
- [mghqw6rscwp.31345] system 13, U6.3 Colony management dialogs: 14100 Transfer Materials (resource drop on a territory 0x434904, R6 and R7; proc 0x44ff1b) ... (names 14100, R6, R7, Transfer Materials)
- [mghqw6rscwp.77280] system 13, U6.3 Colony management dialogs: Behavior (0x44ff1b; init 0x44fd5f, commands 0x44fc4d; rules R7): opened by dropping a stockpile on ... (names R7)
- [mghqw6rscwp.385494] system 13, U6.3 Colony management dialogs: Drop messages (0x434904; rules R6, R7). A drop on a neutral territory or on ... (names R6, R7)
- [mghqw6rscwp.92221] system 14, U10 Art by screen: 9 / 0x481b6c / Oolan's Advice box from Transfer Materials (and 24 other sites) ... (names Transfer Materials)
- [mghqw6rscwp.92306] system 14, U10 Art by screen: 14 / 0x481bbc / Transfer Materials 14100 (and 7 other sites) / U6.3 (names 14100, Transfer Materials)
- [mghqw6rscwp.426597] system 13, U12 Screenshots: O072_dialog_14100_transfer.jpg / 14100 Transfer Materials / 14 / Transferring Materials form / 1024 × ... (names 14100, Transfer Materials)
- [mghqw6rscwp.426718] system 13, U12 Screenshots: O072_dialog_14100_sell.jpg / 14100 Transfer Materials / 14 / Selling Materials form / 1024 × ... (names 14100, Transfer Materials)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.building_efficiency | 0x4977ac | Formulas 2 .48406 |
| formula_tables.json | tables.tax_rate | 0x47f974 | Formulas 7 .53032, F7.1 .216044 |
| formula_tables.json | tables.metal_order | 0x47ff78 | R1 .156939 |
| formula_tables.json | tables.metal_value | 0x47ff88 | R1 .156939 |
| formula_tables.json | tables.square_kind_roll | 0x47f338 | Square types .50092, square kinds .528486 |
| formula_tables.json | tables.square_bonus | 0x47f2d8 | Square bonuses .50390 |
| formula_tables.json | tables.mountain_spread_chance | 0x47f4bc | W4 .153048 |
| formula_tables.json | tables.world_picture_heights | 0x47f6e0 | UI U4.6 .145445, table .149331 |
| formula_tables.json | tables.world_picture_peaks_ocean_and_swamp | 0x47f4e0 | UI U4.6 .145445, table .149331 (rows 0 ocean and 1 swamp) |
| formula_tables.json | tables.world_picture_peaks_forest_and_plains | 0x47f560 | UI U4.6 .145445, table .149331 (rows 2 forest and 3 plains) |
| formula_tables.json | tables.world_picture_peaks_kind_4 | 0x47f5e0 | UI U4.6 .145445, table .149331 (row 4) |
| formula_tables.json | tables.world_picture_peaks_mountains | 0x47f660 | UI U4.6 .145445, table .149331 (row 5 mountains) |
| formula_tables.json | tables.world_picture_patch_colors | 0x47f7a0 | UI U4.6 .146559, table .149767 (column headers) |
| formula_tables.json | tables.world_picture_patch_counts | 0x47f7b4 | UI U4.6 .146559, table .149767 |
| formula_tables.json | tables.world_picture_patch_sizes | 0x47f82c | UI U4.6 .146559, table .149767 |
| formula_tables.json | tables.world_picture_patch_percents | 0x47f8a4 | UI U4.6 .146559, table .149767 |
| formula_tables.json | tables.settlement_drawing_order | 0x480b54 | UI U5.2 .65542 |
| formula_tables.json | tables.settlement_drawing_place | 0x480a80 | UI U5.2 .65542, .212089 |
| formula_tables.json | tables.settlement_road_frame | 0x480b14 | UI U5.2 .65791 |
| formula_tables.json | tables.settlement_bonus_icon_frame | 0x480be4 | UI U5.2 .65996 |
| formula_tables.json | tables.terrain_color | 0x480c50 | UI .83271, .113424 |
| buildings.csv | (whole file), also read here by 0x429d62, 0x42a312, 0x43fa9a (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| races.csv | (whole file), also read here by 0x429d62, 0x42a312, 0x43f5dc, 0x443e91 (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| technologies.csv | (whole file), also read here by 0x4437dc, 0x443e91, 0x44dc78 (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x43f9c8, 0x43fa10 (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 13 | 0x47f974 | Tax rate by tax level | Documented | Formulas 7 |
| 14 | 0x47f98c | Morale penalty by starvation counter | Documented | Formulas 5 |
| 15 | 0x4977ac | Building efficiency table 11x11 | Documented | Formulas 2 |
| 67 | 0x47ff78 | Metal spending order and values | Documented | R1 |
| 125 | 0x445e6d | Set colony-wide tax level | Documented | P10 |
| 126 | 0x445eba | Set territory tax adjustment (-1, 0, +1) | Documented | P10 |
| 127 | 0x445f02 | Move resources by hand | Documented | R6 |
| 128 | 0x4460d7 | Offer resources for sale to another colony | Documented | R7 |
| 129 | 0x4460a1 | Store a sale-offer answer in the seller's answer cell (command 39) | Documented | R7 |
| 130 | 0x445fd6 | Complete a sale | Documented | R7 |
| 213 | 0x43fa10 | Main routine, call 63 "18": unit upkeep | Documented | Formulas 32 |
| 224 | 0x440405 | Economy step, call 4 "L-3": taxes, all territories | Documented | Formulas 7, F7.1 |
| 226 | 0x43fb19 | Economy step, call 6 "L-5": record each territory's food need (+0x674) and energy need (+0x678) | Documented | Formulas 5, F23.5 |
| 228 | 0x43fb62 | Economy step, call 8 "L-7": food eaten and starvation (message 43) | Documented | Formulas 5, F23.5 |
| 229 | 0x43fc2b | Economy step, call 9 "L-8": energy used and energy shortage (message 44) | Documented | Formulas 5, F23.5 |
| 239 | 0x47a8b2 | Message 1: Our units are complaining about the low pay! They will fight at half ... | Documented | Formulas 32 |
| 281 | 0x47aba6 | Message 43: The colonists in %s are starving. They need food! | Documented | Formulas 5 |
| 282 | 0x47abb8 | Message 44: %s is desperately short on energy. Some buildings may be forced to sl... | Documented | Formulas 5 |
| 286 | 0x47ac00 | Message 48: %s has been shipped from %s to %s. This costs %d credits. | Documented | F22.1 |
| 287 | 0x47ac12 | Message 49: A masterpiece was created in %s, raising morale. | Documented | Formulas 31 |
| 335 | 0x47af72 | Message 97: %s | Documented | F22.1 |
| 344 | 0x47bc47 | The colonists in %s are starving. They need food! | Documented | Formulas 5 |
| 346 | 0x480007 | Not enough money in PayForItem | Documented | F22.1 |
| 347 | 0x480026 | Not enough money in _SellMaterials | Documented | F22.1, R7 |
| 379 | 0x4a4a67 | You can only ship resources to territories that another colony owns. | Documented | R7 |
| 920 | 0x428d9a | Find a finished building of a given family in a territory | Documented | F7.1 |
| 940 | 0x429c1e | Output of a building square | Documented | Formulas 2 |
| 941 | 0x429d62 | Output of every bar of a building | Documented | Formulas 2, B10, Appendix |
| 946 | 0x42a312 | Apply production bars of a building (switch on bar type) | Documented | Formulas 2, 31, F23.5, Appendix Save file layout |
| 1090 | 0x4335f3 | Function | Documented | P10 |
| 1144 | 0x435d3e | Function | Documented | P10 |
| 1343 | 0x43f2bc | Whole square root (returns 2 for 2) | Documented | F7.1 |
| 1347 | 0x43f579 | Territory tax level: colony level + adjustment, 0-5 | Documented | F7.1 |
| 1348 | 0x43f5dc | Tax of one territory | Documented | F7.1 |
| 1352 | 0x43f9c8 | Function | Documented | Formulas 32 |
| 1353 | 0x43fa10 | Unit upkeep | Documented | Formulas 32 |
| 1354 | 0x43fa9a | Function | Documented | Formulas 5 |
| 1356 | 0x43fb19 | Function | Documented | Formulas 5, F23.5 |
| 1357 | 0x43fb62 | Function | Documented | Formulas 5, F23.5 |
| 1358 | 0x43fc2b | Function | Documented | Formulas 5, F23.5 |
| 1368 | 0x440405 | Taxes, all territories (L-3) | Documented | F7.1 |
| 1433 | 0x44346c | Log a shipment (up to 100 entries) | Documented | F22.1 |
| 1435 | 0x443536 | Report logged shipments as message 48 | Documented | F22.1, F23.2 |
| 1442 | 0x4437dc | Check technology and credits for a building or unit (no charge) | Documented | F22.1, F23.5 |
| 1447 | 0x443aec | Pay for a building or unit (credits, then materials) | Documented | F22.1 |
| 1448 | 0x443b45 | Function | Documented | R7 |
| 1449 | 0x443b8f | Function | Documented | R6 |
| 1450 | 0x443bb7 | Function | Documented | R6 |
| 1451 | 0x443c1e | SellMaterials: sale between colonies | Documented | F22.2, R7 |
| 1452 | 0x443d36 | Shipping route search (recursive) | Documented | F22.2 |
| 1453 | 0x443e2a | Shipping route tier 0-3 | Documented | F22.2 |
| 1454 | 0x443e91 | Shipping price per unit (route tier, player) | Documented | F22.1, Formulas 22 |
| 1455 | 0x443f34 | Shipping price per unit between two territories | Documented | F22.2 |
| 1457 | 0x443f96 | Pick the supplying territory for a shipment | Documented | F22.1 |
| 1458 | 0x4440a0 | "Collect Material": ship one resource into a territory from the owner's other territories | Documented | F22.1, F23.5 |
| 1525 | 0x445e6d | Function | Documented | P10 |
| 1527 | 0x445eba | Function | Documented | P10 |
| 1528 | 0x445ed8 | Function | Documented | P10 |
| 1529 | 0x445f02 | Function | Documented | R6 |
| 1530 | 0x445f7b | Function | Documented | R6 |
| 1531 | 0x445fd6 | Function | Documented | R7 |
| 1532 | 0x44604e | Function | Documented | R7 |
| 1533 | 0x4460a1 | Function | Documented | R7 |
| 1534 | 0x4460ba | Send command 39 (answer to a sale offer) | Documented | R7, Diplomacy |
| 1535 | 0x4460d7 | Function | Documented | R7 |
| 1536 | 0x4461a4 | Offer resources for sale (command 38) and wait for the answer | Documented | R7, Diplomacy |
| 1712 | 0x44dc78 | Time Dilation payout | Documented | Formulas 16, F23.4 |
