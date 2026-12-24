# 10 Missions, spying, black market, events, diplomacy

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/10_missions_events/README.md](../pseudocode/10_missions_events/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Missions (the Missions table, code mission list 0x4aec58; who may take one 0x455cde, 0x455c5c): each unit has one mission, set in its orders (U10, system 8). Warheads take none. There is no Cloak mission: cloaking is the Spy mission, and units on a covert mission (missions 1 to 6, 0x422ff1) never join a battle (Formulas 24, C4). Patrol, Suppress Population, Repair and Transfer are open to most units, Uncloak to Command Corps once Uncloaking is known; the covert missions and Shaman Dance depend on the unit and its race.

Missions are resolved in two passes each turn (F27.1, 0x451365): the first, before the economy step, handles Repair, Uncloak, Mechanical Sabotage and Transfer (F27.2 to F27.4, F27.7); the second, after unit upkeep, handles Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Shaman Dance and Build Settlement (F27.5, F27.6; effects in Formulas 27). A covert mission is first checked for capture (Formulas 13, 0x4511dc): the chance adds the spy's and the defender's race values, 10 if defenders are present and 10 per patrol, times the mission's risk factor, halved for a veteran and quartered for an elite spy. A caught unit is destroyed; one that is not caught acts again every turn it is in a territory where its mission works, and gains 30 to 99 experience points each time it acts while its experience is below 500 (0x451067; Steal Resources only when it takes something, Mechanical Sabotage and Shaman Dance never).

Diplomacy has no treaties (Diplomacy, black market and random events): a canned message (command 14) can change a computer colony's diplomacy value toward the sender and bring its answer, a declaration of war on the sender or the end of counting the sender as an enemy (on the host, when the message is taken from the message queue; F33.16, 0x415775), while custom texts and notices (commands 15 and 16) change nothing in the game, resources are sold to other colonies at a set price (R7, system 4; only human players make offers), and units are given away with the Transfer mission (F27.7).

The black market (Formulas 14, commands 41 to 44) is the Skirineen trader: information on a territory for 25 credits, resources at fixed prices (`formula_tables.json` skirineen_sale_price and skirineen_purchase_price), technologies from a list drawn once per turn (0x4273be), and 11 named mercenaries, each offered from a fixed turn and priced at 10 × the square root, rounded down, of its strength (mercenaries .80120, 0x427a34). It opens with its command (0x4359ac) or by itself on a visit turn (0x42b445). Every deal is logged (0x448491) and can cause a scandal, checked at the event step (0x448560): its chance depends on the kind of deal and the race, its severity sets the morale lost and the riot chance (`events.json` scandal_deals, scandal_severity).

Random events (Formulas 15, F15.1 to F15.8; event step 0x448774): after turn 8 with Random Events on, and never in the tutorial, one event a turn is picked evenly from eight (plague, crop plague, earthquake, ion storm, celebration, new resources, natives join, faulty scan; handlers `events.json` random_event_handlers); all but the planet-wide ion storm pick a random territory, and nothing happens if that territory does not qualify. The other event messages in the exe are never posted (Formulas 10 .55767, Formulas 15).

The message system that reports missions, deals and events (posting, the log, priorities, Message Viewing Options) is system 13 (Appendix: Event messages); the Skirineen and diplomacy dialogs are system 13 too, advisor and Skirineen clips system 15, the random generator system 2. Read in this order: the Missions table, Formulas 27 with F27.1 to F27.7 and Formulas 13, then the Diplomacy, black market and random events catalog with Formulas 14 and 15, then See also.

## Rules (spec catalog)

### [.36198] Movement, combat and missions (part)

[.38339] Missions

<!-- table .172441 rows .172442 .172503 .172562 .172836 .172903 .172973 .173104 .173180 .173258 .173340 .173453 .173533 .173616 .173711 -->
| Mission | Who can take it (code 0x455cde, 0x455c5c) | Effect |
| --- | --- | --- |
| Build Settlement (0x455de8, 0x451bd9) | Colonizers | Settles the territory (W1) |
| Spy | Scouts and Supernova Spyjets; infantry of a race with the infantry-spy ability (Uva Mosk); with Advanced Cloaking also every infantry unit and Sea Transports (not Colonizers) | Lets you view that territory. A spying unit is cloaked and doesn't fight (Formulas 24, 27) |
| Subvert | Scouts of a race with this ability (Re'Lu) | Formulas 27 |
| Poison Land | Scouts of a race with this ability (Cyth) | Formulas 27 |
| Steal Technology | Scouts, any race | If not caught, 20% chance to steal a technology the target knows and you don't (Formulas 27) |
| Steal Resources | Scouts of a race with this ability (ChCh-t) | Formulas 27 |
| Mechanical Sabotage | Scouts of a race with this ability (Maug) | Formulas 27 |
| Shaman Dance | Command Corps of a race with this ability (Uva Mosk) | Formulas 27 |
| Patrol | Any unit except warheads | Better chance to catch spies; −1 morale per patrolling unit (Formulas 6, 13) |
| Suppress Population | Any unit except warheads that hasn't moved this turn (0x455d08, 0x455df6) | P8 |
| Repair | A damaged unit that hasn't moved this turn | Removes all of the unit's damage at the next end of turn, then the mission ends (F27.2) |
| Uncloak | Command Corps, once you know Uncloaking | Each turn, each cloaked unit of another colony in the territory has a 1 in 2 chance of losing its cloak and having to fight; the Uncloak mission stays on (F27.3) |
| Transfer to (race) | Any unit except warheads (0x455d08); one entry per other race in the game (0x45625c-0x45629f) | Gives the unit to that colony at the end of the turn; it must be in their territory or an unowned one, and a ground unit must not be in an ocean territory; otherwise it stays yours and keeps the mission (messages 25–27) (0x451431-0x4515f2) |

[.173902] Warheads can't take any mission. The code has no separate Cloak mission: its mission list (0x4aec58) is No Mission, Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Mechanical Sabotage, Shaman Dance, Build Settlement, Patrol, Repair, Uncloak, Suppress Population and Transfer to each race. Cloaking is the Spy mission (Formulas 24), so the earlier "Cloak" row is removed.

### [.41082] Diplomacy, black market and random events

[.41124] There are no treaties: diplomacy is messages, trading resources and giving away units (0x447296, 0x4455ad, 0x4455f2, 0x4468ef, 0x4460d7, 0x451431).

[.41211] Diplomacy (Exe: messages are commands 14–16; a canned message (a clip message, command 14) can change the game through the computer colonies among its recipients: on the host, when the message is taken from the message queue, each of them may change its diplomacy value toward the sender, answer, declare war on the sender or stop counting the sender as an enemy (0x415775, called at 0x42aee2-0x42aee9; F33.16); custom texts and notices (commands 15 and 16) change nothing in the game, and the routine the computer colonies have for a custom text is empty (0x415a7a, called at 0x42afd6-0x42afdd); selling is R7; giving units is the Transfer mission)

[.41229] - Send canned or custom messages (insult, threaten, brag, complain) to any players; each plays one of the sender's race clips (Event messages: advisor situations 35–39). Computer players send these canned messages only as answers to one, by their own odds (0x415727, F33.16 .379612), and never a custom text; their notices and their video comments on events (0x415138) come unasked (F33.16). A message whose recipients include the local player opens a box titled "Message from the <sender's race>" with a random clip of the sender race's situation 39 and the text, closed with OK (0x42aefc; dialog 10200, proc 0x42abf6). Each such box costs two draws from the first generator on that machine: 0x42aefc first picks a clip of situation 39 itself (0x42af2e-0x42af42) and puts its file name in the box's record (+0), which the box procedure never reads, and the box then picks the clip it plays (0x42acbe). Then, on the host only, each computer colony among the recipients is handed the text through its personality's custom-message reaction (personality-table slot 5, with recipient, sender and text; 0x42afac-0x42afdd), which is the empty routine 0x415a7a for all five personalities, so computer players never react to custom messages.

[.41312] - Sell resources to another colony at a price you set; if they accept, you are paid at once and the buyer pays shipping. Only human players make offers: the offer (command 38) is sent only from the local player's screen (0x4461a4, called from 0x434a9f). An offer to a computer player is always declined: the host answers for it at once with "decline" (command 39 with 1, 0x446196; when the seller sits at the host, the drop is declined there without any command, 0x434a64-0x434aa8); a human buyer answers 2 to accept or 1 to decline (0x45541a), and on 2 the seller's screen sends 4 and the sale completes (0x4553ed).

[.41478] - Give a unit to another colony with the Transfer To mission: move it into an unowned territory or theirs, and they own it from the end of that turn (0x451431-0x4515f2). A ground unit in an ocean territory, aboard a ship, cannot be given (0x45147c).

[.41607] Black market (Exe: Formulas 14; commands 41–44) — the Skirineen, an eighth race that can't land:

<!-- table .41676 rows .41677 .41705 .41751 .41820 .41864 -->
| Deal | Price | Scandal risk |
| --- | --- | --- |
| Buy or sell resources | Fixed per unit (Formulas 14) | Medium (base 30%) |
| Buy information on one territory (lets you view it for the rest of the turn) | 25 credits | Lowest (base 15%) |
| Buy a technology | 5 × its research cost in credits (250 at level 1, 10,000 at level 6); the list shows a different price and offers only some technologies (Formulas 14) | High (base 40%) |
| Buy a military unit (lands where you choose) | 10 × the square root, rounded down, of the unit's strength rating (Formulas 14) | Highest (base 50%) |

[.41940] - Each deal can cause a scandal; the chance depends only on the kind of deal and the race (Formulas 14). A scandal cuts morale hard and can start riots that damage buildings (F28.4). Technology and unit deals cause worse scandals than information and resource deals; later scandals are no worse than the first.

[.42128] - Art objects have no set price between colonies: the seller names the price of any offer (0x4460d7, 0x443c1e). The Skirineen pay 75 credits for one, the highest price they pay for any resource (0x4781bc), and charge 125 (0x4781e8).

[.279251] - The black market also opens by itself (Exe, 0x42b445, run at the start of each local human's orders by 0x42b532): from turn 2 on, once the turn number reaches the next-visit turn (0x478eb4), the "Choose Your Poison" dialog opens with a Skirineen greeting. Each time the market opens, by itself or with the black market command (0x4359ac), and each time a game is loaded (0x4386fd), the next visit is set to the current turn plus the larger of 20 and (turn − 2 + random 0–4). On a visit that opens by itself it is drawn twice, once as the dialog opens (0x45df80) and again after it closes, after the 1-in-3 farewell draw (0x42b490, 0x42b4e0); the second draw stands. Every new game sets it the same way with the turn counter at 0 (0x42b526, called by the game reset 0x44195c, which the main routine runs before each game and the load routine before reading a save), so the first visit is on turn 20 (the 6 stored in the program is always overwritten before play). Left alone, visits come on turn 20, then turns 40–42, then about turns 78–86, and so on, each gap about as long as the game so far. The next-visit turn is not saved with the game.

[.42215] Random events (Exe: which events and how often, Formulas 15; sizes F15.1–F15.8) — can be turned off in setup:

<!-- table .42266 rows .42267 .42283 .42367 .42448 .42500 .42541 .42581 .42631 .42663 -->
| Event | Effect |
| --- | --- |
| Plague | Kills a quarter of the colonists when it starts, and a quarter again next turn half the time; moving colonists out always spreads it (F15.2) |
| Crop plague | Burns half the territory's stored food once (exactly half only below 65,536 food); it never spreads (F15.3) |
| Earthquake | Each building: 25% chance of 50 labor of damage, repeated while the rolls succeed; no colonists die (F15.4) |
| Ion storm | Blocks Orbital Surveillance for one turn (F15.5) |
| Celebration | At morale 90+, colonists donate the larger of 50 credits and colonists ÷ 10; morale goes to 100 (F15.6) |
| New resources | A settled territory gains a bonus square of a random type (F15.7) |
| Natives join | At morale above 80, (1 to 10) × morale colonists join, up to the free housing (F15.8) |
| Faulty scan | A settled territory loses one bonus square of a random type completely (F15.7) |

[.42711] - Q: Answered: one event is tried each turn after turn 8, all eight types equally likely, and it does nothing if the territory it picks doesn't qualify (F15.1).

## Code behavior (spec Formulas)

### [.54971] 10. Corrections and additions to the catalog (part)

[.55767] - The exe also holds messages for tidal waves, solar flares, hurricanes, a sea beast, a wave of romance, loyal infantry and gentle rainstorms, but no code ever posts them: they are unused leftovers and are not part of the game. Colonists defecting with a technology is real (Formulas 28).

### [.58837] 13. Spying

[.58848] Each turn a spy can be caught with this chance (%) (0x4511dc, 0x451851):

<!-- code .58900 -->
```
\text{catch} = \frac{(S_{spy} + S_{defender} + 10_{\text{if defenders present}} + 10 \times \text{patrols}) \times F_{mission}}{2^{\text{experience level}}}
```

[.59058] - S spy race: row 42 of the working race table 0x4b8600 for the spy’s owner (0x450f6e), 10, Tarth 30 with Standard racial abilities. S defender race: row 43 for the territory’s owner (0x450f88), 0, Maug 10 with Standard racial abilities. Defenders present and patrols are counted over the territory's defender list (+0x76), whoever owns the units; a warhead (unit class 9) counts as neither (0x450f99-0x450fa0). In an unowned territory (Steal Resources is checked there, F27.6) the defender race is read for owner −1, from the byte at 0x4ed2b0 just in front of the player records, which lies inside the 50,000-byte picture buffer 0x4e11a8, and only the Select Your Race still (200 x 248 pixels, read whole into the buffer by 0x4546ad, 0x4547fc) reaches that byte: it is 0 until a race still has been shown since the program started, then 207 (the stills of ChCh-t, Cyth, Human, Maug, Tarth and Uva Mosk) or 241 (Re’Lu), read signed as race 0, -49 or -15 (0x450f76-0x450f88). The term is then race 0’s spy catching bonus (row 43), row 36 race 0 (always 0) or row 40 race 6 (the Uva Mosk column of the battle move delay: -1 with All have best or with One race ChCh-t, else 0); should that make the chance below 0, the roll is compared with it as an unsigned number and the unit is always caught (0x451207-0x451209).

[.59114] - Mission factor F: spy 1; steal technology and subvert 2; sabotage, poison land and steal resources 4 (0x451868, 0x4518bb, 0x4519af, 0x451639, 0x451a71, 0x451af7).

[.59217] - Veteran spies are caught half as often, elite a quarter (0x4511f5, 0x4511f9).

### [.59275] 14. Black-market scandals

[.59302] - Chance per deal (%) = base × race factor ÷ 100, rounded down; the race factor is row 45 of the working race table 0x4b8600 for the colony that made the deal (Human 150% with Standard racial abilities, so a Human information deal has 22%, not 22.5%; 0x4485a4-0x4485c7). The roll (0x448560) also adds a credits field of the deal log ÷ 20, but nothing writes that field (the logger 0x448491 stores colony, territory and kind only), so the money involved never changes the chance. Base: information 15, resources 30, technology 40, units 50 (0x4808b4). Deals are logged per colony (table 0x574c5c, 25 entries each), one entry per territory and kind of deal, and rolled in the next turn's random-event step (0x448560, first step of 0x448774, every turn, F23.2), after which the log is cleared (0x448525). So several deals of one kind in one territory in one turn make one roll, and once a colony has 25 entries its further deals that turn make none.

[.59443] - Severity = deal severity: information and resources 1, technology and units 2. The roll (0x44861c) adds a per-colony count (player +0xa) and caps the sum at 4, but nothing writes that count: it is zeroed with the player records when a new game is set up (0x4419e8) and only saved and loaded after that. So scandals do not grow worse, and severities 3 and 4 never occur.

<!-- table .59588 rows .59589 .59670 .59691 .59714 .59737 -->
| Severity | Morale lost here | Morale lost in your other territories | Riot chance |
| --- | --- | --- | --- |
| 1 | 20–39 | none | 5% |
| 2 | 30–59 | 10–19 | 10% |
| 3 | 50–99 | 25–49 | 20% |
| 4 | 80–159 | 50–99 | 50% |

[.541747] - Scandal effects (Exe, 0x448560; table 0x4808c4, three words a row by severity): with a = the row's first word, the scandal's territory loses (random below a) + a morale, cut from the signed morale byte, so a result below −128 wraps round to a high value before it is held at 0 or more (0x448680), and the colony that made the deal (the log entry's colony) gets message 70. Then, if a draw below 100 is under the riot chance, a riot breaks out there: (a random number below (colonists + 3)) ÷ 4 colonists die, rounded down (message 62 to the territory's owner at the time of the roll, who is not the deal's colony when the territory changed hands since the deal; "The madness has killed %d colonists!"), and each building may be damaged as in any riot (0x440045, F28.4). With b = the row's middle word (0 = none), each other territory of the same colony loses (random below b) + b morale, and that cut is not held at 0, so morale there can go below 0 and, being one signed byte, wraps round to a high value below −128 (0x448730). A morale below 0 is read as a signed number everywhere: the next morale step holds its sum to 0–100 and then to at most the current morale + 10 (0x43fd2c, 0x43feb7), so a morale below −10 comes out exactly 10 higher, still below 0, and one from −10 to −1 gets the usual result (the step of a colony whose working race table row 21 is 0, the Cyth with Standard racial abilities, takes 80 as the current morale, 0x43fd67, 0x43fd72); the territory’s Morale box and the Statistics list show the negative number (0x4337bd, 0x458877); the happy icons use the same formula (0x440122), whose happy share is 25% down to −18, less than that from −19 down and below 0 from −49 down, so only the one happy icon of a territory with colonists is left; and the riot test (0x44035d) and the test for warning message 66 (morale below twice the riot threshold, 0x4403e5) compare it signed; defections have no morale test of their own (F28.3). A cut territory with no colonists gets morale 100 at once from its worker assignment (0x4281e6). The other territories are those owned by the colony that made the deal (0x448715-0x44871e), and the walk runs from territory record 0 through the territory count, so record 0, which is not a map territory, is cut too, with its draw, when its owner byte (+0x20) equals that colony (0x4486fd). In a new game that byte is −1 (the world build's records step sets it, 0x43c20c, and game setup does not write it again), so record 0 is never cut; after a saved game is loaded it is 0 (the reader clears every record and does not load record 0, 0x437ea3), so the deals of colony 0 cut it, with a "Scandal5" draw. Each territory cut has its workers reassigned at once (0x4281d3, 0x448734), and after the riot and these cuts so does the scandal's territory (0x448749), whether or not b is 0. Draw order per logged deal: "Scandal", "Scandal2", "Scandal3", "Scandal4" and then one "DoRiot" for each square holding a building (0x440045) only for a riot, then, when b is not 0, "Scandal5" for each other territory of the colony in territory order (session 74).

[.79735] Skirineen prices (code). Information on a territory costs 25 credits (picked in the Skirineen Spy Report Selection dialog, which offers only territories the buyer sees below level 3; 0x426460): the buyer's seen level of that territory becomes 3 at once, until the next recompute (F23.6), and the deal is logged for the scandal roll at the buyer's home territory number as it stands at the purchase, not at the territory bought, so its scandal strikes that territory, whoever owns it at the roll (0x45dbb8; 0x45dbe4-0x45dbf1). Once the home territory has been forgotten (home number −1, start-of-turn step 0.8, 0x44291b), the deal is logged with −1 and the roll skips it, so it never causes a scandal (0x4485d9-0x4485de). Asking for a report with fewer than 25 credits is refused at once (0x45dcb2), and when no territory is left below level 3 there is nothing to offer ("You have seen the entire planet!"). Each purchase is its own command (41 resources, 42 units, 43 technologies, 44 information) and is refused if the treasury can't pay (command 42 only after making the unit, which stays, F14.1), except the resource trade: command 41 (0x426620; sender 0x446234, receiver 0x446203) adds the amount to the territory's stock (a sale is a negative amount) and moves the credits at the table's prices (sales 0x4781bc, purchases 0x4781e8), but checks neither the stock nor the credits. The command carries the resource, amount and territory as 16-bit words and the other machines read the amount as signed (0x4469c9-0x4469d9, 0x44621e), while the trader's own machine applies the full amount (0x446259), so an amount outside −32,768 to 32,767 changes different stocks and treasuries on the machines of a network game. When the credits are short it only writes a line to DEBUG.TXT: the resources arrive and nothing is paid, and the deal is still logged for the scandal roll (0x426677, Formulas 14). The trade dialog opens only for a territory you own (0x42670a; otherwise Oolan's Advice: "You cannot buy or sell resources from a territory that you do not own.") and keeps its amounts (0x4269c6) within the credits and sends all sales before the purchases. Each amount chosen in it is cut (0x4267b6): a purchase first buys back what was sold earlier in the same dialog, at the price it was sold for, then buys at the purchase price, both only as far as the credits go; a sale first sells back what was bought earlier in the dialog, at the price paid, then sells at the sale price, never more than the stock. Selling a resource whose stock is exactly 0 is refused ("The resources you are trying to sell must be in another territory", 0x42697a); a negative stock is not refused (0x426b17-0x426b1f); buying when one unit costs more than the credits left is refused ("You do not have enough money to buy these resources"). A bought technology is learned at once, and its scandal roll is made in your home territory as it stands at the purchase, and not at all once the home number is −1 (code 0x4275ed; 0x42762a, 0x4485d9). A technology costs 5 × its research cost in credits. Resources trade at fixed prices per unit:

<!-- table .79900 rows .79901 .79954 .79967 .79994 .80009 .80027 .80045 .80071 .80097 -->
| Resource | Skirineen pay you | You pay the Skirineen |
| --- | --- | --- |
| Food | 1 | 2 |
| Energy, wood, iron | 1 | 3 |
| Steel | 2 | 15 |
| Endurium | 4 | 30 |
| Triidium | 6 | 75 |
| Electronic parts | 2 | 10 |
| Anti-matter pods | 5 | 20 |
| Art objects | 75 | 125 |

[.425031] Skirineen technology offers (code; dialog init 0x42777d, commands 0x427824, list 0x4273be). The list is drawn once per turn: it is drawn again only when the turn number differs from the turn of the last draw (0x47823c, 0 at program start), and nothing resets that mark, so after a new game or a load at the same turn number as the last list drawn in this run of the program, the earlier list is shown again with no draw (0x4273d2-0x4273dd): each technology the colony does not know, in number order from 1 to 35, takes one draw of the first generator (0x440696) before its level is tested, and is offered when that draw's two low bits are 0 (a 1 in 4 chance) if its level allows it this turn: level 1 only before turn 40, level 2 from turn 10, level 3 from turn 20, level 4 from turn 40, levels 5 and 6 from turn 60; level 7 and above never. At most 16 are offered: the walk stops at the 16th, so later technologies take no draw (0x4274e7). The list shows each as "name @ price credits" with price = 4 × research cost + 250, and Buy is refused with a message when the treasury is below that price. The purchase itself (command 43, 0x4275ed) charges 5 × research cost and silently does nothing when the treasury is below that. So the shown price is too high for levels 1 and 2 (450 and 650 shown, 250 and 500 charged), right for level 3 (1,250), and too low from level 4 up (2,250 shown, 2,500 charged), where a colony holding the shown price but not the charge gets nothing. After Buy the chosen technology leaves the list whether or not the purchase went through (0x42790b, 0x4274fb), so a colony that holds the shown price but not the charge loses the offer until the list is drawn again.

[.80120] A unit costs 10 × √(strength), the root rounded down to a whole number before the × 10 (0x427a53-0x427a5a), where strength = attack × defense × hit chance ÷ fire delay for your race (warheads ÷ 10). F14.1 Mercenaries (Exe; offer list 0x427a62, table 0x478268, purchase 0x427fc0). Units are sold as 11 named mercenaries, each offered from a fixed turn (game turn counter 0x4ed500 at least the listed number) until that colony buys it; each colony can buy each mercenary once (player +0x3e bit). The list shows the newest offer first, each as the unit type's name with the price on a second line (0x427bf9); the mercenary's name is not shown in the list. The Guns of Fear, Laser Squad, turn 4; Tread Squad, Laser Cannon, 8; Force Eleven, SAM Trooper, 12; The Fierce Group, Fusion Cannon, 16; The Eliminators, Sea Transport, 20; Squad Peril, Battle Trooper, 30; Bloodmaker 4, Disruptor Cannon, 36; World Mucker, Shockwave Dreadnought, 45; Group Ultimate, Assault Trooper, 50; Justice Reborn, Shockwave Carrier, 60; The Mashers, Holocaust Cannon, 75. The unit is created in the territory you choose, subject to the unit limits of F12.2, and is given the mercenary's name (unit +0xb, copied at 0x428037 from the name list 0x4a13b8 by offer number). It is also given the covert mark (unit +0x2 bit 0, 0x428072), so other players' unit counts (0x430f04) leave it out until the next step 7 resets the mark (Appendix, unit +0x02). Each record of the table 0x478268 also holds a name of its own at +0xa: Beverly's Hillbillies, Tanks for the Memories, Hamurabi's Heroes, Dangerous Machines, Lucky Lucy, Dick's Deadly Dudes, Treads o' Dread, Sea Owner, Jane's Ultimates, Eat Birds!, Stainless Steal Death. No instruction reads those names (every reference to the table reads the turn +0, the unit type +4 or the word +8, which is 0 in every record and goes to unit +0x28); until session 78 this rule listed them as the mercenaries' names. The purchase (0x427d5b) is refused when the treasury is below the price; when no territory can take the unit the deal is called off ("That territory already has enough military units!"), and closing the landing dialog cancels the sale. Neither costs anything. When the unit cannot be created (0x422656 returns none, for example with every unit record in use) the purchase does nothing and nothing is shown, although the buyer has already chosen the territory (0x427ffe; the landing dialog 9875 is closed, Build Unit 12700 closes after the purchase, 0x427f01). The purchase command makes the unit before it tests the treasury (0x427ff5, 0x428004): with the treasury below the price the unit stays, but nothing is charged, the unit keeps its ordinary name, the offer is not marked bought and the deal is not logged; only a DEBUG.TXT line is written (0x4280b5). Both senders test the treasury against the same price first (0x427e34, 0x417bd4), so this happens only on a machine whose copy of the buyer's treasury differs. A completed purchase is logged for the scandal roll in the landing territory (0x4280a0).

[.426029] Where a bought mercenary may land (landing dialog init 0x427181, commands 0x427211; marking 0x427018): in each of the colony's own territories where the unit could be created (0x422521, F12.2), and in each unowned ocean territory next to any territory of the colony (whether or not that territory has room, 0x42708e) if it has cells, is not flagged +0x1d bit 0 and passes the same check. A land unit (movement type 1) landed in an ocean territory is put aboard a Sea Transport there at once (0x42808f, F12.2); the result is not read, the landing check having required a transport with a free slot. Every other territory is barred (+0x1c flag 0x4). The lowest-numbered allowed territory is chosen first (0x427140); with none allowed, the dialog closes and nothing is bought, but its init still makes its 1 in 5 draw of the first generator (0x4271c6, after the EndDialog at 0x4271b9), so a Skirineen situation 9 clip may play in the black market dialog before the "Nowhere To Place Unit" box (0x427e82). OK lands it in the chosen territory; Cancel buys nothing.

[.810107] The marking and the first pick walk the territory records from record 0, which is not a map territory (0x42702e, 0x427059, 0x42714c). After a saved game is loaded that record is all zeros (the reader clears every record and reads from record 1 on, 0x437eb6, 0x437ebe), so it reads as an ocean territory of colony 0 with no units. When the local colony is colony 0 and the mercenary is a ship (Sea Transport, Shockwave Dreadnought, Shockwave Carrier), the room check passes there (0x422596-0x4225ec), so record 0 is allowed and, being the lowest, is chosen first (0x427159-0x427161): OK without a map click buys the ship into record 0, off the map (0x427fc0, 0x422656). In a new game the record's owner byte is -1, so this cannot happen (from the code, not checked in play).

### [.59761] 15. Random events

[.59780] - Events start on turn 9 if Random Events is on, and never in the tutorial (0x44877d-0x448796). Each turn one event is drawn evenly from eight (0x4487a9, 0x4808e4): plague, earthquake, crop plague, ion storm (no satellites), faulty scan (a resource bonus disappears, 0x43c53e), celebration, new bonus square, natives join. The event tries a random territory and does nothing when that one does not suit it; only the ion storm is planet-wide and picks none (F15.5).

[.60021] - The other events (romance, rainstorms, loyal infantry, hurricanes, sea beasts, tidal waves, solar flares) never happen: their messages are in the exe (0x47a8a0), but no call of the two posting routines (0x437021, 0x437118) posts them.

[.190189] F15.1 Event step (Exe, 0x448774, 0x447eb7; answers GAP-09 with F15.2–F15.8). After turn 8 with Random Events on, and never in the tutorial (0x499c20; the step then runs no events either), one event is created each turn: a draw below 100 ("CreateRnd") is compared with 100, so it always passes but uses one draw, then its type is picked evenly from the eight (random below 8, plus 1; handlers 0x4808e4), and then every active event runs. Each new event except the ion storm picks its own territory at random from all territories, settled or not, land or ocean; the ion storm is planet-wide and draws none (0x4483ab, F15.5). If the territory picked doesn't meet the event's conditions below, the event does nothing and is dropped without a message, so many turns pass with no event at all. Skirineen scandals (Formulas 14) are checked in the same step, just before. The code keeps up to 50 events but only runs the first 25. The event slots are not in a saved game, and nothing clears slots 0–24, the ones that run (slots 25–49 are the bytes of the Skirineen deal log and are cleared with it, .540015): not the start of a new game, not a load (0x44195c, 0x438579). So events still running when another game is started or loaded in the same run of the program go on in that game, and a game loaded after the program was started again has none, whatever was running when it was saved (F15.5).

[.190828] F15.2 Plague (Exe, 0x447f22, 0x43f72c). Needs a settled land territory with more than 50 colonists. It gets a length of 2 or 3. At each event step while it lasts: if the territory has fewer than 50 colonists it is cured; otherwise the length drops by 1 and, if still above 0, a quarter of the colonists die (rounded down), the territory’s automatic worker assignment runs (0x447fe1), and message 71 gives the deaths and the turns left, else it is cured (message 72). So it kills a quarter on the turn it starts and a quarter again next turn half the time. Moving colonists out of a plague territory always spreads it (message 73): the destination gets a plague of length 2, which kills a quarter of its colonists at the next event step if it has 50 or more, then ends.

[.191532] F15.3 Crop plague (Exe, 0x448417). Needs a land territory with an owner and some food stored; colonists are not asked for (0x44844a-0x448457). Half the food (the 32-bit stock shifted right by one, so rounded down) is named in message 74, but only the low 16 bits of that half, read as a signed number, are taken off the 32-bit stock (0x448460, 0x448474-0x448477). Below 65,536 food that burns the half once; from 65,536 up the amount taken is the half brought into the range −32,768 to 32,767 by adding or subtracting a multiple of 65,536, so from 65,536 to 131,071 food it is negative and the stock grows (a half of 40,000 takes −25,536). In play that cannot happen, because every stock is cut to 10,000 before the event step (0x440456, F23.1) and only the 100 of Time Dilation can come on top (0x4420f3). In every case the territory's automatic worker assignment then runs (0x44847f). The crop-plague icon shows until step 7 of that turn (0x44208c), and only while the territory has Wood in stock, because it is drawn with the Wood slot of the stockpiles (0x431b4a, 0x431b89-0x431bc5). No code spreads it.

[.191838] F15.4 Earthquake (Exe, 0x448271). Needs a territory with colonists. Each building there has a 25% chance of 50 labor of damage, repeated while each new 25% roll succeeds, up to its full labor cost (F28.4). No colonists die. Message 75 names the damage as a share of the labor already built in the territory: under 20% "almost no", then "noticeable", "sizable", "tremendous", "horrible" for each further 20%, and "catastrophic" at 100%. With no damage the word is "no" ("has suffered no damage"; word table 0x4a1314, entry 0). Before the message the territory's automatic worker assignment runs (0x44837a).

[.192342] F15.5 Ion storm (Exe, 0x4483ab). Planet-wide: every player is told (message 76) and Orbital Surveillance sees nothing until the next turn's event step, when the storm ends; it lasts one turn. The storm's event record counts down from 2 (+8; 0 for a new event, 0x447eb7): the first run sets the storm flag (0x571da0 bit 0) and recomputes visibility (0x441d36), the next clears both and frees the record (0x447efd). Since only one event is created a turn, a second ion storm can only arrive in the event step where the first ends; it goes into the first free slot of the 50 (0x447eb7), and slots 0–24 run in order (a slot of 25 or later never runs, Appendix .540015). In a slot before the first storm's, it finds the flag set, ends the storm itself (flag cleared, visibility recomputed) and is dropped with no message; the first storm's record then ends as usual. In a slot after it, the first storm has already ended, so the second starts a new one-turn storm with message 76. The storm flag is saved but the event record is not (F15.1): a game saved during a storm and loaded after the program was started again keeps the storm until the next ion storm event, which finds the flag set, ends the storm and is dropped with no message. While the program keeps running, the first storm never ends early. (Corrects the earlier medium-confidence "can end it early"; session 66.)

[.192623] F15.6 Celebration (Exe, 0x44800e). Needs a settled territory with colonists and morale of 90 or more. The colony gains the larger of 50 credits and colonists ÷ 10 (message 84), and the territory's morale is set to 100, after which the territory's automatic worker assignment runs (0x448099).

[.192842] F15.7 New resources and faulty scan (Exe, 0x4480bf, 0x43c4a4; 0x44813d, 0x43c515). Both need a territory with colonists and pick a bonus type evenly from iron, endurium, energy, food and wood. New resources: starting at a random square and moving forward (wrapping round the 36), the first square of the matching type that has no bonus gets one: food on clear, energy on rough, endurium on lightly wooded, wood on densely wooded, iron on rocky (message 85). Faulty scan: starting at a random square ('RemoveB') and moving forward in the same way, the first square holding that bonus loses it completely (message 79), although the message says the bonus is only smaller. If no square fits, nothing happens and no message is sent.

[.193495] F15.8 Natives join (Exe, 0x4481bb). Needs a territory with colonists, room left in its housing and morale above 80. (1 + a random number below 10) × morale colonists join, cut to the free housing room (message 86). Before the message the territory's automatic worker assignment runs (0x44824b).

### [.73342] 24. Technology visibility and the Maug bonus (part)

[.81087] - Cloaking in the code is the ability to take the Spy mission, and units on a spy mission don't fight (C4). Scouts, Supernova Spyjets and the infantry of a race whose working race table row 48 is set (the Uva Mosk with Standard racial abilities; 0x455c8a) can always do it; Advanced Cloaking adds every infantry unit and Sea Transports (but not Colonizers). Uncloaking lets Command Corps take the Uncloak mission (0x455c5c-0x455cc2, 0x42bcd6-0x42bcf8, 0x455e06-0x455e22).

### [.75517] 27. Mission effects

[.75537] Every covert mission first checks whether the unit is caught (Formulas 13); a caught unit is destroyed and both players are told. In the Who column below, a race names the holder of the ability with Standard racial abilities: the test reads the unit owner’s column of the working race table 0x4b8600 (rows: Spy 48, Subvert 41, Poison Land 50, Mechanical Sabotage 52, Steal Resources 53, Shaman Dance 51; 0x455c8a, 0x455d41-0x455dbd). If it isn't caught:

<!-- table .75687 rows .75688 .75724 .75798 .75866 .75973 .76079 .76232 .76463 .76598 -->
| Mission | Who | Risk factor | Effect |
| --- | --- | --- | --- |
| Spy | Scouts, Uva Mosk infantry, Spyjets; with Advanced Cloaking also all infantry and Sea Transports (0x455c9a-0x455cb6) | 1 | You can view that territory |
| Subvert | Re'Lu Scouts | 2 | Target territory morale −20 (minimum 0) |
| Steal Technology | Scouts | 2 | 20% chance (every race) to gain a technology the target knows and you don't |
| Poison Land | Cyth Scouts | 4 | Burns half the target's stored food once, at the next turn's event step; it does not spread (F27.5) |
| Steal Resources | ChCh-t Scouts | 4 | Takes 3/4 of one of the target's stockpiles, usually the largest (any resource except credits; F27.6) and delivers it to your nearest territory |
| Mechanical Sabotage | Maug Scouts | 4 | Hits the oldest artillery, aircraft or warhead there: a warhead is captured and joins the territory’s invaders, so that it normally strikes there in the same turn’s battles, anything else is destroyed. With none, the oldest finished mine, power plant, Art Complex, factory, Missile Base or Anti-Colony Assault Silo takes 50 labor of damage, plus another 50 with a 25% chance, repeated (F27.4) |
| Shaman Dance | Uva Mosk Command Corps | — | 50% chance to reveal a bonus square of a random type (food, energy, wood, iron or endurium) |
| Build Settlement | Colonizer | — | Claims a neutral territory (or settles your own) |

[.76681] Spy, Subvert, Steal Technology, Poison Land and Steal Resources give the unit experience each turn it acts and is not caught, that is only in a territory where its mission works (F27.6) and only while its experience is below 500 (0x45106e) (Formulas 11; Steal Resources only when it takes something, F27.6); Mechanical Sabotage, Shaman Dance and Build Settlement give none.

[.183219] F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in two passes. The first runs before the economy step and handles Repair, Uncloak, Mechanical Sabotage and Transfer. The second runs after unit upkeep and handles Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Shaman Dance and Build Settlement. Patrol and Suppress Population have no pass of their own: they act through spying, morale and defections (Formulas 6, 13, 28). Units are handled in the order of the unit list 0x4de8e8, rebuilt each turn (0x442be2; with the building list, 0x442c6b): all 560 unit slots sorted by the unit's serial number (unit +0, lowest first; each new unit takes the next number of the counter 0x571da6 of the colony that owns the territory where it is made, 0x422656, F12.3). The order is not random: the same units always come in the same order, and units of different colonies with the same number come in an order set by the sort routine (0x464ab4). The building list 0x4dd948 (0x442c3c) is all 1,000 building slots sorted by building number (+0); buildings with the same number (empty slots, and buildings of different colonies once one colony's counter runs into the next one's numbers, F23.5) come in an order set by the same sort routine (0x464ab4). Neither list is shuffled: no random number is drawn (0x442c6b).

[.183777] F27.2 Repair (Exe, 0x4513f5). In the first pass, a unit on Repair loses all its damage at once, whatever the amount and wherever it stands; message 24 is posted, if it had any damage (0x4513f5), and its mission returns to none. Repair can be ordered only for a damaged unit that still has all its move points (0x455dc8), and moving the unit cancels it (0x42296e). No other code lowers a unit's damage between battles. The damage field (unit +0x2C) has only two writes: this one (0x4513fc) and the after-battle step (0x42cbe0, F20.4). New units start at 0 because they take a cleared record (0x42212f, 0x42228d), and Load Game restores the saved value (0x437d05). Repair takes one end of turn. Step 7 also puts every damaged unit that is not on a covert mission onto Repair by itself (F23.4), so a damaged unit that doesn't move is fully repaired a turn after its battle.

[.184355] F27.3 Uncloak (Exe, 0x4510df). Every turn in the first pass, each unit of another colony in the Command Corps' territory that is on any covert mission (missions 1 to 6: Spy, Subvert, Poison Land, Steal Technology, Steal Resources and Mechanical Sabotage, 0x422ff1), not only a Spy mission, loses its mission with a 1 in 2 chance (one 'Uncloak' draw per such unit, the territory's invaders first, then its defenders), so it is seen and must fight. The Uncloak mission is not cleared and works again next turn.

[.184701] F27.4 Mechanical Sabotage (Exe, 0x451622, 0x4512c9, 0x45130a). It acts only in a territory owned by another colony (not the saboteur's own, not an unowned one; 0x451622-0x451633), after the caught check (risk 4, 0x4511dc). Target: the oldest (lowest unit number) artillery, aircraft or warhead in the territory's defender list (+0x76; its invaders are not searched, 0x4512d7); a warhead changes owner to the saboteur's colony and moves from the territory’s defenders (+0x76) to its invaders (+0x7a, 0x4516a1-0x4516b6), anything else is destroyed. The mission pass comes before the battles, so a captured warhead normally strikes the territory it was taken in the same turn, for the saboteur's colony (0x42f412-0x42f45c). With none, the target is the oldest finished building of the mine, power plant, factory or missile families (2, 3, 4 and 10, 0x45132f-0x45133f, so the Art Complex and the Anti-Colony Assault Silo count too): it takes 50 labor of damage, then another 50 with a 25% chance, repeating until a roll fails or the damage reaches its full labor cost. What building damage does is F28.4. The mission is never cleared and gives no experience: a saboteur that is not caught acts again every turn (no write of unit +0x25 and no 0x451067 call between 0x451622 and 0x4517a5).

[.185301] F27.5 Poison Land (Exe, 0x451a5a). A successful Poison Land starts a crop-plague event in the target (0x447e60). When all 50 event slots are taken no plague starts, but messages 17 and 16 and the experience are still given (the result of 0x447e60 is not read, 0x451ad0). It runs at the next event step that runs events (after turn 8, with Random Events on and outside the tutorial, 0x44877d-0x448796) and burns half the stored food once (Formulas 15); with Random Events off it never runs and keeps its event slot, one of slots 0–24, for the rest of the game (.540015); the 2-turn length stored with it is never read, and the plague does not spread.

[.435527] F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk factor in the table, Formulas 13). Spy, Subvert, Steal Technology and Poison Land act only in a territory owned by another colony; Steal Resources in any territory that is not the unit's own, unowned ones included; Shaman Dance anywhere, with no caught check and no experience. None of these missions ends by itself: a unit that is not caught acts again every turn, and gains experience each time it acts, while its experience is below 500 (0x451067, test at 0x45106e; Steal Technology also when its 20% roll fails, 0x4518e5, the experience draw 0x45107d coming after that roll and the technology pick; Steal Resources only when it takes something). A caught unit is removed (0x4227fb); its colony gets message 6 when it is infantry, Command Corps or a Scout (unit class 1, 6 or 7) and message 7 otherwise (a Spyjet, or a Sea Transport that spies with Advanced Cloaking), and the territory's owner gets message 8. Messages 11 and 12, written for a caught subverter, are never posted. Spy: message 5 to the spy's colony. Subvert: messages 13 and 14; the target's morale −20, not below 0. Steal Technology: a 20% roll (race row 44). On success the code starts at a random technology number (0–35) and walks forward, wrapping round, to the first technology the victim knows and the thief does not (0x450fc8; defections use the same pick, Formulas 28), so a technology that follows a long run of shared ones is likelier to be taken. The thief learns it (message 9), or gets message 10 when there is none. Technology 0 (Nothing) is in the walk too: when the victim's known bit for it is set and the thief's is not, the pick returns 0, which reads as none, so the thief gets message 10 (0x45100e, 0x45101c); that bit is set when technology 0 is learned, for example by the GHOTI code when nothing is being researched (0x444853). Poison Land: message 17 to the poisoner and 16 to the victim (0x451a92, 0x451ac6), then the crop plague of F27.5. Steal Resources: the goods go to the thief's own territory nearest the target by the route search (0x45115a: from the target, range 100, mode 3; only a territory the search reaches counts, so one farther than 100 is never chosen, and on equal cost the lower territory number wins); with none, nothing happens. The code walks the resources from food to art and switches to a resource whenever its stock is more than 3/4 of the stock of the one picked so far, so it does not always take the largest; it moves 3/4 of the picked stock, but only the low 16 bits of that amount, read as a signed number, are taken from the target and added to the thief’s territory (0x451b5f-0x451b7f), so from a stock of 43,691 or more the amount moved is wrong and can be negative, moving goods from the thief’s territory to the target, while messages 18 and 19 show the full amount (0x451b8d). In an unowned territory the owner is −1, so a caught thief's message 8 and the victim's message 19 go to player −1 (0x4512a2, 0x451bc1): no colony logs them (0x437032), and on the host the poster 0x437021 reads player −1's type from the byte at 0x4ed2af, just in front of the player records inside the picture buffer 0x4e11a8; when that byte is 3 or more it calls a reaction routine from the personality table at 0x470b24 + 24 × (byte − 3), with no upper bound on the five entries (0x4370da-0x43710b), but the byte is never 3 or more: only the Select Your Race still (0x4546ad) reaches it, so it is 0, or 207 or 146 from the last race still shown, read signed (0x4370e0), and the reaction never runs. The caught thief’s own message 6 or 7 also names the race read for owner −1, from the byte at 0x4ed2b0, used with no bound as an index into the race name pointers 0x4a1068 (0x45122f-0x451241), so the race word is ChCh’t for race 0, (null) for race -15 (Re’Lu still; the pointer slot 0x4a102c holds 0 and the runtime’s sprintf prints its text 0x4b3a68), and for race -49 (any other race still) the text at 0x49415f00 (the slot 0x4a0fa4 holds bytes of a text), an address the exe never maps, so whether that read faults is decided by Windows. Shaman Dance: a 50% roll (race row 51), then one of iron, endurium, energy, food and wood at random (table 0x4808a0); a bonus square of that type is added if one fits (0x43c4a4; message 15). Build Settlement: the territory needs at least one building square (0x41f3e0) and must be unowned or the colony's own; otherwise nothing happens and the mission stays on, so the Colonizer tries again every turn; an unowned one changes owner (0x441f8e). If it has no Housing-family building, ancient artifacts are checked (F10.1), message 22 is posted and a Housing is placed, finished at once (0x4294c2); otherwise message 23. The Colonizer is then disbanded, adding 100 colonists (0x4227a4, U6).

[.437846] F27.7 Transfer (Exe, 0x451431; first pass; missions 13–19 are Transfer to the colony of race 0–6). The receiver is the colony still in the game whose race is the mission number − 13; with none, nothing happens and the mission stays. The unit must stand in an unowned territory or one of the receiver's, and a ground unit in an ocean territory (aboard a ship) never qualifies; otherwise its colony gets message 26 every turn and the mission stays. When it qualifies, the giver gets message 25 and the receiver message 27; the unit changes owner, its mission returns to none, and in the receiver's own territory it joins the defenders (0x422318). A Sea Transport (unit class 4) takes its cargo along: each carried unit changes owner first, with messages 25 and 27 of its own. The cargo is then gone through a second time: each carried unit's mission returns to none and messages 25 and 27 are posted again, the 25 now to the receiver, its new owner. A Shockwave Carrier's aircraft are not carried units and stay with the giver.

## See also

Blocks of other systems that name this system's rules or code:

- [.147527] system 1, Game setup: Random events / On or off (Formulas 15) / Exe (names Formulas 15)
- [.150145] system 2, Turn structure: T6 / All orders resolve together at the end of the turn, in the ... (names 0x448774, F15.1, Skirineen)
- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names Formulas 27)
- [.154801] system 3, Settlement grid and placement: G6 / Square types: flat land (food), next to water (very good food), light ... (names 0x4808a0)
- [.21623] system 4, Resources and transport: Credits / Taxes; trade at City Centers, factories, shipyards, airports; selling resources (0x440405, 0x42a791, ... (names 0x426620)
- [.158054] system 4, Resources and transport: R4 / The game's code has no road-strike event (the random events are those ... (names F15.1)
- [.168263] system 8, Military units: U9 / Experience gain: 30–99 points per battle survived and each time a unit ... (names F27.6)
- [.168385] system 8, Military units: U10 / Unit orders (command 17, 0x446356): each unit has a battle order, a ... (names 0x4560ad)
- [.450021] system 8, Movement, combat and missions: M6 / Destinations (world view click 0x434387, turn start 0x4345df). Clicking a territory with ... (names F27.1)
- [.170878] system 9, Movement, combat and missions: C4 / Units on a covert mission don't fight. In the code, taking the ... (names 0x422ff1)
- [.39638] system 1, Races: Cyth / Morale is fixed at 80 and they never riot, so heavy taxes ... (names F27.5)
- [.40009] system 1, Races: Maug / Fast research; extra technologies available; faster electronic parts; builds units slightly faster; ... (names F27.4)
- [.186473] system 5, 6. Morale (answers P11): F6.1 Suppress Population (Exe, 0x43fcd5, 0x423c2d, 0x42297b). S is the sum, over every unit ... (names 0x4560ad)
- [.57878] system 9, 11. Battles in detail: Experience. A unit gains 30–99 points each time it survives a battle (F20.4) or ... (names F27.6)
- [.224930] system 8, 12. Moving on the world map (answers M2): - Computer players only: each computer unit belongs to a task force (unit +0x36, ... (names 0x455cc5)
- [.286141] system 9, 20. How a battle runs: F20.5 Border battles and who joins (Exe; per territory 0x42f5ee, border battle 0x42ef7e, setup ... (names 0x422ff1)
- [.620249] system 9, 20. How a battle runs: - Border battle sides. Each side is the owner of the first unit found ... (names 0x455cde)
- [.72605] system 2, 23. End-of-turn order (answers T6): - Random events (Formulas 15). They run at the start of the next turn, ... (names Formulas 15)
- [.72635] system 2, 23. End-of-turn order (answers T6): - Missions, first pass: Repair, Uncloak, Mechanical Sabotage and Transfer (F27.1). (names F27.1)
- [.73155] system 2, 23. End-of-turn order (answers T6): - Bar refresh (F23.1), then missions, second pass: Spy, Subvert, Poison Land, Steal Technology, ... (names F27.1)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x42b445, 0x42b526, 0x42b532, 0x448774)
- [.200254] system 2, 23. End-of-turn order (answers T6): After-battle clean-up, per territory (0x4232da). Units on missions 1–6 (Spy to Mechanical Sabotage) are ... (names F27.2)
- [.201624] system 2, 23. End-of-turn order (answers T6): Unit placement checks (0x42351d, for each territory from the refresh at 0x4420a5), in order. ... (names 0x422ff1, F27.1)
- [.208341] system 2, 23. End-of-turn order (answers T6): Automatic shipping, L-6 (0x44427c, 0x4440a0 "Collect Material"). It runs over resources 1 to 10 ... (names Formulas 14)
- [.209066] system 2, 23. End-of-turn order (answers T6): Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken ... (names F27.1)
- [.241823] system 2, 23. End-of-turn order (answers T6): - 2: the player knows Orbital Surveillance (technology 22) and no ion storm is ... (names F15.5)
- [.241982] system 2, 23. End-of-turn order (answers T6): What the levels allow: at 1 or more the territory's owner (or its terrain, ... (names 0x422ff1, F15.2)
- [.75297] system 8, 26. Aircraft fuel: - A plane on a covert mission is not checked while it is among ... (names 0x455cde)
- [.76777] system 5, 28. Riots and defections: - Riots: below the race's riot threshold (row 21 of the working race table ... (names Formulas 27)
- [.77260] system 5, 28. Riots and defections: - Skirineen scandals can also start riots: see Formulas 14. (names Formulas 14, Skirineen)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x450fc8)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names Skirineen)
- [.89100] system 12, 33. How the original computer players work: Opening script. At the start, a computer player can run a short built-in script. ... (names Skirineen)
- [.89685] system 12, 33. How the original computer players work: Messages. The personality table (0x470b10) holds three message handlers. The reply to another player’s ... (names diplomacy)
- [.316959] system 12, 33. How the original computer players work: - Needs (0x41b78c, score step): every empty slot of every task force asks for ... (names 0x455c5c)
- [.332263] system 12, 33. How the original computer players work: - Spy (kind 6, phase 1, 0x41684e): only the first slot counts (0x41685a); if ... (names 0x455cde)
- [.338721] system 12, 33. How the original computer players work: - Enemy choice (0x4140a9(p, ghosts, &kind, &cont); from personality routines 0x4119fe, 0x411af6, 0x411d7d and ... (names 0x455c5c, diplomacy)
- [.342651] system 12, 33. How the original computer players work: - Declare war (0x41447d(p, q); from the personality routines 0x4116c7, 0x411a05, 0x411b16, 0x411b38, 0x411d84, ... (names diplomacy)
- [.490157] system 12, 33. How the original computer players work: - Computer message queue (0x4bf91c; queue 0x42b204(sender, recipients mask, kind, a4–a7), show 0x42b384, clear ... (names diplomacy)
- [.461704] system 12, 33. How the original computer players work: - Unit counts (0x41ffd9, in the same counts): each unit p sees (0x41ff97, F23.6) ... (names 0x455c5c, 0x455cc5)
- [.349131] system 12, 33. How the original computer players work: - War decision (Bob only; the first step that returns non-zero ends it): (1) ... (names diplomacy)
- [.351162] system 12, 33. How the original computer players work: - Razing empty territories (0x414a20(p, list), Bob, before the war decision): each colony territory ... (names 0x446234, Skirineen)
- [.353955] system 12, 33. How the original computer players work: - Black-market trading (0x415cb8; Bob on a 1 in 12 roll, before the allocation): ... (names Formulas 14, Skirineen)
- [.356622] system 12, 33. How the original computer players work: - Spy task forces gather (0x4166f5; Bob only): X = the summed strength of ... (names 0x455cde)
- [.357738] system 12, 33. How the original computer players work: - Unit missions (0x413ee2(p); all five personalities, after colonists to small territories): every unit ... (names 0x455cde)
- [.366860] system 12, 33. How the original computer players work: - Opening script runner (0x417800; called every turn by each personality's turn routine). While ... (names 0x427a34, 0x446234, 0x4781e8, Formulas 14)
- [.375596] system 12, 33. How the original computer players work: - So the opening scripts never form task forces of other kinds (operation 5), ... (names Skirineen)
- [.376705] system 12, 33. How the original computer players work: - The other four (0x4153dd) first: on messages 14 (a spy may be subverting ... (names diplomacy)
- [.379612] system 12, 33. How the original computer players work: - Replies to diplomacy messages (Exe; personality-table slot 4, 0x415775, the same for all ... (names diplomacy)
- [.89978] system 2, 34. Turn order and ties between players: Human players have no order: all of them plan at the same time (0x4363d8-0x436406 ... (names 0x42b445, 0x42b532, Skirineen)
- [.90040] system 2, 34. Turn order and ties between players: - During planning, each order takes effect at once on the machine where it ... (names 0x4273be, 0x4274fb, 0x427fc0, Skirineen)
- [.90360] system 2, 34. Turn order and ties between players: - units in unit-number order for missions and for settling (0x442be2, 0x442bbd; passes at ... (names 0x451365)
- [.393005] system 13, 37. Menus, keys and dialogs (answers GAP-20): 310 / Diplomacy: Contact Skirineen / F8 / Black market, dialog 13000 (0x4359ac) (names 0x4359ac, Skirineen)
- [.393144] system 13, 37. Menus, keys and dialogs (answers GAP-20): 413–416 / Diplomacy: Send Insult, Threat, Brag, Complaint / Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C / ... (names 0x42b599)
- [.398272] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.5 Research dialog (Exe; dialog 10250 "Assign Research Project", init 0x45ac91, commands 0x45af0f; Reports: ... (names 0x4275ed, Skirineen)
- [.401335] system 13, 37. Menus, keys and dialogs (answers GAP-20): Contact Black Market / Yes / Yes / 0x4359ac (F8) / Black Market Button (names 0x4359ac)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names 0x4275ed)
- [.103471] system 14, Interface: 019 / Status icons / 5 / World-map territory icons: 0 Shipyard or Hydroport, ... (names F15.2)
- [.103904] system 14, Artwork: 014 / Event pictures / 22 / 64x64 pictures shown with event messages (research, ... (names Skirineen)
- [.109126] system 15, Videos: All 1,413 Smacker videos are MP4 in videos/<folder>/<original name>.mp4. Folders: CH ChCh-t, CY Cyth, ... (names Skirineen, diplomacy)
- [.110373] system 15, Race advisor situations: 3 / Game start greeting / STAR / 1/1/1/1/1/1/1 / start of the orders ... (names 0x42b532)
- [.111548] system 15, Race advisor situations: 17 / Research advisor: what next? / TECH / 3/3/3/3/3/3/3 / research dialog opened ... (names 0x4275ed, Skirineen)
- [.111709] system 15, Race advisor situations: 19 / Skirineen commandos landing (black-market units arrive) / ANNO / 2/2/2/2/2/2/2 / never ... (names Skirineen)
- [.111896] system 15, Race advisor situations: 21 / Retaliation threat for hiring Skirineen units / TRIB / 1/1/1/1/1/1/1 / never ... (names Skirineen)
- [.112962] system 15, Race advisor situations: 35 / Diplomacy message: Insult / INST / 20/20/20/20/19/20/20 / diplomacy message from a ... (names diplomacy)
- [.113059] system 15, Race advisor situations: 36 / Diplomacy message: Threaten / THRT / 20/22/20/20/19/21/21 / diplomacy message from a ... (names diplomacy)
- [.113158] system 15, Race advisor situations: 37 / Diplomacy message: Brag / BRAG / 20/20/20/20/20/20/19 / diplomacy message from a ... (names diplomacy)
- [.113253] system 15, Race advisor situations: 38 / Diplomacy message: Complain / CMPT / 20/20/21/21/18/21/21 / diplomacy message from a ... (names diplomacy)
- [.113352] system 15, Race advisor situations: 39 / Diplomacy message: Custom / CUST / 4/4/4/4/4/4/4 / custom diplomacy message: the ... (names diplomacy)
- [.276379] system 15, Race advisor situations: How advisor clips play (Exe; pick 0x42a970, show 0x454851, video window 0x4542ec, idle loop ... (names Skirineen)
- [.277347] system 15, Race advisor situations: Diplomacy clips (35–38) use a least-played rule: each clip has a play count (clip ... (names diplomacy)
- [.278074] system 15, Skirineen trader (SK): Skirineen clips (Exe; answers GAP-26). Situation 3 plays when the black market opens by ... (names Skirineen)
- [.114892] system 15, Oolan the narrator (NA): SGLO / Advice topic: shipping and diplomacy / NSGLOA–D (names diplomacy)
- [.114947] system 15, Oolan the narrator (NA): SSHA / Advice topic: the Skirineen / NSSHAA–C (names Skirineen)
- [.115819] system 15, Shared movies (MISC): <letter>HEADA, <letter>IDLEA–E, <letter>TAILA / Idle loop of the advisor window for each race (C, ... (names Skirineen)
- [.268103] system 14, Shared movies (MISC): Technology paintings (Exe; Research dialog 0x45aa34, also 0x427324; draw 0x43b39b). Technology n, by its ... (names Skirineen)
- [.176340] system 2, All actions are commands: 14 / Diplomacy message / 0x4455ad → 0x42b204 / Diplomacy (names 0x4455ad)
- [.176396] system 2, All actions are commands: 15 / Custom chat message / 0x4455f2 → 0x42b204 / Diplomacy (names 0x4455f2)
- [.176454] system 2, All actions are commands: 16 / Diplomacy message, second form: the message queue 0x42b204 sends command 16 (0x446924) ... (names 0x4455ad, 0x4468ef)
- [.177827] system 2, All actions are commands: 41 / Skirineen: buy or sell resources / 0x446203 → 0x426620 / Formulas 14 (names 0x426620, 0x446203, Formulas 14, Skirineen)
- [.177900] system 2, All actions are commands: 42 / Skirineen: hire a unit / 0x446265 → 0x427fc0 / Formulas 14 (names 0x427fc0, 0x446265, Formulas 14, Skirineen)
- [.177963] system 2, All actions are commands: 43 / Skirineen: buy a technology / 0x4462bc → 0x4275ed / Formulas 14 (names 0x4275ed, 0x4462bc, Formulas 14, Skirineen)
- [.178031] system 2, All actions are commands: 44 / Skirineen: buy information on a territory / 0x446309 → 0x45dbb8 / Formulas ... (names 0x446309, 0x45dbb8, Formulas 14, Skirineen)
- [.441024] system 13, Event messages: - Never posted: messages 4, 11, 12, 35, 36, 37, 68, 77, 78, 80–83, ... (names Formulas 15)
- [.120447] system 0, Data tables in the exe: 0x478dfc / Skirineen situation ranges (12) (names Skirineen)
- [.120987] system 0, Data tables in the exe: 0x4b526c / Attack odds, the computer players’ diplomacy values: 7 × 7 dwords, player ... (names diplomacy)
- [.540015] system 0, Data tables in the exe: 0x4808e4 / Random event routines by event type 0–8, 9 code pointers (0x4487cf; F15.1): ... (names 0x447e60, 0x447eb7, 0x447efd, 0x447f13)
- [.540420] system 0, Data tables in the exe: 0x4808a0, 0x4a1300, 0x47f2ec / Bonus kinds of the new-resources and faulty-scan events and the ... (names 0x4808a0, F15.7)
- [.540970] system 0, Data tables in the exe: 0x4a1314 / Earthquake damage words of message 75, 7 string pointers: "no", "almost no", ... (names F15.4)
- [.541225] system 0, Data tables in the exe: 0x4808b4, 0x4808c4 / Black-market scandals (Formulas 14): by kind of deal (0 information, 1 ... (names Formulas 14)
- [.545481] system 0, Data tables in the exe: 0x4a1054–0x4a1a97 / String pointer block (rewrite data strings.json, string_pointers; session 76): 657 dword slots ... (names Skirineen)
- [.548177] system 0, Data tables in the exe: 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 / Small string pointer tables ... (names 0x4aec58)
- [.121275] system 0, Key code locations: 0x42a970 / Pick a video: speaker (race 0–6, 7 Skirineen, 8 narrator), situation, variant ... (names Skirineen)
- [.203726] system 0, Developer labels in the code: Main routine, turn loop (0x430296) / 0.1–0.8, then 1, 2, 4, 5, 7, 8, ... (names F27.1)
- [.122380] system 16, Original file formats: - Videos: Smacker (.SMK) files with sound; advisor clips 148×148 at about 15 frames ... (names Skirineen)
- [.122535] system 16, Original file formats: - Video transcripts: each clip has a string-table resource in the exe (string numbers ... (names Skirineen)
- [.959217] system 16, What a saved game does not hold: Running random events / 0x5749a0, records 0 to 24, 28 bytes each (records 25 ... (names 0x448525, F15.1, F15.5, Skirineen)
- [.963194] system 16, What a saved game does not hold: Skirineen technology offers: turn of the last draw, list, number / 0x47823c, 0x4bf7dc, 0x4bf85c ... (names Skirineen)
- [.963804] system 16, What a saved game does not hold: Play counts of the diplomacy clips / 0x4a7724, first word of each 8-byte entry ... (names diplomacy)
- [.965147] system 16, What a saved game does not hold: Skirineen deal log / 0x574c5c, 0x578 bytes / Emptied, the first word of each ... (names 0x448525, Formulas 14, Skirineen)
- [.507851] system 16, Game header (block 2): 0x30 / 4 / 0x571da0 / World flags / Bit 0 = an ion ... (names F15.5)
- [.510367] system 16, Player records (block 4): 0x0A / 1 / Deal count / Added to the black-market deal severity, never ... (names Formulas 14)
- [.510864] system 16, Player records (block 4): 0x3E / 4 / Mercenaries bought / One bit per mercenary offer (Formulas 14) (names Formulas 14)
- [.520891] system 16, Units (block 10): 0x02 / 2 / Covert hit mark / Set at every step 7 for ... (names 0x422ff1, Skirineen)
- [.521590] system 16, Units (block 10): 0x25 / 1 / Mission / 0 none, 1–6 covert, 7 Shaman Dance, 8 ... (names 0x451365, 0x4aec58, F27.7)
- [.521759] system 16, Units (block 10): 0x28 / 2 / Experience / Raised by battles (F20.4) and by five of ... (names F27.6)
- [.521927] system 16, Units (block 10): 0x2C / 2 / Damage / 0 = undamaged; written only by the after-battle ... (names F27.2)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names 0x42b445, 0x448525)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names 0x448774)
- [mghqw6rscwp.177351] system 13, U2 Main window: Picture window (class XenoWinG, proc 0x4211f7; not a rule; session 55). The territory pickers' ... (names Skirineen)
- [mghqw6rscwp.5234] system 13, U3 Menus, keys and mouse: &Diplomacy / &Contact Skirineen F8 (310) · &Send Message F6 (804) · Send &Insult ... (names Skirineen)
- [mghqw6rscwp.62103] system 13, U4 World map view: - Then the same overlays as the top-down view (U4.4), placed at the isometric ... (names F15.2)
- [mghqw6rscwp.201727] system 13, U4 World map view: - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): ... (names Skirineen)
- [mghqw6rscwp.64173] system 13, U4 World map view: - Crop plague (+0x1c bit 0x40, F15.3): frame 4 of table 0x479554 over the ... (names F15.3)
- [mghqw6rscwp.189292] system 13, U5 Settlement view: - Last, the caption (0x44a387, session 57): the territory name 16 pixels below the ... (names Skirineen)
- [mghqw6rscwp.184655] system 13, U6.1 Setup dialogs: Black-market information picker use (template 9875, proc 0x426593, opened by 0x45dcb2; F37.7 .79735; session ... (names 0x426460, 0x45dcb2, Skirineen)
- [mghqw6rscwp.364312] system 13, U6.1 Setup dialogs: Mercenary landing picker use (template 9875, proc 0x427297, opened by the Buy of Purchase ... (names 0x427018, 0x427140, 0x427d5b, Skirineen)
- [mghqw6rscwp.14393] system 13, U6.2 In-game dialogs: 10200 Oolan's Advice (advisor question, proc 0x43694d, F37.12: opened by New Game 0x435c8f, by ... (names diplomacy)
- [mghqw6rscwp.14949] system 13, U6.2 In-game dialogs: 10250 Assign Research Project (F37.5; proc 0x45b091; opened by the Research Report, 0x43561d, by ... (names 0x4275ed, Skirineen)
- [mghqw6rscwp.140365] system 13, U6.2 In-game dialogs: Picture panel (session 49). At init (0x43b795) 0x43b6f0 makes a 148 × 148 XenoWinG ... (names Skirineen)
- [mghqw6rscwp.79047] system 13, U6.3 Colony management dialogs: Behavior, mercenaries (proc 0x427f24, opened by Purchase Arms in the black market, 0x45dc70 with ... (names 0x427d5b)
- [mghqw6rscwp.25948] system 13, U6.3 Colony management dialogs: 13000 Choose Your Poison (Diplomacy: Contact Skirineen, command 310, F8, 0x4359ac; the automatic visit ... (names 0x4359ac, Skirineen)
- [mghqw6rscwp.185686] system 13, U6.3 Colony management dialogs: Behavior, Skirineen technology (template 10250, proc 0x4279cc; session 56): WM_ERASEBKGND 0x43b1e0, init 0x42777d, commands ... (names 0x4273be, 0x4274fb, 0x4275ed, Formulas 14)
- [mghqw6rscwp.26803] system 13, U6.3 Colony management dialogs: 13050 Trading Materials (black-market resource purchase and sale 0x42697a, proc 0x426f99) — 197 × ... (names 0x42697a)
- [mghqw6rscwp.75423] system 13, U6.3 Colony management dialogs: Behavior (0x426f99; init 0x426cb1, commands 0x426de8, draw 0x426f31): opened by a Buy (53–62) or ... (names 0x4267b6, Skirineen)
- [mghqw6rscwp.118573] system 13, U6.3 Colony management dialogs: - 0x10000000 unit (low word = unit id, 0x4454cd): icon 0x430b24(owner, type); own unit: ... (names 0x4aec58)
- [mghqw6rscwp.76292] system 13, U6.3 Colony management dialogs: Behavior (0x426b88; init 0x42670a, commands 0x42697a): for the current territory only, and only the ... (names 0x42697a, Skirineen)
- [mghqw6rscwp.88263] system 14, U10 Art by screen: 0x48423c / group 007 / 9 / 148 × 148 / Advisor still when ... (names Skirineen)
- [mghqw6rscwp.89447] system 14, U10 Art by screen: Crop plague over the Food slot (territory flag 0x40; only while the territory has ... (names F15.2, F15.3)
- [mghqw6rscwp.92903] system 14, U10 Art by screen: Other dialog art: building portraits (000) in Select Building (0x45c28d), Building Production (0x456cae), the ... (names Skirineen)
- [mghqw6rscwp.99637] system 15, U11 Sound and video cues: Main window / Orders step of turn 1 / Race advisor STAR greeting, pop-up ... (names 0x42b532)
- [mghqw6rscwp.100029] system 15, U11 Sound and video cues: Research / Opened from messages 46, 47, 60, 65 or a Skirineen purchase / ... (names 0x4275ed, Skirineen)
- [mghqw6rscwp.100161] system 15, U11 Sound and video cues: Black market (13000), its Skirineen technology dialog (10250) and Purchase Arms / Opened, purchases, ... (names 0x4359ac, Skirineen)
- [mghqw6rscwp.101182] system 15, U11 Sound and video cues: Minimized window and movie captions (closed in session 41; U13). The main window's size ... (names Skirineen)
- [mghqw6rscwp.277285] system 15, U11 Sound and video cues: Movie size, place, frames and closing (session 103; rewrite data audio_video.json, video_rules). Every movie ... (names diplomacy)
- [mghqw6rscwp.126812] system 13, U12 Screenshots: Captures of the running game (DEADLOCK.exe v1.31, GOG) taken with computer use on 2026-12-03 ... (names Skirineen)
- [mghqw6rscwp.130487] system 13, U12 Screenshots: 10250_skirineen_tech_for_sale.png / 10250 (Skirineen technology for sale) / — / Opener 0x45dc91 (procedure 0x4279cc), ... (names 0x4275ed, Skirineen)
- [mghqw6rscwp.130624] system 13, U12 Screenshots: 9875_skirineen_spy_report.png / 9875 template (Skirineen spy report) / — / 0x45dcfb, proc 0x426593 / ... (names Skirineen)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| events.json | tables.random_event_handlers | 0x4808e4 | F15.1 .190189 - F15.8 |
| events.json | tables.bonus_kinds |  | F15.7 .192842; F27.6 .435527 |
| events.json | tables.earthquake_words | 0x4a1314 | F15.4 .191838 |
| events.json | tables.scandal_deals | 0x4808b4 | Formulas 14 .59302, .59443 |
| events.json | tables.scandal_severity | 0x4808c4 | Formulas 14 table .59588 |
| events.json | tables.constants |  |  |
| formula_tables.json | tables.skirineen_sale_price | 0x4781bc | Skirineen prices .79735, table .79900 |
| formula_tables.json | tables.skirineen_purchase_price | 0x4781e8 | Skirineen prices .79735, table .79900, F33.16 .347449 |
| strings.json | tables.diplomacy_texts | 0x470da4 | F33.15 .343381 |
| audio_video.json | tables.clip_picks, also read here by 0x42b445, 0x42b532, 0x4359ac (listed under system 15) |  | Assets: Videos .110006 (Triggered by), .276379, .277347, .278074, .278820 |
| buildings.csv | (whole file), also read here by 0x45130a, 0x451365 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| events.json | tables.event_messages, also read here by 0x447f22, 0x44800e, 0x4480bf, 0x44813d, 0x4481bb, 0x448271, 0x4483ab, 0x448417, 0x451365 (listed under system 13) | 0x47a8a0 | Appendix: Event messages .118267 (tables .118380, .118890); Assets: Event messages .107777 (table .108114) |
| races.csv | (whole file), also read here by 0x448560, 0x450f50, 0x451365, 0x455c5c, 0x455cde (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| strings.json | tables.string_pointers, also read here by 0x427d5b, 0x427fc0, 0x4511dc, 0x451365, 0x45dbb8, 0x45dcb2 (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.name_tables, also read here by 0x427a34, 0x427a62, 0x427fc0 (listed under system 13) |  |  |
| technologies.csv | (whole file), also read here by 0x4273be, 0x4275ed, 0x450fc8, 0x451365, 0x455c5c, 0x455cde (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x427fc0, 0x4512c9, 0x451365, 0x455c5c, 0x455cde (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 46 | 0x4781bc | Skirineen sale prices by resource | Documented | Formulas 14 |
| 47 | 0x4781e8 | Skirineen purchase prices by resource | Documented | Formulas 14, F33.16 |
| 48 | 0x478268 | Mercenary offers (11 x 36 bytes) | Documented | F14.1 |
| 68 | 0x4808a0 | Bonus kinds for added bonus squares (event) | Documented | F15.7, Appendix |
| 87 | 0x4aec58 | Mission names | Documented | U10 |
| 107 | 0x4455ad | Diplomacy message | Documented | Diplomacy |
| 108 | 0x4455f2 | Custom chat message | Documented | Diplomacy |
| 109 | 0x4468ef | Diplomacy message, second form | Documented | Diplomacy |
| 131 | 0x446203 | Skirineen: buy or sell resources | Documented | Formulas 14 |
| 132 | 0x446265 | Skirineen: hire a unit | Documented | Formulas 14 |
| 133 | 0x4462bc | Skirineen: buy a technology | Documented | Formulas 14 |
| 134 | 0x446309 | Skirineen: buy information | Documented | Formulas 14 |
| 190 | 0x448774 | Main routine, call 40 "0.1": random events step (scandals, then new and running events) | Documented | Formulas 14, F15.1 |
| 243 | 0x47a8fa | Message 5: Our covert mission is a success! %s is spying in %s. | Documented | F27.6 |
| 244 | 0x47a90c | Message 6: A %s patrol has caught %s spying in %s. It tried to flee and was quic... | Documented | F27.6 |
| 245 | 0x47a91e | Message 7: A %s patrol discovered %s spying in %s. Our unit was destroyed trying... | Documented | F27.6 |
| 246 | 0x47a930 | Message 8: A %s spy was caught snooping around our settlement in %s. This unit i... | Documented | F27.6 |
| 247 | 0x47a942 | Message 9: %s has stolen the plans for %s technology! These plans were pilfered ... | Documented | F27.6 |
| 248 | 0x47a954 | Message 10: %s has infiltrated the research facilities in %s. Unfortunately, the ... | Documented | F27.6 |
| 249 | 0x47a966 | Message 11: Some of our forces are no longer among us. They caught %s subverting ... | Documented | F27.6 |
| 250 | 0x47a978 | Message 12: The mental manipulation of our colonists is over. A %s spy has been c... | Documented | F27.6 |
| 251 | 0x47a98a | Message 13: %s is undermining the morale of the %s colonists in %s. Perhaps we wi... | Documented | F27.6 |
| 252 | 0x47a99c | Message 14: A %s spy could be subverting our morale in %s. Maybe we should send a... | Documented | F27.6 |
| 253 | 0x47a9ae | Message 15: The planet enjoyed the shaman dance of our %s. There can now be more ... | Documented | F27.6 |
| 254 | 0x47a9c0 | Message 16: A %s spy might be poisoning our land in %s. A patrolling unit could f... | Documented | F27.6 |
| 255 | 0x47a9d2 | Message 17: %s is poisoning the farm land in %s. Enjoy the sounds of their starva... | Documented | F27.6 |
| 256 | 0x47a9e4 | Message 18: We stole some resources! %s has run off with %d %s from %s. | Documented | F27.6 |
| 257 | 0x47a9f6 | Message 19: Some enemy spies have raided our stockpile! %d %s were stolen from %s... | Documented | F27.6 |
| 258 | 0x47aa08 | Message 20: %s has sabotaged %s in %s! Our enemies will now fear our next covert ... | Documented | F27.4 |
| 259 | 0x47aa1a | Message 21: A spy may be in %s! Our %s just blew apart into a billion pieces. | Documented | F27.4 |
| 260 | 0x47aa2c | Message 22: Our Colonizer has started a new settlement in %s. | Documented | F27.6 |
| 261 | 0x47aa3e | Message 23: Our Colonizer has disbanded in %s. 100 new colonists have joined the ... | Documented | F27.6 |
| 262 | 0x47aa50 | Message 24: %s just finished repairing its damage. The unit is ready for action! | Documented | F27.2 |
| 263 | 0x47aa62 | Message 25: %s has been given to the %s colony. | Documented | F27.7 |
| 264 | 0x47aa74 | Message 26: %s could not be transferred to the %s colony. We must either move it i... | Documented | F27.7 |
| 265 | 0x47aa86 | Message 27: We got a gift! The %s colony has just given us this %s! | Documented | F27.7 |
| 308 | 0x47ad8c | Message 70: The colonists in %s are grumbling about a scandal. They claim that yo... | Documented | Formulas 14 |
| 309 | 0x47ad9e | Message 71: A killer plague has afflicted %s. %d colonists are dead. Our field me... | Documented | F15.2 |
| 310 | 0x47adb0 | Message 72: The plague in %s has finally been cured. The field medics are all enj... | Documented | F15.2 |
| 311 | 0x47adc2 | Message 73: Colonists from %s have spread the plague. Many in %s are also now dea... | Documented | F15.2 |
| 312 | 0x47add4 | Message 74: The crops in %s are infected with a fatal disease. We have been force... | Documented | F15.3 |
| 313 | 0x47ade6 | Message 75: An earthquake has shaken up %s. This settlement has suffered %s damag... | Documented | F15.4 |
| 314 | 0x47adf8 | Message 76: Ion storms are raging in the upper atmosphere. Orbital Surveillance S... | Documented | F15.5 |
| 315 | 0x47ae0a | Message 77: A massive storm is creating tidal waves in several oceans. All ships ... | Documented | Formulas 15 |
| 316 | 0x47ae1c | Message 78: Solar flares from Gallius IV's sun are messing up airplane navigation ... | Documented | Formulas 15 |
| 317 | 0x47ae2e | Message 79: Our scans were faulty. The %s bonus in %s is not as large as our firs... | Documented | F15.7 |
| 318 | 0x47ae40 | Message 80: There is a hurricane brewing near %s. The colonists have all been ale... | Documented | Formulas 15 |
| 319 | 0x47ae52 | Message 81: A hurricane has struck the coast in %s and has caused %s damage. %d c... | Documented | Formulas 15 |
| 320 | 0x47ae64 | Message 82: One of our sailors has spotted a horrific sea beast near %s. Any ship... | Documented | Formulas 15 |
| 321 | 0x47ae76 | Message 83: A massive sea beast smashed a big hole in the hull of %s. The ship is... | Documented | Formulas 15 |
| 322 | 0x47ae88 | Message 84: The colonists in %s just held a surprise celebration in your honor and... | Documented | F15.6 |
| 323 | 0x47ae9a | Message 85: A recent scan has discovered a new %s in %s. This bonus should really... | Documented | F15.7 |
| 324 | 0x47aeac | Message 86: The planet's natives admire our colony so much that %d of them have de... | Documented | F15.8 |
| 325 | 0x47aebe | Message 87: A wave of romance has caused our population to explode! | Documented | Formulas 15 |
| 326 | 0x47aed0 | Message 88: Our infantry have become fervently loyal to you. They will fight with... | Documented | Formulas 15 |
| 327 | 0x47aee2 | Message 89: The recent gentle rainstorms have increased our food and wood harvest. | Documented | Formulas 15 |
| 341 | 0x478214 | Not enough money in _SkirBlackResource | Documented | Formulas 14 |
| 342 | 0x478240 | Not enough money in _SkirBlackTech | Documented | Formulas 14 |
| 343 | 0x4783f4 | Not Enough money in _SkirBlackUnit | Documented | Formulas 14 |
| 349 | 0x4809ba | Not enough room to Log skirineen event. | Documented | Formulas 14 |
| 354 | 0x4a2331 | Territory information costs %d credits. You cannot afford our price. Please call after yo... | Documented | Skirineen prices (.79735) |
| 359 | 0x4a36f0 | Not Enough Credits | Documented | Formulas 14, F14.1 |
| 360 | 0x4a3703 | Unfortunately, you cannot afford our price for that unit. Please return when your treasury... | Documented | F14.1 |
| 361 | 0x4a3789 | That territory already has enough military units! We cannot land our unit there. This agr... | Documented | F14.1 |
| 363 | 0x4a3c1f | You cannot buy or sell resources from a territory that you do not own. Select one of your ... | Documented | Skirineen prices (.79735) |
| 364 | 0x4a3cc9 | The resources you are trying to sell must be in another territory. Select the territory t... | Documented | Formulas 14 .79735 |
| 365 | 0x4a3edd | You do not have enough funds for this technology! Obviously, we cannot complete this sale.... | Documented | Formulas 14 |
| 403 | 0x4af424 | Not enough cash in _SkirBlackInfo | Documented | Formulas 14 |
| 778 | 0x422ff1 | Unit is on a covert mission (1-6) | Documented | F23.6, F20.1 |
| 853 | 0x426460 | Function | Documented | Formulas 14 |
| 859 | 0x426620 | Function | Documented | Formulas 14 |
| 863 | 0x4267b6 | Function | Documented | Skirineen prices (.79735) |
| 864 | 0x42697a | Function | Documented | Formulas 14 .79735 |
| 871 | 0x427018 | Function | Documented | F14.1 |
| 872 | 0x427140 | Function | Documented | F14.1 |
| 878 | 0x4273be | Function | Documented | Formulas 14 |
| 879 | 0x4274fb | Function | Documented | Formulas 14 |
| 882 | 0x4275ed | Buy a technology from the Skirineen (command 43) | Documented | Formulas 14; Assets: Videos |
| 888 | 0x427a34 | Mercenary price: 10 x square root of strength | Documented | Formulas 14, F14.1 |
| 889 | 0x427a62 | Build the list of mercenaries on offer | Documented | F14.1 |
| 890 | 0x427ad1 | Function | Not a rule |  |
| 895 | 0x427d5b | Function | Documented | F14.1 |
| 897 | 0x427fc0 | Buy a mercenary (command 42) | Documented | F14.1 |
| 960 | 0x42b445 | Black market visit schedule | Documented | Black market |
| 961 | 0x42b526 | Function | Documented | Black market |
| 962 | 0x42b532 | Turn-1 greeting or black market visit | Documented | Black market; Assets: Videos |
| 963 | 0x42b599 | Send a canned diplomacy message (35-38) | Documented | Assets: Videos |
| 1134 | 0x4359ac | Open the black market (player) | Documented | Black market; Assets: Videos |
| 1294 | 0x43c4a4 | Add a bonus square of a type | Documented | F15.7 |
| 1295 | 0x43c515 | Remove a bonus square of a type | Documented | F15.7 |
| 1537 | 0x446203 | Function | Documented | Formulas 14 |
| 1538 | 0x446234 | Function | Documented | Formulas 14 |
| 1539 | 0x446265 | Function | Documented | Formulas 14 |
| 1541 | 0x4462bc | Function | Documented | Formulas 14 |
| 1542 | 0x4462e1 | Function | Documented | Formulas 14 |
| 1543 | 0x446309 | Function | Documented | Formulas 14 |
| 1544 | 0x44632e | Function | Not a rule |  |
| 1590 | 0x447e60 | Create an event in a given territory (plague spread, Poison Land) | Documented | F15.2, F27.5 |
| 1591 | 0x447eb7 | Create a random event of a type | Documented | F15.1 |
| 1592 | 0x447efd | Clear an event record | Documented | F15.1 |
| 1593 | 0x447f13 | Function | Not a rule | F15.1 |
| 1594 | 0x447f22 | Event: plague | Documented | F15.2 |
| 1595 | 0x44800e | Event: celebration | Documented | F15.6 |
| 1596 | 0x4480bf | Event: new resources | Documented | F15.7 |
| 1597 | 0x44813d | Event: faulty scan | Documented | F15.7 |
| 1598 | 0x4481bb | Event: natives join | Documented | F15.8 |
| 1599 | 0x448271 | Event: earthquake | Documented | F15.4 |
| 1600 | 0x4483ab | Event: ion storm | Documented | F15.5 |
| 1601 | 0x448417 | Event: crop plague | Documented | F15.3 |
| 1602 | 0x448491 | Function | Documented | Formulas 14 |
| 1603 | 0x448525 | Function | Documented | Formulas 14 |
| 1604 | 0x448560 | Skirineen scandal checks | Documented | Formulas 14 |
| 1605 | 0x448774 | Event step: scandals, create one event, run events | Documented | F15.1 |
| 1795 | 0x450f50 | Function | Documented | Formulas 13 |
| 1796 | 0x450fc8 | Function | Documented | F27.6 |
| 1797 | 0x451025 | Function | Not a rule | F27.6 |
| 1799 | 0x4510df | Uncloak: 1 in 2 chance per cloaked enemy unit | Documented | F27.3 |
| 1800 | 0x45115a | Function | Documented | F27.6 |
| 1801 | 0x4511dc | Covert mission: caught check and messages | Documented | Formulas 13, 27 |
| 1802 | 0x4512c2 | Function | Not a rule | F27.6 |
| 1803 | 0x4512c9 | Sabotage: pick oldest artillery, aircraft or warhead | Documented | F27.4 |
| 1804 | 0x45130a | Sabotage: pick oldest finished mine, power, factory or missile building | Documented | F27.4 |
| 1805 | 0x451365 | Mission passes (pass 1 or 2) | Documented | F27.1, F27.2, F27.6 |
| 1906 | 0x455c5c | Function | Documented | Formulas 24 |
| 1907 | 0x455cc5 | Function | Documented | Formulas 24 |
| 1908 | 0x455cde | Which missions a unit may take | Documented | Missions, F27.2 |
| 1910 | 0x4560ad | Function | Documented | U10 |
| 2035 | 0x45dbb8 | Function | Documented | Formulas 14 |
| 2039 | 0x45dcb2 | Function | Documented | Skirineen prices (.79735) |
