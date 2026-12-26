# Errors of the original and how the remake corrects them

The rules and the interface document describe the original 1996 game as it is, errors included. This file holds its errors one by one: what the original does, what one sees in play, and the exact steps of the correction. The short form of the same list, under the same numbers, is in the Remake notes (`remake_decisions`), section Other errors of the original. Errors that crash, hang or damage memory have a table of their own there (numbers 4.x).

- 263 errors. A number that is missing (ECO-15, UI-15) was dropped, because the case cannot happen.
- 35 corrections had more than one sensible form, change the balance of play, or go against an earlier decision. The owner of the project accepted them on 2026-12-23 as they stand here: BAT-2, BAT-7, BAT-14, BAT-16, BAT-34, BAT-35, BAT-36, BAT-37, BAT-40, BAT-42, AI-1, AI-7, AI-9, AI-11, AI-30, AI-31, AI-43, AI-44, AI-45, ECO-22, ECO-23, ECO-24, MIS-1, MIS-4, MIS-12, MIS-13, MIS-19, MIS-20, MIS-21, MIS-22, MIS-23, MIS-24, MIS-26, SET-4, SET-6.
- Test vectors, recorded turns and recorded battles come from the original with its errors. Every correction is a switch of its own: off in the tests against the original, on in the game. Each correction gets a test of its own. A few corrections need another one or belong together; "Goes with" names it.
- "Random draws" says what a correction changes in the order of the random numbers. With the switches off nothing changes.
- Addresses (0x...) are places in DEADLOCK.exe v1.31. Numbers like .168385 are paragraphs of the rules, numbers like F20.4 are their sections.
- "Row 4.x of the copied faults" means the table of the decisions file up to 2026-12-22, which the entries here have replaced.
- "Checked" says how sure the entry is. "Read in the code" means that nobody has seen it happen on the screen.

## Battles and units

### BAT-1 Units of a third colony and of an unowned territory are counted for the wrong side

- **Original**: A battle keeps two numbers of living units: attackers 0x4bfdcc and defenders 0x4bfdd0. When a unit joins (0x42bfe0-0x42c003) or leaves the field (0x42e3ed-0x42e410) the code asks "is its side the attacking colony?" and otherwise takes the defenders' number. When a unit is destroyed (0x42cfc1-0x42cfe4), taken by Mind Control (0x42ec81-0x42ecc6) or counted for the replay (0x42f979-0x42f998) it asks "is its side the defending colony?" and otherwise takes the attackers' number. A unit that is neither is so added to the defenders and taken off the attackers. That is every unit of a third colony that takes part in a border battle, and in an unowned territory (fought for only when a missile is among the invaders, BAT-40) the finished, undamaged and switched-on fortifications (the same would hold for the Militia, but land without an owner has no colonists and so no Militia): their side is the byte 255 (0x42c0b7, 0x42c64e), the battle record holds -1, and the two are never equal. Mind Control gives the target to the attacking colony when it was on the defending colony's side, and to the defending colony in every other case, whichever colony the Command Corps belongs to. The unit also keeps its battle order (+0x9). A Juggernaut taken over by the defenders so goes on tearing down the buildings that it now defends, because 0x42dac4 sends it to its building before the test for a defender (0x42daf9). This needs a new side that has Juggernauts too, so it happens only when all races have the best abilities (0x41f0cd). A Human squad on Berserk fights on at normal strength when its new side does not have that order (0x4240f3), but is removed after the battle all the same (0x42cb96), without a message.
- **In play**: Three colonies meet at a border. A squad of the third one falls, and the battle can end with "Our defenses hold! They were destroyed without mercy" while an attacking squad stands there unhurt. A Re'Lu Command Corps of a third colony makes presents to its enemies.
- **Correction**: Write one function group(side): attackers when the side is the attacking colony of the battle (+0x8), otherwise defenders. The neutral side of an unowned territory is a side of its own (no colony) and belongs to the defenders.
  1. 0x42cfc1, destroyed: number of group(side of the unit) - 1.
  2. 0x42ec81-0x42ecc6, Mind Control: number of group(target) - 1; side of the target = side of the shooter; number of group(target) + 1. Then look at its battle order (+0x9): it becomes Attack Normal (0) when it is Juggernaut (2) and the unit now belongs to the defenders, as when such a unit joins (0x42be17), and also when the new colony may not give this order (orderAllowed, BAT-11; a warhead keeps its order). The longer fire countdown and the 2 damage follow as before.
  3. 0x42f979, replay: count with group(), as when the battle was fought.
  4. Use group() also at the other places that ask "side = defending colony": 0x42daf9 (a defender never looks for buildings to attack), 0x42e626 (edge of the field for a retreat), 0x42e52a (where aircraft fly in the last 20 ticks), 0x42edb5 (the 8 points of the defenders in the order of turns) and 0x42bdf3 (a defender's Juggernaut order becomes Attack Normal when it joins). 0x42daf9 is needed because of BAT-22: a fortification has order 19, for which no kind of building exists, and in an unowned territory it would otherwise start to shoot at the buildings it defends. (0x42b792 asks the same question; its correction is in BAT-26.)
  5. Messages after the battle (0x42cc21-0x42ce2e): count the units that changed their colony and survived by (new colony, former colony). For every new colony, in the order defending colony, attacking colony, others by slot: message 40 to it with its total, then message 41 to each former colony, by slot, with the number it lost and the race of the new colony. The words "unit / units" and "unit is / units are" go by the number in the same message. With two colonies these are the messages of the original in their old order.
  6. A unit that changed its colony and still stands in the battle's territories goes, in the territory where it stands (+0x3c), to the defenders list if its new colony owns that territory, otherwise to the invaders list (0x42cc48-0x42cca7). The original does this only in the normal battle on land (flag +0xb), so after a border battle the unit stays in the wrong list when its new colony owns the territory it stands in. Example: two armies cross at a border, and a Re'Lu Command Corps takes over a squad that has just entered the Re'Lu's own territory. It stays among the invaders there, and the fights for that territory which follow count the Re'Lu as one of the invading colonies (0x42f24a, 0x42f438). For units that left the field see BAT-25. The unit starts without task force, destination and mission (BAT-44).
  Battles between two colonies in an owned territory change only after Mind Control: by step 6 and by the words "unit / units" of step 5.
- **Random draws**: none added or left out by the correction itself. A battle with a third colony, or against fortifications of an unowned territory, takes another course, so its later draws and the experience draws after it can differ.
- **Goes with**: BAT-16 (its loop after the battle holds steps 5 and 6), BAT-10 (same mix-up for the Command Corps bonus), BAT-11 (which orders a colony may give), BAT-44 (the order that stays in the map record), BAT-12 and BAT-13 (units taken off twice), BAT-22 (step 4), BAT-25 (retreat territory after Mind Control), BAT-26, UI-39. Replaces the first half of row 4.12 of the copied faults. Rule .256059.
- **Checked**: read in the code by two readers.

### BAT-2 The same border battle is fought again and again

- **Original**: 0x42f5ee looks among the invaders of territory T for a unit u that came from N, and among the invaders of N for a unit v of another colony that came from T (0x42f5f9, 0x42f63b), both not covert and not warheads. It then calls 0x42ef7e and, whatever happened there, starts the search again from the first unit (0x42f677-0x42f680). When both armies still have a unit in place, the pair is found again and fought again with a new battle record. That is so when at 750 ticks the attackers have no territory to retreat to, or when units of either side that have none leave the field before because they are stuck (0x42e969). For the attackers that is usual here, because the land they came from holds the enemy's invaders and is refused as a retreat (0x42bc5a-0x42bc88). Every battle uses up places of the 839 battle units of the turn (0x42bcfd). When none is left, no unit joins, the battle is skipped and the search finds the same pair for ever: the turn never ends. The same happens without any shortage when 0x42ef7e finds no colony for one of the two sides (0x42f060-0x42f06e), because the search does not leave out land units when T is an ocean, but 0x42ef7e does (0x42efd0, 0x42f033). Example: your squad lands from a ship in the ocean T, which is not the rival's, on the rival's coast N, while the rival sends an aircraft from N out over T, and T comes before N in the order of the territories. Afterwards the pass of N looks at the same pair once more with the sides exchanged. Also, 0x42ef7e chooses the two sides anew (0x42ef9a-0x42f05c): the owner of the first unit in number order that came the right way, without asking whether it is covert or whether both sides are the same colony. When the first unit on the attackers' side (invaders of T that came from N, 0x42effd-0x42f05c) is covert and no other unit of its colony joins, the battle has no attackers and is skipped (0x42c898), and the search finds the same pair for ever here too.
- **In play**: Several reports "Our defenses hold!" for one place in one turn, and the survivors gain experience in each (except those that left the field unhurt, 0x42cbe4-0x42cc00). In rare cases the turn never ends.
- **Correction**: Keep a list MET for the turn, emptied at the start of the battle step (0x42fbd6). An entry is two territories and two colonies, both without order.
  1. canJoin(unit, T) = not on a covert mission (0x422ff1), not a warhead, and not a land unit (movement type 1) when T is ocean.
  2. In the pass of T: for each invader u of T in number order whose "came from" +0x40 is set and is another territory N, and for which canJoin(u, T) holds, go through the invaders v of N in number order with +0x40 = T, another owner than u, and canJoin(v, T). If ({T, N}, {owner of u, owner of v}) is not in MET: enter it, fight the battle, and start the search again at the first unit.
  3. The sides are the two colonies found: attacking = owner of u, defending = owner of v. Leave out the choice at 0x42ef9a-0x42f05c. Who joins stays as at 0x42f082-0x42f132: every unit that came the right way and can join, also of a third colony.
  4. In the pass of N the pair is found in MET and is not fought again.
  Each battle adds an entry, so the search always ends. Both sides of a pair have at least one unit that joins, so no border battle is skipped any more. With three colonies A and C against B, C can still fight B after A has fought B; units of A that are still there take part as a third colony.
- **Random draws**: a battle that is no longer repeated takes no record, so the next battle of the turn gets its seed, and its experience draws and the message reactions of computer colonies are not made. The 32 seeds of the turn stay.
- **Goes with**: the decision row "Endless border-battle rescan": the skipping of a pair must be replaced by this. All four causes named there are gone (with BAT-9, step 4, and BAT-38 there is no limit of 839; that a ship counts as coming from a land territory is corrected in BAT-48). Also BAT-1, BAT-9, BAT-16 (border battles are left out there), BAT-36. Replaces the second half of row 4.12. Rules .286617, .620249.
- **Checked**: read in the code by two readers. The endless search was seen in runs of the original's code (.286617, .620249).

### BAT-3 "Our missiles targeted ..." for a colony without missiles

- **Original**: After every battle that was fought 0x42ca47-0x42ca82 sends message 39 ("As you commanded, colony leader, our missiles targeted ...") to every colony in the mask +0xa of the battle record that is neither the attacking nor the defending colony. The mask gets the owner of every unit that joins (0x42bdbf). In the normal battle of a territory another colony can only join with warheads, so the message is right there. In a border battle warheads never join, but the troops of a third colony do.
- **In play**: Your squads fight as the third army at a border, and the report says that your missiles hit the territory.
- **Correction**: Keep a second mask in the battle record, empty when it is opened. At 0x42bd82-0x42bda6, where a warhead whose owner is neither the attacking nor the defending colony is put on the attackers' side, set the bit of its real owner. The loop at 0x42ca47 uses this mask. The old mask +0xa stays as it is: it decides who may watch the battle (0x42f703, 0x452e12). The message 39 to the attacking colony at 0x42c922 is another case and stays.
- **Random draws**: none.
- **Goes with**: BAT-1 (third colony), BAT-26 (messages 38 and 39), BAT-36 (own wording for border battles).
- **Checked**: read in the code by two readers.

### BAT-4 A disbanded unit stays aboard as an empty link

- **Original**: 0x42243d puts a ground unit on a ship. When ship and unit belong to different task forces (+0x36), 0x41d65e lets the unit join the ship's task force or disbands it (0x41d670-0x41d677, 0x41d6e5-0x41d6ec; it disbands it when the ship is in no task force, and when the unit does not fit the kind of the group). After a disband the unit's record is cleared and is the first of the free list (0x42228d), but the boarding goes on (0x422463-0x42247c): the empty record is entered in the ship's slot and gets the link +0x48 to the ship. The next new unit of any colony gets this very record, or, when other units are taken out after it, a later one (0x422204, 0x4222e3-0x4222f4), and 0x422656 does not clear +0x44 to +0x50 and +0x2c. In the computer's own moves only ships of the same task force are offered (0x4223c6-0x4223ee), so this comes up when a computer unit retreats from a battle onto a ship (0x42e4a8).
- **In play**: A new Laser Squad in your factory counts as aboard an enemy transport far away, until it makes its first move (0x4229a4-0x4229af). When that ship is sunk before, your squad is gone too. If the new unit is itself a ship, the two carry each other, and the loss of one of them stops the program (0x42281d-0x422831 calls itself without end). The transport also has one place less.
- **Correction**:
  1. 0x42243d: after the call of 0x41d65e, if the unit no longer exists, stop there: no slot, no link.
  2. 0x422886, after the call of 0x42243d (0x4229bc): if the unit no longer exists, return 1 (done) and write nothing more into it.
  3. 0x4456e2: if the unit no longer exists after the move, send no move command for it. The disband command has already been sent.
  4. 0x42c88a: a battle unit that was made from a map unit which no longer exists is passed over (not Militia and not fortifications, which never have one, 0x42caa4-0x42cb87: they are dealt with as now) after the battle: no damage, no experience, no change of owner, and it is not counted for the messages 40 and 41.
  5. 0x422656: a new unit starts with no destination, no ship, no cargo (+0x44 to +0x50 = 0) and no damage (+0x2c = 0).
  6. When a save of the original is read: empty a ship's slot when the unit in it does not point back to the ship or is not a ground unit in the same territory. And the other way round: set a ground unit's own link +0x48 to 0 when the ship it names does not hold it, because BAT-43 asks that ship.
  That the unit is disbanded is an explicit call and stays.
- **Random draws**: none, except that the disbanded unit no longer makes an experience draw after the battle.
- **Goes with**: BAT-16 (step 2 of its loop), BAT-28 (which ships are offered), ECO-22 (what a computer colony gets back for the disbanded unit). Replaces the first half of row 4.13 of the copied faults. Rule .224930.
- **Checked**: read in the code by two readers.

### BAT-5 Two units can have the same number

- **Original**: Units and buildings share one counter for each owner of a territory: 8 words at 0x571da4, first 0x2000 for no owner, then 0x2800 + 0x800 x player number (0x441a5b). A new unit (0x4226b9) or building (0x4293af, 0x4294f8) takes the next number of the owner of the territory it is made in. After 2,048 numbers a counter runs into the range of the next colony. Units and buildings are searched apart, so only two units, or two buildings, can clash. 0x42ef3b walks a list by "the next higher number" and passes over a second unit with an equal number. 0x4454cd takes the first unit with the number it is given.
- **In play**: Only in very long games with large colonies. A unit does not take part in a battle although it stands there; a click on one of two units with the same number selects the other, and an order moves that one, in a game for one person too (0x4342b9, 0x4454cd); after loading a save a ship can carry the wrong unit.
- **Correction**: The number of a unit or building is a pair: w = 0 when the territory in which the thing is made has no owner, otherwise the player number of that owner + 1 (as now, 0x4226b5, 0x4293ab, 0x4294f4), and a count s = 1, 2, 3 and so on without a limit, one counter for each w, shared by units and buildings as before. Compare w first, then s; below 2,048 that is the order of the original. Everything that uses the number takes the pair: the walk through a list 0x42ef3b, the order of units (0x442bbd) and of buildings (0x442c11), the searches 0x4454cd and 0x445487, the answer of the click test 0x43417e (it puts unit numbers, territory numbers and the stock places from 0xf000 on into one number: give back apart what was hit and which one), the choice of the oldest unit and the oldest building for Sabotage (0x4512c9, 0x45130a), the rows of the units in Statistics (they hold the number together with the mark 0x10000000: 0x458324, 0x458536-0x458545, 0x4586fe), all commands between machines, and the links in a save. The slots of a task force (+0x24) hold a unit, a wanted class or nothing: store which of the three, not a sign. Two places take a remainder and give the same result with s: the start cell in a battle uses s mod 4 (0x42baa2), the number in a unit's name s mod 1024 (0x42270e). Reading a save of the original: w = (number - 0x2000) div 0x800, s = the remainder; a number above 0x5fff or one found twice gets the next free s of the unit's owner (for a building: of the owner of the territory it stands in). Links in the save with a number that was found twice go to the first record that has it, as in the original (0x4454cd, 0x445487). The counter of each w goes on from its saved word (0x571da4), which is the last number given out: s = that word - (0x2000 + 0x800 x w), or the highest s found in the save if that is higher.
- **Random draws**: none.
- **Goes with**: item 4.30, whose text stays true but whose limit 0x8000 no longer exists. Replaces the second half of row 4.13 of the copied faults. Rule .224930.
- **Checked**: read in the code by two readers.

### BAT-6 The points for the highest attack are never given

- **Original**: When several units wait for their turn in the same phase, 0x42ed4e gives points: 32 for more experience than any seen so far, 16 for less damage, 8 for the defending side, 4 for a longer fire delay, and 2 when the attack is above the mark [ebp-0x1c]. The marks for experience and fire delay start at 0, but this one starts at 0xffffffff (0x42ed7c), and the comparison has no sign (0x42edf0-0x42edf3), so it is never passed.
- **In play**: Nothing one can see. The order of turns differs only when all the stronger points are equal.
- **Correction**: In 0x42ed4e start the mark for the attack at 0. When the unit's attack (0x423c2d) is above the mark: 2 points, and the mark becomes this attack. The first unit looked at always gets them (an attack is at least 1). The unit with the most points acts, the first in the list among equals, as before. The routine serves the move phase and the fire phase.
- **Random draws**: none added or left out. Where the order changes, the same draws go to other units, so such a battle takes another course.
- **Goes with**: BAT-12 (destroyed units stay in the list and in this scoring). Row 4.18 of the copied faults (first half). Rule .235217.
- **Checked**: read in the code by two readers. In a small model of the choice the order changed in no tick with fresh units, and in 0.2 / 0.8 / 2.9% of the ticks with 3 / 4 / 6 waiting units of mixed experience and damage.

### BAT-7 The random choice between equal targets never runs

- **Original**: 0x42da92 scores every living enemy (when it is about to fire, only those within range, 0x42dbc8-0x42dbd7) in list order (warheads and Juggernauts choose elsewhere, 0x42dab5, 0x42dac4, and a unit whose order names buildings and that has found one does not come here, 0x42db30-0x42db62); a higher score replaces the target (0x42dcd2). For an equal score there is a random choice at 0x42dc75-0x42dccf, but only when the enemy is nearer than the nearest mark (0x42dc6d-0x42dc73). The mark was lowered to this enemy's own distance just before (0x42dbf4-0x42dc0a), so it is never nearer, and the lines are never reached.
- **In play**: Of two equal enemies at the same distance the one first in the battle list is always shot at.
- **Correction**: Leave out 0x42dc68-0x42dccf. A target is replaced only by a higher score. Nothing changes against the original.
- **Random draws**: none.
- **Goes with**: BAT-51 (the distance that this routine stores), row 4.18 of the copied faults (second half). Rule .236866, and .234442 ("Nothing in a battle is random except ..."), which stays true.
- **Checked**: read in the code by two readers.

### BAT-8 Too many squads are disbanded when a sea territory is overfull

- **Original**: 0x42351d holds the owner's units in a sea territory to 3 ships, 9 ground units, 3 aircraft and 4 warheads (table 0x498530). These are the four limit groups at sea; on land they are infantry with Scouts and Command Corps, artillery with Colonizers, aircraft, and warheads (0x430dea). It counts them once (0x4235cf-0x4235e5), and each disband takes 1 off its own limit group only (0x42367d). The squads that go down with a disbanded ship (0x4227fb) are not taken off. Then the limit group of the squads is checked with the old number.
- **In play**: 4 full Sea Transports end the turn in one sea territory of yours. One goes with its 3 squads, and 9 squads on 3 ships would be allowed, but 3 more are disbanded. With 5 full ships 3 squads are left, with 6 none, and with 7 the turn never ends: nobody is left to disband while the old number is still above 9 (0x423676-0x4236a0).
- **Correction**: In 0x42351d count the units of the limit group anew in the defenders list before every test at 0x4236c3. While the number is above the limit, choose one as before (lowest rank, then lowest type, then least experience, then first in number order), send message 29 and remove it with its cargo. If none can be chosen, go on to the next limit group. Their order stays: ships, ground units, aircraft, warheads. Do the same in the land loop (test at 0x423862) and in the loop for units of other colonies (test at 0x4239a0); nothing changes there for units without cargo.
- **Random draws**: none in the check. Fewer messages 29.
- **Goes with**: BAT-31 (the limits of visitors at sea; it needs this counting too). Contains item 4.21 and replaces row 4.21 of the copied faults. Rule .201624.
- **Checked**: read in the code by two readers.

### BAT-9 Only 32 battle records in a turn

- **Original**: There are 32 battle records with 32 seeds, drawn at the start of the battle step (0x42fbf2). When a fought battle brings the count to 32, it is set back to 0 (0x42cee3-0x42ceee). So after exactly 32 battles none can be watched, and the 33rd takes the first record with the same seed. A battle that is skipped or dropped gives its record back (0x42c8a1, 0x42f5cf). Opening a record (0x42ee56) clears its lists and its mask of colonies, but not the two marks for a Command Corps (+0xc, +0xd), so the next battle in the same record starts with them.
- **In play**: After a turn with 32 battles or more, the Combat Report shows only those after the 32nd. More often: an army with a Command Corps takes an undefended territory of another colony without a fight (message 42), and in the next battle of that turn other attackers have 20 points more in their hit chance (0x42e9f4) although they have no Command Corps.
- **Correction**:
  1. The records are a list without a limit; leave out 0x42cee3-0x42ceee. The readers (0x42f720, 0x452e31) go over all battles of the turn.
  2. 0x42ee56 also clears the Command Corps marks (see BAT-10).
  3. Seeds: the 32 draws at the start of the battle step stay. The k-th record has the k-th seed. A record that is given back keeps its seed for the next battle; that is no error, because no tick was run with it. When a record after the 32nd is opened for the first time, draw its seed then, with the same generator (0x44066c).
  4. There is also no limit of 839 units (0x42bcfd) and 999 buildings (0x42c168) for all battles of a turn: every unit and building takes part (BAT-38, which also gives every unit of the turn a running number). Build this step together with BAT-2: while the switch of BAT-2 is off, the limit of 839 units and the skipping of a pair that cannot be fought (decision row Endless border-battle rescan) both stay, because only the two together end the repeated border battles that neither side can win.
- **Random draws**: one more draw of the second generator for each record after the 32nd. None in turns with up to 32 records.
- **Goes with**: BAT-2 (needed for step 4; fewer records), BAT-38 (the same limits), BAT-10, UI-4, UI-7 and UI-35 (the Combat Report). Replaces the first row 4.25 of the copied faults. Rules .198867, .255389.
- **Checked**: read in the code by two readers.

### BAT-10 The Command Corps of a third colony helps its enemies

- **Original**: The battle record has one mark for the defenders' Command Corps (+0xc) and one for the attackers' (+0xd). When a Command Corps joins, the first is set if its side is the defending colony, otherwise the second (0x42bf5b-0x42bf86). In the hit roll a shooter of the attacking colony reads the second, every other shooter the first (0x42e9ce-0x42ea04). In a border battle a third colony's Command Corps therefore sets the attackers' mark, and the third colony's units read the defenders' mark. Besides, 0x42ee56 does not clear the two marks when it opens a record; only the start of the battle step does (0x42fb6c). A battle that is skipped or dropped gives its record back (0x42c8a1, 0x42f5cf), and its marks go on to the next battle, which takes the same record.
- **In play**: You are the third army at a border and bring a Command Corps: the attackers hit 20% better, your own units do not. Or an army with a Command Corps takes an undefended territory of another colony without a fight, and in the next battle of that turn the attackers hit 20% better, although they have no Command Corps.
- **Correction**: The battle record holds one mark for each colony (a mask by player number) in place of the two. 0x42bf5b: set the mark of the unit's own side. 0x42e9ce: add 20 to the hit chance when the mark of the shooter's present side is set. All marks are cleared when the record is opened (0x42ee56). As in the original, the mark stays when the Command Corps is destroyed or taken over, and a unit that was taken over uses the marks of its new side. A unit of nobody (a fortification in an unowned territory) has no mark. The replay reads the same marks.
- **Random draws**: none by itself. A changed hit chance changes the result of a shot; a chance of 0 or less, or of 100 or more, makes no draw (0x42eaa4-0x42eab6).
- **Goes with**: BAT-1, BAT-9. Battles between two colonies change only when their record brings marks from an earlier one: from a battle that was not fought, or, from the 33rd battle of a turn on, from one that was (0x42cee3, BAT-9). Replaces a row 4.25 of the copied faults. Rule .255389.
- **Checked**: read in the code by two readers.

### BAT-11 Group orders give a battle order to units that may not have it

- **Original**: Opened with Alt held down, Unit Orders gives its order, mission and retreat setting to every unit of the colony in the same territory, the same list (defenders or invaders, 0x4566cf-0x456705) and the same limit group (0x456714-0x456755). In the tutorial Alt does nothing here (0x4564af). A mission is listed only when each of these units may have it (0x4560ad, called at 0x456239). The battle orders are listed by the clicked unit alone (0x4563cb-0x4563f6). The double attack and defense of Berserk need infantry of a race that has it (0x4240f3), but every unit with that order that is still on the field is destroyed after the battle (0x42cb96; warheads, fortifications and Militia never have it).
- **In play**: Human Laser Squads and a Command Corps stand together. A group order Berserk, given from a squad, kills the Command Corps after the battle it won, and it was no stronger for it. At sea all ground units are one limit group, artillery and Colonizers too. Ground units do not fight at sea (0x42f4f1), but with the order given there those still on the field die after their first battle on land.
- **Correction**:
  1. orderAllowed(unit, order): a warhead only Attack Forts (18); a ship (movement type 2) only Attack Normal (0); every other unit 0 and 3 to 18, and Berserk (1) only infantry (class 1) of a race with Berserk (race table row 27 not 0), Juggernaut (2) only infantry of a race with Juggernaut (row 28 not 0).
  2. In group mode list a battle order only when orderAllowed is true for every unit that will get it: same colony, same limit group (0x430b7a at sea, 0x430dea on land), same list (0x456692-0x45675a). For a single unit the list stays as it is.
  3. When the clicked unit's present order or mission is not in the list, select Attack Normal or No Mission (a warhead: Attack Forts). Write nothing into any unit before OK (BAT-15).
  4. OK gives order, mission and retreat to the whole group. The patch notes of the game describe that ("give one battle order, mission, or retreat percentage to an entire stack of units").
  5. The receiver of the order (0x446384) takes a battle order only when orderAllowed is true for the unit. The attack of the computers (0x450634) passes over members that are on the way to be given away (missions 13 to 19). It gives order 3 to every other member that gets neither Juggernaut nor Berserk there, ships included (0x4506af): write the order only when orderAllowed is true. The retreat setting beside it and its draw (0x4506b7) stay.
- **Random draws**: none.
- **Goes with**: BAT-15 (same box), BAT-32 (Alt orders to the whole group), MIS-24 (which missions a moved unit may have), TUT-12. Replaces the row 4.25 "Group orders" of the copied faults; its second half (mission and retreat for all) is meant and stays. Rule .168385.
- **Checked**: read in the code by two readers.

### BAT-12 A destroyed unit still gets its turn

- **Original**: In each phase of a tick a list of the living units whose countdown is 0 is made (0x42fab3 for moves, 0x42fb08 for shots). Whether a unit is alive is asked again only after its choice of a target (0x42e6d0, 0x42eb11), and before a retreat step not at all (0x42e5ef-0x42e6bd). A unit destroyed after the list was made therefore still chooses a target, and in that step a warhead that has reached its target explodes (0x42d832-0x42d8ef) and a Juggernaut, when it is about to fire, strikes the building beside it (0x42d68a-0x42d69f). A destroyed unit whose damage has reached its retreat damage (0x42e5ef-0x42e5f7; always so, except in a colony that could not pay its units, BAT-24), that has a retreat territory and is still on its first side (0x42e5fd-0x42e60e) makes a retreat step. When that does not bring it off the field, it walks on by a cell and marks its old and its new cell as taken (0x42e852-0x42e8a5; an aircraft marks none). When it does, it is alive after the battle (unless its retreat territory is full by then or the way there is too long, BAT-18, 0x42e4b1), and its side's number is lowered a second time (0x42e408, 0x42e410).
- **In play**: A damaged missile that an exploding power plant destroys before its own turn in the shots of that tick still explodes when it has reached its target. (A power plant explodes only when a building is hit, and that happens in the shots.) A squad at the edge of the field that an exploding missile kills before its own move of that tick walks off and lives. (Shots are fired after the moves, and the next list of moves holds living units only.) Because its side then counts one unit too few, the battle can end while one of its units still stands. When it was the last unit of its side, the number falls below 0 and nobody notices the end (0x42b7cd-0x42b82c): the battle runs on to tick 750, and then the attackers count as beaten (0x42fa4c), also when no defender is left.
- **Correction**: First step of 0x42e5ab (move) and of 0x42eaec (shot): when the unit is not alive, return. Keep the later tests, because a warhead destroys itself and a Juggernaut can die of its own blow. Leave destroyed units in the waiting list and in the scoring of 0x42ed4e, so that the order of the living ones stays the same.
- **Random draws**: none added in the battle; a destroyed unit made none there. After the battle one falls away: a destroyed unit that walked off the field survived, and when it was hurt, had less than 500 points of experience and the battle had a defending colony (0x42cc00-0x42cc0c), it made the draw for experience (second generator, 0x451076). The battle takes another course after such an event. In a battle that is watched, the explosion of a dead warhead also makes draws of the first generator: it is shown as nine explosions (0x42d8f6-0x42d935), each with two draws for its picture (0x452588, 0x45259a) and more for its sound (0x4525d1). In the remake such draws are on the separate stream.
- **Goes with**: BAT-1 and BAT-13 (with these three every unit is taken off its side's number exactly once), BAT-20 and BAT-21. Replaces the row 4.25 "A unit destroyed earlier in the same phase" of the copied faults. Rule .234791.
- **Checked**: read in the code by two readers.

### BAT-13 Destroyed attackers come back to life when the time is up

- **Original**: When a battle reaches tick 750 and is not decided, 0x42fa24-0x42fa4a sends every unit of the attacking side off the field (0x42e3da), without asking whether it is alive or still there. That sets its cell to 127,127, and after the battle this cell means "left the field alive" (0x42cb9c-0x42cbb0). So units destroyed long before and warheads that have exploded are alive again, with a damage of at most their table defense - 1, can gain experience when they were hurt, the battle had a defending colony and they have less than 500 points, and go to their retreat territory if they have one. Units that had already left get their retreat move a second time; when the retreat territory is full by now, that move is refused and they are destroyed (0x42e4b1).
- **In play**: After a long battle that the attacker lost, the squads that he lost in it are alive again and stand in their retreat territory, if they have one. The missiles that he had fired are worse for the defender. They have no retreat territory (0x42bb8a-0x42bbb1), so they stay among the invaders and count as open units of a rival at the end of the turn (0x423038). The whole open garrison is removed because of them (0x4232e6-0x42334f), and then the missiles themselves (0x42352c-0x423554). Dead squads that have no retreat territory (Berserk ones, or when no own land with room and without open invaders is next to it, 0x42bc27, 0x42bc64) are worse still: they stay in the same way, the garrison is removed, and because they are ground units the territory becomes theirs (0x4233a6-0x4233da), although the message said that the defenses held.
- **Correction**: At 0x42fa24 send a unit off the field only when it is on the attacking side and alive (+0x17 not 0). The attackers' number is then set to 0 as before (0x42fa4c), so the defenders hold.
- **Random draws**: none in the battle. Destroyed attackers make no experience draw after it (second generator, 0x451076). One draw can be added: a unit that had left before, and that is no longer destroyed by a refused second move, makes it when it was hurt, the battle had a defending colony and it has less than 500 points.
- **Goes with**: BAT-1, BAT-12, BAT-16 (what happens to the living ones that have no retreat territory), BAT-25. Rule .617646.
- **Checked**: read in the code by two readers.

### BAT-14 Cells stay marked as occupied after a unit has left

- **Original**: A ground unit or ship marks two cells as occupied (bit 0x1): the one it stands on and the one it came from (0x42e852-0x42e8a5). A marked cell costs 50 to enter. When a unit leaves the field (on a retreat, 0x42e6be, after 101 failed moves, 0x42e970, or as an attacker at tick 750, 0x42fa40), 0x42e3da first sets its column and row to 127 and then clears the cell it came from, and for a ship "its own cell", which is now 127,127 and off the field. The cell it really stood on stays marked (for a unit that has not moved yet the two are the same, 0x42bedc-0x42beeb, so nothing stays). The routine does not ask whether the unit is an aircraft (0x42e416), although aircraft never mark a cell; an aircraft that leaves so clears the mark of a unit that holds that cell. When a unit is destroyed (0x42cfea-0x42d04a), a ship clears both cells, a ground unit only the one it came from (for one that has not moved yet this is its own cell), an aircraft none.
- **In play**: After a retreat others walk round a cell where nobody stands.
- **Correction**: In 0x42e3da keep the unit's column and row before they are set to 127. When the unit is not an aircraft or warhead (movement type 3): clear bit 0x1 of the cell it came from (+0x1b, +0x1c) and of the cell it stood on, each only when it lies on the field (columns 0 to 26, rows 0 to 17) and no other unit holds it (BAT-49). For movement type 3 clear nothing. In 0x42cf85 (destroyed) change nothing but what BAT-49 says: the wreck of a ground unit stays on the field in the replay (only the pictures of ships and aircraft are taken away, 0x42d094-0x42d0bd), and its cell stays an obstacle.
- **Random draws**: none by itself. The ways after a retreat can differ, and so the rest of that battle.
- **Goes with**: BAT-49 (a mark that another unit still needs), item 4.10 (cells off the field). Replaces the row 4.25 about occupied cells of the copied faults. Rule .614698.
- **Checked**: read in the code by two readers.

### BAT-15 Unit Orders changes the unit even when it is cancelled

- **Original**: While 0x45615a fills the two lists, it writes into the unit: mission 0 when the unit's mission is not offered (0x4562a1-0x4562b3), battle order 0 when its order is not offered (0x4563f6-0x456408), and Attack Forts for a warhead (0x45640c-0x456417). Cancel (0x456779; refused in the tutorial, 0x456769) puts nothing back and sends nothing. After a reset to 0 no line of the list is selected (a warhead gets Attack Forts selected, 0x45640c-0x45645c), and OK then stores -1 (byte 0xff) as mission or order when the player picks none (0x45656b-0x456591, 0x456612-0x45663d).
- **In play**: A unit suppresses the population and is moved to another territory of yours, where it goes on doing so. You look at its orders in the same turn and press Cancel: the mission is gone. (From the next turn on it has its move points back, 0x4234da, the mission is offered, and nothing is lost.)
- **Correction**: Opening the box writes nothing. When the unit's mission is not offered, select "No Mission"; when its battle order is not offered, select "Attack Normal"; for a warhead select "Attack Forts", its only entry. Exactly one line of each list is always selected, so -1 cannot come up. Only OK writes mission, order, retreat and name (the name only for a single unit, 0x456640). A warhead needs no order in its record: the battle gives it order 18 by itself (0x42bf30). When a save of the original is read, a mission or battle order of 0xff becomes 0.
- **Random draws**: none.
- **Goes with**: BAT-11 (group orders), MIS-24 (which missions a moved unit may have), TUT-12 (same routine, refused box in the tutorial). Rules .168385, .186473 (its last case, "even if closed with Cancel", falls away).
- **Checked**: read in the code by two readers. The value 0xff was seen in a saved game of the original (.168385).

### BAT-16 The beaten attacker takes the territory

- **Original**: A unit that leaves the field without a retreat territory (+0x14 = 0xffff) is not moved (0x42e47a). It stays in the invaders list of the battle territory and counts as a survivor (cell 127,127, 0x42cb9c-0x42cbb6). That happens to every attacker without a retreat territory when tick 750 is reached and both sides still have units (0x42fa0f-0x42fa16), and to one that could not move for 101 tries in a row. At the end of the turn 0x4232da asks whether an open unit of another colony is among the invaders (0x423038). It takes any such unit for the winner of the battle: every defender that is not on a covert mission is removed with its cargo and without a message (0x4232fc-0x42334f), and when an open ground unit or ship is left over, the units of its colony there become defenders and the territory goes to that colony (0x4233a6-0x4233da), with 0 colonists. When only aircraft are left over, the garrison is removed all the same and the owner stays, but only where colonists live: a sea, or land without colonists, then belongs to nobody (0x4420a5-0x4420ba), unless a covert ground unit or ship of the owner still stands there (0x4420b1). A unit has no retreat territory when no neighbor of the battle territory belongs to its colony, is in use and no unusable slot (0x42bc14-0x42bc1a), has room and is free of open invaders (and for aircraft lies in fuel reach); warheads, fortifications, Militia and infantry with the order Berserk of a race that has this order never have one (0x42bb73-0x42bbb1).
- **In play**: you read "Our defenses hold!" at the start of the turn, but your garrison has vanished without a word and the territory belongs to the beaten colony. It is most likely after a landing from a sea that the attacker does not own.
- **Correction**: In 0x42c88a, in the loop over the units after the battle, before 0x42cb90 (so not for Militia and fortifications): when
  - the battle is not a border battle, and
  - the unit is on the side that lost (attackers when the attackers' number is 0, otherwise defenders; when both are 0, the attackers have lost; use group() of BAT-1 with the unit's present side), and
  - it left the field (not alive, cell 127,127), and
  - it has no retreat territory (+0x14 = 0xffff),
  then remove it with its cargo like a destroyed unit (0x42ccae): no damage, no experience, no change of owner.
  The battle record needs its kind for this: normal battle, border battle, or battle between two invading colonies. The flag +0xb does not tell: it is 0 for the last two and also for a normal battle at sea. Border battles are left out because what is left of both armies goes on into the battles of the two territories, which decide.
  0x4232da stays as it is: after a lost attack no open invader is left, and after a won one it is right to remove what is left of the defenders.
  A Berserk unit of the attackers that is still on the field at tick 750 is destroyed too (BAT-41); in the original it survives. (No warhead is on its way any more at that time.)
  The loop over the units after the battle (0x42ca99-0x42cd21), all corrections together. For each battle unit in list order:
  1. Militia: BAT-27. Fortification: as before (0x42cb1c-0x42cb87). Go to the next unit.
  2. The map unit no longer exists: next unit (BAT-4).
  3. A warhead is set to not alive, as before (0x42cb8c).
  4. Battle order 1 (Berserk): go to step 7 (BAT-41).
  5. The four conditions above: remove.
  6. Alive, or left the field (127,127): it survives. Damage as before. If its side now is not its side at the start: count it for the messages (BAT-1 step 5), give it the new owner, and change its list only when it did not make a retreat move (BAT-25 step 3, BAT-1 step 6). Then its experience, as before but after the change of owner (BAT-47).
  7. Otherwise it is destroyed as before (0x42ccae).
  "Remove" is the same as step 7 without the test for a special name.
- **Random draws**: the removed units make no experience draw after the battle (second generator, 0x451076), which they make in the original when they were hurt, have less than 500 points and the battle had a defending colony.
- **Goes with**: BAT-1, BAT-2, BAT-12 and BAT-13 must be done as well: they make sure that a battle is over only when one side is really gone and that only living units leave. Solves most of BAT-17. BAT-4, BAT-27, BAT-41 and BAT-47 (steps of the loop). BAT-44 (a unit that changes its colony starts without orders). BAT-18 and BAT-25 decide which units have or reach a retreat territory. Rules .258307, .617646, .200254.
- **Checked**: read in the code by two readers. How often a battle reaches tick 750 was not measured.

### BAT-17 The winner among several invading colonies is forgotten

- **Original**: When two or more colonies invade the same territory with open units that are no warheads (0x42f27b-0x42f297), 0x42f24a lets them fight one another in a random order until one is left (the order is drawn from the number of the turn, 0x42f2c9-0x42f2ce, so it is the same everywhere in one turn). 0x42f142 returns the winner of each fight, but the last winner is dropped (0x42f34b-0x42f34f), and 0x42f24a returns nothing. The normal battle 0x42f3cd then takes as attacker the owner of the last open unit in the invaders list that is no warhead (0x42f438). A beaten colony can still have a unit there (BAT-16). When that unit is last in the list, its colony attacks, and only its units and the warheads join (0x42f52f-0x42f56a; no ground units at sea, no units on a covert mission and no warheads of the colony that defends, 0x42bcd5-0x42bcf4).
- **In play**: You beat the other invader, but in the battle for the territory his last squad attacks and your army only watches. Who gets the land in the end depends on the order of the list.
- **Correction**:
  1. 0x42f24a returns the winner of its last fight, or "none" when there was no fight.
  2. 0x42f3cd: when a winner is given and still has a unit among the invaders that can join (canJoin of BAT-2), it is the attacker. Otherwise choose as before.
  3. With BAT-16 the loser of each of these fights has no open unit left in the territory apart from warheads, so the winner is alone. The warheads of all colonies but the defending one still join on the attackers' side, as before.
- **Random draws**: none by itself.
- **Goes with**: BAT-16 (step 3; steps 1 and 2 can be built without it), BAT-1, BAT-36 (wording of the reports of these fights).
- **Checked**: read in the code by two readers.

### BAT-18 A retreat fails because the way is too long

- **Original**: A unit that leaves the field is given 127 moves (0x42e488; also 0x42cce4), which can only mean that its retreat shall always succeed. But the move order 0x422886 never reads this value. It measures the way from the territory where the unit began the turn (+0x38) to the retreat territory (0x4228ae-0x4228e4) and refuses when that is more than the moves of the unit type (0x422900-0x422912). A step into own land from land that is not one's own costs 25 (0x422bd5), except from the territory where the unit began the turn, where it costs 2 (0x422ba7-0x422bbe), so in practice only a way through own land counts. For aircraft every step costs 1 (0x422b73). A refused unit gets column 126 (0x42e4b1) and is destroyed after the battle. The retreat territory is the first neighbor of the battle territory in number order that fits (0x42bb67), not the nearest to where the unit came from.
- **In play**: Infantry (3 moves) attacks, is hurt and walks off the field alive. Its retreat territory is 4 own territories away from where it began the turn, and the squad is gone.
- **Correction**: Give 0x422886 a mark "retreat". The call at 0x42e4a8 sets it, and so does the one at 0x42ccf8; all other calls do not. With the mark, leave out the comparison at 0x422900-0x422912. Everything after it stays: the retreat territory (0x42bb67 chooses only own ones) must have room (0x422920), at sea a ground unit needs a free place on a transport. When there is no room, the unit is destroyed as before. A unit that has retreated has 0 move points left (+0xa); in the original the byte holds what a long way leaves over (0x4229c8). Nothing reads it before the end of the turn sets it anew.
- **Random draws**: none in the battle. A unit that now survives makes its experience draw (second generator, 0x451076) when its experience is below 500, it was hurt in this battle, and the battle had a defending colony (0x42cbe4-0x42cc10).
- **Goes with**: BAT-16 (units without any retreat territory), BAT-25 (retreat territory after Mind Control), BAT-28 (free transports), BAT-4 (a computer unit that boards). Rule .258307.
- **Checked**: read in the code by two readers.

### BAT-19 Attacking aircraft fly to the middle when they are to retreat

- **Original**: A retreating attacker heads for the last field column of the row it is in (0x42e63c-0x42e67e, table 0x478f4c): column 17 in rows 0-2, 20 in rows 3-5, 23 in rows 6-8 and 15-17, 26 in rows 9-14. The flight step replaces every target column above 21 by 9 (0x42e05a), so in rows 6 to 17 the aircraft steers for column 9. It leaves only when its turn happens to bring it within 1 column of the edge, or at 750 ticks. The closing flight of attackers who have won and have no target left (0x42e4c8, 0x42e4e2) to column 27 (0x42e53a) is turned to column 9 in the same way.
- **In play**: A damaged bomber set to retreat turns back over the enemy instead of flying home, and often does not get away.
- **Correction**: 0x42e049 gets a mark from its caller. For the retreat step (0x42e5ef-0x42e6c3) and for the closing flight (0x42e515-0x42e543) the target column is used as it is; only for flight at a unit or a building does "above 21 becomes 9" stay. The row limit (above 18 becomes 9) stays in all cases. The aircraft leaves when it is within 1 cell of the edge cell, tested before each step, as before. This holds for the retreat only; in the closing flight nothing leaves the field, as before. (The second caller, a ship with no cell ahead, 0x42e2fc, flies at column 9 and does not change.) Units of a third colony in a border battle go to column 0, see BAT-1.
- **Random draws**: none of its own; battles in which an attacking aircraft retreats run differently afterwards.
- **Goes with**: BAT-1, BAT-18.
- **Checked**: read in the code by two readers. The flight step was run in a small model with the turning table 0x47901d, from every cell and direction: corrected, every aircraft reaches the edge within 28 steps; in the original only 20 to 73 of 100 did in rows 6 to 17, depending on the row.

### BAT-20 A destroyed building is destroyed again

- **Original**: 0x42d137 adds the damage of a hit and then tests "damage at least hit points", without asking whether the building was destroyed before. The first time 0x428b39 clears the building's record. The second time 0x42d1e0 reads square 0 from the cleared record, and 0x428c4a removes whatever building of one square stands on square 0 (not for housing, 0x42d1d7, and not in a replay, 0x42d1ce). A building of the power plant family explodes again: 3 damage to the units around it (0x42d16d-0x42d1c7, BAT-46). It happens when a warhead reaches a building that another unit destroyed first (0x42d867), and when a Juggernaut that is about to fire strikes a building beside it that others destroyed after its last move step (0x42d68a-0x42d69a; in the move step it gives such a building up, 0x42d6c1-0x42d6de). One Juggernaut alone is enough too: it strikes the building beside it already while it chooses its target (0x42dace, 0x42d69a) and then fires at the same building in the same step (0x42ebdd), also when the strike has destroyed it. This shot always hits, because its chance is 100 or more (100 for a Juggernaut, 0x423fed, and 25 more, because the strike sets the distance to 0, 0x42d685; cover takes at most 25). It falls away only when the Juggernaut is dead by then, from the 2 points of damage of its own strike or from a power plant that exploded (0x42d69f, 0x42d1c2, 0x42eb11).
- **In play**: The building on the topmost square of the settlement disappears, when it takes up one square only, although nobody attacked it.
- **Correction**: First step of 0x42d137: if the damage counted so far is already equal to or above the hit points, return at once. The late warhead still explodes and still damages the units around (0x42d878-0x42d8ef). Housing is never removed in battle (0x42d1d7) and loses nothing by this, because damage above its hit points is not counted anyway (0x42cea6).
- **Random draws**: none of its own; a battle in which a power plant no longer explodes twice can run differently. In a battle that is watched, the draws for the picture and the sound of the second row of explosions fall away too (0x42d1f6-0x42d262; first generator, in the remake the separate stream).
- **Goes with**: BAT-21, BAT-37, BAT-46.
- **Checked**: read in the code by two readers.

### BAT-21 Juggernauts and buildings that are already destroyed

- **Original**: 0x42d619 keeps the building a Juggernaut has chosen (+0x2c). Whether it is destroyed is asked only within 1 cell and only in the move step (0x42d6c1-0x42d6d5). Farther away the Juggernaut walks on to the ruin, and in the fire step it strikes the ruin beside it once more and takes the 2 points of damage itself (0x42d68a-0x42d6a4). In the choice of a new building, 0x42d5e0 passes over every building that another Juggernaut has picked, dead ones included.
- **In play**: A Juggernaut walks across the field to a ruin, and buildings that a dead Juggernaut had picked are left standing until nothing else is left.
- **Correction**: First step of 0x42d619, in the move step and in the fire step: if a building is chosen and its damage is at least its hit points, clear the choice and choose anew in the same call (0x42d700). In 0x42d5e0 count only Juggernauts that are alive (+0x17 not 0). The warheads' count of picks (0x42d26d, 0x42d2c0) stays, exploded warheads included: it spreads the warheads over the targets.
- **Random draws**: none of its own (a new choice sets distance 9999, so there is no shot and no fire draw in that step when another building is found); the battle runs differently.
- **Goes with**: BAT-20, BAT-12.
- **Checked**: read in the code by two readers.

### BAT-22 Units told to attack one kind of building give up on buildings

- **Original**: Battle orders 5 to 17 name one building family (order minus 4). When 0x42d423 finds no such building, it sets order 4 (Attack Buildings) and calls itself (0x42d5b0-0x42d5c0). The inner call stores the building it found in +0x2c; then 0x42d5c6 stores the outer call's empty result over it. Only the distance is kept. 0x42db49 finds no building, and the unit goes on to choose enemy units. In the fire step the search looks only at buildings within range (0x42d561), so there "none" means "none in range".
- **In play**: A unit with Attack Farms shoots only at enemy units once the farms are gone, although other buildings stand beside it.
- **Correction**: After the inner call (0x42d5bb) take over its building as well as its distance: the outer result becomes what stands in +0x2c. Nothing else changes. The unit then goes for that building as with Attack Buildings. In the fire step this also means: on its way to a farm it shoots at any building in range, and at enemy units only when no building is in range. The next move step chooses the farm again. Attack Forts does exactly this in the original (0x42d489-0x42d496).
- **Random draws**: battle generator only: the empty fire draw at 0x42eb3a-0x42eb7c goes, hit rolls on buildings come.
- **Goes with**: BAT-1 (step 4, needed), BAT-23, BAT-37 (which kind an Art Complex is). It touches only attacking units to which a person gave such an order: computer colonies give orders 0 to 3 only (0x41e433, 0x41e47b, 0x41e4b9, 0x45067b, 0x4506a1, 0x4506b3, 0x450b52), and units of the defending colony never look for buildings (0x42daf9-0x42db18). That test asks "side = defending colony". The fortifications of an unowned territory fail it (side 255 against -1). They have order 19, for which no building family exists, so with this correction alone they would shoot at the buildings of their own territory. Step 4 of BAT-1 (test the group, not the colony, at 0x42daf9) must be done with it.
- **Checked**: read in the code by three readers.

### BAT-23 The weaker of two equally near targets

- **Original**: The choice of a building (0x42d571-0x42d595) and of a fortification (0x42d3d5-0x42d3fb) goes by distance; on equal distance the one with less left should win. But the mark "least left" is set only by a tie, not when a nearer target is taken. It still holds its start value, the highest possible, so the second of two always wins the first tie.
- **In play**: Of two buildings at the same distance the unit attacks the one that comes later in the list, even when the other one is almost destroyed.
- **Correction**: In both places, when a nearer target is taken, also set the mark to what that target has left: hit points minus damage for a building (0x42d576), defense minus damage for a fortification (0x42d3da). The comparison on a tie stays "less than", so with equal values the first in the list stays. The choice of a building by warheads (0x42d551) sets both already and does not change. Nor does the choice of a building by Juggernauts, which take the nearest one and on a tie the first in the list (0x42d77d-0x42d782).
- **Random draws**: none of its own; targets, and so the course of battles, can change.
- **Goes with**: BAT-22 (the same search for buildings), BAT-51 (the same choice of a target).
- **Checked**: read in the code by two readers.

### BAT-24 Retreat damage of a colony in debt

- **Original**: When a unit joins a battle, 0x42be33-0x42be58 works out its retreat damage as defense times retreat percentage. The mark "colony has not paid" (+0x16) is still 0 then; it is set later, at 0x42be79-0x42be94. In the battle the mark halves the defense (0x423e81). Example: defense 24, retreat at 50%: the retreat damage is 12, and at 12 damage the unit is destroyed.
- **In play**: A colony could not pay its units. Those of them that are set to retreat at 50% or more (units with little defense also at less) never get away because of their damage; they are destroyed first. (Attackers still leave when 750 ticks are over, and a unit that is stuck leaves too.)
- **Correction**: In 0x42bcbc do the step 0x42be79-0x42be94 (the mark +0x16) before 0x42be33. The retreat damage then goes by the halved defense. Rounding and the least value 1 for a percentage above 0 (0x42be5c-0x42be69) stay. Units of nobody count as paid (item 4.4).
- **Random draws**: none of its own; battles of colonies that could not pay their units run differently, and more survivors mean more experience draws (0x45107d).
- **Goes with**: BAT-18.
- **Checked**: read in the code by two readers.

### BAT-25 A mind controlled unit that leaves the field

- **Original**: A unit taken over by Mind Control keeps the retreat territory of its first side (+0x14). At 750 ticks, when its new side is the attacking one (0x42fa24-0x42fa3f), or after 101 failed moves on either side (0x42e969), 0x42e3da moves it there while it still belongs to its old colony. After the battle it gets its new owner (0x42cc40-0x42cc45), the change of list, which is tried only after a normal battle on land (+0xb, 0x42cc48), fails because it is no longer in the battle territory (0x42cc82, 0x42239b), and at the end of the turn it is a stranger among the defenders of the old colony's territory and is removed (0x42359a). Only an aircraft within the fuel reach of its new colony is put among the invaders there and stays, as long as that colony has no open ground unit or ship there (0x423407-0x423464).
- **In play**: The Re'Lu read that they have mind controlled a unit, but they never get it.
- **Correction**: (1) When Mind Control changes the side (0x42ec81-0x42ecc6), choose the retreat territory again for the new side with 0x42bb67. A unit that comes back to the side it started on gets its first retreat territory back: keep that one beside the new one, and let a replay start every unit with it. In a replay the choice is not made: a unit on another side than at the start never walks to the edge, so its retreat territory does not matter there. (2) In 0x42e3da, not in a replay, when the unit has a retreat territory and its side now (+0x18) is not its side at the start (+0x8), as at 0x42cc15 (do not compare with the owner of its map record: a missile of a third colony fights on the attackers' side): first give the map record the new owner, put it into the list of the territory where it stands (+0x3c) that fits this owner (defenders if the colony owns that territory, otherwise invaders), then make the retreat move. (3) After the battle (0x42cc15-0x42cca7) count the unit for messages 40 and 41 as before, but change its list only if it did not leave the field with a retreat move. The list always goes by the new owner and the territory the unit stands in: defenders if that colony owns it, otherwise invaders; after border battles too, where the original leaves the list as it was (0x42cc4a). The retreat by damage stays closed to it (0x42e608; the manual says so). Without a retreat territory it stays; if its new side lost, BAT-16 applies.
- **Random draws**: none.
- **Goes with**: BAT-1 (which colony gets the unit), BAT-13, BAT-16, BAT-18, BAT-44 (it starts without orders).
- **Checked**: read in the code by two readers.

### BAT-26 A conquest reported as a missile attack

- **Original**: 0x42b768 calls a battle a missile attack when all its units are warheads (that question has an error of its own, BAT-50), or when no unit of the battle list, destroyed ones included, is on the defending side at the end (+0x18). Mind Control changes the side, so when every defender was taken over, the defenders get message 38 and the attackers 39 instead of 33 and 31 (0x42c8d1-0x42c937). Militia and fortifications cannot be taken over (0x4240a5-0x4240cf), so it needs a battle without them: in a territory where nobody lives or works in a building, or in the open.
- **In play**: After such a battle both sides read of a missile attack although no missile was fired.
- **Correction**: At 0x42b792 test the side at the start (+0x8) instead of the present side (+0x18). A unit of nobody in an unowned territory counts as a defender here too (compare "no owner" with "no owner", see BAT-1). The second condition itself stays: ground units and missiles against a territory without any defender still give 38 and 39.
- The battle for an unowned territory (there is one only when a missile is among the invaders, BAT-40) now comes to the messages 31 to 34 when something defends it, unless only missiles attack (BAT-50). The original would send 32 or 33 to player -1 and read the race of player -1 for 31 and 34 (0x42c93c-0x42ca42). Send nothing to nobody. The attacker reads, without a race: after a victory with a unit that can take the territory "All defending forces have been either killed or driven off.  We now control %s.", after one without such a unit the text of BAT-40, after a lost attack "The defenses of %s held off our attack.  We have lost the battle." Message numbers (31, 34), priority and picture stay. A computer colony does not react to these messages, just as it does not react to 39, which it gets in the original.
- **Random draws**: none in the battle. After a conquest that was called a missile attack the reactions of computer colonies change: the defender's 33 starts the same draw as 38 (0x415457) and can start one more for a comment (0x415369, 0x4153a3); the attacker's 31 starts one of its own (0x41555b) and can start one for a comment, where 39 starts none. (Psycho Psusie has no such reaction, 0x470b54, only the comments.) Rule .376168.
- **Goes with**: BAT-50 (the other question of the same routine), BAT-1, BAT-36, BAT-40.
- **Checked**: read in the code by two readers.

### BAT-27 A Militia that leaves the field counts as killed

- **Original**: After the battle every Militia that is "not alive" costs the territory 100 colonists, as long as the defenders still have units (0x42cabb, 0x42cadd-0x42cb17). Leaving the field after 101 failed moves in a row also sets alive to 0 (0x42e969, 0x42e3e1). A Militia has no retreat territory, so this is its only way off the field.
- **In play**: Rare: a Militia that finds no way to its target 101 times in a row disappears from the battle, and 100 colonists are gone although nobody hit it. (Other units do not shut it in: a cell in which one stands is only dear to enter, 0x42dd95.)
- **Correction**: At 0x42cadd subtract the 100 colonists only when the Militia is not alive and does not stand at 127,127. If the defenders lost, the colonists are set to 0 as before (0x42cd27-0x42cd50: after a battle for a settlement whose territory still belongs to the defenders).
- **Random draws**: none.
- **Goes with**: BAT-16 (its test must not reach Militia).
- **Checked**: read in the code by two readers.

### BAT-28 No room on a transport after a computer colony's move

- **Original**: 0x412293 notes the unit that is moving in 0x477928 (0x4122b9). Three ways out do not clear the note: a warhead that cannot reach its goal this turn (0x412346), an aircraft beyond its fuel reach (0x412391; for a person only when it would have to stay where it is, otherwise the crash question comes), Cancel in the crash question (0x4123c8). While a unit of a computer colony is noted, 0x4223c6-0x4223ee accepts only transports of that unit's task force. A person's transports have task force 0 (one that was taken over from a computer colony can keep its number, BAT-44). So when the noted unit is in a task force, they are passed over until the next move order replaces the note; when it is in none, the two numbers are equal and nothing goes wrong.
- **In play**: Only when a warhead or an aircraft of a task force was the last computer unit to get a move order, and could not carry it out, and only until the next move order of anybody (0x4122b9, 0x41241b): your squads are refused a free Sea Transport of your own: when you pick the squad up, the sea is not marked as reachable. (The order to board still works, because it notes your own unit first; only in a network game another machine that carries it out can refuse it, 0x44562e.) A squad beside the sea that retreats from a battle never chooses the ship (0x42bc20-0x42bc2e): it gets another territory, or none and fights to the end.
- **Correction**: Do away with the note. 0x4223ae and 0x422521 get the boarding unit as an argument, handed on by 0x412293, 0x41e1c4 and their way search (0x422b0d there asks for type 22 and must hand on the unit too), and by the move that 0x412293 orders (0x4456e2, 0x422886 with its way search, its room test 0x422926 and the search for the ship 0x422447), by the choice of the next step on a long way (0x422c72, room tests 0x422dbd and 0x422e82), and by the routine that carries out a move ordered on another machine (0x44562e, which calls 0x422886). The task force is compared only when that unit is given and belongs to a computer colony. All other callers (the retreats 0x42e4a8 and 0x42ccf8, which call 0x422886 themselves, marks of reachable territories, new units) give none, and there is no task force test. The comparison at the boarding itself (0x422452) is made only for a unit of a computer colony too.
- **Random draws**: none.
- **Goes with**: BAT-4, BAT-30 (it changes the same room test), BAT-34 and BAT-35 (they rewrite 0x422c72; where their steps ask whether a territory has room, ask with the boarding unit as here), BAT-44 (it changes the comparison of the task forces at the boarding).
- **Checked**: read in the code by two readers.

### BAT-29 Fuel reach after a Shockwave Carrier has moved

- **Original**: The fuel reach marks of all territories (+0x6d) are worked out only by 0x423210, which is called at one place, the start of the territory refresh (0x441fe0: end of turn, new game, load). During the orders a carrier that has moved still counts where it stood. The crash question for a person's plane (which is refused without a question when its step of this turn is the territory where it stands, 0x412386) and the refusal for a computer colony's plane (0x412356-0x4123b9) and the retreat territory of aircraft (0x42bc46-0x42bc58) use the old marks. The computers also choose places to refuel (0x41bccf) and send fleets (0x41eaf4) by them.
- **In play**: Planes flown to the carrier's new place are warned of a crash that will not come; planes left behind get no warning and crash at the end of the turn.
- **Correction**: Work the marks out from the present state whenever they are asked for during the orders and the battles, or anew after each change: a unit of type 14 was made, moved, lost or changed owner; a building of family 8 or 12 was finished, damaged, repaired or removed; a territory changed owner; the colony learned Neutrionic Fuel (0x423166-0x42317a), which the Skirineen can sell during the orders, or Transporters (BAT-42; during the orders only by the cheat code). Rules of reach stay (0x423152). Keep the marks apart from the results of a way search that is still in use. During the territory refresh at the end of the turn all crash tests use the marks worked out at its start, as in the original, so that the order of the territories does not matter (.82576).
- **Random draws**: none.
- **Goes with**: BAT-35, BAT-42 (Transporters lengthens this reach too).
- **Checked**: read in the code by two readers.

### BAT-30 Room for a new ship in another colony's sea

- **Original**: A new unit is put among the defenders if its colony owns the territory, otherwise among the invaders (0x422681-0x42268c). The room test (0x422692) calls 0x422521, which always counts the defenders list (0x422533). In a sea of another colony the owner's ships decide. In an unowned sea nothing is counted, so a 4th ship is made, and in the same end of turn one of the four is disbanded, not always the new one (0x423631-0x42366a).
- **In play**: Your Shipyard's ship waits because another colony has 3 ships in that sea, although you have none there.
- **Correction**: In 0x422656 count the units of the maker's own colony that stand in the territory, whichever list they are in, by the same limit groups and limits (sea 0x430b7a and 0x498530, land 0x430dea and 0x498520). For a ground unit at sea look for a free transport of the maker's colony. In an own territory nothing changes. A unit without room is not made and stays finished in the queue; it is tried again in every turn in which the building works (0x4299a7-0x4299ae). The landing box of the Skirineen (0x427078, 0x4270e5) counts in the same new way, so that it offers only territories where the unit can be made. When the hired ground unit then goes aboard (0x42808e, 0x42243d), only a transport of its own colony is taken: the search 0x4223ae does not ask for the owner (0x4223bd-0x4223fd), and in a sea that belongs to nobody a hidden transport of another colony can stand first in the list. The other tests in 0x422521 stay for all callers (a warhead needs a finished and undamaged Missile Base or Anti-Colony Assault Silo, 0x422546; no ship on land). The other callers keep their count too; the choice of the first launch sea of a Shipyard (0x42922b) so goes on preferring seas by the ships of their owner.
- **Random draws**: none.
- **Goes with**: BAT-28, BAT-31.
- **Checked**: read in the code by two readers.

### BAT-31 Unit limits of visitors at sea

- **Original**: At the end of the turn 0x423885-0x4239d0 counts each colony's units in the invaders list by the limit groups of the land (0x430dea) and holds them to the land limits (0x498520: 4, 2, 3, 4), at sea too. Ships fall into the infantry group there. For the owner's units the routine asks for land or sea (0x4235b3). The open units of visitors, except aircraft, are already gone at this point (0x42352c-0x423554), so the count in the invaders list meets only hidden units and aircraft.
- **In play**: 2 Sea Transports with 6 squads, all on spy missions in a foreign sea, count as 8 of 4 infantry units, and 4 are disbanded.
- **Correction**: In 0x423885-0x4239d0, when the territory is ocean, use the limit groups of the sea (0x430b7a) in the count (0x4238b0) and in the choice of the unit (0x4238f9), and the sea limits (0x498530: 3 ships, 9 ground units, 3 aircraft, 4 warheads) in the test (0x4239ad). The choice of the unit to disband stays: lowest rank, then lowest type, then least experience, then the lowest number. Count again after each disband, because a ship takes its squads with it.
- **Random draws**: none. There are fewer messages 29, as with BAT-8.
- **Goes with**: BAT-8 (the same fault of counting once), BAT-30.
- **Checked**: read in the code by two readers.

### BAT-32 Alt and the destination of a group

- **Original**: With Alt held, an order to go somewhere is given to every unit of the same colony, the same limit group and the same list as the selected unit (0x4344ce-0x4345b0). But when the place clicked is the territory where the unit stands, 0x4344b5-0x4344c9 clears the destination of the selected unit before Alt is asked for.
- **In play**: You call back a group with Alt, but only one unit stays; the others walk on next turn.
- **Correction**: At 0x4344b5: if Alt is held, clear the destination (+0x44) of every unit of the group, chosen as at 0x4344de-0x43458a (what is asked for warheads after that, 0x43458c-0x4345a0, is about the place to go and does not matter here); without Alt only that of the selected unit.
- **Random draws**: none.
- **Goes with**: BAT-11 (Alt for a whole group).
- **Checked**: read in the code by two readers.

### BAT-33 Selecting and disbanding another colony's unit, and an own unit that a click does not reach

- **Original**: Shift + click on the selected unit goes on to the next unit of the same limit group (0x434b45; not in the tutorial, 0x434da7). In a territory that is not the player's own, 0x430e4c counts through all units there that do not belong to the territory's owner and that the player sees (own ones, and those that are not covert in a territory seen at level 2 or more), those of a third colony too (0x430e89-0x430ec7). Del then asks (0x4336ba) and sends the disband command (0x4336c2), and neither it nor the receiver 0x44572c asks whose unit it is. A click or a double-click itself (0x43417e, called at 0x434c87 and 0x435055) refuses other colonies' units (0x4342a3, 0x434313). But it looks at one unit only: the one at the place 0x47a720 of the stack, normally the first, counted among all units of 0x430e4c in the order of the unit records (0x43428a for the units that do not belong to the territory's owner, 0x4342fb for the owner's). When that is a unit of a third colony, the click picks up nothing, although own units stand behind it.
- **In play**: Where your units and those of a third colony stand together in a foreign territory, or yours and those of any other colony in one without an owner, Shift + click can select the other colony's unit, and Del disbands it. Or you click on the stack and pick up nothing, because the first unit in it belongs to the other colony: you cannot move your own unit away.
- **Correction**: 
  1. In a click and a double-click (0x43417e with the third argument 0) 0x43428a and 0x4342fb count only the player's own units of that stack. The place 0x47a720 then is a place among the own units. When there is no own unit at this place, because the stack has become smaller, the first own one is taken and the place set to 0; when the player has none in the whole stack, the click is refused, as now.
  2. Shift + click (0x434b45) counts in the same way: it goes on to the next own unit, and at the end starts again at the first own one. It counts in the territory of the stack that was clicked (the original takes the selected territory 0x478014, which the click changes only afterwards, 0x434ee8).
  3. The right-click for help (0x425c90, third argument 1) stays: it counts all visible units, and every hit opens the same help page (0x425ce1). The pictures of the units on the map (0x4310a9, 0x431104, 0x43117f, 0x4311da) and in the settlement view (0x4312e1, 0x431321) and the list in Statistics (0x45828e) use 0x430e4c too and go on counting all visible units; so the new test belongs into the two callers above, not into 0x430e4c.
  4. The server accepts every order for a unit (move, battle order, mission, retreat, name, task force, disband) only from the colony that owns the unit. It goes by the player who sends the order, not by a number in the order: the original writes the owner of the unit into it (0x44576d, 0x4463f5), whoever gives it.
- **Random draws**: none.
- **Goes with**: BAT-44 and UI-62 (a selected unit that changes its colony or no longer exists), SET-22.
- **Checked**: read in the code by two readers. A foreign unit cannot be moved in this way: a move needs the unit picked up by a click, which is refused.

### BAT-34 Fuel Depots, and units that stand still or go to and fro on a long way

- **Original**: The way search takes 1 off the cost of entering an own territory with a finished Fuel Depot, but only in path mode 1 (0x422be4-0x422c0f). The step toward a destination on land is picked with mode 1 (0x4122bf-0x4122d5). The move itself is measured with mode 5 (0x4228a4-0x4228a9), which leaves the 1 out. So the bonus never reaches a move, and a step picked through a depot can be refused, every turn again. Example: infantry (3 move points), destination 5 own territories away, 2 of them on the way with depots: the search says 3, so the destination itself is the step; the move costs 5 and is refused. A second cause does the same without depots: 0x422c72 never looks for a longer way. When the cheapest way leads over a territory of another colony, that territory has less than 8 points and counts as no way (0x422dff-0x422e0b; except for Battle Troopers, BAT-35), and so does for a computer colony an unowned territory in which it sees units of others (+0x648 not 0, 0x422dca-0x422dee); the territories of a longer way cost more than the place where the walk back stands and are left out (0x422d78-0x422d86), and no step is found (0x422edc-0x422eef). Example: from your own land over one territory of a rival into land of nobody costs 2 + 5 = 7, the way around over three territories of nobody 2 + 5 + 5 + 5 = 17 (0x422ba7-0x422bdb); infantry sent there stands still. Ships are led by the same routine, so the same happens at sea. A third cause sends units to and fro. The walk back takes the neighbor with the most points, and own land has the most (16), also when it costs as much as the place where the walk back stands and only leads aside (0x422d9c-0x422dfb). So the step can lead away from the destination, and in the next turn the walk back leads to where the unit came from. The same happens when no way leads to the destination: every territory that the search has not reached costs 1,000 (0x422f60-0x422f65), and the walk back goes on over these territories (0x422d7b-0x422d86). And a unit that already stands beside a destination its path mode can never enter (for a ground unit a sea that is not its colony's own or has no ship with room for it, 0x422b04-0x422b10; land for a ship) does not stay there: its own territory is no candidate (0x422d49), the destination costs 1,000, and so another neighbor of the destination can become the step, turn after turn.
- **In play**: The help promises that ground units entering a Fuel Depot territory can go one territory further. They cannot, and a unit sent a long way through depots can stand still for ever without a message. The same can happen without any depot, when another colony's land lies on or beside the way (for a ship another colony's sea), although a way around it is free. Other units go to and fro between the same territories for ever, most often when no way leads to the place where they are sent, and very rarely one that has a free way. Infantry that waits at the coast for a Sea Transport can walk up and down the coast every turn.
- **Correction**: three rules.
  1. Depots. At 0x422be4 test "path mode 1 or 5". Entering an own territory with a finished Fuel Depot then costs every ground unit 1 less, the total at least 0, in the choice of the step, the move, the marks of reachable territories (0x434da2, 0x434e0d) and the can-move check (0x41e1c4) alike. At 0x422a87 the search stops only when the cost is greater than the limit, no longer when it is equal: from there only free steps can follow (0x422c11). Without this the choice of the step (limit 100) counts a free step at the end of the way and the move (limit = move points) does not, and the unit stands still again. The search still ends: a territory is entered again only at a lower cost (0x422c1e). Note: a step from own land into own land with a depot then costs 0, so along an unbroken row of depots (50 credits, 20 energy and 25 metal each) a ground unit goes any distance in one turn.
  2. Dead ends. The walk back from the destination (0x422c72) can run into a dead end, because a territory can cost the same as the one before it, with depots, or without any when foreign land lies around it (every step out of foreign land, but not out of the territory where the way begins, costs 25, or 5 into land of nobody): it then gives up (0x422e6e) and the unit stands still. Instead go back to the territory before and try its next best neighbor, leaving out those already visited; only when the destination itself has none left does the walk back find no step. Go back in this way only when the search has reached the destination: its cost is not 1,000, or, when the path mode can never enter it (a sea for a ground unit in mode 1 and for the two searches of War, mode 4; land for a ship), the cost of one of its neighbors is not 1,000. A territory that still has the cost 1,000 is then no candidate. When the search has not reached the destination, the walk back stays as in the original: at a dead end it gives up.
  3. Turns left. This rule belongs to the move order 0x412293 only (not to the two searches of War named in (d)) and not to warheads, which move only to the destination itself (0x41232d-0x412346). It comes after the walk back, when the destination itself is not the step by (a).
     - When the path mode can never enter the destination, and the unit stands beside it (+0x3c) or began the turn beside it (+0x38), there is no step: it waits where it stands. (In the tutorial a Colonizer dropped on a sea beside its home then stays at home and can be dragged again, TUT-8.) An exception goes before this: when the route flag is 1 and the unit began the turn beside the destination or in it, the step of the walk back stays as it is, also when the path mode can never enter the destination. The groups of the computers that wait there go on changing their places, as in the original.
     - A place to stop is a territory that is own or unowned (for a computer colony an unowned one only when its mark +0x648 is 0), has room for the unit (0x422521) and, for an aircraft of a computer colony, is in reach of a place to refuel (its mark at +0x6d + player is not above the unit's type, 0x412356-0x41236d; a human player's aircraft is not held back by this, the question at 0x4123b9 stays).
     - The turns left of a territory are the fewest turns in which the unit can get from there to the destination. In each turn it goes by the way search 0x4229fb, with the path mode of the move order, from the territory where it begins the turn and within its move points; it may cross any territory that this search lets it cross, but it ends the turn in a place to stop or at the destination. When the path mode can never enter the destination, or the route flag is 1, it has arrived in a place to stop beside the destination. With the route flag 0 and a sea as destination that a ground unit can board (an own sea with a Sea Transport that has room for it; for a computer colony only one of the unit's own group, 0x4223ae), it has also arrived in every place to stop from which it can go aboard in the next turn (path mode 5, 0x4122c4-0x4122d5), for example one territory behind the coast. (Work it out backward from the destination: first all places to stop from which it is one turn, then those from which these are one turn, and so on.) The territory where the unit began the turn (+0x38) gets a number in the same way, whoever owns it and however full it is. These searches must not overwrite the costs of the first search (0x4122f0), which the next point and BAT-48 need.
     - When the territory where the unit began the turn has a number of turns left: the step of the walk back counts only when it is a place to stop and has fewer turns left than that territory. Otherwise, or when the walk back has found no step, take a place to stop in reach this turn (its cost in the first search is within the move points) that has one turn less than that territory: an own one before an unowned one, then the one with the lowest cost, then the first in number order. There is always one.
     - When it has none, because no chain of places to stop leads to the destination: the step of the walk back counts only when it is nearer to the destination on the map than the territory where the unit began the turn, counted in borders to cross, over land and sea alike. Otherwise there is no step and the unit stands still.
     So a unit arrives whenever a chain of places to stop leads to its destination, also around the land of another colony, and, except for the waiting groups just named, no unit goes to and fro as long as the map stays as it is. Two refusals of the original stay: the move into an own destination that has no room (0x42292d-0x422937), and for an aircraft of a computer colony the move to a destination out of reach of a place to refuel (0x412356-0x412391). The unit then waits before it.
  All steps of the walk back, with BAT-35: (a) When the route flag is 0 (the caller hands it to the move, 0x412301), the destination itself is the step when its cost is within the move points; the way list then holds the destination and after it the start, if it lies beside it, otherwise the best candidate of step (c) (0x422ea1-0x422ed0). (b) Otherwise clear all marks (once, before the walk back begins), start at the destination and mark it. Candidates of the present territory are its neighbors that are not the start, not the destination, not marked, usable (0x422d6e), not left out by rule 2 because the search has not reached them, and whose cost is not above the present one; points as before (1 when its cost equals, 2 when it is below that of the best candidate so far, at first that of the present territory; 4 room; 8 unowned, for a computer colony only when its mark +0x648 is 0; 16 own); below 8 points only an aircraft may take it. (c) Take the candidate with the most points, the first in number order among equals, and mark it. The way list is filled as now (0x422e2f-0x422e3e: every candidate with more points than those before it). (d) It is the step when its cost is within the limit that the caller hands over (the move points for a move, 0x412308-0x41230b; 1 for the two searches of War that use the way list to look for a place to launch or to refuel, 0x41a325 and 0x41bde8, always with the route flag 1), it has room, and, for an aircraft, it is own or unowned (for a computer colony unowned only when its mark +0x648 is 0, as BAT-35 says). (e) Otherwise go on from it with its own candidates, as in (b). Without a candidate go back (when rule 2 allows it) to the territory before it, take the entries of that territory's candidates and all later ones out of the way list, and look at its candidates anew; when the destination itself has none left, there is no step. Without a step the way list is empty, also when rule 2 does not allow going back (0x422edc-0x422eed).
  Whether a unit has moved this turn is asked by its place, not by its points left: at 0x455cfc it has moved when its territory (+0x3c) is not the one where it started the turn (+0x38), because such a move can cost nothing. For a ground unit aboard a ship (+0x48 set) the test of the points left stays: the ship's way changes its place but not its points, and it may still take Repair.
- **Random draws**: none by itself; the moves of computer colonies change with each of the three rules, and their Reserve and Defend task forces, when they choose their place themselves, draw once or twice for every own territory in their reach (0x41e5d2, 0x41e5fb) and once for a free one when the group stands in an own territory with colonists (0x41e638), so a longer reach brings more draws.
- **Goes with**: the row Fuel Depots of the Remake notes; BAT-28 (the tests for room get the boarding unit); BAT-35 (both change the walk back 0x422c72, and rule 3 holds for aircraft too); MIS-24 (which units have moved); BAT-42 (it changes the test of the points left at 0x455cf5; the test of the place comes first); TUT-8 (the Colonizer that stays at home); BAT-48 (where a unit came from is no longer read from the way list, which only the two searches of War still need).
- **Checked**: read in the code by two readers. The way search and the walk back were run in a small model (80 own territories, 3 move points): with depots in 1 of 20 to 1 of 5 territories the walk back found no step in 2 to 32 of 1,000 long ways; with rule 2, and without depots, in none. That holds where all land is own land. The three rules together were run in a model of journeys, turn by turn (80 territories, a fifth to two fifths of them of other colonies, owners that do not change; ground units, ships and aircraft; in two of six runs 5 or 8 of 100 territories always full, but never the destination; without the reach of the places to refuel). Of 97,001 journeys 42,931 had a chain of places to stop. With rule 1 and the walk back of the original (for aircraft with BAT-35) 36,650 of these arrived, with all rules every one. With the walk back of the original 2,696 of all journeys went to and fro for ever, with the rules none. Three readers built their own models of these rules, with aircraft that need fuel and computer colonies as well: every unit with a chain of places to stop arrived, but for the two refusals named under rule 3, and none went to and fro. Units that arrived with the walk back of the original still arrive (Battle Troopers excepted, who no longer stop on foreign land, BAT-35). Not tried in the running game.

### BAT-35 Aircraft on a long way over foreign land

- **Original**: For a destination that is more than one turn away, 0x422c72 walks back from the destination to find this turn's step. A neighbor that belongs to another colony, and for a computer colony also an unowned one in which it sees units of other colonies (+0x648 not 0, 0x422dca-0x422dee), counts only for unit type 3, the Battle Trooper (0x422dff-0x422e0d; the argument is the unit's type, 0x4122fc). Meant is class 3, aircraft, as asked for elsewhere (0x41234d, 0x423373). So a plane finds no step when every way back leads over foreign land, and does not move. A destination within one turn's moves is not concerned when the route flag is 0 (0x422ca0-0x422cb9). The Soften groups of the computers ask with flag 1 as long as they are not complete or cannot all reach the target (0x41e492, 0x41e4d0), so then it is; when they strike they ask with flag 0 (0x41e451).
- **In play**: A bomber sent over an enemy's land to a target behind it stands still turn after turn without a message, while Battle Troopers alone walk into enemy land on their way and fight there.
- **Correction**: At 0x422dff test the class of the type (unit table 0x498540 + 24 x type, byte 11) for 3 instead of the type. In addition, at 0x422e74-0x422e89 the walk may stop only at a territory that is own, unowned (for a computer colony only one with +0x648 = 0) or the destination itself; at any other it goes on to the next nearer one. If none is left, rule 3 of BAT-34 looks for another chain of places to stop; without one the plane stays where it is. Battle Troopers lose the exception. The other two callers (0x41a321, 0x41bde4) ask for type 24 and do not change. The fuel test of the step stays (0x41234d-0x4123cc).
- **Random draws**: none.
- **Goes with**: BAT-29, BAT-34 (its rule 2 also changes the walk back, and its rule 3 can choose another step), BAT-48 (where a unit came from).
- **Checked**: read in the code by two readers.

### BAT-36 Reports of battles that are not about the territory

- **Original**: 0x42c93c-0x42ca42 posts messages 31 to 34 after every battle but a missile attack (38 and 39; the program also takes a battle for one when no unit in its list, destroyed ones included, is on the defending side at the end, 0x42b792-0x42b7c5, BAT-26). It does so also after a border battle (0x42f134) and after a fight between two invading colonies (0x42f22d). After a battle that is skipped it posts nothing. "We now control X" and "They have taken over X" are then untrue: the battle for X is still to come.
- **In play**: You read that X was taken, or that its defenses held, when two armies only met on the way or two invaders fought each other.
- **Correction**: After a border battle or a fight between two invaders post other texts in place of 31 to 34. To the winner: "We have beaten the %s forces in the field at %s." To the loser: "The %s forces have beaten ours in the field at %s." (race of the other colony, territory). Go by the kind of battle, noted when it is opened, not by the flag +0xb, which is 0 for main battles at sea too. Message numbers, priority, picture and the reactions of computer colonies stay those of 31 to 34. The winner is the attacking colony when its side has units left, otherwise the defending colony. But when neither of the two has a unit left while units of a third colony still stand, that third colony is the winner (of several the one whose unit comes first in the battle list): it gets the winner's text with the race of the attacking colony, and the attacking and the defending colony both get the loser's text with its race, under the numbers the original gives them then (34 and 32). In a border battle a third colony all of whose units were destroyed or left the field gets the loser's text with the race of the winner, otherwise none. A winner's or loser's text to a third colony, which the original does not send, starts no reaction of a computer colony (31 and 34 would draw from the first generator, 0x41555b, and so can 32 and 33, 0x415457; 31 to 33 can also draw for a comment, 0x415369, 0x4153a3).
- **Random draws**: none, as long as the attacking and the defending computer colony react as to 31 to 34.
- **Goes with**: BAT-1, BAT-2, BAT-3, BAT-16 (after a border battle the losers may live on, so message 32 "destroyed without mercy" would be wrong there).
- **Checked**: read in the code by two readers.

### BAT-37 The Art Complex in battle

- **Original**: The building table gives the Art Complex (type 22) the family of the power plants, 3 (0x497d1b); Cultural Center and Museum have family 6. So Attack Power Plants (order 7) also takes Art Complexes (0x42d4c8), Attack Culture Centers (order 10) does not, and a destroyed Art Complex explodes: 3 damage to every unit from 1 cell before to 3 cells after its top left cell (0x42d160-0x42d1c7; it covers 5 cells each way, so units at its right and lower side are not reached), in a battle that is watched with the larger explosion picture (0x42d227-0x42d23e).
- **In play**: Units told to destroy culture buildings leave the Art Complex standing, and units beside it are hurt when it falls.
- **Correction**: Leave the table as it is: the family also decides upgrades (0x428606), which minister owns the building, the labor share-out and more. In the battle only: at 0x42d4c8 building type 22 counts as family 6; at 0x42d160 and 0x42d227 type 22 is no power plant.
- **Random draws**: none of its own; battles with an Art Complex can run differently.
- **Goes with**: BAT-20, BAT-22, BAT-46.
- **Checked**: read in the code by two readers.

### BAT-38 No room for all units and buildings of a turn's battles

- **Original**: All battles of a turn take their battle units and battle buildings from two pools that are emptied only at the start of the battle step (0x42fb6c): 839 units and 999 buildings. Places are never given back, not even by a battle that is skipped. When a pool is used up, 0x42bcfd leaves the unit out and 0x42c168 the building. A finished, undamaged and switched-on fortification that finds no place among the units is not taken as a building either (0x42c144).
- **In play**: Only in a turn with very many or repeated battles: some units stand in the territory but do not fight.
- **Correction**: No limit; the steps stand in BAT-9 (step 4), to be built together with BAT-2. In addition keep a running number for every battle unit of the turn, counted from 0 at the start of the battle step, units of skipped and of dropped battles (BAT-9) included. When a warhead moves onto the cell of a living warhead that stands before it in the battle list (0x42e1cb-0x42e1cd), 0x42e200-0x42e228 sends the one that moves up a row when its number is odd and down a row when it is even, both only within the field (BAT-45). The number is stored with the starting units of the battle, together with their retreat territory, their retreat damage and the mark for unpaid (row Battles), so that the replay moves the missiles in the same way.
- **Random draws**: none in turns that stay within the limits.
- **Goes with**: BAT-2 (its repeated battles use up the pool), BAT-9, BAT-45.
- **Checked**: read in the code by two readers; the running number by one.

### BAT-39 The word "unit" or "units" after Mind Control

- **Original**: After a battle the defenders' number of units taken is at [ebp-4], the attackers' at [ebp-8]. For the messages about the units the attackers took, 0x42cdcf and 0x42cdf5 test the defenders' number for 1 instead of the attackers'.
- **In play**: "Our forces have mind controlled 1 units", or "3 unit is now in their power".
- **Correction**: Choose "unit / units" (message 40) and "unit is / units are" (message 41) by the number shown in the same message. It is part of step 5 of BAT-1.
- **Random draws**: none.
- **Goes with**: BAT-1.
- **Checked**: read in the code by two readers.

### BAT-40 "We now control" after a victory of aircraft alone

- **Original**: When attackers are left and no defenders, 0x42c9c9-0x42ca42 posts 33 to the defender ("They have taken over X") and 31 to the attacker ("We now control X"), whatever the attackers are (battles that count as missile attacks have the messages 38 and 39 instead, BAT-26, BAT-50). The end of the turn gives a territory only to a colony with a ground unit or ship there that is not on a covert mission (0x4230a7, 0x4233a6-0x4233b3). After a victory of aircraft alone the colonists are set to 0 (0x42cd27-0x42cd50) and the territory belongs to nobody (0x4420aa-0x4420ba), unless a ground unit or ship of the owner on a covert mission is still there (an aircraft on such a mission does not hold it, 0x42343d-0x423464). The same is so when only Berserk units are left, because they die after the battle (0x42cb96). Two cases end without a battle, when no missile is among the invaders: an unowned territory, whatever stands in it (0x42f45c-0x42f482), and an owned one without a defender, a fortification or Militia (0x42f59f-0x42f5ca). In both the attacker gets message 42 "Our forces are in control of X". In the first the code leaves it out when only aircraft came (0x42f46b); in the second it does not ask, though aircraft take nothing there either.
- **In play**: You read that you control X, and next turn X belongs to nobody. Or your aircraft fly alone into an empty territory of a rival: you read that your forces are in control of it, but it does not become yours.
- **Correction**: Only in the battle for a territory, before 31 and 33 are posted: look for a unit on the attackers' side that will stand in the territory after the battle and can take it: a map record of its own (so no Militia and no fortification), movement type not 3 (so neither aircraft nor warhead), not on Berserk orders, and either alive or gone from the field without a retreat territory. If there is one, post 31 and 33 as before. If there is none, post other texts in their place. To the attacker: "All defending %s forces at %s have been either killed or driven off." To the defender: "The %s colony has beaten back our forces at %s." (race of the other colony, territory). In an unowned territory the attacker reads "All defending forces at %s have been either killed or driven off.", and nobody gets the other text. Message numbers, priority, picture and the reactions of computer colonies stay those of 31 and 33; in an unowned territory a computer colony does not react (BAT-26).
  Message 42 in an owned territory: ask as in an unowned one. Keep the answer to "only aircraft came" (edi, 0x42f3d9 and 0x42f436) in a place of its own, because 0x42f491 writes over it; when only aircraft came, post nothing at 0x42f5b1-0x42f5ca. The rest there stays.
- **Random draws**: none, as long as computer colonies react as to 31 and 33.
- **Goes with**: BAT-36 (the texts after battles that are not about the territory), BAT-26 and BAT-50 (attacks with missiles alone have messages 38 and 39; texts after a battle in an unowned territory), BAT-41.
- **Checked**: read in the code by one reader, the part about message 42 by two.

### BAT-41 A Berserk unit that left the field survives

- **Original**: Berserk units that left the field outlive their battle: one that leaves it after 101 failed moves in a row (a move that succeeds sets the count back to 0, 0x42e94b); every attacking one when tick 750 is reached, because then all attackers are sent off it (0x42fa24-0x42fa40; also those destroyed before, BAT-13); and one that got the order with its group (BAT-11), has a retreat territory, is still on its first side and leaves when its damage reaches its retreat setting (0x42e5ea-0x42e6bd). After the battle 0x42cb90 asks first whether the unit is alive on the field, and only then for the Berserk order (0x42cb96). A Berserk unit that left the field is not alive, stands at 127,127 and is taken for a survivor (0x42cb9c-0x42cbb6). If it was hurt in this battle and the battle had a defending colony, it gains experience, when it has less than 500 points. Infantry of a race that has this order has no retreat territory (0x42bba5) and stays where it is; another unit that got the order with its group (BAT-11) goes to its retreat territory, if it has one (0x42e47a-0x42e4a6).
- **In play**: A Berserk unit that was shut in and never reached the enemy, or that attacked until the time ran out, is still there after the battle, although the manual says that Berserk units die when the battle is over.
- **Correction**: At 0x42cb90, before everything else there: a unit with battle order 1 (the one it has in the battle, which Mind Control can change, step 2 of BAT-1) goes to 0x42ccae and is removed, whatever its cell. This holds after every kind of battle, border battles too, as in the original for those still on the field. When it is done, BAT-16 is not needed for Berserk units any more.
- **Random draws**: the removed unit makes no experience draw (0x451076, second generator), which it makes in the original when it was hurt, its experience is below 500 and the battle has a defending colony.
- **Goes with**: BAT-1, BAT-16, BAT-40, BAT-11 (which units can have the order at all).
- **Checked**: read in the code by one reader.

### BAT-42 The technology Transporters does not lengthen the way of units

- **Original**: The help on Transporters says "Increased Unit Movement" and "fuel can be transported into all military units, increasing the distance they can travel by one territory". No code asks for the technology when a unit moves: the move points come from the unit table alone (byte 16), and the reach of aircraft from a refuel point is 2 territories for the Turbo Wing Fighter, 3 for the Starflare Bomber and 4 for the Supernova Spyjet, each 1 more with Neutrionic Fuel (0x423161-0x4231e7). Transporters only make shipping free (0x443e98-0x443eb1) and change the picture of the roads on the world map (0x432deb).
- **In play**: You research one of the last technologies, and your units go no farther than before.
- **Correction**: One function gives the move points of a unit: the table value, plus 1 when its colony knows Transporters and the unit is infantry, artillery, a Command Corps, a Scout, an aircraft or a warship. Colonizers, Sea Transports and warheads (whose value is their range) keep the table value. Use this function wherever the original reads byte 16: 0x41230b, 0x416988, 0x41bd19, 0x41e20d, 0x41e238, 0x41e534, 0x42010a, 0x4226e6, 0x4228c6, 0x422907, 0x4229c8, 0x4234e1, 0x434e21, 0x434e70, 0x455cf5, 0x455fdc. (Two more places read it, for warheads only: 0x41a0d1 stays; for 0x41e743 see AI-48.) When a colony learns the technology during the orders, the point is also added to the points left (+0xa) of these units, so that those which have not moved do not count as moved (0x455cf5). The same once after reading a save of the original, which holds the points of the unit table: for the units of every colony that knows the technology. In play a colony cannot learn it during the orders, because the Skirineen sell technologies of levels 1 to 6 only (0x427425) and this one has level 7; the cheat code that completes the research (0x444853) can do it. The reach of aircraft from a refuel point is also 1 more, on top of Neutrionic Fuel, for the marks (0x423161) and for the plans of computer colonies (0x41bccf).
- **Random draws**: none by itself; the moves of computer colonies that know the technology change, and their Reserve and Defend task forces, when they choose their place themselves, draw once or twice for every own territory in their reach (0x41e5d2, 0x41e5fb) and once for a free one when the group stands in an own territory with colonists (0x41e638), so the longer way brings more draws.
- **Goes with**: BAT-34 (the other promise of the help on movement; it changes the same test of whether a unit has moved, 0x455cfc), BAT-29 (when the marks are worked out), AI-48 (the search of the missile groups takes the move points of an aircraft from this function). Rules .32110, .169710.
- **Checked**: read in the code by two readers. The help texts are texts 500 and 501 of the game.

### BAT-43 A hidden transport takes a sea without a fight

- **Original**: With Advanced Cloaking a Sea Transport may go on the mission Spy (0x455cae). Its squads have missions of their own; when they stay on No Mission, the code takes them for open units among the invaders of the sea (0x422ff1 reads only the unit's own mission). In the battle step their colony becomes the attacker (0x42f438), but ground units do not join a battle at sea (0x42f554) and the hidden ship does not either, so nobody attacks and the battle is skipped (0x42c898). At the end of the turn 0x423038 finds the squads as open units of another colony, so every open defender is removed without a message (0x4232fc-0x42334f). Then 0x4230a7 finds a ground unit, and the sea goes to the ship's colony (0x4233a6-0x4233da).
- **In play**: Three Dreadnoughts guard a sea. One hidden transport with a Laser Squad aboard comes in, is not caught (0x451868), and at the end of that turn the Dreadnoughts are gone and the sea belongs to the transport's colony.
- **Correction**: A ground unit (movement type 1) aboard a ship counts as covert also when its ship is on a covert mission (1 to 6): 0x422ff1 asks for the ship (+0x48) too. One place needs a new test: in a sea of the colony's own that is held only by such a hidden ship, or only by hidden units, an own aircraft counts as an intruder (0x42343d-0x423464 asks 0x4230a7, which passes over covert units). In the original this happens already with a hidden ship without squads; with the test above it would happen with squads aboard too. So at 0x42343d a hidden ship or ground unit of the territory's own colony counts too, and its aircraft are not moved to the invaders then. Everything else stays: an own sea in which only aircraft are left becomes free at the end of the turn (0x4420a4-0x4420ba). Five places go on asking only for the unit's own mission: Uncloak (0x4510fb, 0x45112f), the setting of Repair for a damaged unit (0x4234fc), 0x4506d3, and 0x41dd68, where a computer colony asks whether every unit of a group with a ship, its Sea Transports apart, is hidden (0x41dd49-0x41dd7b). With the new test there, a group with open squads would count as hidden and land its squads in the rival's territory (0x41ddb3), instead of turning into a group of kind 8 (0x41ddab). The mark "covert" of the squads (+2, set at the end of the turn, 0x4234cb) follows too, so rivals no longer see them on the map (0x430f41-0x430f47), nor do computer colonies (0x41ffc3). The squads then neither attack nor take the sea, and the last clean-up (0x423549) does not remove them.
- **Random draws**: none by itself. When a third colony has open units in the same sea and the squads stood behind them in the list, the third colony attacks now instead of nobody, and that battle makes its draws.
- **Goes with**: BAT-16, BAT-17, BAT-31, BAT-40.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-44 A unit that is taken over keeps the orders of its old colony

- **Original**: After Mind Control only the owner of the unit is changed (0x42cc40-0x42cc45). Its task force number (+0x36), its destination (+0x44) and its mission (+0x25) stay those of the old colony; the same holds for the task force and the destination of a missile captured by Mechanical Sabotage (0x4516a7) and of a unit that is given away (0x45155f). (a) Task force: a unit that was in a task force of a computer colony keeps its number when a person takes it over. When it boards the person's own transport, which has none, 0x422452 finds two different numbers, 0x41d669 finds the ship in no task force, and the unit is disbanded (0x41d677). When a computer colony takes it over, it does not put it into a task force of its own in its next turn (0x41c25e-0x41c28a; only at the end of the step of War does 0x41cc48 clear the number). (b) Destination: only units of persons have one, so this needs a game with several persons: when the goal is still ahead, the unit walks on toward the goal of its old colony at the next turn start (0x4345f9-0x43462a). (c) Mission: the old one stays in the record. Build Settlement and Shaman Dance are carried out after the battles of the turn (0x4433ca), for the owner the unit has then. So a Colonizer on Build Settlement that was taken over in a territory of nobody founds a settlement for its new colony in the same turn (0x451bd9-0x451c48, when there is a building square; where the new colony has housing already, it is disbanded and its 100 colonists join, in the land of another colony nothing happens), and for a unit on Shaman Dance the draw is still made (0x4517e2). Of the other missions only Patrol still counts, once: a unit that attacked while on Patrol and was taken over by the defender in a normal battle on land (0x42cc48) stands among the defenders at the end of the turn, and each defender on Patrol adds 10 to the roll against every spy there (0x450fa7-0x450fb0; the roll 0x4511dc then multiplies by the risk of the mission and halves the result once for each rank of the spy). After that nothing comes of the old mission: the unit is always damaged then, and the clean-up at the end of the same turn (0x4433dd) gives every damaged unit that is not on a covert mission the mission Repair (0x4234f4-0x423505). (d) Battle order (+0x24): a unit that is given away keeps it (0x45155f, cargo 0x45159b). A Human squad on Berserk that is given to another race fights at normal strength, but when it is still on the field at the end of its next battle, it is destroyed all the same (0x42cb96). (A squad on Berserk that Mind Control takes over is lost in the same way at the end of the same battle: BAT-1.)
- **In play**: A Re'Lu player takes over a squad that belongs to a task force of a computer colony, sends it onto his ship, and it is gone.
- **Correction**: Whenever a unit changes its colony (BAT-1 step 6, BAT-25, 0x4516a7, 0x45155f, and the cargo of a ship in MIS-9), set +0x36 = 0 and +0x44 = 0, and its mission +0x25 = 0 where the original does not do so already. (A Colonizer that is taken over so founds nothing in that turn; its new colony can give it orders in the next one.) When orderAllowed (BAT-11) is false for its battle order in the new colony, the order becomes Attack Normal (+0x24 = 0; for the battle in which a unit is taken over, step 2 of BAT-1 does this at once, so that the unit is still there afterwards); a warhead is left out of this, because the battle gives it its order.
- **Random draws**: the draws for the Shaman Dance of a unit that was taken over in this turn fall away (second generator, 0x4517e2, and after a success also 0x451808 and those of the new bonus; a success needs a chance above 0 in row 51 for the race that has the unit now, by Standard racial abilities only the Uva Mosk's), and so does the draw for an artifact when the Colonizer would have founded a settlement where one lies (0x451c13). The rolls against spies in the territory stay, but their chance no longer counts the Patrol of such a unit.
- **Goes with**: BAT-1 (steps 2 and 6), BAT-4, BAT-11, BAT-25, BAT-28 (the comparison at the boarding), MIS-9, UI-62 (such a unit is no longer the selected one). Rule .224930.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-45 A missile that sidesteps can leave the field

- **Original**: When a flying warhead comes to a cell where another living warhead stands that is before it in the list of the battle (0x42e1cb), it steps one row up or down, by the number of its battle unit (0x42e200-0x42e228). The step up stops at row 0. The step down is made while the row is below 18 (0x42e21f-0x42e226), but the field has only the rows 0 to 17, so the missile can stand in row 18.
- **In play**: With several missiles aimed at the lowest rows, one can fly along below the lower edge of the field. It still explodes at its target.
- **Correction**: at 0x42e21f step down only while the row is below 17. In row 17 the missile stays in its row, as one in row 0 does now.
- **Random draws**: none by itself. The missile stands one row higher than in the original, so who shoots at it, and with it the course of the battle, can change.
- **Goes with**: BAT-38 (the number that decides between up and down). Rule .237837.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-46 A destroyed power plant hurts units unevenly

- **Original**: When a power plant is destroyed, every unit from 1 cell before to 3 cells after its top left cell takes 3 damage, across and down alike (0x42d180-0x42d1ba). The power plant covers only 2 cells each way, its top left cell and the next one (3 x size - 1, 0x42b841; all power plants have size 1), the last 2 of the 3 cells of its map square (0x42c042, 0x42c055). So the damage reaches 1 cell to the left and above, but 2 cells to the right and below.
- **In play**: Units that stand 2 cells to the right of a power plant or below it are hurt when it explodes. Units 2 cells to the left or above are not.
- **Correction**: Take the building's own size: from 1 cell before its top left cell to 1 cell after its last one, that is from c - 1 to c + 3 x size - 1 for its column c, and the same for its row. For a power plant this is c - 1 to c + 2. 1 cell is what the original reaches on the other two sides. The picture of the explosion (0x42d234-0x42d262) covers 2 cells on all four sides and stays.
- **Random draws**: none of its own; a battle in which a power plant explodes can run differently.
- **Goes with**: BAT-20, BAT-37 (an Art Complex no longer explodes). Rule .240272.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-47 The promotion of a mind-controlled unit is reported to its old colony

- **Original**: After a battle whose defending side is a colony, 0x42c88a gives each survivor its experience (0x42cc10, 0x451067), except one that left the field unhurt (0x42cbe4-0x42cc0c). When this brings a new rank, message 2 ("%s has become a veteran unit!") or 3 ("%s is now an elite unit!") goes to the owner written in the unit (+0x8, 0x4510b8, 0x4510d0). Only after that a unit that changed its side gets its new owner (0x42cc40-0x42cc45).
- **In play**: You lose a squad to a Re'Lu Command Corps and read that it has become a veteran unit.
- **Correction**: In the loop over the units after the battle write the new owner first and give the experience afterwards (step 6 of the loop in BAT-16). Everything else about the experience stays.
- **Random draws**: the draw for the experience (below 70, second generator, 0x451076, only with less than 500 points) stays, in the same order. Message 3 lets a computer colony that has not yet answered a message this turn draw for a comment (first generator, 0x415369, 0x4153a3); that is now the new owner instead of the old one. Message 2 starts no draw.
- **Goes with**: BAT-1 (step 6), BAT-16 (step 6 of the loop), BAT-44.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-48 A unit on a long way is noted as coming from the wrong territory

- **Original**: With every move the game stores in the unit the territory it came from (+0x40, 0x4229de; at a retreat, where the caller names none, the territory it goes to, 0x4229e3). The border battles go by it: two armies that cross fight when each came from the territory the other goes to (0x42f5ee). 0x412293 takes it from the way list of 0x422c72: the first territory in the list that belongs to the unit's colony (0x4123cc-0x4123f8), and when there is none, the territory where the unit began the turn (0x412401). For a goal within one turn's reach the list holds the goal and after it the start, if that lies beside it, otherwise the best neighbor of the goal (0x422ea1-0x422ed0). For a goal that belongs to the colony this notes the goal itself. That does no harm: the border battles look only at invaders (0x42efa3, 0x42f5f9, 0x42f63b), and a squad that boards a ship in an own sea and sails on with it in the same turn is so noted as coming from that sea, as it should be (the moves of the ship write only the note of the ship, 0x4229de). For any other goal it is right, except that it can be an own neighbor beside the way, and that the start is noted when an aircraft comes to the goal over land that is not its colony's (0x4123fd-0x412401). For a goal farther away, and for a near one that a computer player's group is not to enter yet (route flag 1, 0x422ca0), the list is filled from the goal backward to this turn's step (0x422e2c-0x422e3e). It holds what still lies ahead of the unit, the step last, and some territories beside the way, and the first own territory in it is the one nearest to the goal.
- **In play**: Rare. Your Battle Troopers in your territory M are sent to a distant goal. The way leads through S, which belongs to a rival, and then through your own territory N. This turn they reach S. In the same turn the rival's army marches from S to M. The two armies cross, but there is no border battle, because the game has noted that yours came from N. If the rival's army marches from S to N instead, a border battle is fought with troopers it never met. The same goes wrong when no own land lies ahead and the unit comes to S by way of another own territory than the one where it began the turn: then the territory where it began the turn is noted (0x412401).
- **Correction**: In 0x412293, when the step S is chosen, work out where the unit enters it from, in place of 0x4123cc-0x412401. When S belongs to the unit's colony, note S itself, as the original does for a goal of the colony's own. (With the land it came from, a squad that boards a ship in an own sea and sails on in the same turn could be drawn into a border battle on the coast while it is at sea.) Otherwise:
  1. Take those neighbors of S that are the unit's start territory (+0x38) or belong to its colony, and from which it can go into S by the rules of the search for the way at 0x4122f0 (0x4229fb, with the path mode of that search).
  2. Of these keep the ones on a cheapest way: the cost of the neighbor plus the cost of the step into S is the cost of S, all by that same search. (This holds for a step that rule 3 of BAT-34 has chosen too.)
  3. Take the start territory if it is among them, otherwise the first in number order. When none is left (an aircraft that comes over land that is not the colony's, or a unit put back on its start territory), take the start territory, as now.
  4. Two other places read the field. 0x41c599 takes it for the place where a computer player's aircraft stands, when its move failed and it needs a place to refuel. There take the territory where it stands (+0x3c). The two differ only for an aircraft that has already moved in the same turn. And after a battle a destroyed Laser Squad or Laser Cannon with a certain name goes back to that territory when it belongs to its side (0x42ccae-0x42ccf3, step 7 of BAT-16); this stays, with the new value.
  This territory goes out with the move (0x412404-0x412413). The choice of the step does not change. A move that is refused changes nothing, as now.
- **Random draws**: none by itself. Every border battle takes the next battle record and its seed (BAT-9), so with one more or one less the later battles of that turn get other seeds, and the survivors of that battle with less than 500 points of experience (one that left the field only when it was hurt, 0x42cbe0-0x42cc00) make or do not make their draws for experience (second generator, 0x451076).
- **Goes with**: BAT-2 (what a border battle does), BAT-9, BAT-34 and BAT-35 (the costs and the walk back), row Endless border-battle rescan (a ship noted as coming from a land territory no longer happens). Rules .286314, .286617.
- **Checked**: read in the code by two readers. Not seen in play.

### BAT-49 A unit that moves on frees a cell in which another unit stands

- **Original**: A ground unit or a ship marks the cell it stands on and the one it came from as occupied (bit 0x1, 0x42e852-0x42e8a5; its first cell when it joins, 0x42bfab-0x42bfdc; Militia are marked elsewhere, 0x42c6cf-0x42c86f, fortifications not at all). A marked cell costs a ground unit or a ship 50 to enter (0x42dd72, 0x42dd95), but it is not closed: when it is still the cheapest way, the unit goes in and shares it. The mark does not say whose it is. When a unit moves on, the mark of the cell it had come from is cleared (0x42e85b-0x42e86e), also when another unit stands there or has come from there. The same happens when a unit leaves the field (0x42e416-0x42e429) or is destroyed (0x42cfff-0x42d01a, a ship also its own cell, 0x42d031-0x42d04a).
- **In play**: Hardly noticed: in a crowd some units take a way through a cell where another one stands, instead of going round it.
- **Correction**: Before one of these places clears a mark, look at the other units of the battle. The mark stays when another living unit (+0x17) that is a ground unit or a ship (movement type not 3) stands on this cell (+0x19, +0x1a) or has come from it (+0x1b, +0x1c). For a unit that leaves the field the rest is in BAT-14. The cells of buildings are not concerned: a ground unit cannot enter them (bit 0x2, 0x42dd4e-0x42dd68). The mark of a wreck still goes when a unit has passed over it, as now.
- **Random draws**: none by itself. The ways can differ, and so the rest of that battle.
- **Goes with**: BAT-14 (which cells a unit frees when it leaves the field). Rules .614698, .263551.
- **Checked**: read in the code by two readers. How often it happens was not measured.

### BAT-50 An attack with missiles alone on a defended territory is reported as a lost battle

- **Original**: After a battle 0x42b768 decides whether it was a missile attack: yes, when all units of the battle list are warheads (0x42b77d-0x42b790), or when none of them is on the defending side (BAT-26). Then the defender gets message 38 ("The %s just pounded %s with a missile attack!") and the attacker 39 (0x42c8d1-0x42c937). But the first question goes over the defenders too, and a defender is never a warhead: those of the owner do not join a battle (0x42bcd6-0x42bcf4). So it can be answered with yes only when nobody defends the territory, and then the second answers yes anyway. When a unit, a fortification or Militia of the colony that owns it defends it, the exploded missiles count as an army that was wiped out (0x42c93c): the defender gets message 32 "Our defenses hold!" and the attacker 34 "We have lost the battle".
- **In play**: You fire three missiles at a rival's garrison. Two of his squads die, and you read that you have lost the battle. The reports are the same when the last defender dies and the colonists of the territory with him (0x42cd27-0x42cd50).
- **Correction**: At 0x42b77d leave a unit out of the first question when it was on the defending side at the start: side at the start (+0x8) = defending colony of the battle record (+0x6), the comparison of BAT-26, a unit of nobody in an unowned territory included. So a battle is a missile attack when all attackers are warheads, or when nobody was on the defending side at the start. When missiles alone attack a defended unowned territory, the attacker gets message 39 and nobody gets 38 (0x42c8e1), as before; when squads attack with them, the reports are those of BAT-26. There the original answers the second question with yes, because the side 255 of the defenders is never equal to the -1 of the battle record (0x42b792-0x42b7a3). Losses, colonists and owner of the territory do not change.
- **Random draws**: none in the battle. When a computer colony gets one of these messages, its reaction changes (0x4153dd). As the defender: 38 is handled like 32 (while the colony has sent no message in this turn, 0x41543f: one draw when it is at war with somebody, after which it goes on only 1 time in 8, 0x41544d-0x41545e; then a declaration of war or a message to its enemy, which can be another one, 0x415506-0x415540). But 32 also has a comment, when the colony has still sent no message then (0x415156: a draw below 100 for its 20 percent, 0x415306, 0x415369, and on success one for the text, 0x4153a3), and 38 has none. As the attacker: 34 makes a draw of its own (0x41555b), 39 none. In 1 of 4 cases that draw makes the beaten colony drop the defender from its enemies and ask for peace, if it has sent no message in this turn (0x415560-0x41557b). With message 39 it stays at war. Psycho Psusie has only the comments. Rule .376168.
- **Goes with**: BAT-26 (the second question of the same routine; build both together), BAT-40 (what the other reports say). Rules .258868, .65538.
- **Checked**: read in the code by two readers.

### BAT-51 The hit chance counts the distance to the nearest enemy, not to the target

- **Original**: While 0x42da92 goes through the enemies in the order of the battle list, it keeps the smallest distance met so far as a mark (when it is about to fire, only enemies within its range count, 0x42dbc8-0x42dbd7; dx² + dy²; it begins with the distance of the building found, or with the highest number, 0x42db2d, 0x42dae1). A nearer enemy lowers the mark (0x42dbf4-0x42dc0a) even when it is not chosen. An enemy that is chosen sets it to its own distance (0x42dcdd-0x42dce0). At the end the mark, not the distance of the chosen enemy, is stored as the distance of the target (0x4d1868, 0x42dcfb-0x42dcfe). The two differ when a nearer enemy that is not chosen comes after the target in the list. That happens only when the target aims at this unit (128 points) and the nearer enemy does not, and when both of them are beside the unit or in its cell (distance 2 or less, 256 points) or neither is. The hit roll reads the value: 25 points more in the same cell (0x42e99c-0x42e9a5), 10 more up to 5 when the range of the shooter is above 5 (0x42e9aa-0x42e9b8). The move step reads it too: a ground unit, a Juggernaut excepted, stands still when it is 2 or less or below the range of the unit (0x42e722-0x42e741), and battle order 19 compares it with the range of the target, when that is an enemy unit (0x42e774-0x42e788).
- **In play**: An enemy three cells away aims at your squad, another one, later in the list and two cells away, aims at somebody else. Your squad shoots at the first with a hit chance that is 10 points too high. Or your squad stops on its way because an enemy is within its range, although the target that it has chosen is still too far away; it then shoots at the near one.
- **Correction**: keep the distance of the chosen target in a value of its own. It begins like the mark (0x42db2d, or the highest number), is set together with the target at 0x42dcdd, and is what 0x42dcfb stores in 0x4d1868. The mark itself stays as it is, because the scores need it. So every unit chooses the same target as before, and without an enemy unit the distance of the building counts, as now.
- **Random draws**: none in the choice of the target. The hit roll of a shot draws only when its chance lies between 1 and 99 (0x42eaa4-0x42eab8), so a draw can be added or fall away. Other shots hit and units stand elsewhere, so the battle can take another course.
- **Goes with**: BAT-7 and BAT-23 (the same choice of a target). Warheads and Juggernauts choose in another way (0x42dab9, 0x42dace) and are not concerned, except a Juggernaut that finds no building and then chooses like the others (0x42d78f-0x42d79d). Rules .236866, .238452, .255196, .57316 and .57347: they speak of the distance of the target; in the original it is this mark.
- **Checked**: read in the code by two readers.

## Computer players

### AI-1 War with nobody, and war with the colony in slot 0

- **Original**: The enemy choice 0x4140a9 returns -1 when it finds nobody. William the Cool (0x4119fe-0x411a05) and Spyder the Spoiler (0x411d7d-0x411d84) pass that on to the war declaration 0x41447d without a test. It drops the present enemies (here there are none, 0x4119d7, 0x411d68), sets bit 31 of the enemy mask 0x4b5330[p], makes a 1 in 2 draw for a declaration that nobody receives, and writes -1 into two values that belong to others: one that nothing reads (0x414507), and the odds of the colony in the slot before it toward slot 6 (0x4144f2; from slot 1 on), so that this colony, when it is a computer colony, answers slot 6 as an enemy, prefers it when it chooses its next enemy (0x41413d, 0x4114c9), and declares war on it in 1 of 4 cases when a clip of slot 6 is shown to it (0x415a05-0x415a36). Dropping enemies looks at bits 0 to 6 only (0x414465, 0x414569), so the colony counts as at war for good (only a Spyder who becomes Psycho Psusie, 0x415033-0x415046, gets out of it, through her war step at 0x411ad6). The war with nobody has two more effects: William governs with the weights he uses in a war (0x41181f-0x411831, while he has no more than 1,000 credits), and William and Spyder answer an attack with a declaration of war only 1 time in 8, as a colony does that has a war already (0x41544d-0x41545c; and, like every colony, only when it has not answered another message this turn, 0x41543f). The other choice, 0x411459, used by Senator Bob (0x4116c0) and Techademus (0x411fb2), starts its answer at 0 (0x411468) and returns 0 when no neighboring territory belongs to a rival. When the computer colonies are allied (switch 0x40 of 0x47fb5c), the land of other computer colonies does not count (0x4114cb-0x4114e9), so it also returns 0 when all neighbors are computer colonies. Slot 0 then gets the declaration of war, also when slot 0 is the colony itself (this war with itself ends at the end of the same turn, 0x41cd9b, and is declared again the next time). (Only when the computer colonies are allied and slot 0 is one of them, 0x41449e-0x4144b8 refuses it.)
- **In play**: William and Spyder never choose an enemy of their own again after one failed search. A Bob or Techademus with no rival next to its land (for example alone on an island) goes to war with the first player, in a single-player game the human, as soon as the step of his turn that chooses an enemy is reached.
- **Correction**:
  1. 0x411459: start the answer at -1 instead of 0, so that "no neighbor qualifies" is -1.
  2. 0x41447d gets a player number from 0 to 6 only. Callers: William 0x4119fe, Spyder 0x411d7d, Bob 0x4116c0, Techademus 0x411fb2. When the answer is -1, skip the call of 0x41447d and nothing else.
  3. William: the Spy task force that follows (0x411a0a-0x411a21, enemy -1, no destination) is still formed when he has none.
  4. Techademus: he takes the war script 0x470acc (0x411fbe) only when his enemy mask 0x4b5330 is not 0 after this step, as Senator Bob does (0x411735). Otherwise he keeps the default script 0x470aa0 set at 0x411f7f. Without this the war script would form an Attack task force without an enemy every turn, which can push out another task force (0x41bf98) and is ended again the same turn (0x41ce68-0x41ceb1).
  5. Bob: nothing else changes; his script follows the enemy mask (0x411735).
  6. The search is made again: William on his next 1 in 10 roll, Spyder on his next turn (while he knows the technology tested at 0x411d49-0x411d66), Bob and Techademus on the next turn on which their war step is reached.
  7. The enemy mask has bits 0 to 6 only. When a save of the original is read, keep mask AND 0x7f, and clear the bit of the colony itself.
- **Random draws**: with -1 the 1 in 2 draw at 0x4144d0 and, when it is even, the notice draw at 0x42b010 are no longer made. When Bob or Techademus no longer declares war on slot 0, the peace notices to the enemies that they drop for it fall away too, with one draw each (0x4144ba, 0x4143f0-0x414405, 0x42b010). When slot 0 no longer goes to war with itself, the peace notice that ends this war (0x41ce57, 0x4143f0-0x414405) and its draw (0x42b010) fall away too. The draws inside 0x4140a9 (0x4140d5, 0x4141c4, 0x414296) stay, and are made again at every new search, which the original never made. The draw below 8 before a declaration of war after an attack (0x415457) is not made while the colony is at peace. William's own 1 in 10 roll before the search (0x4119e1) comes back too, on every turn on which he is at peace and his opening script is done.
- **Goes with**: decision row War with nobody (the same correction in short). AI-27 (Psycho Psusie, who already tests for -1 at 0x411afd). Rules .342651, .349131, .363763.
- **Checked**: read in the code by two readers.

### AI-2 The Gov. minister does not ask for the energy of its next Shipyard

- **Original**: Every minister works out the energy its buildings use (0x412653) and keeps it twice in its slot: as the amount it asks for (+0x3c) and as the start of that amount (+0x40). 0x4125bb adds the use of the building it wants only while the two are equal (0x4125f5-0x4125fd). The Gov. minister (0x41893e) stores only +0x3c (0x41897a); its +0x40 stays 0 from the setup of the slots. So the energy of the wanted building is added only while its own buildings use 0 energy.
- **In play**: Once a computer colony's Gov. minister has one Shipyard, the 2 energy for the second one is not asked for; its share of the energy can be too small and the Shipyard is refused (0x41242e, test of +0x3e). The second Shipyard comes late or not at all.
- **Correction**: in 0x41893e, at 0x41897a, store the sum in +0x40 as well as in +0x3c. Nothing else is needed: 0x4125bb (0x4189f9) then adds the use of the wanted building (Shipyard 2, City Center 0). The five other ministers have one more step after this: when +0x3c is still equal to the start, they add the largest rise that an upgrade of one of their buildings would bring (0x4126fe). Leave that step out for the Gov. minister: it never sets an upgrade bar and its orders and follow-up staff only bars 2 and 14 (mask 0x4004, 0x418a2a, 0x418a50), so the 3 energy for a Hydroport would be kept back every turn for an upgrade that never starts.
- **Random draws**: none.
- **Goes with**: AI-15, AI-16 and AI-30 (same routine 0x41893e and its orders). Rule .297342.
- **Checked**: read in the code by two readers.

### AI-3 William the Cool queues a Colonizer in an unfinished City Center

- **Original**: 0x411849 runs only after his opening script and then in 1 turn of 8 on average (0x411995, 0x411a26-0x411a2d). It works only while he has no Expand task force (0x4118a2), and only for a region of his that borders on unowned land (0x41188d), has a City Center (0x4118af) and has on average at least 300 colonists for each of his territories in it (0x4118ba-0x4118cc). For such a region it goes over all building records and tests the type (33, 0x4118d9), an empty first queue place (0x4118de), the owner (0x4118fe), more than 300 colonists (0x411905) and the price (0x41190d-0x41191e), but not whether the City Center is finished. The queue routine 0x429696 does not test it either. The price is paid and 100 colonists leave the territory at once.
- **In play**: A City Center that William the Cool has only started takes 100 colonists and the money for a Colonizer, which can come only after the City Center is finished, many turns later.
- **Correction**: in the loop of 0x411849, right after the type test at 0x4118dc, pass over a building that still has labor left (the word +0x14 is not 0; go on at 0x41192e). This is the test that the other routines that queue units make: 0x41a450, 0x415dc8, 0x417658. A damaged City Center under repair also has labor left and is passed over.
- **Random draws**: none.
- **Goes with**: AI-31 (same loop: only City Centers of the War minister), AI-43 (units on order). Rule O009.
- **Checked**: read in the code by two readers.

### AI-4 The Defense minister's value of a territory grows with every square

- **Original**: 0x417c5c works out a value for each territory of the colony and gives the new defense to the highest above 0 among those that may still get one (0x417e6f-0x417ec6). The sum over the buildings is right, but the three closing steps stand inside the loop over the 36 squares (0x417d9b-0x417dd7, loop end 0x417dd9-0x417ddd): value 0 when a defense was counted and the value is under 100; value x 4 / 3 + 75 when enemies are near (B at [ebp-0x18] not 0); value x 3 / 2 + 150 when B is larger than the own strength A. So with enemies near, the value grows more than 30,000-fold, buildings on the first squares count far more than those on the last, and with B above A the value can pass 32 bits and become negative. A negative value never wins (the best starts at 0).
- **In play**: A computer colony under threat can put its new defense in a nearly empty border territory while its City Center goes without one, or build none at all.
- **Correction**: in 0x417c5c keep in the loop over the squares only the sum, the counts of defenses and the weakest defense. After the loop (at 0x417de3), do once and in this order: (1) when at least one defense was counted and the value is under 100, value = 0; (2) when B is not 0, value = value x 4 / 3 + 75; (3) when B is larger than A, value = value x 3 / 2 + 150. Divisions round down. Everything after that (demolition, the limits by threat, highest value above 0, the first of equals) stays. The value then stays small (below 10,000 in play), so nothing overflows.
- **Random draws**: none.
- **Goes with**: AI-23 (the building counts 0x4b5718 read here at 0x417d85). Both callers get the new answer: the score step 0x417f92 and the orders step 0x417fe6. Rule .302985.
- **Checked**: read in the code by two readers.

### AI-5 The Labor minister places more workers than it was handed

- **Original**: 0x418f43 works on a copy of the number of workers handed to Labor (0x4b51fc). (a) In the last stage, for unfinished buildings and upgrades, the walk leaves only the territory when the copy reaches 0 (0x419218, 0x4192a7 jump to 0x4192b6), and nothing tests it before the next worker, so every later territory of that pass still gets one worker for each such building. (b) In the culture stage the inner test lets one more worker through at 0 (0x419138-0x41913c), but only when a worker who was not counted has just stopped a fall of morale (0x4190ce-0x41917d). (c) The number 0x4b51fc itself is never lowered. The share-out between the orders and the follow-up (0x416fcd) then keeps that number of free workers for Labor once more, but only when Labor had placed all of them (with workers left over its mark is set, 0x4192e4, and it gets none, 0x416fab), as far as its buildings still have open places (0x41701c-0x41702f), and the follow-up (0x419768) places them again. The last staffing run (0x416b34) hands the number out once more (0x416b4f), a third time in the same turn; only then is it lowered.
- **In play**: The sites of the Labor minister (Farms and Museums) are full of workers while labs, factories and mines of the same computer colony stand short of them.
- **Correction**: all in 0x418f43:
  1. At 0x419218 and 0x4192a7: when no worker is left, end the last stage (go on at 0x4192db), not only the territory.
  2. At 0x41913c: go on with the same building only while more than 0 workers are left, or while morale is falling (forecast 0x4dd8b8 below the present morale 0x4dd898). The worker who is not counted while morale is falling (0x41911c) is meant and stays, and so does the other test of this loop, a forecast below 100 (0x41914b).
  3. At the end (0x4192db): when workers are left, set Labor's mark (entry 5 of the table 0x4b51f0, at 0x4b51fa) and take them off +0x42, as now. Then, in every case, set Labor's number (entry 5 of the table 0x4b51fc, at 0x4b5206) to 0, as 0x4170ea does for the other ministers (0x417307). The next share-out hands Labor new workers by its weight, like the others, unless its mark is set.
- **Random draws**: none.
- **Goes with**: AI-10, AI-21 and AI-45 (same staffing). Psycho Psusie and Techademus staff Labor's buildings by 0x4170ea first (0x411c38, 0x41203c), which lowers the number itself; that stays as it is. Rule .310175.
- **Checked**: read in the code by two readers.

### AI-6 A second Attack or Ghosts task force against the same enemy is never ended

- **Original**: 0x41cd5f goes through the 8 task forces for each enemy of the colony that is still in the game (0x41cd83-0x41cdaf). At the first Attack (3) or Ghosts (9) task force aimed at that enemy it counts 1 (0x41ce02) and leaves the search (0x41ce05 jumps to 0x41ce25). The lines that end a further one (0x41ce07-0x41ce18) are there but are never reached. Two come about when a build-up script forms an Attack task force without an enemy (0x416678-0x416686) and this one later chooses the enemy that already has one (0x41e2a8).
- **In play**: Such a computer colony attacks with two half-filled armies instead of one, and has one place less for other tasks.
- **Correction**: in 0x41cd5f, after counting the first (0x41ce02) and after ending a further one (0x41ce18), go on with the next task force (0x41ce1f) instead of leaving the search. The first in slot order stays, whether it is Attack or Ghosts. Ending is 0x41cf43 as elsewhere: the units keep the orders they have this turn, count as free (+0x36 = 0) and are taken into other task forces later. Only kinds 3 and 9 with this very enemy are ended; task forces with no enemy yet (-1), OwnSeas and Suicide (14) are not touched, so a group that was split into two Suicide task forces stays split.
- **Random draws**: none here. The draws that the second task force would have made on later turns fall away.
- **Goes with**: AI-37 (splitting makes Suicide task forces only, so there is no conflict). Row 4.25 of the copied faults ("A second Attack or Ghosts task force ...") falls away. The build-up scripts want 1 Attack task force and count Attack and Ghosts together (0x4162f0), so none is formed again in turn. Rule .357323.
- **Checked**: read in the code by two readers.

### AI-7 A computer colony without a home still judges continent 0 and land group 0

- **Original**: When a colony loses its home territory (it belongs to another colony or to nobody), 0x44291b sets the home (player record +6) to -1 for good. The personality change 0x414f00 (only Psycho Psusie and Spyder the Spoiler can change there, 0x414f52-0x414f68) tests only for 0 (0x414f1f, 0x414f81, 0x414fcf) and the Expand request 0x41bc04 tests nothing (0x41bc57-0x41bc6b). Both then use -1 as a territory number and read a byte in front of the territory records. It belongs to the world map and is 0 except on the largest maps: continent 0 and land group 0, which usually belong to somebody else. The aircraft refuel request 0x41bccf reads the same byte (0x41bf42-0x41bf56), without an effect in play.
- **In play**: A computer colony driven from its home can change its personality because of a continent that has nothing to do with it. It sends Colonizers to land beside another colony far away, while free land next to its own towns can stay empty.
- **Correction**:
  1. 0x414f00: when the home is 0 or -1, do nothing: no change, no draw.
  2. 0x41bc04: the test "an Expand task force with this purpose exists" (0x41bc17-0x41bc51) stays first. Then, when the home is 0 or -1, or the home's land group (+0x5d8) is -1, take instead the land group of this colony (records 0 to 31 at 0x4bb938, 0x6a bytes each, owner +0x4 = the colony) with the most territories (+0x6), the lowest number on a tie. When it owns none, answer 0 and form nothing. The rest is unchanged (target search 0x41df7a, weight, purpose, value to beat).
  3. 0x41bccf: without a home the land group stored in the new task force is -1.
  4. Opening script 0x417800, steps 8 and 9 (0x417b2a, 0x417be1): with home -1 the step fails and ends the script, like every other step that fails. (No script of the original has one of these two steps.)
- **Random draws**: the 1 in 10 and 1 in 2 draws of the personality change (0x414fb2, 0x415014, 0x415033) are no longer made for a colony without a home, and, where the change would have come, nor is the draw for the opening script of the new personality (0x415076, 0x4120a4, 0x4177a9). None is added.
- **Goes with**: replaces the earlier decision 4.28 (copy continent 0 and land group 0 on every map size). AI-16, AI-17 and AI-18 (the same Expand request). Rules .460592, .301634.
- **Checked**: read in the code by two readers.

### AI-8 Most buildings under construction count as nothing in the computers' forecast

- **Original**: The computers ask 0x429d62 in its "potential" mode (last argument 1) what a building would give with all its workers. The routine takes the workers from the building table (0x429df1), but the row of the efficiency table 0x4977ac from the present worker limit (0x4280c8 at 0x429e55-0x429e5d). That limit is 4 for a building under construction and 0 for one that is switched off or waits for materials. In that table more workers than the row allows give 0. So a Farm (8 workers) under construction counts 0. Only the types with few places count for something once their materials are there: with 4 places (Food Replicator, Mantle Drill) in full, with 3 places 75 percent, with 2 places 50.
- **In play**: The Labor minister wants another Farm while one is being built, when the forecast is below the need (0x41960f-0x41961e), and, when the finished Farms give less than half of what is needed, marks the colony as short of food as if no Farm were being built (0x41977b-0x4197be). The forecast of the Commerce minister (0x4180f1) makes the same mistake with mines and power plants. The computers build more Farms and mines than they need.
- **Correction**: in 0x429d62, only when the potential mode is on (0x429db8, 0x429dd9): a building that is switched off (+0x2, value 4 not set) gives 0. (The original gives 0 too, except in a territory without any housing room, where row 0 and column 0 of 0x4977ac give 10 percent.) For every other one L = the worker limit of the finished building, that is the last part of 0x4280c8 (0x428108-0x42815d) without its tests of the materials and the labor left. Row = the smaller of L and 10. Column = the smallest of L, 10 and the result of 0x43f788, as now (with AI-9: divided by 100, rounded down). In the normal mode nothing changes. The callers' own tests stay: Labor leaves switched-off Farms and Museums out (0x418ad3, 0x418bdd). The forecast of the Commerce minister has no test of its own, so the rule above is the only one there. Switched-off buildings go on counting as nothing because a computer colony switches only its labs on again (0x419d3d); it can have others from a human colony.
- **Random draws**: none.
- **Goes with**: AI-9 (same lines), AI-10 (one caller hands over a wrong mode), AI-55 (the metal in the same forecast). The production screens of the human use the normal mode only and do not change.
- **Checked**: read in the code by two readers; all 22 calls of 0x429d62 were looked at.

### AI-9 The computers compare worker places with colonists

- **Original**: In the same potential mode 0x429ddf-0x429e0c takes the smaller of the worker limit from the building table (2 to 8 workers for all buildings that produce) and the housing room of the territory from 0x43f788, which is a number of colonists: 500 for one Housing (1,000 for the ChCh-t), 400 for one under construction, up to 5,000. The room is therefore never the smaller one, unless the territory has no housing at all (0).
- **In play**: A computer colony takes a Farm in a territory with one small Housing for fully staffed, although only 5 workers can live there. It orders the next Farm or mine later than it should.
- **Correction**: at 0x429de7, in potential mode only, divide the result of 0x43f788 by 100, rounded down, before the comparison. One worker stands for 100 colonists. With no housing the room stays 0 (10% output, as now). The room is not shared out between several buildings of the territory; that stays as it is.
- **Random draws**: none.
- **Goes with**: AI-8 (do both at once; together they give the column of the table).
- **Checked**: read in the code by two readers. How strongly it changes the play of the computers was not tried out: count their Farms in test games.

### AI-10 The build-up steps count a Farm with one worker as fully staffed

- **Original**: 0x414602 adds up what the colony's Farms give. It hands the number of workers of the building (0x41464c) to 0x429d62 in the place of the mode argument. Any number but 0 means the potential mode, so a Farm with one worker counts as fully staffed at 100%. The Farm step of the build-up scripts (0x41468f, called from 0x4163b4 and from the choice of a one-step script 0x41483c) puts workers on Farms until this number covers the need (colonists / 100, rounded up, less the food in stock, 0x4164a0-0x4164ce), and so stops as soon as the Farms with at least one worker would cover the need if they were fully staffed: with one Farm that can cover the need alone, after its first worker. (It counts only finished Farms that are switched on and have their materials, 0x414630-0x41464a, and does nothing for a race without morale, 0x416452-0x416469.)
- **In play**: Senator Bob, Psycho Psusie, Spyder and Techademus take their food as covered when it is not, and go on to the next building of their list. Labor's own staffing later in the turn counts correctly, but has fewer free workers left.
- **Correction**: at 0x41464c pass 0 (the normal mode) instead of the worker number. A Farm whose share for food is 0 then counts as 0 food: one that only makes wood for Commerce (0x4185a9-0x4185ee), and one that Labor or Commerce is upgrading (upgrade 100%, food 0%; Labor: 0x4193b9 and 0x419535-0x419561, Commerce: 0x418678-0x4186b3). This needs two additions. First, 0x4129a9 passes over every such Farm in this step (the call at 0x4146d3 only, not Labor's own staffing later in the turn); otherwise the step would put up to 8 workers into a Farm that gives no food. Second, at the end of the step (0x41475a), when the need is not covered, the food is added that the Farms which Labor is upgrading, and which are switched on and have all their materials (the same tests as at 0x414630-0x41464a), would give fully staffed at a share of 100%; if the need is covered with it, the step answers "covered" (1). Otherwise another Farm would be started at every upgrade. The other Farms have got their workers by then.
- The loop 0x41468f still ends: every pass places one worker, marks the building (0x414740), or once at most moves a group of 100 without a worker coming of it (0x41471c-0x414733); a marked or full building is not chosen again (0x412a05-0x412a10), and it stops when no building is left (0x4146dc). When the food need cannot be covered, the script starts one Farm, or staffs the one under construction, and waits, as it is written for (0x4164e0-0x416500).
- **Random draws**: none.
- **Goes with**: AI-8, AI-9.
- **Checked**: read in the code by two readers.

### AI-11 The computer skill's production, surveillance and technologies are lost before turn 1

- **Original**: While each colony lands, 0x4414c8 gives a computer colony the advantages of the skill level or of the box Custom Difficulty Settings (flags 0x47fb5c, 0x441567-0x441609): -20% (flag 0x8), +20% (flag 0x100), Orbital Surveillance (0x400), and Nuclear Fusion, Synthetic Fertilizer, Metallurgy and Electronics (0x800). Afterwards the main routine builds the working race table (0x41f02c at 0x44310d, the only place that does) and clears the technology table (0x44dfdc at 0x44311b), so all of this is gone. Besides, 0x441497 adds the 20% to the column with the player's number (0x441570, 0x441584 hand over the slot), not to that of the player's race. What lasts are the double stocks and credits with a Laser Defense (flag 0x80, 0x441589-0x4415a8), the double population with one more Housing (flag 0x200, 0x4415b0-0x4415c1) and the alliance.
- **In play**: Hindered plays like Fair Fight; only Techademus differs, who builds extra defenses and pulls down empty territories from Fair Fight on (0x411f42, 0x411f5f). Boosted and Supercharged give the computers only their richer start, Supercharged also their alliance.
- **Correction**: leave the landing and the two steps 0x44310d and 0x44311b where they are, take the race values and the technologies out of 0x4414c8, and in a new game do this right after 0x44311b (before the seen levels are worked out at 0x44312c), for each computer colony in slot order:
  1. flag 0x8: add -20, flag 0x100: add +20, to rows 0 to 17 and row 20 (tax) of the working race table 0x4b8600, in the column of the colony's race (player record +2). With both flags the two cancel out.
  2. flag 0x400: learn Orbital Surveillance (0x498f54) with 0x44de3b.
  3. flag 0x800: learn the technologies at 0x498c0c, 0x498c34, 0x498c84 and 0x498c5c with 0x44de3b, in this order.
  Every race is held by one colony only, so nobody else gets the 20%. The changed race table is saved with the game and is not built again at a load (0x44310d runs at a load from the start menu too). A save of the original is played on without the advantages, as it was. Done in this place, the start position of the human colonies stays exactly as it was; to build the table earlier would change how the colonists are put to work at the landing.
- The opening scripts have to allow for the 20% less. A University needs 100 labor, and with -20% its 4 workers give 80 in a turn. The step of the next turn that sets its bars then finds it unfinished and ends the whole script (0x417a01-0x417a08); this happens in turn 2 in 6 of the 12 scripts of the races, and in a seventh (0x475e10) in turn 3 with a Factory that is to build a unit. (Not to the ChCh-t, who still have 100%, and not with Fast Production.) Research comes later too (a University gives 20 in a turn instead of 25, the Maug 32), so three of them would end at a later step: at the Hydroponic Farm (0x475aa4), at the upgrade of the Nuclear Plant (0x475bf4) and at the Missile Base (0x475f90). So in 0x417800 a step waits in three cases. They are tested before the step does anything; b. and c. are left out when the computers do not research (flag 0x20, always on Hog Tied; AI-47):
  a. The building is not ready: the step "set the bars" (operation 2, 0x4179af) or "order a unit" (operation 3, 0x417a66) finds no finished building of its type, but one that is still under construction (+0x14 not 0), has all its materials and is switched on. Idle colonists of its territory are then put to work on it one by one, up to its limit (0x428741, as operation 1 does it). A step 2 that sets the construction bar itself (kind 2) is carried out at once, as now.
  b. The technology is not ready: the step "start a building" (operation 0, 0x41786f) or "set the bars" with the upgrade bar (operation 2, kind 17) needs a technology that the colony does not know (that of the building type, for an upgrade that of the next type), and the colony is researching just this one (player record +0x3a). Idle colonists are then put to work in its first University (type 17) in the same way.
  c. The next technology is not open yet: the step "start researching" (operation 6, 0x417b0a) names a technology that the colony does not know (its bit in the technology record +0 is 0) and that is not open to it either (its bit in +2 is 0, because the one before it is not learned yet), and the colony is still researching another one (+0x3a not 0). Idle colonists are put to work in its first University here too. Without this the script 0x475f90 would leave Electronics unfinished at -20%, and the colony would learn Rocketry without it, for operation 6 and the research itself (0x44df27) test nothing.
  They have to be put to work here because every computer turn sends all workers home before the script goes on (0x416c0d), and the script's own step that staffs the building often comes only after the waiting one. If the building of a. or the University of b. and c. then has at least one worker, the turn of the script ends as after operation 10, but its place stays at this step, and next turn the step is tried again. In every other case, and when the same step has waited five turns (this number need not be saved), the step does what it does in the original; a step that cannot be carried out ends the script. The waiting also helps the script with number 3 (0x475d5c), which sets the bars of an Airport one turn too early even without the 20%. When the colony knows the technology of operation 6 already (Supercharged gives four of them, step 3), it takes the automatic choice instead (0x44ddb9: for a computer the first open technology of the table, without a draw); otherwise it would research the known one a second time. When the computers do not research, operation 6 does nothing (AI-47), and these three scripts end at the steps named above. Three other scripts (0x4760c8, 0x476230, 0x47638c) end early at any production, because they want a fifth worker in the turn in which the University gets its four, and a home with 400 colonists has only four (0x476134, 0x47629c, 0x4763f8; 0x417979-0x417995). This correction does not change that; only with doubled colonists (flag 0x200) do they go on. A script that ends early does no harm: the normal turn of the colony takes over at once.
- By level (0x4af074): Hog Tied -20% (and no research, see AI-47); Hindered -20%; Fair Fight nothing; Boosted +20%; Supercharged +20%, Orbital Surveillance and the four technologies. The tutorial uses Hog Tied.
- **Random draws**: none in these steps. The later draws of the computer colonies change because they produce and know something else.
- **Goes with**: AI-47 (the same box: no research). Rules .77881, .78051, .78079, .83458, and .366860 for the opening scripts.
- **Checked**: read in the code by two readers. The waiting was run through all 12 scripts with the abilities of every race that uses them, in a small model of labor, research and four workers, in which all workers go home every turn: with -20% nine of them come to their end, at most three turns later than at full production, and no step waits longer than two turns; the other three end at the fifth worker. With eight workers all twelve come to their end.

### AI-12 A computer colony starts its opening script again after a load or a change of personality

- **Original**: The reader of a saved game clears the marks "opening script runs" (0x4381e9-0x4381f2, and 0x438286 for a human slot that becomes a computer). Afterwards 0x4387a0-0x4387aa calls the setup 0x4120a4 for all seven slots; for a computer colony (type 3 or more, 0x4120b8-0x4120bf) that ends with the choice of a script, which sets the mark again (0x41779e; Senator Bob's own script 0x41162c). The change of personality calls the same setup (0x415076). While a script runs, 0x417800 answers 1 and no minister works.
- **In play**: A saved game of turn 120 is loaded: every computer colony starts the first buildings of its opening once more, some of them set their tax or their research to the values of the opening, and the ministers do nothing until the script ends or a step of it fails.
- **Correction**:
  1. Keep in the save for each colony: script runs or not (0x4b56fc), which script and which step (0x4b56c4). A load puts them back and chooses nothing. The setup 0x4120a4 is not run at such a load for a colony that was a computer already, so the other values that it writes are in the save too (the research list, the limit of research buildings, the defense level, .965611, and the mask of AI-29), and so are the research wishes of the ministers (0x4b58f0) and their turn counters (0x4b5998), which the original sets back at a load (0x419a81).
  2. For a save of the original, for a human slot that becomes a computer, for a colony that no player has claimed and that a network load gives to the computer (0x410556), and for a colony without a personality (type 127, item 4.27): no script runs (0x4b56fc = 0). The setup 0x4120a4 runs for them without the choice of a script (0x417774 is not called); for Senator Bob without 0x4115f8 to 0x411646. A colony that was a computer already keeps its personality in a network load too; the original gives every colony that no player has claimed a new one by its slot (0x410584-0x410591, 0x41051c-0x410540). That mark (-1 at 0x410591) has to stay for a moment, because a player can only claim a colony that has it (0x4105ba); so put the old personality of a computer colony (type 3 or more) aside there, and give it back at 0x41051c when nobody has claimed the colony. A human colony that nobody claims gets one by its slot, as now. When the load moves the colonies to other slots (0x4102b6, 0x4103a4), the values of step 1 move with them, like everything else that belongs to a colony (SET-25).
  3. Change of personality 0x414f00: the setup 0x4120a4 runs without its choice of a script (0x417774 is not called, so nothing is drawn for it), and 0x4b56fc is 0 for the colony. A script that was running ends too.
  4. Only the start of a new game chooses a script (0x4418b2).
- **Random draws**: no longer made at a load and at a change of personality: the choice of the script (0x4177a9) and Senator Bob's 1 in 2 (0x4115f8). Techademus's 1 in 2 for his research list (0x411eba) is not made at a load of the remake's own save for a colony that was a computer already, because the list chosen (0x4b5218) is saved. It is made once for a slot that becomes Techademus at the load, and for every Techademus of a save of the original. (For a human slot that becomes a computer the original runs the setup twice, 0x43827f and 0x4387a1.) No colony becomes Techademus or Bob by a change of personality.
- **Goes with**: SET-11 (what a load runs), AI-29 (Spyder's extra setting at the same change), SET-25 (a network load in other seats), the decision on saved games (D004, D007). Rules .365891, .460592.
- **Checked**: read in the code by two readers.

### AI-13 Only the first 35 building records get a minister

- **Original**: Every turn, once the opening script is over, 0x413b08 gives each building of the colony that has no minister (building +0xe = 0) one by its family. Its loop ends at 0x5243fa (0x413b9f), after 35 records; there are 1,000 (all other building loops end at 0x56545e). A later building that no minister ordered keeps 0, which is also the number of the Defense minister. This concerns buildings taken from a human colony and the buildings of a human slot that becomes a computer. (Native Shrines and the buildings of the first settlement start without a minister too, but stand nearly always among the first 35 records. The first Housing of every settlement that a computer colony founds keeps 0 too when its record is a later one, because the game places it by itself, 0x451c2e and 0x4294c2. There it changes nothing: the one bar of Housing is set by the game, 0x429ad6, and no minister staffs Housing.)
- **In play**: A computer conquers a human's territory with labs and factories: they get few or no workers, and nobody sets what they make, unless their record is one of the first 35 (records are used again).
- **Correction**: 0x413b08: go through all 1,000 building records (end 0x56545e in place of 0x5243fa). The rest stays: only a building of the colony with +0xe = 0 is changed. Families 1, 2 and 3 (farm, mine, power plant, Art Complex) go to Commerce (3); 4, 7, 8, 9, 10 and 12 (factory, Shipyard, Airport, City Center, Missile Base, Fuel Depot) to War (1); 5 and 11 (labs, Native Shrine) to Tech (4); 6 and 13 (culture, housing) to Labor (5); 14 (defenses) keeps 0, which is right, they belong to Defense. The step runs once a turn for each computer colony whose opening script has ended, as now.
- **Random draws**: none.
- **Goes with**: AI-3 and AI-31 (City Centers that fall to War this way are the ones William may use for Colonizers). Rule .295569.
- **Checked**: read in the code by two readers.

### AI-14 Only the colony in slot 0 learns Chaos Computers before the higher technologies

- **Original**: 0x4197d4 starts the technology a computer has chosen. When it is of level 3 or higher (+0x1c, 0x4197de) the code means to ask "does this colony not know Chaos Computers yet", but the "not" is applied to the whole mask of colonies that know it (0x498d74) before the player's bit is taken out (0x4197ec-0x419805). The result is 1 or 0, so the test can only be true for slot 0, and only while no colony at all knows Chaos Computers. Slot 0 is a computer only in a loaded game.
- **In play**: Computers go for the expensive technologies without having the Tech Lab.
- **Correction**: 0x4197d4: when the chosen technology is of level 3 or higher and this colony does not know Chaos Computers (bit of the colony in 0x498d74 is 0), start Chaos Computers (technology 10) if the colony knows Electronics (bit in 0x498c5c), else Electronics (technology 3). Otherwise start the chosen one. This is for every computer colony, whatever the others know. The test for Electronics two lines later (0x419807-0x419819) is written in just this way, for the own colony only, which shows what was meant. There is no loop: a technology that is under way stays chosen until it is known (0x419847-0x41986f), and both are below level 3 (Electronics 1, Chaos Computers 2), so the switch never acts on them. Chaos Computers may always be researched once Electronics is known.
- **Random draws**: none.
- **Goes with**: AI-22 (the choice that is handed to this routine), AI-11 (Supercharged gives Electronics). Rule .294691.
- **Checked**: read in the code by two readers.

### AI-15 The Gov. minister counts the Tech minister's Shipyards

- **Original**: To limit its Shipyards the Gov. minister asks 0x4138e1 for the building counts of minister 4 (0x418956). 4 is Tech; Gov. is 2. Tech never orders Shipyards, so the count is nearly always 0, and the two limits (fewer than 2 Shipyards, and at least 8 labor for each one it has, 0x4189bb-0x4189cd) never hold it back.
- **In play**: Hidden in the original, because the Gov. minister hardly ever builds a Shipyard (AI-30). With AI-30 corrected alone it would, from turn 21 on (0x4189a8), order one Shipyard after the other, until each of its settlements at a coast has one (0x4188f5).
- **Correction**: 0x418956: hand over 2 in place of 4. The count is that of family 7 (Shipyard and Hydroport) owned by the Gov. minister in the whole colony.
- **Random draws**: none.
- **Goes with**: AI-30 (must be done together), AI-2, AI-16. Rule .305243.
- **Checked**: read in the code by two readers.

### AI-16 A Shipyard is judged by a continent nobody asked for

- **Original**: The square score 0x412f75 allows a Shipyard only where the bit "purpose" is set in the territory's mask of continents across the sea (+0x5d4, 0x41330e-0x41331e); without it every square is worth -10,000. Purpose is a plain number that means something else for most callers: the Gov. minister hands over 14 (0x418a11), the build-up steps 0 (0x416052), War 0 when its wish has no site (0x41bac0). So a good coast is refused unless its sea happens to touch continent 14 or 0. The opposite mix-up is in 0x41372f: when a territory has room but no good place is found in it (0x413583 answers 2) and the wait of 3 turns is not over (0x41379a-0x4137be), the number is looked up as a resource (0x4137c9, table 0x4137de), and War's continent number for a Shipyard (3, 4, 12, 13 or 15; 13 only with enough wood in stock, 0x41380f) then sends the Expand task force after land for a farm, a mine or energy, when the value of the site is below 15 (0x41385a); from 15 on it only waits. When no task force for this purpose exists already and none can be formed, the building is ordered at once on the poor site (0x413876). War's Shipyard comes here in practice only when its territory has no free square, which counts as room (AI-17); the order is refused then.
- **In play**: When its sea does not touch the continent with number 0, the build-up list of a computer colony with a good coast stays at the step Shipyard, and all steps after it are not done, until an order of a minister builds one, which may never happen (AI-30). An order of the Gov. minister, or of War without a site, takes the coast as a poor site (0x413583 answers 2) and gets its Shipyard mostly 3 turns later (0x4137ad-0x4137c4). When War's own search has found the site, the number is a continent of that site (0x41badf-0x41baf5), and the Shipyard is ordered at once. When it is finished the list goes on, because it counts every building of the colony (0x415e99, 0x416553-0x416587), a Hydroport too.
- **Correction**: keep "purpose" and "continent asked for" apart.
  1. 0x412f75, family 7: leave out the test of +0x5d4. The square is scored as before (5,000 - Q - 50 x distance number, -500 in swamp, -250 in mountains). That the territory borders a sea is still tested for each square by the placement check (0x428fc8).
  2. 0x4176bd, family 7: when a continent was asked for, the territory counts only when that continent's bit is set in +0x5d4 (that the bit is set in +0x5d0, or that the territory lies on that continent, +0x22, is not enough by itself: the original lets both through there but then refuses them in the score. A coast of that continent itself counts all the same, because +0x5d4 holds the bit of its own continent too, 0x41fdc7-0x41fe1c). With no continent asked for (-1), every territory counts.
  3. War's search for a site (0x41b4f8-0x41b523) asks for the continent of its wish; for its last line (no certain continent: number 32, with item 4.23 the row of the whole colony) it asks for the continent of the colony's first territory (+0x22), as now.
  4. The Gov. minister (0x418a11), the build-up steps (0x416052) and War's order step (0x41bac0-0x41baf5 falls away; purpose 9 as for its other buildings) ask for no continent.
  5. 0x41372f: only for families 1, 2 and 3 is the purpose turned into a resource for the Expand task force; for all others the task force looks for housing (0).
  A colony without any coast still stops at the step Shipyard, as in the original.
- **Random draws**: none.
- **Goes with**: AI-24 (the same search for sites; there the site stays with the wish), AI-30 and AI-15 (without this one the Gov. minister's Shipyard finds no place), AI-7, AI-17, AI-46 (the Art Complex is of the power plant family). Rules .312915, .366860, .304937, .305243.
- **Checked**: read in the code by two readers. No opening script orders a Shipyard (the 13 scripts were listed), so nothing changes there.

### AI-17 No free square counts as room, and square 0 as no room

- **Original**: The site finder 0x413583 asks the automatic placement (0x428eba) for a spot in each territory (or only in the one that the caller names, 0x4135d7) that passes its other tests (housing there, the price, land, coast, one City Center for each territory, 0x4135c6-0x413651), until one has room (0x41366a), and takes any answer but 0 as "there is room" (0x413674-0x41367b). The answers are the square, 0 to 35, or -1 for "no spot". So -1 counts as room and square 0 as none.
- **In play**: A computer colony whose land is full waits three turns for a building, tries to place it on a square that does not exist, and starts to wait again. New land is asked for during the wait too (0x41383e-0x413876). For a Farm, mine or power plant it waits only while a task force for new land can be had; otherwise it tries every turn (0x413878). A Farm wanted for wood tries every turn as long as there is less than 10 wood (0x41380f).
- **Correction**: 0x413679: there is room when the answer is not -1. If no territory that can pay has room, the answer of the site finder is 0: no waiting, and 0x4138c4 asks for an Expand task force for housing (value to beat: AI-18). The remembered territory and square are then always real ones.
  No flood of task forces: 0x41bc04 forms at most one Expand task force for each purpose.
- **Random draws**: none in this step. A new Expand task force can change later draws.
- **Goes with**: AI-7, AI-16, AI-18 and AI-25 (Expand task forces). Rule .300863.
- **Checked**: read in the code by two readers.

### AI-18 The value of a site for housing starts from an unset number

- **Original**: The square score 0x412f75 returns a second number, the value of the site. It is set only for families 1, 2 and 3 (farm, mine, power plant); for all others the routine hands back whatever stood in that place of memory (0x4134fa). The search for new land adds points of its own to this number, whatever the purpose (0x41df16-0x41df66). Within one search the leftover number is the same for all land with a free square, so it does not change which land is the best, only whether it is above the value to beat.
- **In play**: Whether a computer colony finds new land for housing is partly chance.
- **Correction**: 
  1. 0x412f75: set the value of the site to 0 at the start. For housing the value of a territory is then only what 0x41dedd adds: 1 for each square with a bonus, 1 for each building, and 5 more when that building is a City Center or a Native Shrine.
  2. In the search 0x41df7a, when the purpose is 0 (housing), the value to beat is -1, whatever number was handed over (0 at 0x4138c4, the value of the site at 0x41383e, 0 from an opening script at 0x417ab9, the number stored in the task force at 0x41e049). Otherwise land without any bonus and building, which has the value 0, would never be settled for housing.
  3. In the same search, for housing, leave out seas (territory +0x21 = 0). The original does not ask for land (.301634), and with -1 a sea would count like plain land.
  The rest of the search stays: land in which the colony sees no units of other colonies (+0x648 = 0) goes first. As soon as one such territory is found, all others are out and the value to beat begins again at its start value (0x41dfd6-0x41e00c), for housing at -1. Seas are left out before this. Among what is left the highest value wins, the first of equals. For the purposes 1 to 5 (a resource) nothing changes.
- **Random draws**: none.
- **Goes with**: the decision row "Stack bytes the code never wrote" (2026-12-17), which says the same for step 1. AI-7, AI-16, AI-17 and AI-46 (requests for land for housing). Rule .301634.
- **Checked**: read in the code by two readers.

### AI-19 Units a task force still wants are counted with the strength of another kind

- **Original**: A place of a task force holds -k while it waits for a unit of class k. Its strength is read from the table 0x476b08 (unit type by class), which holds 0, 1, 5, 9, 13, 15, 23, 24, 16, 19: the Sea Transport (class 4) is missing, so from class 4 on every class gets the type of the next. A wanted Command Corps (0x45001d) counts as a Scout, a wanted Scout of a Ghosts task force as a Colonizer, a wanted warship as a Command Corps. Infantry, artillery and aircraft (classes 1 to 3) are right.
- **In play**: Hardly visible. Only a Ghosts task force is concerned: it counts each Scout that it still wants as a Colonizer, at about two thirds of its strength, and asks for more Scouts than it needs. An attack group counts right, because a Command Corps and a Scout have the same strength.
- **Correction**: table 0x476b08 by class 0 to 10: 0, 1, 5, 9, 12, 13, 15, 23, 24, 16, 19 (Laser Squad, Laser Cannon, Turbo Wing Fighter, Sea Transport, Shockwave Dreadnought, Command Corps, Scout, Colonizer, Scatterpack Warhead, Laser Defense). Three places read it: 0x41d254, 0x41d2e1, 0x41d2ff. In 0x41d281, which leaves out what moves by sea, classes 4 and 5 are now both left out, as ships already there are (0x41d2c0).
  The loop that adds wanted units until the strength is enough (0x450e08-0x450e34) still ends: 0x44ffac stops at 12 units.
- **Random draws**: none of its own. Targets and the turn of an attack can change, and with them later draws.
- **Goes with**: AI-6 (Attack and Ghosts task forces). Rule .302196.
- **Checked**: read in the code by two readers.

### AI-20 Each Art Complex counts as a power plant with 100 energy

- **Original**: The step that staffs the power plants (0x416c7c) takes every finished, running building of family 3. The Art Complex (type 22) is in this family but has no energy bar, so 0x412e57 answers -1 and the code reads the number before its list (0x416d7d, 0x416dbf): the percentage it was called with, always 100.
- **In play**: A computer colony with an Art Complex believes it has 100 more energy than it has. It staffs too few power plants, and its buildings run short of energy. The Art Complex gets its workers first, before the real plants with an output below 100.
- **Correction**: 0x416c7c:
  1. a building of family 3 without an energy bar (kind 15) is passed over at both places, for the sum 0x4b56bc and for the choice of the plant to staff.
  2. The Commerce minister, who owns the Art Complex, staffs it: at 0x4187fc add the art bar (kind 8, 0x100) to its mask 0x4b5770 while at least one of its Art Complexes (finished, switched on) stands in a territory with fewer than 5 art objects in stock (+0x62). Only the first 5 in a territory raise the morale there (0x43fe48-0x43fe67). The wish for art (0x4b576c) cannot serve as the test, as it does for the other bars: no building and no unit has a price in art, so it is always 0. For the same reason no minister ever orders an Art Complex (0x4769a0); the computers only have those that they took over, or that a colony had before a computer took its place. Without this step the Art Complex would only get what is left over in the last staffing of the turn (0x416b34).
- **Random draws**: none in these steps. An Art Complex with other workers changes the chance of its art draw, not the number of draws.
- **Goes with**: BAT-37 (the Art Complex in battle, the same family); AI-21 and AI-52 (the same power plant step). Rules .315443, .307060.
- **Checked**: read in the code by two readers. Step 2 is an addition; the number 5 rests on the morale rule, not on code of the computer players.

### AI-21 The search for colonists to move can pick the receiving territory, and a full building ends the staffing

- **Original**: When a building of a minister gets no worker (0x428741: no idle worker there, or the building is at its worker limit), the minister looks for a territory that can send 100 colonists (0x416bb5: more than 300 colonists, an idle worker, no plague). It does so only in a step that has credits for it (argument 5 of 0x4170ea above 0, 0x4171ff: the follow-up steps of War, Gov., Commerce and Tech) and only when its grant and the pool together hold at least 25 credits (0x4171ec-0x4171f9). (Labor's own staffing 0x418f43 has no such argument: it looks for colonists in the orders and in the follow-up, for Farms and, in its last stage, for a building with work left on it, 0x419223, but only until a first group has moved in this step (0x41922a, 0x419265), and asks only for the 25 credits, 0x41901b, 0x419234.)
  - The search does not leave out the receiving territory. In 0x4170ea and in the last stage of Labor's staffing it begins at the receiver (0x417209, 0x41923f), for Labor's Farms at the first territory of the list (0x419020). When the building is only full, idle workers live beside it and the receiver passes the tests, the receiver itself is found, the move to itself is refused (0x43f679), and nobody comes. Otherwise another territory sends group after group to the full building (AI-45).
  - After a failed move 0x4170ea goes on with the next territory (0x4171ec to 0x4172a7), so one building that is already full when its turn comes, or becomes full before its tries are over, ends the staffing of its territory for this step (a building gets up to 4 tries each time round, 0x417102, so the buildings before it go on getting theirs, those behind it do not). In the steps in which nobody is looked for it does the same at once.
  - For power plants the search gets the last territory of the colony's list in place of the plant's (0x416e37, edi in place of [ebp-0x8]). The number of colonists of that territory then decides whether the test for more than 400 credits applies (from 400 colonists on) (0x416bca-0x416be7).
- **In play**: A computer colony has two labs in one territory. The first is full already, and the second stands empty although there are idle people beside it, until the last staffing at the end of the turn (0x416b34) hands out the workers that are left, square by square.
- **Correction**: all three steps together:
  1. Before any search for colonists, test the building: when its worker limit (0x4280c8) is not above its workers (+0x18), nobody is moved. In 0x4170ea (at 0x4171ec, before the two tests for the credits) go on with the next building (0x41729a); in Labor's staffing (at 0x419223) go on with the next building (0x4192a9); in the opening script (at 0x417925) no worker is added and the step ends as now.
  2. 0x416bb5: leave out the territory that is to receive.
  3. 0x416e37: hand over the territory of the power plant.
  Step 2 without step 1 would do harm: the loops 0x417233-0x41723c and 0x41926c-0x419275 move 100 colonists after 100 until a worker fits, and with a full building they would empty the other territories.
  Farms (0x4129a9) and power plants (0x416e90) are chosen only when they have room, so nothing is needed there.
- **Random draws**: none.
- **Goes with**: AI-5 (Labor's staffing, the same routine), AI-20 and AI-52 (the same power plant step), AI-45 (the same loops; to be built after this). Rules .299937, .310175.
- **Checked**: read in the code by two readers.

### AI-22 The Gov. minister wants Electronics for ever

- **Original**: Each minister has a wish for research (0x4b58f0), and the ministers take turns by weight (when the opening script is over, the list of the personality itself has given nothing and no technology that the colony does not know yet is in work, 0x419844-0x4198b5; never when the computer colonies do no research, as with Hog Tied, 0x419edc). Five of them work their wish out every turn (0x419ae0); Gov. never does, so it keeps the start value Electronics (0x476a58). When it is Gov.'s turn, 0x4199a3 starts Electronics without asking whether the colony knows it, and the research points of that turn go into a known technology.
- **In play**: From time to time a computer colony loses the research of one turn, and when it had researched Electronics itself, it learns it once more each time (0x44df45-0x44df68; message 46 about it goes only to that computer colony). This concerns William the Cool and Psycho Psusie, and the others when nothing on their list can be researched, now or any more.
- **Correction**: 0x41983b, before the wishes are looked at (0x4198b7): set to 0 every wish whose technology the colony knows (its bit in word 0 of the technology record). A minister with wish 0 takes no turn and gathers no points, as now. When no wish is left, nothing is started. The test for this (0x4198be-0x4198e5) counts only wishes of ministers with a weight above 1; count every wish there. In the rounds a weight below 1 counts as 1 already (0x41992a-0x41993e). Without this William the Cool, who gives War the weight 0 while he has more than 1,000 credits (0x470910), would research nothing when only War still has a wish. (In the original the wish of Gov. that never ends kept the rounds going then, and War got a turn from time to time.) While Gov. still wants Electronics and the colony does not know it, its turn counts as before.
  Only Gov. is ever affected: the ministers work in the order Defense, Labor, War, Gov., Commerce, Tech (0x470be8), and Tech chooses after the others have worked out their wishes.
  The rounds still end, because they run only when a minister with a wish is left.
- **Random draws**: none.
- **Goes with**: AI-14 (what is started for the wish), ECO-1 (a technology that is still chosen after it was learned). Rule .293153.
- **Checked**: read in the code by two readers.

### AI-23 The Defense minister's score uses the building counts of another colony

- **Original**: The value of a territory for a new defense (0x417c5c) gets 50 more for a building that is the only one of its family (0x417d81-0x417d98, count table 0x4b5718, not for family 14). That table is filled in one place only, by 0x413a44 in the Defense orders (0x418024-0x41802a), and all colonies share it. The orders step reads it right. The score step (0x417f4b, call at 0x417f92) runs before the count, so it reads the counts of the computer colony that gave its Defense orders last; with one computer colony these are its own of the turn before (while an opening script runs, 0x417800, no Defense orders are given and the counts stay as they were). Second fault: the bar mask of the Tech minister's follow-up (0x4b58e4) is written only in 0x419eb9 (0x419f34, 0x419f4d). With the setting Hog Tied (0x47fb5c, flag 0x20) that part is skipped (0x419edc), and 0x419f98 reads what an earlier game left there.
- **In play**: A computer colony sometimes asks for the resources for a defense it then does not build, or does not ask for them, and shares out its money, materials and energy and trades with the Skirineen by these wrong needs (Psycho Psusie does not trade). With Hog Tied its labs can be staffed differently in a second game played without closing the program.
- **Correction**:
  1. At the start of 0x417f4b, before 0x417f92, count the buildings of the own colony with 0x413a44 into the table, as the orders do. Keep the count in the orders too, because the building lists can start buildings between the two steps. (Defenses themselves never get the 50.) The table belongs to the colony whose turn it is.
  2. In 0x419eb9, set the mask to 0 at the start, before the test at 0x419edc. With Hog Tied the follow-up 0x419f75 then uses mask 0 (0x4170ea still adds the extra mask 0x4b534c, see AI-29).
- **Random draws**: none.
- **Goes with**: AI-4 (same routine 0x417c5c; the 50 belong to the sum over the squares, inside the loop, before the three closing steps), AI-29. Rule .303821.
- **Checked**: read in the code by two readers.

### AI-24 War's wanted building loses its site or takes the site of another

- **Original**: War's choice of a building (0x41b376) searches a site for City Center, Factory, Airport and Shipyard and stores the answer in the site cell 0x4b6804[p] each time, also when it is 0 = none (0x41b3df, 0x41b459, 0x41b4af, 0x41b528, 0x41b5c6). When nothing new is found it returns the wish of an earlier turn (0x41b5de-0x41b5ef), whose site has been wiped out if one of these searches ran this turn. With site 0 the orders (0x41bb2a) let the building go to any territory. The other way round, when warheads are wanted (0x41b54d), no launch site is found, or only one that has a missile building already (0x41b566-0x41b571), and War has no Missile Base yet, 0x41b590-0x41b59e returns Missile Base without a launch site and leaves an old site of another building in the cell. The request for a Fuel Depot for aircraft (0x41beeb-0x41befb) also stores a wish with a site and suffers in the same way.
- **In play**: A Fuel Depot that aircraft need on their way, or a Factory meant for one continent, is built somewhere else. A Missile Base stands where a Factory or an Airport was planned.
- **Correction**, in 0x41b376:
  1. Keep the answer of each of the five searches in a local value. Write it into 0x4b6804[p] only when it is not 0, just before the building type is returned.
  2. At 0x41b599 set the site to 0 before returning Missile Base (31).
  3. At 0x41b5de, when there is an old wish with a site: set its site to 0 when the site has an owner other than p, or when p owns it and 0x428eba(site, wished type) answers -1 (no spot). Otherwise leave the site. A site without an owner stays, because War forms an Expand task force for it. The wish itself is returned in every case; without a site it goes anywhere, as now.
- The colony cannot get stuck on it: a new search that succeeds replaces both wish and site.
- **Random draws**: none. The draw at 0x41b625 is reached under the same conditions.
- **Goes with**: AI-16, AI-17 (placement), AI-25 (Expand task force for the site). Rule .304710.
- **Checked**: read in the code by two readers.

### AI-25 War forms an Expand task force for the same site every turn

- **Original**: When War's wanted site is not the colony's own, or is its own without finished housing, the orders form an Expand task force for it (0x41bb53-0x41bb8f, call at 0x41bb78) without looking whether there is one. The wish stays, so one more is formed each turn. The new one has War's weight (slot +1, 0 to 20) and takes the place with the lowest weight that is not higher (0x41bf98). Task forces for attack, spying and defense have weight 100 (Soften 90, 0x45017c) and are not pushed out; other Expand task forces of the ministers can be, except those formed for idle Colonizers, which have weight 100 too (0x41b6d1).
- **In play**: The free places of a computer colony fill up with settler groups for one and the same territory. Its idle Colonizers all go there, one settles, and the other territories it wanted wait.
- **Correction**: in 0x41ba63, before 0x41bb78, look through the 8 task forces of the player. When one has kind 1 (Expand) and its destination (+0x10) is the site 0x4b6804[p], form none and go on at 0x41bb92 (bar shares and staffing still run). This is the test that the aircraft request makes at 0x41bf07-0x41bf40.
- The colony keeps expanding: the task force ends when all its members have arrived and get the order to settle (0x41e0de-0x41e0f1) or when units of others that the colony sees stand there (0x41e0ae-0x41e0cb), and looks for a new target when another colony takes it, as long as it has a member (0x41e049); without one, or when it finds none, it ends (0x41e0f8). After that a new one can be formed for the site.
- **Random draws**: none.
- **Goes with**: AI-24 (the site stays with the wish), AI-43 (fewer Colonizers wanted). Rule .304937.
- **Checked**: read in the code by two readers.

### AI-26 War pays for units that the queue refused

- **Original**: In 0x41a430 War takes the price from its budget (0x4124cc) before it gives the queue order (0x445b6b), does not read the answer, and lowers its need in any case. Places: 0x41a556 Command Corps, 0x41a624 Scout, 0x41a6f6 artillery, 0x41a7a1 infantry, 0x41a8e6 Sea Transport, 0x41a969 warship, 0x41aa47 aircraft, 0x41ab16 and 0x41ab8b warheads. The order is refused when all 4 queue places are full, when the treasury cannot pay the credits or the technology is missing (0x443aec; missing materials do not refuse it, the unit waits), and for a Colonizer in a territory with 100 colonists or fewer (0x42971d). Only the Colonizer is queued first (0x41a5c5), but it is paid and counted only when the answer is exactly 0 (0x41a5ca); one that was queued with materials missing is not counted.
- **In play**: When a Factory's queue is full, the price is gone from War's budget for that turn without a unit, and a second Factory with a free place goes without when only one unit was wanted.
- **Correction**, in 0x41a430: give the queue order first. The unit is queued when the answer is not -1 and has none of the bits 0xf001 (the test at 0x445b86; other bits mean that materials are still missing and the unit waits for them). Only then take the price from the budget and lower the need by 1. When it was not queued, go on as after a refusal for the price: a Shipyard goes on to the warships at 0x41a911, a warhead for a task force goes on to the next task force, a spare warhead goes on to the next building, all others go on to the next kind or row. Use the same test for the Colonizer, where War's labor (+0x42) is lowered too.
- No loop arises: every place makes one try for each row and pass, as now.
- **Random draws**: none.
- **Goes with**: AI-43 (same routine), AI-51 (the same test in the opening script). Rule .319346.
- **Checked**: read in the code by two readers.

### AI-27 Psycho Psusie plays on as at war with a colony that is out of the game

- **Original**: The other four personalities begin their turn with 0x41452b, which takes players without a colony out of the enemy mask (0x411662, 0x411968, 0x411d44, 0x411f25). Psusie's turn (0x411b81) lacks the call. Her dead enemy is taken out only by 0x41cd5f at the end of her own turn (0x411c82) (rarely also by a declaration of war after a message, 0x415476, 0x415a36, 0x4144bb, by her war step itself, which clears the whole mask when she has neither an Attack nor a Ghosts task force, 0x411ab9-0x411ad6, and by 0x4506ff, when a Suicide group finds a target but no way to it, 0x450ce7, 0x4509ff), after her war step and her choice of the build-up list.
- **In play**: In the turn after her enemy is destroyed Psusie still builds and plans as at war, and looks for a new enemy one turn later than she could.
- **Correction**: call 0x41452b(player) at the start of 0x411b81, before anything else (before 0x411b91).
- **Random draws**: 0x41452b draws nothing. Her war step (0x411ab0) can now look for a new enemy (0x4140a9) one turn earlier, so its draws come one turn earlier. In the original the task force aimed at the dead enemy looks for a new one itself in that turn (0x450d42, 0x41e2e2-0x41e2f6), with the same kind of draws. They fall away, because 0x41452b ends every task force aimed at a colony that is gone (0x4143c0, 0x414418-0x414421).
- **Goes with**: AI-1 (she already tests for "nobody found"). Rule .361463.
- **Checked**: read in the code by two readers.

### AI-28 The first type of reply comes up one percent too often

- **Original**: 0x415727 draws a number from 0 to 99, takes off the weights of insult, threat and brag one after the other, and takes a type as soon as the rest is 0 or less (0x415762-0x415764, jle). So insult (35) has one chance in a hundred more than its weight and complaint (38), which gets what is left over, one less. Threat and brag are right.
- **In play**: Nobody will notice it: with a weight of 30 an insult comes 31 times in 100.
- **Correction**: at 0x415764 take the type only when the rest is below 0.
- **Random draws**: the same single draw (and after it, as before, the one that decides whether the answer is sent at all, 0x4159d3). One of its 100 values gives the next type instead of the one before, for each of the three limits.
- **Goes with**: nothing. Rule .379612.
- **Checked**: read in the code by two readers.

### AI-29 A colony that stops being Spyder keeps some of his settings

- **Original**: Spyder the Spoiler sets an extra mask of production bars for his workers (0x4b534c, written in his turn when his opening script is over: 0x20 research as long as he does not know Rocketry, 0x411e35, 0x4000 trade once he does, 0x411e42), Techademus sets one in his setup (0x411ef1). A change of personality (0x414f00) sets up the new one (0x4120a4), which clears the six minister slots but not this mask. Also, the turn code reads the personality before the change (0x436354) and then runs the turn of the OLD one (0x436390-0x43639c). So Spyder's turn runs once more after the change: it sets the mask again (when the new opening script runs that turn, the mask of the turn before just stays) and puts Spyder's minister weights (0x470a04, at 0x411d89) over the new ones. William sets his own weights every turn, but Psycho Psusie never does, so a Spyder who becomes Psusie keeps Spyder's weights (Defense 15, War 20, Gov. 5, Commerce 20, Tech 20, Labor 20) instead of hers (30, 20, 0, 15, 15, 20) until the game is loaded. The mask is not saved.
- **In play**: A colony that changes from Spyder to William or Psusie goes on staffing its buildings as Spyder did, and as Psusie builds fewer defenses than she should. After a save and load it plays differently.
- **Correction**:
  1. In 0x4120a4 set the mask 0x4b534c of the player to 0 before the setup routine is called (before 0x412145). Techademus's setup then sets his own.
  2. In 0x4362ca read the player type once more after 0x414f00 has run (the reading at 0x436354 stays for the test at 0x43635c), so that the turn routine is already the one of the new personality. Before that, right after the setup in 0x414f00 (0x415076), run 0x41cd5f for the colony: it forms an Attack or Ghosts task force for every enemy it still has. The change ends all eight task forces (0x415053-0x415073), and Psycho Psusie's war step, which comes early in her turn, takes a colony without such a task force for one at peace and clears its enemies (0x411ab9-0x411ad6), without a word to them. In the original Spyder's last turn formed them (0x41cd5f runs at the end of every turn), so the wars went on.
  3. Write the mask of each player into the save; a load puts it back like all other state of the computer players. A load of the remake's own save does not run the setup 0x4120a4 for a colony that was a computer already (row Saved games), so its minister slots, its research list and its mask stay as they were. For a save of the original the setup runs, and the mask is what it gives: 0x20 for Techademus, 0 for the others.
- **Random draws**: only from the turn of a change on: that turn makes the draws of the new personality's routine instead of the old one's.
- **Goes with**: AI-7 and AI-12 (the change of personality), AI-23 (the mask is added to the Tech minister's). Rule .460592.
- **Checked**: read in the code by two readers.

### AI-30 The Gov. minister wants a Shipyard only when it cannot pay for one

- **Original**: 0x41893e wants a Shipyard (23) when all of these hold, else a City Center (33): turn above 20 (0x4189a8), a coast territory with colonists and without a shipyard (0x4188f5), at least 8 workers given to the Gov. minister (+0x42) for each shipyard that it has (0x4189bb), fewer than 2 shipyards (0x4189c9), and credits BELOW the price of 150 (0x4189d5-0x4189e2). The last test is turned round: with the money there it always wants a City Center.
- **In play**: The Gov. minister of a computer colony practically never builds a Shipyard by itself; the build-up list has to order it (William the Cool has none), or the War minister when it wants ships (0x41b4f8-0x41b53e) or draws a Shipyard by lot (0x41b625-0x41b640).
- **Correction**: in 0x41893e
  1. The last test becomes: credits at least the price of the Shipyard. The other conditions stay, and one is added: the weight of the Gov. minister (slot +0x1) is not 0. With weight 0 (Psycho Psusie always, list 0x470940; William the Cool at war with 1,000 credits or less, 0x41181f-0x411831) the minister gets no share of the energy (0x416c9f-0x416cc2 clears its request before the energy is shared out), so its Shipyard, which needs 2 energy, would be refused every turn (0x4124b2-0x4124bb), and it would never order a City Center again. With weight 0 it wants a City Center, as in the original.
  2. This makes a further condition necessary in 0x4188f5, which has no other caller: the territory must also have finished housing (family 13) and a free spot for the Shipyard (0x428eba(territory, 23) is not -1). Without it a full coast territory would make the minister want a Shipyard it cannot place, every turn and for good, and it would never want a City Center again. City Centers win the game. (The search for the place itself also accepts unfinished housing, 0x4135c6; so the wish can come some turns later than it could.)
  3. In 0x41483c (0x414910-0x414929) both reasons for a Shipyard, the wish and a Shipyard of the Gov. minister under construction (0x4147e7), choose the one-step list 0x470cdc only while the colony has no finished Shipyard or Hydroport. With one finished, that step (count 1) is met at once, and the list of the personality, with Techademus's war decision, would be left out in every turn in which the second Shipyard is wanted or built. The Gov. minister's own orders place and staff the second one (0x418a23, 0x418a36).
  What changes: from turn 21 on up to 2 Shipyards of the Gov. minister come before further City Centers. They do not bring ships any sooner: the War minister orders units only in buildings of its own (+0xe = 1, 0x41a45b), and a building keeps the minister that ordered it (0x4138ba). The Gov. minister staffs its Shipyards for construction and trade only (0x4004, 0x418a2a).
- **Random draws**: none.
- **Goes with**: AI-2, AI-15 and AI-16 (same routine and its orders; all four together), AI-17 (what counts as a free spot). Rule .305243.
- **Checked**: read in the code by two readers.

### AI-31 The computers order units in buildings where nobody works on them

- **Original**: After his opening script, in 1 turn of 8 on average (0x411995, 0x411a26-0x411a2d), and when one region of William has enough people (the conditions stand in AI-3), 0x411849 queues a Colonizer (24) in every City Center of his that has an empty queue and stands in a territory with more than 300 colonists, as long as he can pay (0x4118d5-0x411929), whichever minister owns it. The units bar gets its share only in buildings of the War minister (0x41afeb), and the Gov. minister staffs only construction and trade (0x418a28, mask 0x4004). The building lists of the computer colonies make the same mistake when a step asks for units: 0x41609e (0x415d98) takes the first finished building of the right family in the order of the territories, whichever minister owns it. In play this matters for Psycho Psusie, whose lists for peace and for war (0x470970, 0x470994) ask for one Command Corps from a City Center, and for Senator Bob, whose list for peace (0x470770) asks for Laser Squads from a Factory. A Factory that is not War's is one without a minister (AI-13: taken from a human colony, or built by a human player whose place became a computer colony), and nobody sets its units bar. (Commerce could order Factories, 0x4769a0, but only for steel or triidium, and no price asks for these, so it never does. The bars of a Factory that it has all the same get practically nothing for units, 0x4185a0-0x4185f9.)
- **In play**: In a City Center of the Gov. minister the price is paid and 100 colonists are gone, but the Colonizer never comes. Psusie's Command Corps is paid and never comes either when a finished City Center of the Gov. minister stands before those of War in the order of the territories (her first one, at home, is War's, 0x413b96), and because it counts as on order (0x4b561c), her list stops at this step every turn (0x4165a8, 0x41661a-0x416648), so nothing that stands behind it is done. The same happens to Senator Bob in peace when a Factory without a minister comes before one of War in the order of the territories, or when War has none, because the step before counts the Factories of all ministers (0x415e67-0x415ea0): the Laser Squad is paid and does not come (unless the human had left a share on the units bar of that Factory, 0x416249), and his list stops there until he has enough infantry units from elsewhere.
- **Correction**: in the loop of 0x411849, next to the test of AI-3 (building finished: +0x14 is 0), also ask for the War minister (+0xe is 1); otherwise go on with the next building (0x41192e). The roll before it (0x411a26) and all other conditions stay. William has a City Center for it whenever one was without a minister, since 0x413b08 gives those to War.
  In the building lists:
  1. 0x415d98 (0x41609e is its only caller) takes only a finished building of the War minister (+0xe is 1).
  2. When the colony has finished buildings of the family but none of them belongs to War, the step is passed over and the list goes on with the next one (0x416697). When it has no finished building of the family, the list stops at the step, as now. Without this the list would wait for good for a building that War may never get; that the step is passed over is a choice.
  3. The count of units on order (0x415ec8, table 0x4b561c) takes only units in buildings of War. This matters for a save of the original, where such a Command Corps may stand in a queue.
  4. For the same reason 0x416249, which puts workers into buildings with waiting units, takes only buildings of War (test at 0x416257).
- **Random draws**: none.
- **Goes with**: AI-3 (same loop), AI-13 (who gets a building without a minister), AI-43, AI-26 and AI-51 (when a unit counts as queued). The entry matters for AI-43: a Colonizer that is never finished must not count as on order. Rule .361019.
- **Checked**: read in the code by two readers.

### AI-32 Every Factory plans with the same iron and endurium, and as if it stood empty

- **Original**: 0x41afa1 sets the bars of War's Factories one after the other. It raises or lowers the triidium share until the output reaches the endurium in stock, then the steel share until it reaches the iron in stock. Two faults. (a) To take off what a Factory uses, it subtracts the old share of the bar, which is always 0 (0x41b1f3-0x41b1f7, 0x41b2f2-0x41b2f6), so each Factory plans with the whole stock. (b) The output is asked from 0x429d62 with the workers present, and at this moment there are none: all workers were sent home at the start of the turn (0x416c0d). The efficiency table 0x4977ac gives 10 percent for 0 workers, so the output is a tenth of the full one, whatever the share: 0 or 1 for the first two kinds of Factory (0 or 2 with Fast Production). (Besides the test for the credits named below, the triidium share is looked at only when there is endurium in stock or on the way, 0x41b12d-0x41b13d, the steel share only with iron, 0x41b22c-0x41b23c.)
- **In play**: With more than one endurium in stock nearly every Factory of War, and with exactly one the plain Factory, turns to 100 percent triidium, or without endurium, but with more than one iron, to 100 percent steel, far more than there is material for. (The larger kinds stop earlier when there is very little metal, because they give a little more even without workers: at 2 or 3 endurium, with Fast Production up to 6.) Not touched are a Factory under construction or repair (0x41b06b), one with a unit in the first place of its queue (0x41b0a2), the first building of War with an upgrade bar, if that is a Factory (0x41b07f), one whose colony does not know the metal yet, and, with less than 100 credits in the treasury, the metal of which 20 or more are in stock (0x41b117, 0x41b216). Trade income is lost and the workers stand in Factories that can make nothing.
- **Correction**, in 0x41afa1, for triidium and then for steel:
  1. Ask the output of the bar at a given share from 0x429f55(player record, territory, square, bar, workers), not from 0x429d62. The routine reads the share from the building (+0x19 + bar), so write the share to be tried there first. Workers = the smaller of two numbers: the Factory's worker limit (0x4280c8), and the workers still at home in its territory (0x42868d) less those already counted for an earlier Factory of War in the same territory in this call, but at least 1. (With 0 the table gives 10 percent, and a Factory that finds nobody left would turn to metal altogether again.)
  2. The search stays: start at half of what is left, go up while the output is below the target and the share below what is left, or go down while the output is not below the target and the share above 0, then up by 1. The output compared is always that of the share now in the building.
  3. When the share is final, ask the output once more and take it off the target: endurium for triidium, iron for steel. The next Factory uses what is left. A target of 0 or less gives share 1, as a target of 0 does now.
  4. The conditions before (credits, stock and change of the materials, 0x41b104-0x41b13d and 0x41b203-0x41b23c) go on reading the colony's own stock, not the lowered target.
- Taking off the output without step 1 would change next to nothing. Each search ends, because the share moves by 1 between 0 and 100. What a Factory does not need for metal goes to trade, as now.
- **Random draws**: none.
- **Goes with**: AI-8 (output of buildings without workers in the forecast). Rule .319461.
- **Checked**: read in the code by two readers.

### AI-33 Scouts give up a better mission for Poison Land, which they cannot do

- **Original**: A Spy group chooses only when all its members, except ships, reach the destination this turn (0x41e24f at 0x416a12-0x416a1c) and the roll at 0x416a22 lets it (by the rank of the first Scout; rank 0: 1 in 4, rank 1: 1 in 2, rank 2: 3 in 4). Then 0x41684e compares the values of Poison Land, Subvert, Mechanical Sabotage and Steal Resources, each only when the first Scout may take it. The best value starts at 0 (0x416a3e), but the value itself starts at 20 (0x416a43). When Poison Land is not allowed, 20 is higher than 0 and Poison Land (3) is chosen, unless a later value is above 20. 0x41cf76 then gives it to nobody who may not take it, so the Scouts keep No Mission, and 0x413ee2 later makes them plain spies (or sets a damaged one that has not moved to Repair, 0x413fa5-0x413fb8). A Steal Technology chosen just before (0x416a0b; the same test of the reach, 0x4169e7, and a coin of 0 or 1 that must be below the rank, 0x4169f3-0x416a09) is lost too. With Standard racial abilities only one race may take Poison Land.
- **In play**: The better a computer's Scout is, the more often it only spies instead of stealing technology or doing the special mission of its race.
- **Correction**: at 0x416a43 start the value at 0. A mission that is not allowed then never beats the best so far. When nothing is above 0 the mission stays what it was before this choice (Spy, or Steal Technology). All comparisons stay "strictly higher".
- **Random draws**: none changed in this routine; all its draws come before this point. The other mission makes other draws at the end of the turn than Poison Land or Spy would (0x4518d3, 0x450fe9, 0x451790).
- **Goes with**: AI-34 (Mechanical Sabotage is now chosen from a value of 1 on), AI-39. Rule .332263.
- **Checked**: read in the code by two readers.

### AI-34 Mechanical Sabotage is valued with the eyes of the player at the machine

- **Original**: For the value of Mechanical Sabotage 0x41684e calls 0x430f04 (0x416a96-0x416aaa; only for a unit that may do this mission, which is so for the Maug alone, 0x416a90, only when the group can reach the place in this turn, 0x416a12-0x416a1c, and when a number from 0 to 3 is not above the rank of the unit, 0x416a22-0x416a38). That routine counts what the local player (0x4dd920) can see (seen level +0x66 of the local player, 0x430f50) and adds to two arrays that 0x41684e never clears.
- **In play**: The same computer colony chooses another mission depending on who sits at the machine and on what that player has explored.
- **Correction**: do not call 0x430f04 here. Count from 0, for the colony that chooses: when its own seen level of the destination (+0x66 + player) is 2 or more, every unit in use of the territory's owner whose territory at the start of the turn (+0x38) is the destination and whose covert mark (+2, bit 0) is not set. The units are counted by limit group (0x430dea on land, 0x430b7a on sea, numbered from 0). The value is the sum of the groups 1, 2 and 3. With a seen level below 2 the value is 0. 0x430f04 stays as it is for its two other callers (0x430ffb, 0x43127f), which draw for the local player.
- **Random draws**: none.
- **Goes with**: AI-33 (same choice). Decision row "Stack bytes the code never wrote" (the arrays start at 0). Rule .332263.
- **Checked**: read in the code by two readers.

### AI-35 A warhead group overlooks targets and can keep one it cannot reach

- **Original**: In a turn in which it looks for a target at all (0x41e707-0x41e73d), the Pummel task force (0x41e6cf) marks all territories in range (0x41e77b), then goes through the map and reads the marks (0x41e7a3-0x41e7b1). For each territory that is the best so far it asks 0x41e24f whether all members can reach it, and that test runs a search of its own (0x41e1c4, 0x422f9c) that wipes and rewrites the same marks. From then on the walk reads marks of another search. Also, the candidate is written into the destination (+0x10, 0x41e896) before the test and stays there when no territory at all passes the test (0x41e8cd-0x41e8d6).
- **In play**: Computer colonies pass over cities their warheads could hit, and may plan for a target, and a Missile Base for it, that not all warheads of the group reach (0x41e24f).
- **Correction**, in 0x41e6cf:
  1. After the search 0x41e77b make a list of the marked territories. Walk the map in the same order (1 to the last) and test against the list. All other conditions and the score stay, and so does "not lower than the best" (0x41e891: of equals the later one wins, the best starts at 0).
  2. Test the reach of a candidate with a temporary destination. Write +0x10 only for the winner (0x41e8d3).
  3. With no winner +0x10 keeps the value it had before the search. For a group that never had a target this is 0 (0x416678-0x416686), and for a group without a destination the War minister looks for no launch site (0x419ffc). In the original the refused candidate stood there and served for that. So keep the last candidate that failed only the test of the reach, the one the original would have left in +0x10, in a value of its own, saved with the game; a search with a winner sets it to 0, and so do the end of the task force and the start of a new one in its place (0x41cec4, 0x41cf43). Only 0x419fb8 reads this value (for the choice of the base that gets new warheads, 0x41ab41, and for a new launch site, 0x41b584): it hands it over whenever there is one, otherwise the destination, and at 0x419fff-0x41a003 a group with such a value counts as one with a destination. After the first strike the destination is never 0 again (0x41e8d3, 0x41e8f1), so a test for "no destination" would never let the value through, and War would go on planning its launch site for the old target. Everything else that reads the destination, among it the threat to the enemy (0x4155fb) and the request for a Soften group (0x4500ff), goes on reading +0x10. (In the original the filling of the group reads the refused candidate too, 0x41c2bc-0x41c2ce and 0x41c352: free units on its continent go first. In the remake such a group has no destination there, and the first free unit that fits is taken.)
- **Random draws**: the draw at 0x41e707, which decides with others whether the group looks for a target, stays. In the search one draw (number mod 10, 0x41e7fc) for every territory in range that has colonists and passes the conditions before it. The original overlooks some of them, but it can also draw for territories that the first search did not mark, because after its first test of the reach it reads the marks of another search.
- **Goes with**: AI-41 (the launch site for the target), AI-48 (the range of the search). Rule .329598.
- **Checked**: read in the code by two readers.

### AI-36 A patrol fleet turns a Shipyard to the wrong sea

- **Original**: For every finished Shipyard or Hydroport of War 0x41d6f8 sets the sea into which new ships are launched (0x41a87a), before ships are queued. It takes the first task force whose first place still wants a Sea Transport (-4) or a warship (-5) (0x41d717-0x41d742) and reads its target continent (+0x14). A patrol fleet (OwnSeas, kind 13) wants a warship in its first place but never has a target continent; the field is 0 and is taken for continent 0. When the Shipyard touches a sea next to continent 0, that sea is set and the search ends, before a transport group further down the list is looked at.
- **In play**: A Shipyard on two seas launches its Sea Transports into the wrong one, and the settlers or troops wait on the shore. Shipyards on one sea are not affected.
- **Correction**: in 0x41d6f8 look only at task forces of kind 4 (Colonize Cont.) and 5 (Transport Units), which always get their target continent when they are formed (0x41debc, 0x411b75, 0x41c40f). Continent 0 counts for them as any other. (Groups of kind 8 want a Sea Transport in the first place too, but one without its ship is ended in the same turn, 0x41dec7.) The rest stays: first group in slot order, first fitting sea in the order of the territory numbers. When none is found the launch sea stays as it is.
- **Random draws**: none.
- **Goes with**: nothing. Rule .318809.
- **Checked**: read in the code by two readers.

### AI-37 An attack group that is split breaks up itself

- **Original**: A large Attack or Ghosts task force can be split into two Suicide task forces (0x450b7e). Large means 8 members or more, or 6 or more when the colony has only one territory; once the countdown to the split runs, 4 are enough (0x450ec1-0x450ee0). Every further unit that the group asks for in the same turn counts as a member here, except, from the second on, the one that closes the gap in strength (0x450e08-0x450e34). The question comes only when no member is on a Transfer mission (0x450d71), the group has found a target (0x450d8c) and does not strike in this turn (0x450eb0). Each new one is made by 0x41cec4, which first ends the task force of the lowest weight not above the weight of the group (0x41bf98; the first of equals). Attack groups and most others weigh 100. So when no lighter task force is left, the place taken can be that of the group being split, or at the second call that of the first new one. In the first case the members are let go before they can be handed over; in the second case both halves are the same record.
- **In play**: A computer colony gathers an army for many turns, and at the moment of the attack the army falls apart or goes in one group. That can happen when at most one of its eight places for task forces is free or held by a lighter one. (With one such place it goes well all the same when a third group of the same weight has a lower number than the attack group and the first new group; then that third group is ended.)
- **Correction**, in 0x450b7e at the point where the countdown has reached 0 (0x450bac):
  1. Choose two places before anything is ended: twice the place with the lowest weight that is not above the weight of the group (an empty place weighs 0; the first of equals), leaving out the group itself and, the second time, the place already chosen.
  2. When there are not two, end nothing, leave the countdown +0x20 at 0 and answer 0 (the same result as at 0x450bfa-0x450c16). The caller goes on with its normal attack or move, and the countdown is drawn again next turn, if the group is still large enough. With 8 places and no weight above 100 this will hardly happen.
  3. Otherwise end the task forces in the two places and form the two Suicide task forces there with the values of the group (player, region, enemy, destination, weight). Then hand over the members as now: odd slots to the first, even slots to the second (counted from 0). Their countdowns (+0x14, 0x450ca8-0x450cb3; not the countdown to the split, +0x20) are 0 for the first and 1 for the second, as now. Each half has one turn for its strike: the one in which its countdown falls below 0. It strikes then only when all its members except ships can reach the target in that turn and the strike lock 0x57e4a8 is free (0x4505c0-0x45061d); otherwise its members only move toward the target. At the start of its next turn it is ended in any case (0x450d05). The group that was split keeps its place without members and asks for new units again. So the halves have their turn one turn apart when both places lie before or both behind the place of the group. A place behind it is served in the same turn already, because the loop over the places goes on (0x41d011-0x41d03f), and that takes 1 off its countdown (0x450cd4). So with the first place before and the second behind they have it in the same turn, and the other way round two turns apart. That stays as it is.
- **Random draws**: none new in this routine, and the countdown draw at 0x450b90 stays. The two groups now always both exist: the second one makes a draw in the turn in which it waits (0x450cd9), and when a group strikes, it makes one for each of its units that gets Attack Units Only (0x4506b7).
- **Goes with**: AI-6 (Suicide task forces are not ended by it). Rules .324972, .302196.
- **Checked**: read in the code by two readers.

### AI-38 Computer colonies pull down housing of their own race and needed City Centers

- **Original**: In every turn in which no opening script runs, 0x414a20 (called for Bob, William and Psusie, and for Techademus only from Fair Fight on, 0x411f5f, never for Spyder) goes over the colony's territories without colonists and demolishes all their buildings, for certain when the enemy strength that can reach the place is greater than the strength of the own defense buildings there (0x414a7b-0x414a87; own units are not counted, and units of colonies at peace count as enemy strength too, 0x420131-0x42014c), else on a 1 in 2 draw. Then it sells all the stocks of the territory (resources 1 to 10) to the Skirineen (0x414ab2-0x414ad9). It is meant to pass over two kinds. (a) Territories with housing of the own race: 0x414a2f hands the player number to 0x4149dd, which compares it with the race stored in the building (+6), so the test is right only for a colony whose slot number happens to equal its race number. (b) Territories with a City Center while the colony is exactly one short of the number needed to win (0x414a4b-0x414a72): 0x414a40 asks 0x428d62 for 0x21 (at 0x414a42), the building type, but that routine compares families, and City Centers are family 9. It never finds one.
- **In play**: Computer colonies demolish their own houses in a territory that has just lost its people (and that they keep only because a unit stands there), and even the City Center that would nearly have won them the game.
- **Correction**, in 0x414a20:
  1. At 0x414a2f hand over the race of the player (player record +2).
  2. At 0x414a42 ask for family 9, and keep the City Center from one short of the needed number on, also when the colony has the number already or more: of the two tests at 0x414a4d-0x414a72 only the first stays (count at least the needed number - 1). With the second one a colony that has just reached the number could pull a City Center down in the very turn in which it must hold them.
  3. The sale of the stocks stays, also where no building stood, but it is not noted as a deal (0x426677 is left out for it), so no scandal can come of it. In the original its scandal costs nothing: it strikes the territory itself, where nobody lives, and at severity 1 no other one. With MIS-11 it would move to the territory of the colony with the most colonists, and with MIS-12 its chance would grow with the credits and the later scandals of the colony would become worse. That was not meant by either.
  Everything else stays: a territory with foreign housing only, and a City Center while the colony is two or more short, is still pulled down. That now includes foreign housing whose race number happens to equal the slot number, which the original keeps.
- **Random draws**: the draw at 0x414a89 is not made for a territory that is kept, and can be new for foreign housing that the original kept by mistake. The sale no longer brings a roll for a scandal at the next turn start (0x44860c, second generator), nor the draws that follow a scandal (0x448677, 0x4486bd, 0x4486d4).
- **Goes with**: AI-40 (it sends new colonists to such a territory), MIS-11 and MIS-12 (scandals), ECO-27 (its demolitions give back what the queue of the building holds). Callers: Bob, William, Psusie, and Techademus from Fair Fight on. Rule .351162.
- **Checked**: read in the code by two readers.

### AI-39 A unit without a group is judged by the group of the unit before it

- **Original**: 0x413ee2 gives a mission to every unit of the computer colony that has none, when one fits. It sets the task-force pointer only for a unit that is in one (0x413ef8-0x413f15) and does not clear it for the next, not even when the unit before belongs to another colony. At the end (0x414066-0x41407d) a unit does not get Spy when the pointer is an Attack, Ghosts or Suicide task force that has struck (+0x18 above 0).
- **In play**: A computer's Scout (or another unit that may spy) in foreign land that belongs to no group sometimes gets no Spy mission and stands there in the open, to be seen and attacked.
- **Correction**: in 0x413ee2 set the pointer for every unit: its own task force when +0x36 is not 0, else none. With none the unit gets Spy when it may take it, as now (not in the territory noted as its own destination, 0x414029-0x41403c, which a computer unit normally does not have): in land of its own colony only 1 time in 2 (0x41403e-0x414045), and only when none of the missions that are tried before Spy fits.
- **Random draws**: none changed in 0x413ee2; the draws at 0x413f52 and 0x41403e do not depend on it. The unit that spies now makes the draws of the mission Spy at the end of the turn (second generator, 0x451868, 0x45188e).
- **Goes with**: AI-33, AI-44 (same routine). Rule .357738.
- **Checked**: read in the code by two readers.

### AI-40 Moving colonists is booked at 4 credits and costs 25

- **Original**: 0x414949 sends colonists from the largest territory (300 or more colonists) to small ones that have a finished building of the Housing family (fewer than 100 colonists, when the largest has more than 300; fewer than 500, when it has more than 4,000; 0x414998-0x4149c2), 100 at a time, while the pool of credits left over for the turn (0x4b51c4) holds at least 4 (0x4149c4), and takes 4 for each move (0x414991). The move itself charges 1 credit for 4 colonists, 25 for 100 (0x43f69e-0x43f6fb).
- **In play**: A computer colony moves up to six times as many groups as it has money left for. The difference comes out of the money kept for the upkeep of its units and for the step of its building list that it could not pay this turn. (William the Cool keeps no such money.)
- **Correction**: at 0x4149c4 ask for at least 25, at 0x414991 take 25. Nothing reads the pool after this in the turn. In a turn in which the opening script runs (0x417800 answers 1) the allocator 0x412aa2 does not fill the pool: it holds the credits from before the script spent some (0x413bf1), or what another computer colony left. In that case set the credits of the pool (0x4b51c4) to the credits of the colony (player +0xc) before 0x414949. The upkeep of the units is not taken off first, as the original does not take it off in these turns either (0x413bf1). The moves do not end for good: with fewer than 25 credits left over there is no move this turn, and the next turn has a new pool.
- **Random draws**: none.
- **Goes with**: UI-9 (the same price). Rule .353395.
- **Checked**: read in the code by two readers.

### AI-41 The launch site for warheads follows another rule for slot 0

- **Original**: When no own territory will do and the colony knows a warhead technology (0x41a0e1-0x41a0e7), 0x41a076 looks for an unowned one to settle. For each finished City Center (the first 20 at most, 0x41a195) it marks what can be reached by land from there with 0x1000 << player (0x41a25f-0x41a272), then what lies in range of the target for the best warhead type that the colony knows (0x41a0a9-0x41a0dc) with 0x1000, not shifted (0x41a277-0x41a285). Each search first clears its own mark everywhere. For slot 0 both are the same mark, so the first result is gone and only the range counts. For slots 1 to 6 both conditions hold. Slot 0 is a computer only after a load.
- **In play**: After a load, the computer colony in slot 0 can plan a missile territory on another island, where its settlers cannot walk.
- **Correction**: in the third part of 0x41a076 keep the two results apart. A site must be unowned, reached by the search from the City Center, and have a cost of at most the warhead range in the search from the target. This is asked for one City Center after the other, in the order of the list: among its sites the lowest cost wins, the first of equals, and the first City Center whose site passes the check of the route ends the search (0x41a24f-0x41a395), as now. The same for every slot. The check of the route after it (0x41a2fb-0x41a386) stays, with the correction of item 4.29.
- The question for a free spot at 0x41a1c7 names building type 10 (Nuclear Plant) instead of 31 (Missile Base). Both take one square and have no further conditions, so the answer is the same; ask for 31.
- **Random draws**: none.
- **Goes with**: item 4.29, AI-35. Rule .341202.
- **Checked**: read in the code by two readers.

### AI-42 A weaker unit is disbanded although there is room for the new one

- **Original**: 0x41c995 counts the units of the defenders' list in each territory of the colony by limit group (BAT-8). The four places of every unit queue there are read too, and each unit that is finished and waits for room is counted with the limit groups of the land (infantry, artillery, aircraft, warheads, 0x41c5b7), a ship in a Shipyard as if it were infantry (0x430dea gives 0 for it). Then it sends the surplus over the stack limit to a neighbor with room (of the same kind, land or sea, that is its own, or nobody's and without units that it sees, 0x41c8f5-0x41c92f; units aboard ships are passed over, 0x41c9fe), one try for each unit too many (in a sea next to a Shipyard or Hydroport of War one try for a ship also without a surplus, 0x41ca30-0x41ca5e), always with the first unit of the group in the list (a Sea Transport only with 3 units aboard, 0x41ca87-0x41caa8). A try lowers the count here and raises it there (the neighbors, land or sea and the limit group are those of the territory where the unit began the turn, 0x41c8a0-0x41c8bf, which in a normal turn is the same) without reading the answer of the move 0x412293 (0x41cad6-0x41cb00 at sea, 0x41cbb0-0x41cbda on land). That answer is 0 when no way leads there (0x412324; a warhead must get there in this turn, 0x412336-0x412346), when the way from the territory where the unit began the turn costs more than its type can go (0x422900-0x422912), and when there is no room, no fuel, or no place for a warhead. Then 0x41c6c3 looks at the units that wait in the first place of a queue on land, and disbands a weaker unit for one of them when the count of its group has reached the limit (0x41c772-0x41c779). But the count includes the waiting unit itself, so a count equal to the limit means that there is room for it.
- **In play**: A computer colony disbands an infantry squad for a better one although another squad has just marched away and there was room for both. And a neighbor that a unit could not reach counts as fuller than it is.
- **Correction**: 
  1. At both places change the two counts only when 0x412293 answers 1, and raise that of the territory in which the unit then stands (it can be one on the way, 0x422e74-0x422e89). The number of tries stays as it is: the surplus; without a surplus none, except one for the ships in an ocean marked in 0x4b5208 (0x41ca30-0x41ca5e). Every try takes the first unit in the list that the search accepts (at sea a Sea Transport only with 3 units aboard, 0x41ca87-0x41caa8), but passes over a unit whose try failed before in this territory and limit group; the original takes the same one again.
  2. At 0x41c779 disband only when the count is above the limit, no longer when it is equal.
  3. In 0x41c5b7 leave out ships that wait in a Shipyard or Hydroport (classes 4 and 5): they will not stand on this land.
  4. 0x41c6c3 takes only units of the colony itself (the original does not ask for the owner of the unit, 0x41c7be-0x41c80d). The choice stays: at most one unit per colony and turn, the lowest type of the same class below the waiting unit's type among the colony's territories of the same land group (for a waiting Colonizer any unit of its limit group), and never a Colonizer. When a Colonizer waits and another one stands in any of these territories, nobody is disbanded for it (0x41c7ff-0x41c844).
  Steps 1 and 2 belong together: with step 2 alone, a unit that could not leave would count as gone, and nobody would make room.
  The disbanded unit can stand in another territory of the same land group. Then the place becomes free only when a unit moves over, and another weaker unit can go next turn. The original does the same.
- **Random draws**: none.
- **Goes with**: BAT-8 (the limit groups), AI-43 (a waiting unit still counts as on order), ECO-22 (what the colony gets back for the disbanded unit). Rules .340062, .340478.
- **Checked**: read in the code by two readers.

### AI-43 The computers do not see what they have already ordered

- **Original**: 0x41abde counts the units in the queues of the colony in a table 0x4b5cc2 of 33 rows (continents 0 to 31, row 32 = the whole colony) with 11 classes. All readers use the table with continent and class exchanged (0x41ad56, 0x41ad78, 0x41ad9a, 0x41ae0f, 0x41ae31, 0x41aea6, 0x41aec8, 0x41af3d in the requests 0x41ac65, and 0x41a587 in the orders 0x41a430) and nearly always find 0. For warheads 0x41af5c uses a register left over from an earlier step as the row. And the count begins with the second building record (0x41abfb), while the readers begin with the first.
- **In play**: A computer colony asks War's money again every turn for units that are in the queue already, as long as the building has fewer than 2 units in its queue (0x41ac99), and its City Centers take 100 more colonists for one more Colonizer every turn as long as a settler is wanted. The settlers left over are sent out to found more territories.
- **Correction**:
  1. All readers named above use the word at 0x4b5cc2 + 22 x continent + 2 x class, the same way as the table of needs 0x4b59ec is read.
  2. 0x41af5c compares with row 32 (the whole colony; by row 4.23 of the crash faults in the decisions it gets a place of its own), class 9 (0x4b5f94), whatever came before.
  3. 0x41abde begins with building record 0 (0x521e3e).
  4. 0x41abde counts only buildings that the readers look at too: finished (+0x14 is 0) and of the War minister (+0xe is 1). Otherwise one Colonizer in a City Center where nobody works on it (AI-31, or an old save) would count as on order for good, and War would order no more Colonizers for that continent and that colony row.
- What changes: War's requests for all kinds of units, and the orders of Colonizers. In 0x41a430 only the Colonizer is compared with the count (0x41a57c-0x41a58f); ships are compared with the Shipyard's own queue (Sea Transports 0x41a82d-0x41a891, warships 0x41a911-0x41a92c). Command Corps, Scouts, infantry, artillery, aircraft and warheads are still queued every turn while one is wanted and the money is there. Leave that as it is.
- The colony does not stop: a unit leaves the count when it leaves the queue, and materials that queued units lack are still asked for (0x41b864). A unit built on one continent for a group on another counts in the row where it is built and in row 32, so for such a need orders go on as before. A Colonizer on order counts in both rows too: while one is on order from an earlier turn, a second one that the whole colony wants waits until it has left the queue. When nothing is on order yet, both are ordered in the same turn, because an order does not raise the count.
- **Random draws**: none in these routines. Fewer Colonizers without a group mean fewer draws at 0x41b72a.
- **Goes with**: AI-26 (same routine), AI-42 (units that wait for room), AI-3 and AI-31 (Colonizers that are never finished), AI-25. Rules .317311, .317587.
- **Checked**: read in the code by two readers.

### AI-44 Senator Bob's Scouts never gather for their attack

- **Original**: At the end of Bob's turn, unless an opening script ran in it (0x411684), 0x4166f5 adds up the strength of all his Spy task forces (0x4166b4) and takes the first one whose lead unit stands in another colony's land territory that he sees at level 2 or more and whose strength (+0x640 plus +0x644) is below that sum. Two loops over all Spy task forces follow, but both work on the one that was found: it is moved, tested and counted once for each Spy task force (0x4167cc, 0x4167d6, 0x4167e0; only the destination is written into every one, 0x4167b2-0x4167c9), and it alone is released to No Mission (0x41681a, 0x416824), when the strength counted in this way is enough (0x4167f6) and all its members are there. Later in the same turn 0x413ee2 (called at 0x411790) gives every unit without a mission in foreign land the Spy mission again (when it may take it, 0x414047), a damaged one that has not moved this turn Repair (0x413fa5-0x413fb8), with which it fights alone at the end of the turn, so the attack of all Scouts together never happens.
- **In play**: Bob's Scouts only spy. The attack by all Scouts together, for which the code is there, is never seen.
- **Correction**:
  1. In the first loop use the task force of the loop: set its destination (as now), move it (0x41c4b0), and when all its members are there (0x41d04e) add its strength (0x41d20c).
  2. When the sum reaches the strength of the territory, go through the Spy task forces again and set the members of each one that is completely there to mission 0 with 0x41cf76.
  3. Remember the units released in step 2 until the end of this turn, and let 0x413ee2 pass over them completely (no Spy, no Repair). They then enter the territory openly and fight at the end of the turn.
  4. Groups that are not there yet keep the mission they have. On the next turn their normal action (0x41684e) chooses a new target first, and the gathering is tried again after it.
- The code does not ask whether Bob is at war with the owner of the territory, and that stays: such an attack can also strike a colony he has peace with.
- Correcting the loops alone, without step 3, would be worse than the original: all Scouts would stand in one territory and only spy there.
- **Random draws**: none in these routines. The Scouts released in step 2 make no draws for the mission Spy any more, and their battle makes its own.
- **Goes with**: AI-39 (same routine 0x413ee2), AI-33. Rules .356622, .357738.
- **Checked**: read in the code by two readers.

### AI-45 A computer colony keeps moving colonists to a building that gets no worker

- **Original**: When a building gets no worker (0x428741 answers 0, because no colonist is idle there or the building is full), the minister moves 100 colonists from another territory, under the conditions of AI-21, and asks again. As long as the answer is no, the same loop moves the next 100 (0x417233-0x41723c, 0x41926c-0x419275, 0x419046-0x41904f; for power plants 0x416e25-0x416ea1). It ends only when no territory can send anybody (0x416bb5), or when a move is refused. Each move costs 25 credits, but the minister's own budget is lowered by 25 once at most (0x417260). Before each move the minister asks whether its grant and the pool together hold 25 credits (0x4171ec, 0x419011, 0x419230), and 0x4170ea also whether its argument 5, the credits allowed for moves, is above 0 (0x4171ff). It is 25 where moves are allowed at all, and neither number goes down in the loop. The Farm step 0x41468f moves one group at most in each call (0x4146fe, 0x41472f), but it books that nowhere.
- **In play**: A computer colony with an unhappy territory pours its people into it, hundreds in one turn, and pays for every group.
- **Correction**: When a group of 100 brought no worker, no more colonists are moved to that building in this staffing step, and the minister goes on with the next building (Farms and power plants: set the tried mark +0x12, as at 0x41909b and 0x416e57). This holds for each building by itself: other buildings of the same unhappy territory can still draw one group each in the same step (that is accepted; the original draws group after group for the first of them). The tests for the credits stay. Because argument 5 is 25 at most, 0x4170ea so moves one group in each call, with or without a worker. Labor's Farms and the power plants go on with further groups as long as each one brings a worker, as now; Labor's last stage still moves one group only (0x419265). Every move is booked at once, with or without a worker: 25 less of the credits allowed for moves (argument 5 of 0x4170ea) and 25 less of the minister's grant (+0xe); what the grant does not hold comes out of the pool 0x4b51c4, as in 0x4124cc. The Farm step of the building lists (0x41468f, move at 0x41471f) works for no minister, and in the original it books nothing in the pool. In the remake every move there takes 25 out of the pool 0x4b51c4, but not below 0 (a pool that is below 0 already, 0x411725, stays as it is). (Only in the call 0x411f74 of Techademus, which comes before the pool is filled, nothing is booked; the allocator reads the credits after it.) The step that staffs the power plants (0x416c7c) works for no minister either and has no grant: the allocator reads the credits (0x412abd) again after it, before it fills the pool. Build it after AI-21, whose step 1 already ends the case of the full building.
- **Random draws**: none.
- **Goes with**: AI-21, AI-5, AI-52 (the power plants). Rule .299937.
- **Checked**: read in the code by two readers. How often it happens in play is not known.

### AI-46 Computer colonies place an Art Complex like a power plant

- **Original**: The square for a new building is chosen by its family (0x412f75; family = building table, 0x4979ab). The Art Complex is in the family of the power plants (3), so it gets the square with the best score for energy (the energy squared, less half the squares of the other yields, 0x413194-0x4131c4), plus 100 for each research building in the territory. The purpose of its site is energy too (0x4183cc, table 0x4769d0), so when the best site yields less than 15 (0x41385a; below 20 it first waits 3 turns, 0x4136ed-0x413707; land without a free square counts as a site too, AI-17), the Expand task force looks for new land with energy (0x4137c9, 0x41bc04).
- **In play**: The Art Complex of a computer colony takes the square on which the next power plant would have given the most.
- **Correction**: Treat the Art Complex as a building that needs no resource. (1) In 0x412f75 its squares are scored like those of Housing. (2) In 0x4183cc its purpose is the same as that of a Factory (11, no resource), so the request to the Expand task force is for housing (AI-16). (3) In 0x413583 the test for a site value below 20 (0x4136ed-0x413707) leaves out the Art Complex (type 22), because the value of its site is now always 0 (AI-18). It is built at once when there is room. The count of power plants that raises the score of a research building (+0x5e0, 0x4131f5) goes on counting the Art Complex too.
- **Random draws**: none by itself; the places of buildings change.
- **Goes with**: AI-20 and BAT-37 (the same family). AI-16 (what the Expand task force looks for). Rules .312915, .307060.
- **Checked**: read in the code by two readers.

### AI-47 Computers that should not research still learn technologies in their opening

- **Original**: The setting "AI doesn't research techs" (flag 0x20 of 0x47fb5c, also part of Hog Tied) is tested in play at two places only: the Tech minister's orders (0x419edc) and the wish for a research building (0x4199e7). Every computer colony runs an opening script in its first turns. Six of the 13 scripts (never one of a ChCh-t or Cyth colony, and not Senator Bob's own) start one or two technologies (operation 6, 0x417b0a-0x417b10), and these steps do not ask for the flag.
- **In play**: On Hog Tied some computer colonies learn, for example, Synthetic Fertilizer or Nuclear Fusion in their first turns, although the box says that the computers do not research.
- **Correction**: At 0x417b0a: when the flag 0x20 is set, operation 6 does nothing, and the script goes on with its next step (0x417c0d). The script's other steps stay, the University included. A later step can need the technology that was left out. In three scripts (0x475aa4, 0x475f90, 0x47638c) the last building ordered needs it and is then refused (0x443810). In two others (0x475bf4, 0x4760c8) a step gives the whole production of the Nuclear Plant to its upgrade, for which there is then no bar (0x4179f6-0x417a08). The script ends at that step, as after every step that fails.
- **Random draws**: none by itself; the later draws of these colonies can differ.
- **Goes with**: AI-11 (the other settings of the same box). Rules .296851, .83558.
- **Checked**: read in the code by two readers.

### AI-48 Missile groups look for targets with the range of the smallest missile

- **Original**: The Pummel task force marks the territories that lie in range of its last member before it chooses a target (0x41e743-0x41e77b). For the range it always reads the table value of the first warhead type (0x4986d0, 3 territories; 1 more with Neutrionic Fuel), whatever type the member is (it can also be an aircraft). The other two types have 4 (0x4986e8) and 5 (0x498700).
- **In play**: Computer colonies with long-range missiles mostly overlook cities that lie 4 or 5 territories away (with Neutrionic Fuel only those 5 away). Only after a nearer target has been tested can the search find some of them, because the test changes the marks (AI-35).
- **Correction**: at 0x41e743 take the range from the unit whose place the search starts from (the last member, 0x41e774): for a warhead the value in its table row, 0x498550 + 24 x its type, for an aircraft its move points from the function of BAT-42 (the same table value, 1 more with Transporters). The 1 more for Neutrionic Fuel stays as it is, although the test of the reach does not know it (0x41e231-0x41e240): a territory that lies 1 beyond the range is looked at, makes its draw and is refused. The test that every member can reach the target (0x41e24f) stays and decides.
- **Random draws**: one more draw (number mod 10, 0x41e7fc) for each further territory in range that has colonists and passes the conditions before it.
- **Goes with**: AI-35 (the same search; build both together), AI-41 (the launch site), BAT-42 (the move points of an aircraft). Rule .329598.
- **Checked**: read in the code by two readers. Not seen in play.

### AI-49 William the Cool miscounts a very large region

- **Original**: The colonists of each region are added up in 16 bits (0x41fa26-0x41fa2a). William queues Colonizers for a region only while he has no Expand task force and when the region borders on unowned land, has a City Center and on average at least 300 colonists for each of its territories (0x41188d-0x4118cc, AI-3), and reads the sum with a sign (0x4118ba). From 32,768 to 65,535 it is negative and the test fails; from 65,536 up it is too low by 65,536 or, from 98,304 up, by 131,072 (negative again), and so on, and the test fails or passes by chance.
- **In play**: This needs a region of seven or more full territories (5,000 each). William then queues no extra Colonizers for his largest land in the turns in which he makes this step (one in eight on average once his opening script is done, 0x411a26-0x411a2d); he makes only those that his ministers ask for. When another region of his passes the test, he queues one in each of his City Centers that has an empty queue and more than 300 colonists and can pay, wherever it is (0x4118ce-0x41191c).
- **Correction**: keep the sum of the colonists of a region as a whole number of at least 32 bits (region record +0x32). Nothing else in the game reads it, only a line of the debug text (0x4208c5).
- **Random draws**: none by itself; what follows from the further Colonizers changes.
- **Goes with**: ECO-3 (amounts cut to 16 bits). Rule .361019.
- **Checked**: read in the code by two readers. Not seen in play.

### AI-50 A fleet hunts its earlier enemy for one more turn

- **Original**: The task force that guards the colony's own seas (OwnSeas, 0x41eaf4) puts its enemy aside at the start (0x41eb00), then chooses it again (0x41eb0d), and gives the number put aside to the search for a target (0x41eb83). A new fleet has no enemy yet, so it looks for no ship in its first turn. (The enemy is chosen before the test for a member, 0x41eb0d, 0x41eb34, so a fleet that gets its first member later has one by then.)
- **In play**: As long as the enemy of this fleet is not a colony it is at war with, it is chosen anew every turn (0x41e2d0-0x41e2fb), for example when the colony is at war with nobody. When the choice changes, the fleet hunts for one more turn the ships of the colony chosen before, and may attack them. After a real war this does not happen: peace ends the task force itself (0x4143c0).
- **Correction**: read the enemy (+0x8) after the call at 0x41eb0d. With no enemy (-1) the search finds no ship, as now.
- **Random draws**: the draw for a target (0x41eac5) is made for a transport of the new enemy instead of the earlier one, so it can come or fall away in that turn, and with it the draws whether the fleet attacks or escorts (0x41ecbc, 0x41eccb, 0x41ed4a); for a new fleet it can come one turn earlier.
- **Goes with**: AI-6 (the same choice of an enemy). Rule .336404.
- **Checked**: read in the code by two readers. Not seen in play.

### AI-51 A unit that waits for materials ends the opening script

- **Original**: Step kind 3 of an opening script queues a unit (0x417a66). The script goes on only when the answer of the queue order is exactly 0 (0x417a95). The answer also holds bits for materials that are still missing; then the unit stands in the queue and waits for them, but the script is ended for good (0x4b56fc = 0, 0x417a9d). It ends in the same way when the colony has no finished building of the type (0x417a66-0x417aab); that stays. Only one script has such a step (0x475e10, a Laser Cannon in the Factory). It is drawn 3 times in 12 by the ChCh-t and 1 time in 12 by the Humans, Tarth, Maug, Re'Lu and Uva Mosk. (Senator Bob draws among the scripts of his race only half the time, 0x4115f8-0x4115ff.)
- **In play**: Hardly visible. Such a computer colony leaves out the rest of its opening: more workers for the Factory, all of the Factory's work on units, lower taxes, and a mine for iron. From then on its ministers decide.
- **Correction**: at 0x417a95 use the test of AI-26: the unit is queued when the answer is not -1 and has none of the bits 0xf001. Then go on with the script; otherwise end it, as now. The similar test in the building lists (0x41616d) can stay: there a unit that waits for materials only ends the list for this turn, its price is set aside all the same (0x415de6), and next turn it counts as on order.
- **Random draws**: none by itself. The script then runs some turns longer, and while it runs the ministers and their draws are left out (0x417800 answers 1).
- **Goes with**: AI-26 (the same test), AI-12 (when a script runs at all). Rules .366860, .373002.
- **Checked**: read in the code by two readers. Not seen in play.

### AI-52 One power plant without people stops the staffing of all others

- **Original**: 0x416c7c staffs the power plants, always the one with the highest output first. When that one has no idle worker beside it, the routine looks for a territory that can send 100 colonists (0x416bb5). When there is none, it sets a mark (0x416e65) that ends the whole step (0x416df6). When a territory was found and only the move failed, the plant is just marked as tried (+0x12, 0x416e57), and the next one follows.
- **In play**: Buildings of a computer colony run short of energy while power plants with idle people beside them stand empty. The last staffing of the turn (0x416b34) hands out the workers that are left, so the plants may still be filled at the end of the turn, but the ministers have already planned with too little energy.
- **Correction**: at 0x416e65 do the same as at 0x416e57: set the plant's mark +0x12 to 1 and go on at 0x416d19 with the next best plant. The step still ends, because every pass that brings nobody marks one plant, and the marks are cleared only at its start.
- **Random draws**: none.
- **Goes with**: AI-20, AI-21 (step 3) and AI-45 (the same step). Rules .315443, .299937.
- **Checked**: read in the code by two readers. How often it happens in play is not known.

### AI-53 The minister that waits for energy is forgotten

- **Original**: 0x412795 shares out the energy that is left over, once a turn for each computer colony whose opening script is over (0x412db4). It begins only when energy is left over (0x4127ab) and a minister with a weight above 1 lacks some (0x4127de-0x4127f7). When it does not cover the whole need of the minister that won, the sharing ends and the number of this minister is noted (0x4b53bc, 0x41292c), and the routine is written so that a noted minister is served first (0x4127b7, 0x41281a). But the note is set to -1 at every start (0x4127a1), and there is only one for all colonies.
- **In play**: Not visible. The minister keeps its place through its counter (0x4b5368), so it mostly wins again the next turn, unless one with a larger weight overtakes it.
- **Correction**: one note for each colony. Do not clear it at the start, also not when no energy is left over. When it names a minister, look first whether this one still needs energy (+0x24 plus +0x3e below +0x3c, as at 0x4127e7): if so, it is the winner of the first round, and no counter is raised for this round (0x412823); if not, clear the note and begin as usual. When its need is covered, clear the note, as at 0x41291d; when it does not fit again, the note stays and the sharing ends for this turn. So as long as the energy left over does not cover the need of the minister that is noted, no other minister gets any; that is what the note is for. Everything else stays (the winner's counter falls by 100 when its need was covered, 0x4128ff). The setup of a computer colony, which clears the note too (0x41213b), clears only the one of its own colony, and after a load of the remake's own save it does not run any more for a colony that was a computer already (AI-12). The note is saved with the game; in a new game and after a save of the original it is -1.
- **Random draws**: none.
- **Goes with**: SET-22 (the counters 0x4b5368 are saved too), row Saved games. Replaces a row of the table Looked at and left as they are. Rule .307607.
- **Checked**: read in the code by two readers.

### AI-54 Computer colonies carry the plague from their largest territory into others

- **Original**: 0x414949, which every computer colony runs once a turn (0x41178a, 0x411a86, 0x411c76, 0x411e7f, 0x41207a), looks for its territory with the most colonists (300 or more, 0x41495a-0x414978) and sends 100 at a time to its small ones (the conditions stand in AI-40). It does not ask whether the plague is in that territory (mark 0x20 at +0x1c). The search for colonists for a building does ask and passes over such a territory (0x416be9). A move out of a territory with the plague starts one in the target (0x43f72c-0x43f749).
- **In play**: The plague breaks out in the largest town of a computer colony. It sends groups of 100 to its small towns, and next turn a quarter of the people die there too.
- **Correction**: In the search 0x41495a-0x414978 pass over a territory whose mark 0x20 is set, as 0x416be9 does. The largest of the others sends the colonists, when it has 300 or more; the other conditions stay. A target with the plague still gets colonists, as now; no other step asks for that either.
- **Random draws**: none by itself. The plagues that are not brought along no longer run, and so the later game differs.
- **Goes with**: AI-40 (the same routine: price and credits), MIS-28 (how a plague is passed on), SET-12 (a mark without a plague). Rules .353395, .190828.
- **Checked**: read in the code by two readers.

### AI-55 The Commerce minister counts only raw iron when it looks whether metal runs short

- **Original**: Every price in metal is asked for as iron (resource 4). 0x418055 works out what there will be of each resource: the stock (0x418090-0x4180a2, added at 0x418190-0x4181a4) and the output that the bars of Commerce's own buildings can give, for metal twice (0x418141-0x418147; most others count four times, 0x418150, energy once). For the outputs iron, endurium, steel and triidium all go into the number for iron, one for one (table 0x476958). For the stock only the raw iron does; steel, endurium and triidium stand in places of their own that nobody asks for. When this number is below what is asked for (0x41834b-0x41835c), a Surface Mine is ordered (0x4769a0, 0x4183cc). The other places count steel and endurium 5 times and triidium 10 times: the credits and materials given out in the same turn (0x412b52-0x412b6d), Commerce's own test for the staffing (0x4187cc-0x4187e7) and the payment, which takes triidium, endurium and steel before iron (0x47ff78, 0x47ff88).
- **In play**: A computer colony has 40 iron and 200 endurium in stock, and its ministers ask for 250 metal. It can pay everything, because its metal is worth 1,040. But its Commerce minister sees 40 iron and what its mines will give, and orders a Surface Mine, again and again, until the possible output of its mines covers the number.
- **Correction**: in 0x418055 count the metal by its value, as the payment does, in the number for iron only: for the stock iron + 5 x steel + 5 x endurium + 10 x triidium; for the bars twice the output of iron, as now, and twice the output of endurium times 5, of steel times 4 (each uses up one iron) and of triidium times 5 (each uses up one endurium). The bars are read from the building table (0x429db8), which also names bars that the colony cannot use yet; so count a bar only when the colony knows its technology, as the building itself does (0x429b8d-0x429bc7): endurium needs Endurium Mining (0x498e3c), steel Metallurgy (0x498c84), triidium Triidium Processing (0x498f2c). Without this test a mine of a colony that knows none of them would count 5 times its possible endurium, and too few mines would be ordered. The bars of the other resources are counted as now. The table of the stocks by themselves (0x4b57d4) stays as it is, because the shares of the bars go by it (0x41844c).
- **Random draws**: none.
- **Goes with**: AI-8 (the output of buildings under construction in the same forecast), AI-32 (the metal in War's Factories). Rules .306077, .314246.
- **Checked**: read in the code by two readers.

## Economy, colonists and buildings

### ECO-1 A known technology is learned again, and "Nothing" can be learned

- **Original**: The research step (0x44df27, step L-14) adds the points of the turn to the chosen technology (0x44df48) and never asks whether the colony knows it already. The progress is never lowered, so the cost is reached again every turn, also with 0 points: message 46 is posted and the technology is learned again (0x44dfb3). With nothing chosen the points, when there are any (0x44df4d-0x44df55), go to record 0 ("Nothing", cost 0): message 47 is posted while a technology is open (0x44df8d), and record 0 is marked as known (0x44de3b). The automatic choice at the start of the turn (0x442b65; it runs only for the person at each machine, never for a computer colony, which chooses in its own turn) reads just that mark (0x442b93): with nothing chosen it picks a technology only when record 0 is known.
- **In play**: Hardly visible. It happens to computer colonies that have nothing left to choose, or that make no new choice while their opening script runs or, with Hog Tied, after it (0x419edc), or whose Gov. minister starts Electronics once more (AI-22). A player sees it only after buying from the Skirineen the very technology that is being researched, leaving the choice as it is, and reaching its cost in the same turn: it is then reported as just developed. (A technology that was stolen, found or brought by defectors comes after the research step, and the start of the next turn makes a new choice, 0x442b65.)
- **Correction**: In 0x44df27, with t = the chosen technology:
  1. t is not 0 and the colony knows it: do nothing. No progress, no message 46, no learning. The points of the turn are lost, as now.
  2. t is not 0 and not known: as now (add the points; when the progress reaches the cost, message 46 and learn it).
  3. t = 0 and 0 points: nothing. t = 0 and points: post message 47 if 0x44ddb9 finds a technology, as now, and set a mark of this colony, "has made points without a choice". Store no points and do not learn technology 0.
  4. In 0x442b65 test this mark where the original tests the known mark of record 0. The rest stays: the choice is made only for colonies played by people, with nothing chosen the colony needs a lab (ECO-12; when the chosen technology is known already, it needs none), and the pick is 0x44ddb9. The mark is never cleared during a game (the original never clears it either), it is saved with the game (when a network load gives the colonies other slots, it goes with its colony, as the marks of SET-17), and a new game starts without it. In a save of the original the known bit of technology 0 (0x498be4) is this mark: take it from there and then clear the bit.
  5. The cheat code that completes the research (0x444853) learns nothing when nothing is chosen; it only stores the new pick.
  6. The chosen technology itself is not cleared when it is learned: message 46 opens the research box only while the choice is still the technology it names (0x436b19) and another one is left to research (0x436b25-0x436b34).
- **Random draws**: none (0x44ddb9 and 0x44de3b draw nothing).
- **Goes with**: ECO-3 (width of the points), ECO-12 (own labs only), MIS-3 (technology 0 in thefts and defections; with both, technology 0 is known to nobody).
- **Checked**: read in the code by two readers.

### ECO-2 A farm or mine that shrinks in its upgrade produces twice

- **Original**: The production pass (0x42a312) goes over the squares 0 to 35 and reads the building of each square at that moment (0x42a35e). When the Upgrade bar finishes a building of 2 x 2 squares whose next type has one square, the building is placed again on the best of its four squares (0x42a53f-0x42a595; order: its own square, right, above, above right). If that is the square to the right, the pass meets the building a second time and adds a second output, now with the figures of the new type. Only Hydroponic Farm to Food Replicator and Surface Mine to Mantle Drill can move. The second output comes only when the building has no more workers than the new type may have (4), because more workers than the limit give 0 in the table 0x4977ac.
- **In play**: In the turn of such an upgrade, a farm or mine with at most 4 workers and a share left for food or metal gives the output of the old building and that of the new one.
- **Correction**: At the start of each production pass make a list of the territory's buildings in the order of their squares (0 to 35) and handle every building of the list once, wherever it stands by then. In the pass that finishes the upgrade the building produces with the figures of its old type, because the outputs are worked out before the type changes (0x42a3a0). The second pass (steel and triidium) makes its own list; a Factory upgraded in the first pass makes them there with the figures of its new type, as in the original. All else stays: message 58, next type, upgrade progress 0, share of the Upgrade bar 0, new square, roads.
- **Random draws**: none. The art draw of an Art Complex (0x42a490) is not touched.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### ECO-3 Large amounts are cut to 16 bits

- **Original**: The research points of a colony are summed in a 16-bit number (0x42a83a, 0x43f550), read with a sign (0x4405f3) and added to a 16-bit progress (0x44df48). Above 32,767 they become negative. The commands between machines carry amounts in 16 bits: resources moved by hand (0x445f4e), sales between colonies (0x44600a; the offer is read in the same way, 0x45551f), and purchases from and sales to the Skirineen (0x44621e; these with a sign, so the amount goes wrong from 32,768 on, the others from 65,536 on). The machine of the player books the full amount, the others the cut one.
- **In play**: Research of a very large colony goes backwards. That needs about 7 territories full of Collective Tech Labs with Fast Production, or about 13 without, for the Maug, about 13 and 26 for the ChCh-t, and about 10 and 20 for the other races. In a network game a very large shipment differs between the machines.
- **Correction**: Keep, add and send every amount as a whole number of at least 32 bits with sign: research points and progress, resources, credits, amounts in commands, and the production sums of 0x42a312 (0x42a40d-0x42a797, 0x42a7dc-0x42a825, the research points 0x42a836-0x42a83a, 0x42a843, 0x42a8d4-0x42a8fc) with the trade, culture and research that a territory notes for the turn (+0x2a, +0x2c, +0x2e, 0x42a905-0x42a922). Cut nothing to 16 bits. The roundings, the stock limit of 10,000 (0x440456), the housing limits and the order of the steps stay as they are. Unit numbers and marks are not amounts and are not meant.
  The other cases named in the rules practically never happen in play: a theft from a stock of 43,691 or more (all stocks are cut to 10,000 at 0x4433b7, just before the missions that steal) and a territory's production above 32,767.
- **Random draws**: none.
- **Goes with**: ECO-1. It replaces the row "Large amounts wrap at 16 bits" (4.25) of the faults the remake copies.
- **Checked**: read in the code by two readers.

### ECO-4 After a demolition the old roads stay

- **Original**: Demolish (0x428caa) removes the building first, which clears its record (0x428c4a, 0x428ba0). Then it reads the number of the territory from that record (0x428d43), gets 0, and rebuilds the roads of record 0, which is not on the map.
- **In play**: The road to a demolished building stays until something else is started, or an upgrade is finished, in that territory (0x429427, 0x429534, 0x42a5da). A battle there sees it too, because roads make movement in the battle field cheaper for ground units (0x42dda5-0x42de07), and a target on a road is hit with 25 points more (0x42ea30).
- **Correction**: At 0x428d43-0x428d54 rebuild the roads (0x448edc) of the territory that was given to the routine, after the workers have been assigned again (0x4281d3), as now. 0x448edc clears all road links of the 36 squares and lays them again from the first Housing-family building; without one no roads remain. This holds for every caller: the player's order (0x4458b4, 0x445874), a colony that leaves (0x441e5c) and an eliminated colony (0x45320a). Buildings destroyed in battle go another way (0x42d129, 0x42d1ef) and do not rebuild roads; that stays.
- **Random draws**: none in the demolition. A later battle in that territory can go differently from the original's, because its road cells differ.
- **Goes with**: ECO-27 (the same order). It replaces the row on demolition (4.25) of the faults the remake copies.
- **Checked**: read in the code by two readers.

### ECO-5 An order ships in the whole amount, not the missing part

- **Original**: The payment (0x443935) works out "owed less stock" only to see whether something is missing (0x4439c2-0x4439cb). Then it asks the shipping for the whole amount owed (0x4439cf). With metal it is the same: 0x443a4d hands over the whole value owed. The territory keeps the stock it had and the colony pays the fee for units it did not need. This happens whenever a part, but not all, of a material is in stock: when a building or unit is ordered (0x443b35) and at the end of the turn for sites and queued units that wait (0x42a10a, 0x42a1dc).
- **In play**: A building needs 50 wood, 40 are in stock, a unit costs 2 credits to ship. The box shows a fee of 20, but 100 are taken, and 40 wood stay in the territory.
- **Correction**: This is the full description of a shipment. ECO-6 to ECO-10 name the step they change.
  Words: T = the territory that receives, C = its colony, S = a supplier. Materials are numbered 1 food, 2 energy, 3 wood, 4 iron, 5 steel, 6 endurium, 7 triidium, 8 electronics, 9 anti-matter, 10 art. In a price, number 4 means metal of any kind by value: iron 1, steel 5, endurium 5, triidium 10.
  A. Price per unit from S to T (0x443e2a, 0x443e91, not changed). Route only over own land 2 credits, or 1 with Hoverway; route that needs neutral land 3; route that crosses ocean 4. Add row 47 of the race table (Humans -1), never below 0. With Transporters always 0. Without such a route S cannot supply T.
  B. Collect n units of one material for T (0x4440a0). It is run either "real" or "count only". It gives back how many units came and the fee.
     1. Begin with the supplier T used last (+0x6c8), but only if it belongs to C now and has a route to T now; work out its price new (ECO-7). Otherwise begin without a supplier.
     2. Repeat while n is above 0:
        a. If there is no supplier, or it has nothing to spare of this material, or (real only) its price per unit is above the treasury: search one (0x443f96). Go through the territories in map order from number 1, leave out T, and take the first that belongs to C, has something to spare, has a route, and (real only) whose price per unit the treasury covers. A price of 0 is always covered. If there is none, stop.
        b. Amount = the smallest of: n; what S can spare; 10,000 less the stock of T; and (real only, price above 0) treasury / price, rounded down. At price 0 the treasury does not limit it (ECO-8). If the amount is 0 or less, stop.
        c. Real: take the amount from S, add it to T, take amount x price from the treasury, write it into the report (ECO-10). Count only: add amount x price to the fee and note the amount as promised by S, so that it is not counted twice.
        d. n = n - amount.
     3. Real: S stays the supplier T used last. Count only: work on copies; at the end nothing in the game has changed.
     "Can spare" = stock less wanted level less what is promised. The wanted levels are 0 for everything during a payment, which clears them first (0x44394d). In the automatic shipping they are the food and energy needs.
  C. Gather and pay the materials of a price (0x443935), for the materials 1 to 10 in this order:
     - Not metal: owed = price - received so far. If owed is above the stock of T, collect (owed - stock). Then pay the smaller of owed and stock.
     - Metal (at number 4): owed = metal price - value received so far. Missing = owed - value of all metal in T. For triidium, endurium, steel, iron in this order, while missing is above 0: n = missing / value of the metal, rounded up; collect n; missing = missing - value x units that really came. (The original takes off the smaller of n and the stock, 0x443912, which would count metal that was there before; do not keep that.) Then pay as in ECO-9.
     - What is still owed is marked as short, as now (0x443a1f, 0x443abf).
  D. An order (0x443aec) is refused without the technology or with fewer credits than the price. Otherwise first the price in credits is taken, then C is run, so the fees come out of what is left of the treasury. At the end of the turn all sites (0x42a07a) and after them all queued units (0x42a13c) run C alone, both in the order of the building numbers, only in buildings that are switched on (0x42a0ab, 0x42a171), units only in one that has all its own materials (0x42a167).
  E. The fee shown in the boxes: ECO-6.
  F. The automatic shipping of food and energy (0x44427c) and the production of steel and triidium (0x42a85f-0x42a89c) use B too. They already ask only for the missing part and stay as they are. The automatic shipping (0x44427c) also forgets the suppliers of all territories before each material (0x44428a, 0x443f61) and gives each territory at most 10 units in a round (0x4442bc-0x4442df). A new round follows as long as at least one territory got all that it asked for in the last one (0x4442dc-0x444301). All of that stays too.
- **Random draws**: none.
- **Goes with**: ECO-6, ECO-7, ECO-8, ECO-9, ECO-10: build them together.
- **Checked**: read in the code by two readers. A model of the original steps and of the steps above was run with 200,000 random cases: whenever the credits cover price and shown fee, the fee charged is the fee shown, everything available is gathered, and with ample credits no order costs more than in the original.

### ECO-6 The price in the boxes contains the wrong shipping fee

- **Original**: Select Building (0x45bdb7-0x45bdee) and Build Unit (0x447862-0x44788f) show one number: price + estimated shipping fee. The estimate (0x444316) differs from the payment in these points: it counts the missing part while the payment ships the whole amount (ECO-5); it compares the metal price with the iron in stock alone and asks for iron alone (0x444334), while the payment counts all four metals and ships triidium first; it tests every material against the whole treasury, although the price is taken first; and when one material cannot be brought in full it gives -1 (0x44435c), so no fee at all is shown, although the payment ships and charges what there is. It also leaves a wrong price beside the supplier T used last (+0x6cc).
- **In play**: A building needs 50 metal and 10 steel and no iron are in stock, which is enough. The box adds a fee for 50 iron (when other territories can send them), but nothing is shipped or charged.
- **Correction**: The estimate runs step C of ECO-5 "count only", for all materials 1 to 10 in order, on copies of the stocks and of the supplier used last, and without a limit by the treasury. The supplier is carried from one material to the next, as in the payment. The result is the sum of the fees for everything the colony can bring to T now, also when a part is missing everywhere; -1 is not used any more. Nothing in the game changes, the supplier of T and its price included.
  Both boxes show price + this fee. Colors of the number: red when the credits are below the price (the order is refused), yellow when they cover the price but not price + fee, else normal. With enough credits the order takes exactly the number shown. When it is yellow, the order is accepted, only as much is shipped as the rest of the credits pays for, and the rest is tried again at the end of every turn in which the building is switched on (0x42a0ab, 0x42a171).
  Do not limit the estimate by the treasury: the yellow case could then never appear.
- **Random draws**: none.
- **Goes with**: ECO-5, ECO-7, ECO-8, ECO-9; UI-26 and UI-27 (colors of the same number).
- **Checked**: read in the code by two readers. Shown and charged fee compared in the model run of ECO-5: equal in every case in which the credits cover both.

### ECO-7 Materials are taken out of a conquered territory

- **Original**: Each territory keeps the supplier it used last (+0x6c8) with its price (+0x6cc). A shipment takes that supplier again as long as it has something to spare (0x4440e7-0x444107) and its old price is not above the treasury (0x444118-0x44412f), without asking who owns it, whether a route still exists or what the price is now. Only the search for a new supplier tests the owner (0x443fc5). Nothing clears the supplier when a territory changes hands; only the automatic shipping at the end of the turn clears all of them (0x443f61, once before each material), and the later steps of that turn set them again before the battles.
- **In play**: The enemy conquers your territory B. An order in A can still take wood out of B, out of the enemy's stock, at the old price. The other way round, an order of the enemy in B can take it out of your A.
- **Correction**: Step B.1 of ECO-5: at the start of every collection (0x4440a0) the supplier used last counts only if its owner is the owner of T and a route of the first three kinds exists at this moment (0x443e2a gives 0, 1 or 2). Its price is worked out new (0x443e91) and written to +0x6cc. Otherwise search a supplier (0x443f96). Within one collection go on as now. The estimate follows the same rule on its copy.
- **Random draws**: none.
- **Goes with**: ECO-5, ECO-6.
- **Checked**: read in the code by two readers.

### ECO-8 Free shipping does not work without credits

- **Original**: When the price per unit is 0, the amount of a batch is cut to the number of credits in the treasury (0x444199-0x4441ab); the branch only avoids a division by 0. With 0 credits every batch is 0 and nothing moves. With 1 credit or more everything moves, only in more batches. Shipping is free with Transporters, and for a colony with the race advantage of the Humans (row 47 of the race table) and Hoverway over its own land.
- **In play**: A colony with Transporters pays the price of a building with its last credits. None of the materials come from its other territories, although shipping costs nothing. The automatic shipping of food and energy at the end of the turn is hit only when taxes and trade, which come in before it, leave the colony without a credit, when units that a circular queue orders again have taken the last ones (0x429a41), or when paid shipments earlier in the same step have (0x44421c; Hoverway is free only over own land).
- **Correction**: Step B.2 of ECO-5: at price 0 the treasury does not limit the amount, and a price of 0 always counts as covered (0x444055, 0x44412c). The limits "what the supplier can spare" and "10,000 in stock" stay. A batch of 0 still ends the collection (0x4441ed), so nothing repeats without end.
- **Random draws**: none.
- **Goes with**: ECO-5 (the price is taken before the materials are shipped, step D).
- **Checked**: read in the code by two readers. Both cases (0 and 5 credits) run in the model of ECO-5.

### ECO-9 Triidium is used up for a small rest

- **Original**: Metal is paid unit by unit: triidium, endurium, steel, iron. When less is owed than a unit is worth and the cheaper metals cover it, the code means to leave the dear metal alone (0x443a87-0x443a8d) and works out what the cheaper ones are worth (0x443aa2). But it goes on with the same metal, takes its value off again and again, and takes the unit in the end.
- **In play**: 3 metal are owed, 1 triidium (worth 10) and 5 iron are in stock. The triidium is gone and the 5 iron are still there.
- **Correction**: Paying metal in step C of ECO-5 (0x443a56-0x443abf). For triidium (10), endurium (5), steel (5), iron (1) in this order, repeat while something is owed and T has a unit of this metal:
  1. Owed is at least the value of a unit: take one unit, owed = owed - value.
  2. Else, if the metals that come after it in this order are together worth at least what is owed (their stock in T x value): leave this metal and go on with the next one.
  3. Else take one unit; the part that is too much is lost, as now.
  In the code: after 0x443aa2 go to 0x443ab6 instead of 0x443aa4. The order stays: dear metal still pays first as long as a whole unit is owed. The rounding up when metal is shipped in (step C) stays too, because the fee goes by units.
- **Random draws**: none.
- **Goes with**: ECO-5.
- **Checked**: read in the code by two readers. In the model run of ECO-5 the new steps always paid in full when the stock was worth enough, and never overpaid more than the original.

### ECO-10 The shipping report is full after 100 lines

- **Original**: All colonies share one list of 100 shipments (0x5720ec, test at 0x4434b9). A shipment with the same source, destination and material as a line is added to that line. When the list is full, every further shipment of any colony that cannot be added to a line gives the player at the machine message 97, "No Slots to record Shipments" (0x4434f7; like every message only when its kind is not switched off in Message Viewing Options and the log has room, MIS-15), and the shipment is missing from the report.
- **In play**: In a late game with many territories some of your own shipments are not reported, and a note meant for the programmers appears instead.
- **Correction**: Every colony has its own list without a limit. A line holds source, destination, material, units and fee; shipments with the same first three are added together, as now. At the start of the turn (0x443536, called at 0x443207) every line becomes one message 48 to its colony, in the order in which the lines were made. A line belongs to the colony that owned the destination when the shipment was made. (The original sends it to whoever owns the destination at the start of the next turn, 0x4435ab, so a conqueror reads about the shipments of the beaten colony.) Message 97 is never posted. The lists are emptied at the start of the economy step (0x4404c9), as now, so the report covers the shipments of the turn's end. Shipments paid with an order of the player's turn are not in it, as in the original; their fee stands in the box (ECO-6).
- **Random draws**: none.
- **Goes with**: ECO-5, SET-22 (the lists are empty in a new game), MIS-16 (the message log has no limit, so no line is lost there).
- **Checked**: read in the code by two readers.

### ECO-11 The square root of 2 is 2

- **Original**: The routine for the whole square root (0x43f2bc) stops at once when its try reaches the number itself, so for 2 it gives 2. All other numbers are right. It is used for the tax (0x43f607), for the strength the computer players see in the colonists of a territory (0x4205b5: happy icons x strength of a Militia x root of the icons) and for a price from a unit's strength (0x427a53).
- **In play**: A territory with 2 colonists pays 2 credits instead of 1 at the tax level Moderate (100%), before a City Center (0x43f635-0x43f642) or Fast Production (0x43f644) doubles it; with the lower taxes of the ChCh-t, Cyth and Uva Mosk 1 instead of 0. More often it shows with the computer players: a territory with 2 happy colonist icons (200 colonists) that they see at level 3 or more (0x420588) counts for them as strong as 4 Militia instead of 2.
- **Correction**: 0x43f2bc gives the largest whole r with r x r not above n: 0 for 0, 1 for 1 to 3, 2 for 4 to 8, and so on. For a negative number the same with a minus sign, as now. All three users take it.
- **Random draws**: none in the routine. Computer players can decide differently where a territory has 2 happy icons.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### ECO-12 A rival's lab counts as yours

- **Original**: At the start of a turn the game chooses a technology by itself for a colony played by a person (never for a computer colony, ECO-1) in two cases: when the technology that was chosen is known by now (0x442b6d-0x442b71; no lab is asked for then), and when nothing is chosen, the technology "Nothing" is marked as known (by research points without a choice, ECO-1, or by defectors who had nothing to give, MIS-3), and a lab exists. The test for the lab (0x442b34) goes through all building records and takes any building of the University family that is paid for and switched on, whoever owns it.
- **In play**: Hardly visible: a player without a lab of their own can find a technology chosen because another colony has a lab.
- **Correction**: In 0x442b34 count a building only when the territory it stands in (+0x8) belongs to the colony that is asked about. Family 5, paid for and switched on stay as they are. A site that is paid for but not finished still counts, as now. The first case stays as it is: there no lab is needed.
- **Random draws**: none.
- **Goes with**: ECO-1.
- **Checked**: read in the code by two readers.

### ECO-13 Removing a unit from the queue loses its materials

- **Original**: Each place of a unit queue records the materials received (building +0x5c + 0x2c x place). Remove gives back the price in credits and the recorded materials (0x4297f7-0x429815), for a Colonizer also its 100 colonists (0x42981a-0x42982a). When everything is paid with the order, the record stays. When the last material comes in at the end of a turn (only in a paid and switched-on building in a territory with an owner, 0x42a15d-0x42a196), the record is cleared (0x42a1ee-0x42a200), so nothing comes back.
- **In play**: A unit waited a turn for metal and got it. You take it out of the queue: the credits come back, all its materials are lost. The manual says that Delete Unit gives you back your resources.
- **Correction**: At 0x42a1ee-0x42a200 do not clear the record; only set the labor of the unit (0x42a1e5), which marks it as paid. The record is cleared where it is cleared already: when the unit is made (0x4299b0-0x4299c9), before a new order uses the place (0x429703) and when the places move up (0x42984c, which moves the records along). A place that still waits gives back what has come in, as now. Shipping fees are not given back, as now. Buildings are not concerned: demolishing a paid building goes by its price (0x428ccd).
  Nothing is paid twice, because only a place with labor -1 gathers materials (0x42a1a1) or counts as short for the computer players (0x41b899) and for the queue list (0x456d8e).
- **Random draws**: none.
- **Goes with**: ECO-5 (the record holds the materials paid there, dear metal unit by unit), ECO-27 (a demolition gives the queue back in the same way).
- **Checked**: read in the code by two readers.

### ECO-14 A refused unit still changes the production bars

- **Original**: Add Unit sends the order (0x457648) and does not look at the result. Then, if the bar for units stands below 50, it is raised to 50, or as far as locked bars allow (0x45694b-0x4569c2), and the other bars shrink (0x457665-0x457698), also when the order was refused. A Colonizer is refused in a territory with 100 colonists or fewer (0x42971d-0x429725); the result is -1 and no box says why. For a missing technology or too few credits the box "Not enough Stuff!" comes (0x4297af).
- **In play**: You add a Colonizer in a territory with 100 colonists. Nothing appears in the queue, no reason is given, and the City Center's bars have changed.
- **Correction**: At 0x457648 keep the result of the order. The unit was added when none of the bits 0xf001 are set in it (the test of 0x445b86). Only then do the step at 0x457665-0x457698. Redraw the queue list in both cases. When the result is -1 and the unit is a Colonizer (type 24), show a box "Oolan's Advice" with a new text, for example: "A Colonizer takes 100 colonists with it. This territory needs more than 100 colonists." The box for missing credits or technology stays as it is.
- **Random draws**: none.
- **Goes with**: TUT-8 (step 19 is done when the Colonizer stands in the queue).
- **Checked**: read in the code by two readers.

### ECO-16 A repair is reported as a new building

- **Original**: When the labor left of a building reaches 0 (0x42a64d), a mark (+0x2, bit 0x40) decides between message 50 "A new ... has been built" and message 51 "... has been fully repaired" (0x42a6fc). Buildings that are placed finished (0x4294c2: the first Housing and City Center, extra buildings of the start options, the Housing of a new settlement, shrines) come without the mark, so their first repair gives message 50. (The mark is set in one place only, right after message 50, 0x42a726.) A City Center does not use the mark at all (0x42a695): every repair gives message 54 to its owner and message 53 "The ... colony has a new City Center!" to the other players.
- **In play**: A riot damages a City Center. When it is repaired, every player is told that the colony has a new City Center.
- **Correction**:
  1. 0x4294c2: set the mark on the building it places.
  2. At 0x42a695, when a building's labor left reaches 0: mark not set: City Center: message 54 to its owner and 53 to every other colony; any other building: message 50 to its owner. Then set the mark, for the City Center too. Mark set: message 51 to the owner, City Center included, and nothing to the others.
  3. 53 and 54 go only to colonies played by people, as in the original, where only the player at each machine gets them. The computer players have replies to 53 and 54 (0x415138) that would otherwise start and use random numbers. 51 has no reply.
  The mark is saved with the building. When a save of the original is read, set the mark on every building that has no labor left (+0x14 = 0). (A City Center, or a building that was placed finished, that is under repair at this moment has labor left and gets no mark, so this one repair is still reported as a new building.) A building that is damaged before it was ever finished still gives message 50, or 54 and 53.
- **Random draws**: none in the game, if step 3 is kept. Where another message is shown than before, the advisor draws for another clip (0x436521, 0x42a9e8; in the remake the separate stream).
- **Goes with**: UI-8 (the advisor's clip belongs to message 54).
- **Checked**: read in the code by two readers.

### ECO-17 Idle colonists stay at home although a site has room

- **Original**: When idle colonists are put to work without a chosen building (0x428836-0x4288c8), each building site is offered the smallest of: labor left less its workers, colonists still to place, and its full limit of 4 workers (0x428884), not the places that are still free. The whole number is then taken off the colonists still to place (0x4288b8), also when they were refused. A site of the building Housing gets nobody in this way (0x4286e5) and is still offered up to 4.
- **In play**: A site with 7 or more labor left has 3 of 4 workers, and 4 colonists are idle. One goes there, 4 are counted as placed, and 3 stay at home although a second site has room. It shows after a Colonizer has joined a settlement or a small settlement has grown, and with computer colonies.
- **Correction**: In this pass, for each site in the order of the squares: number = the smallest of (labor left - workers), colonists still to place, and (worker limit 0x4280c8 - workers), not below 0. Move that many with 0x4286cd and take off only those that really moved (it gives 1 for each). The later passes (0x4288ce, 0x428942) and the case with a chosen building (0x4287c4) stay.
- **Random draws**: none.
- **Goes with**: ECO-21, ECO-28 (from which housing the workers are taken).
- **Checked**: read in the code by two readers.

### ECO-18 "You will abandon this territory" is asked too early

- **Original**: When all colonists of a territory are dropped on another territory of the world map (0x434649), the question comes first (0x434758-0x434795). Only after OK does the game test whether the target belongs to the colony (0x4347a1), has a building of the Housing family (0x4347c8), whether the credits are enough (0x4347f4-0x434817), whether there is room (0x434838-0x434844), and in the tutorial whether the step allows it (0x434879).
- **In play**: You drag the last 100 colonists to a foreign territory that has room for them (without room the question does not come, 0x434758). "Are you sure that you want to leave Alpha?" OK. "You can only move colonists into territories you own."
- **Correction**: In 0x434649 use this order: number to move = 100, or all when there are fewer than 200, but not more than the target has room for (as now); then owner, Housing, room, credits, each with its text (room before credits, and the text about the credits: UI-9); then the tutorial test, without marking the step as done yet; then, if the source has no more colonists than the number to move, the question. Cancel: nothing happens and the colonists leave the pointer. After OK read the room of the target once more and lower the number to it, as now (0x4348a6-0x4348c7); when nothing is left of it, nothing is sent. Then send the move (0x4348d0); in the tutorial the step is marked as done (0x43488c) only when the move succeeded (TUT-8).
- **Random draws**: none.
- **Goes with**: UI-9 (text about the price of the move), TUT-8 (step 44).
- **Checked**: read in the code by two readers.

### ECO-19 A building is called idle while a unit waits in it

- **Original**: After the queue of a building has been worked on, message 56 ("... is not manufacturing anything. It doesn't have any more units left in its queue.") is posted when a unit was finished this turn and the first place has no labor left (0x429a9c-0x429aa7). An empty place has no labor left, but a finished unit that waits because the territory has no room for it has none either.
- **In play**: Two units are finished in one turn and the territory has room for one. The report says that the queue is empty, although the second unit waits there.
- **Correction**: At 0x429aa2 test whether the first place is empty (unit type +0x23 = 0) instead of its labor (+0x28). So message 56 comes when a unit was finished this turn and, after the places have moved up and the circular queue has run, no unit is left in the queue.
- **Random draws**: none (message 56 has no reply of the computer players).
- **Goes with**: BAT-30 (a ship without room waits in its queue).
- **Checked**: read in the code by two readers.

### ECO-20 Metal delivered to a building site counts twice

- **Original**: The colony summary takes the materials that building sites still need (switched on and not yet paid in full, 0x43f318-0x43f322) off the change per turn (0x43f2f2, 0x43f47d). Steel, endurium and triidium that a site has received are first taken off the metal still needed, by value (0x43f36b-0x43f386), and then once more off "steel needed", "endurium needed" and "triidium needed" (0x43f388-0x43f395). No price asks for these three, so their need falls below 0 and looks like income.
- **In play**: A site got 20 steel and still waits for wood. The change per turn in the stats bar and in the statistics shows 20 steel too much every turn. The computer players use the same numbers for trade and for their Factories.
- **Correction**: In 0x43f2f2, for every building site that is switched on and not paid in full: food, energy, wood, electronics, anti-matter and art: needed = price - received, as now. Metal (number 4): needed = metal price - value of all four metals received (0x443684), but not below 0, because the last unit may overpay (ECO-9). Steel, endurium and triidium: add nothing.
  Shipping is not touched: the needs written here are cleared before every payment (0x44394d) and before the automatic shipping (0x4404d7).
- **Random draws**: none. Computer players can trade differently while a site waits.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### ECO-21 New colonists put to work after growth are counted wrongly

- **Original**: After the growth 0x43f847 first re-staffs the territory (0x4281d3) and then sends idle colonists to building sites (0x42879b). Their number is new / 100 - (old - 100) (0x43f94f-0x43f95d), where new / 100 - old / 100 makes sense: one side counts workers, the other colonists. The result is above 0 only when the territory had about 100 colonists or fewer, and is then up to 99; for every larger territory it is 0 or below and nobody is sent.
- **In play**: Hardly visible, because the step before has already given most new colonists work. In a settlement that had at most 100 colonists before it grew, the one colonist you left at home is sent to a building site. That happens in the few turns until the settlement has more than 100, often only once. In larger settlements a site of a housing building gets one of the new colonists only when it stands before the finished housing with room in the order of the squares.
- **Correction**: Count the idle workers of the territory (0x42868d) before the new number of colonists is stored (0x43f945) and again after the automatic assignment (0x43f94a). Number = second count less first count. When it is above 0, call 0x42879b with it, as now. So only new colonists who found no work are sent, and nobody whom the player left at home. In fact only the site of an Apartment Complex or a Luxury Housing can still take one: Housing takes no workers (0x4286cd), and every other site is full after the automatic assignment, or nobody is left at home.
- **Random draws**: none.
- **Goes with**: ECO-17 and ECO-28 (same routine 0x42879b). Rules .51342 and .166172 (B13).
- **Checked**: read in the code by two readers.

### ECO-22 Disbanding a unit gives nothing back

- **Original**: The routine 0x4227a4 gives 100 colonists for a Colonizer, on land and up to the housing room; every other unit is just removed (0x4227fb). No price is looked up, and nothing is given back. Text 678 ("Half the resources that were used to make it are returned to your stockpile.") belongs to a help page that nothing opens. For buildings the program does what this text says: a demolition gives half of the credits and half of each material back (0x428d10-0x428d34; for a building whose materials are not all there yet, half of what was paid so far).
- **In play**: You disband a Holocaust Cannon to save its upkeep, and nothing comes back.
- **Correction**: When a colony gives the order to disband (command 20, 0x44575c and 0x44572c), and the unit is no Colonizer: (this holds for computer colonies too, wherever they give this order: 0x41b946, 0x41b963, 0x41c854, 0x41d677, 0x41d6ec, 0x41dc44) credits + half of the price of the unit type, and each material + half of its amount in the stock of the territory where the unit stands, if that territory is the colony's own, an own sea included (goods can be shipped from there, 0x443f96); each half rounded down, metal as iron. The limit of 10,000 for a stock is not looked at here, as at a demolition; the cut at the end of the turn (0x440456) takes what is above it. Nothing comes back when the game itself removes a unit (too many units in a territory at the end of the turn, no fuel, a caught spy, a lost battle). The units that a disbanded Sea Transport takes down with it (0x422811) count in the same way: half of their credits comes back, and in an own territory half of their materials. A Colonizer aboard gives nothing, as now. Where a Colonizer gives its colonists: ECO-25.
- **Random draws**: none.
- **Goes with**: ECO-25, ECO-27 (units in the queue of a demolished building), AI-42 and BAT-4 (computer colonies that disband).
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### ECO-23 Time Dilation pays every turn

- **Original**: Text 504 describes a wave that is switched off again and says "This can only be done once." The step 0x4420f3 calls the payment 0x44dc78 every turn from turn 2 on, for every colony that knows the technology.
- **In play**: The colony that learns the last technology gets 100 of all ten resources in each of its settled land territories, and 500 credits, every turn until the end of the game.
- **Correction**: Keep a mark for each colony "Time Dilation was paid", saved with the game. 0x44dc78 pays only a colony without the mark, and then sets it. The forecast adds the 100 of each resource (0x43f4a3) and the 500 credits (0x43f509) only while the technology is known and the mark is not set. In a save of the original the mark is set for every colony that knows the technology, because it was paid already.
- **Random draws**: none.
- **Goes with**: SET-11 (0x441fd2 also runs once after a save of the original is read, but with the argument 1, which leaves the payment out, 0x4420e4). Rules .60194, .46433, .200012, .579563.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### ECO-24 Two race advantages are smaller than the help says

- **Original**: The race table has 110 for the ChCh-t in row 11 (units) and 150 for the Humans in row 14 (trade). Texts 569 and 570 say "Produce All Units at 150% Rate" and "extremely fast"; text 575 says that Humans have double trade income. The manual says of the ChCh-t too that they "manufacture military units faster than other races". The other numbers of the help fit the table.
- **In play**: A full Factory gives the ChCh-t 22 labor for units a turn, the Maug 25. The help promises the ChCh-t 30. (Fast Production doubles all these numbers, 0x42a05d.)
- **Correction**: Race table (0x499184, from which 0x41f02c fills the working table 0x4b8600): row 11 ChCh-t 150, row 14 Human 200. Racial abilities "All have best" follows by itself (it takes the highest): 150 and 200. A saved game keeps the numbers it was saved with, a save of the original 110 and 150.
- **Random draws**: none.
- **Goes with**: AI-11 (the same table; it is not built again at a load any more, so a saved game keeps its numbers). This changes the balance between the races.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### ECO-25 A Colonizer disbanded in foreign land gives its colonists to the owner of the land

- **Original**: When a Colonizer is disbanded on land, 0x4227a4 adds 100 colonists to the territory it stands in and cuts them to the housing room there (0x4227af-0x4227d7). It does not ask whose territory it is.
- **In play**: You disband a Colonizer that stands in a rival's territory, and 100 colonists more live there, as far as there is room.
- **Correction**: At 0x4227b8 add the colonists, cut them to the room and share out the workers anew (0x4227b8-0x4227ea) only when the territory belongs to the colony of the Colonizer (territory +0x20 = unit +0x8). Founding a settlement does not change: there the land already has its new owner (0x451c00) when 0x4227a4 is called (0x451c49).
- **Random draws**: none.
- **Goes with**: ECO-22 (what disbanding gives back). Rule .167755.
- **Checked**: read in the code by two readers. Not seen in play.

### ECO-26 A Colonizer that finds too few colonists is reported as a lack of resources

- **Original**: With the circular queue switched on, a finished unit is ordered again at once (0x429a1c-0x429a9a). For a Colonizer the order is refused when the territory has 100 colonists or fewer (0x42971d-0x429725). (When credits or a technology are missing, the box "Not enough Stuff!" opens besides for the player at the machine, 0x42978f-0x4297af; not here.) Whatever the reason of a refusal, message 57 is posted: "We do not have enough resources to make another %s.  It has been dropped from the unit queue." (0x429a73-0x429a91).
- **In play**: Your City Center makes Colonizers in a circular queue. One day you read that the resources are missing, although there is plenty of everything.
- **Correction**: At 0x429a73, when the unit is a Colonizer (type 24) and the answer of the order is -1, give message 57 another text: "We do not have enough colonists to make another %s.  It has been dropped from the unit queue." Number, priority, picture and category stay, and the unit is dropped as now.
- **Random draws**: none.
- **Goes with**: ECO-14 (the same refusal in the box Building Production). Rule .163903.
- **Checked**: read in the code by two readers. Not seen in play.

### ECO-27 Demolishing a building loses the units in its queue

- **Original**: Units are paid when they are put into the queue. Delete Unit (0x4297cc) gives back the whole price in credits, the materials recorded for the place in the queue and, for a Colonizer, its 100 colonists. Demolish (0x428caa) gives back half of the price of the building (of a site whose materials are not all there yet, half of what it has received, 0x428ccd-0x428d1e) and then clears its record (0x428c4a, 0x428b39), with its up to four queued units. Nothing is paid for them. The box that asks before (0x433a45-0x433a86, .92704) says that the building will be gone and that half of its resources come back; it does not mention the queue.
- **In play**: You demolish a City Center in whose queue a Colonizer waits. Half of the price of the building comes back, but the credits and materials for the Colonizer are lost, and so are 100 colonists.
- **Correction**: When a colony gives the order to demolish (command 22, 0x44587e and 0x445841; the player at 0x433aa1, computer colonies at 0x414aa7 and 0x417e6a):
  1. If a building stands on the square, before 0x428caa is called take every unit out of the queue of the building as Delete Unit does: call 0x4297cc for place 0 until the queue is empty (the other places move up, 0x42984c).
  2. Then demolish as now.
  Do this in the order, not in 0x428caa itself, because that routine also clears away the buildings of a colony that leaves the game (0x441e5c) or is eliminated (0x45320a), and there nobody is left to be paid.
  Shipping fees do not come back, as with Delete Unit. The 100 colonists stay in the territory; what is above its housing room goes at the end of the turn, as always (0x43f87e).
- **Random draws**: none by itself. A computer colony that pulls down a territory without colonists (0x414a20) gets the 100 colonists of a waiting Colonizer back there. If they find no food at the end of the turn, message 43 comes, which can bring draws of the first generator (0x415369, 0x4153a3).
- **Goes with**: ECO-13 (needed, so that all paid materials come back), ECO-4 (the same order), ECO-22. Rules .163903, .92704.
- **Checked**: read in the code by two readers. Not tried in play; it is easy to try.

### ECO-28 Builders of an Apartment Complex are taken away while colonists sit idle

- **Original**: Colonists without work are kept as the workers of the housing. 0x42868d counts the idle ones, and only in finished housing (0x4286b2: no labor left, +0x14 = 0). But 0x4286cd, which takes one of them to a building, does not ask this: it takes from the first building of the family housing (13), in the order of the squares, that has workers (0x428703-0x428729; the building that gets the colonist must not be Housing or finished housing, and must have a place free, 0x4286dc-0x4286ff; the building that is to get the colonist is passed over). In an unfinished one these are its builders. When such a site stands before the finished housing in that order, its builders are taken first. All calls of 0x4286cd are in 0x42879b (0x428826, 0x4288a8, 0x428920, 0x428987), which puts idle colonists to work: when a person starts a building (0x429421) or the game itself places one (0x42952e), when the 100 colonists of a Colonizer disbanded on land come back or a Colonizer settles (0x4227ea; the second calls the same routine, 0x451c49), after the growth of a very small settlement (0x43f96b), and at the end of the orders of a computer colony whose opening script is over (0x416b8c).
- **In play**: You have 6 idle colonists and start an Apartment Complex on a square before the homes: 4 of them go there (its materials are there at once: it costs only credits). In the same turn you start a Farm: 2 builders leave the Apartment Complex for the Farm, and 2 colonists go on sitting at home. Computer colonies lose builders in the same way at the end of their orders.
- **Correction**: In 0x4286cd (at 0x428720) pass over a housing building that is not finished or is damaged (+0x14 is not 0), the same test as at 0x4286b2. 0x42879b never places more colonists than are idle in finished housing (0x4287b1), so one is always found there.
  0x428741, with which the ministers of a computer colony fetch workers, takes them in the same order, but stays as it is. Every computer colony begins its orders by sending all its workers home (0x411673, 0x411979, 0x411b97, 0x411d9c, 0x411f3d), and that fills the housing that is being built like the finished one (0x428168, up to 4 to a site). So these are idle people then, not builders. (Only an opening script puts builders on a housing site on purpose, 0x4178dd-0x41796c; a later step of the same script can fetch them away again, and that stays.) The count of the free workers (0x416c2c) holds them too, and with the new test there nobody could fetch them any more. Colonists whom the player drags from one building to another are not touched either.
- **Random draws**: none.
- **Goes with**: ECO-17 and ECO-21 (the same routine 0x42879b). Rule .166172.
- **Checked**: read in the code by two readers. Not tried in play; it is easy to try, as described above.

## Missions, events, diplomacy and victory

### MIS-1 Poison Land has no effect when random events are off

- **Original**: A successful Poison Land mission posts messages 17 (to the poisoner) and 16 (to the victim) and puts a crop plague (event type 3) into the list of waiting events (0x451acb-0x451ad0, routine 0x447e60). Only the event step at the start of a turn (0x448774) carries it out. That step rolls the Skirineen scandals and then returns at once when the turn number is 8 or less (0x44877d), when Random Events (0x47fb50) is off, or when the tutorial runs (0x499c20). The loop over the waiting events (0x4487bc-0x4487d9) stands behind these tests, so the poisoning is not carried out either: with Random Events off or in the tutorial never, up to turn 8 only at the start of turn 9.
- **In play**: You read that the crops of a territory were poisoned, but its food stays. In the first turns the food is halved some turns later.
- **Correction**: In the event step 0x448774:
  1. Roll the scandals (0x448560), as now.
  2. Only if the turn number is above 8, Random Events is on and it is not the tutorial: create the random event as now (draw below 100, draw below 8, type = that draw + 1).
  3. Always, in every game and every turn: run all waiting events in the order of their places (a new event takes the first free place).
  The crop plague itself stays as it is (0x448417): the territory must have an owner, be land and hold food; it loses half of its food once, the loss rounded down (of 5 food 2 are lost, 0x44845d-0x448477), message 74 goes to the present owner, the crop mark (0x40 at territory +0x1c) is set, the workers are assigned again and the event ends. The length 2 that is stored with it is never read and is not needed. The list has no limit: in the original it holds 50 places of which only 25 run, and the last 25 share their memory with the log of Skirineen deals.
  Messages 16 and 17 and the experience stay as they are.
- **Random draws**: none added or left out. The crop plague draws only when it has no territory, and a poisoning always has one.
- **Goes with**: MIS-22 (it puts crop plagues into the same list), MIS-28 (at most one plague of the colonists in a territory). SET-12 (waiting events, poisonings included, are saved). Item 4.15 is changed to match: no event is dropped. Row 4.18 "The length of Poison Land is never read" is then no fault. Rule .185301.
- **Checked**: read in the code by two readers.

### MIS-2 A scandal pushes morale below 0

- **Original**: When a black-market scandal breaks out, the territory of the deal loses a + (draw below a) points of morale and every other territory of the buyer loses b + (draw below b). For the first territory the result is held at 0 or more (0x448683-0x4486a1). For the others it is not (0x448720-0x448730), and the subtraction is made in one byte: below -128 it wraps round to a high value. The table of a, b and the riot chance (0x4808c4) by severity 0 to 4: 0, 0, 0% / 20, 0, 5% / 30, 10, 10% / 50, 25, 20% / 80, 50, 50%.
- **In play**: After a scandal over a technology or a unit (severity 2, the only one of the original that cuts them) the other territories can have a morale below 0, so they need longer to recover. After many scandals in one turn (seven or more when it began at 0, fewer when it was below 0 already) one of them could suddenly be content.
- **Correction**: In 0x448560, for both kinds of territory: new morale = the larger of 0 and (old morale - a - draw below a), or b in place of a for the other territories. Work with whole numbers, not with one byte. That matters also for the first territory: with severity 4 (reached only with MIS-12 or MIS-19) the cut is 80 to 159, which can wrap in the original's byte before the test for 0 (when the old morale less the cut is below -128). As now, a severity with b = 0 cuts no other territory and draws nothing for them.
- **Random draws**: none added or left out.
- **Goes with**: MIS-11, MIS-12, MIS-19. Rows 4.18 (morale below 0) and 4.25 (below -128) of the copied faults are replaced. Rule .541747.
- **Checked**: read in the code by two readers.

### MIS-3 The technology "Nothing" is learned or stolen

- **Original**: The routine that picks a technology for a thief or for defectors (0x450fc8) draws a number below 36 and goes from there, round the list, to the first technology that the giver knows and the taker does not. Number 0 (Nothing) takes part. The answer 0 also means "none found". A Steal Technology mission that ends on number 0 gives message 10 (nothing to steal), although there may be something (0x45197d). At a defection the colony learns the answer without a test, also 0 (0x4402e1 skips only the message, 0x44030a-0x44031e learns), so it then "knows" technology 0, and a later theft from it can end on it.
- **In play**: A theft from a colony that knows more than you can bring nothing, although there is something to steal.
- **Correction**: In 0x450fc8 pass over number 0: draw below 36 as now, walk upward from the drawn number and from 35 to 1, take the first technology from 1 to 35 that the giver knows and the taker does not; none = 0. At a defection learn only when the answer is not 0. Everything else that learning does (0x44de3b) then happens only for a real technology.
  Technology 0 is also marked as known when a colony makes research points without having chosen a technology (0x44dfb3-0x44dfb8). The automatic choice at the start of the turn (0x442b65) reads that mark. Keep it as a mark of its own, "research points without a choice", so that nothing is lost.
- **Random draws**: none added or left out.
- **Goes with**: ECO-1 (research points without a choice). Replaces the row "Technology 0 (Nothing)" of 4.25. Rules .188461, .435527.
- **Checked**: read in the code by two readers.

### MIS-4 The messages for a caught subverter are never sent

- **Original**: Every caught spy is reported by the same routine (0x4511dc): message 6 (unit classes 1, 6 and 7: infantry, Command Corps, Scout) or 7 (others) to the spy's colony, then message 8 to the owner of the territory. The game also has two messages for a caught subverter: 11 "Some of our forces are no longer among us.  They caught (unit) subverting morale in (territory)." and 12 "The mental manipulation of our colonists is over.  A (race) spy has been caught lowering morale in (territory)." They have their own picture (10), and the computer players' answer to 12 is the same as to 8 (0x415138: 75%, kind 2), but nothing posts them.
- **In play**: A unit caught while it subverts is reported as if it had only been snooping around.
- **Correction**: In 0x4511dc, when the unit is caught and its mission (+0x25) is 2 (Subvert): post message 11 to the unit's colony with (name of the unit, territory) in place of 6 or 7, then message 12 to the owner of the territory with (race name of the unit's colony, territory) in place of 8, then remove the unit (0x4227fb). Same order, priority (30) and message category (Spy Mission Results) as now. All other missions keep 6, 7 and 8.
- **Random draws**: none added or left out. The roll for being caught, the computer player's 75% roll and the choice of its clip are the same for 8 and 12.
- **Goes with**: nothing. Rule .435527.
- **Checked**: read in the code by two readers.

### MIS-5 A sale that moves nothing is reported as done

- **Original**: When another colony accepts an offer of resources, 0x443c1e cuts the amount to what its treasury can pay: treasury / (price + shipping for one unit). When it is 0, the move of 0 units counts as a success, so the seller reads "Your offer is accepted with enthusiasm.  More money is yours!" (0x4a15b0). The fitting text "They like your offer.  Unfortunately, they do not have enough money to pay your price." (0x4a15b4) is shown only when the seller's own stock is short or the territory with the goods has no owner any more (0x443c30-0x443c38). The buyer is told "Sale Completed. You have made the purchase!" (0x4a1a10, 0x4a1a14) before the sale is worked out at all (0x4553ed, 0x434ab5). An offer that is refused, as every offer to a computer colony is (0x434aa8), shows "This colony felt that your offer would cost too much.  They refuse to trade with you." under the title "Trade Completed!" (0x434b12, 0x4a15ac).
- **In play**: Both sides are told that a sale took place, but no goods and no credits have moved. A refusal appears under the title "Trade Completed!".
- **Correction**: On the server, when the offer is accepted:
  1. amount = the smaller of the offered amount and (treasury of the buyer, at least 0) / (price + shipping for one unit), rounded down, as now. If price + shipping is 0, the amount is not cut.
  2. If the amount is 0: nothing moves. The seller gets the text 0x4a15b4, the buyer "You do not have enough money to buy these resources." (an original text, 0x4a1464). Both boxes have the title "Transfer failed" (an original text, 0x4a1598). If the seller's territory holds less than the amount (only possible when the goods were used after the offer was made), nothing moves either, as now, and both boxes say that the resources are no longer there (new words).
  3. If the amount is above 0: do the sale as now, then show both success boxes as now. If the amount was cut, name the amount that was sold in both boxes (new words; the original does not tell).
  If the offer is refused: the text 0x4a15b8 as now, title "Transfer failed".
- **Random draws**: none.
- **Goes with**: UI-25 (the same offer, cancelled). Rule .217570.
- **Checked**: read in the code by two readers.

### MIS-6 The victory test depends on the slot

- **Original**: Once a turn 0x453338 goes over the slots 0 to 6 and keeps the best number of City Centers seen so far, starting at 0. A colony passes when its number is at least the target (0x4533e0) and at least the best so far (0x4533ec), so it is compared with the colonies of LOWER slots only. A colony that passes and carries the mark "reached the target at the last check" (0x57e874) is a winner; without the mark it gets the mark; both raise the best (0x45349c). A colony that does not pass loses the mark. Example, target 3: slot 0 holds 3 and slot 2 holds 6, both for a turn. Both are winners, the tie step throws out slot 0 and all others, slot 2 reads that the target is now 7 and wins one turn later as the last colony. With the two slots exchanged the colony with 6 wins at once.
- **In play**: Two games with the same numbers of City Centers end differently, only because the players sit in other slots.
- **Correction**: This is the whole test. It replaces 0x453338 and also corrects MIS-7 and MIS-8. It runs once a turn at the same place (0x4433ee: after battles, upkeep and the refresh of the territories).
  1. Do nothing when the game has already ended or was started with one player (0x47fb48 is 1). Count for each colony its territories (in use, not an unusable slot) and its finished City Centers (0x453109), as now.
  2. In slot order: every colony in the game without a territory is eliminated (0x4532b2: message 92 to itself, 90 with its race name to every other player; its units and buildings are removed, territories that still belong to it, in step 7, lose their owner and their colonists, 0x4531de-0x4531e4, and its slot is closed, 0x45318c), as now. (Not taken over from the original: the developer switch 0x4d1d14 at 0x4532b9, and the end of the limited version at turn 40 with message 96, 0x4534c9-0x45350a. Neither acts in the full game.)
  3. No colony left: the game ends without a winner. Exactly one colony left: it wins by conquest (message 94 to it), and the game ends.
  4. Candidates are the colonies in the game that have at least as many City Centers as the target AND carry the mark from the last check. After that set the mark of every colony anew: on when it has at least as many City Centers as the target, otherwise off. Colonies are not compared here.
  5. No candidate: the test is over. Otherwise top = the highest number of City Centers among the candidates; the winners are the candidates with that number.
  6. One winner: message 94 to it, message 93 (its race name, the target) to every other colony still in the game, and the game ends.
  7. Two or more winners (a tie): every colony that is not a winner is eliminated, in slot order (93 with the names of the winners and the old target to itself, 90 to the others, removal as in step 2). The target becomes top + 1. The marks of ALL colonies are switched off. Message 95 with the names and the new target goes to the winners. The game goes on.
  The marks "has won" (0x57e882) are no longer needed. The target and the marks are saved with the game.
  A colony that reached the target only this turn has held nothing yet, so it neither wins nor stops another one. The other reading (a rival who has just got more City Centers blocks the win) is what the original does when that rival has the lower slot; the tutorial ("able to hold them for one turn") and messages 93 and 95 ("has held them for one turn") speak against it.
  Everything else that reads the target or the counts stays as it is: war on a near winner (0x414575), razing (0x414a50; it works only with AI-38), the computer players' choices (0x450606, 0x45098e, 0x41e838), the choice of the advisor's clip (0x43658a), Statistics and View Game Options.
- **Random draws**: none in the test itself, before and after. (When a colony is eliminated, the view is laid out again and new music can be picked, 0x4532a6; in the remake that draw is on the separate stream.) Messages 90 to 95 bring no answer of a computer player.
- **Goes with**: MIS-7, MIS-8 (parts of the same test), SET-17 (the target and the marks after a load), MIS-15 and MIS-18 (the messages always appear and end the game), row End of the game, row Saved games. Rule .90644.
- **Checked**: read in the code by two readers. Both rules were run in a small program: 12 examples, some with exchanged slots, and 20,000 random games with invented numbers of City Centers. Exchanging the slots changed the result in 4,354 of them with the original's rule and in none with the corrected one.

### MIS-7 A tie can remove every colony

- **Original**: With two or more winners, 0x45361e-0x453630 keeps only the colonies that have at least the best number of City Centers AND the mark "has won"; every other colony is removed. The best number is raised also by a colony that has reached the target only this turn (0x453492, 0x45349c), and that one has no mark. Example, target 3: slots 0 and 1 have held 3 for a turn, slot 2 goes from 1 to 5 in this turn. Slots 0 and 1 are the winners but have fewer than 5, slot 2 has 5 but no mark: all of them fall, and every other colony too. The target becomes 6.
- **In play**: All players read at the same time that they have lost, and nobody has won.
- **Correction**: Steps 4 to 7 of the test in MIS-6. The winners always stay, everybody else is eliminated, and the new target is the winners' own number of City Centers + 1 (in the example 4). In the example slots 0 and 1 stay and slot 2 is eliminated.
- **Random draws**: none.
- **Goes with**: MIS-6 (the whole test), MIS-8. Rule .90939.
- **Checked**: read in the code by two readers. In the 20,000 random games of MIS-6 "nobody left" came up 100 times with the original's rule and never with the corrected one.

### MIS-8 After a tie the marks "held for a turn" stay

- **Original**: The tie step raises the target (0x453695) but clears no mark. (1) The mark "reached the target at the last check" (0x57e874) of the tied colonies stays on. Example: a tie at 3, the new target is 4. The colony that finishes its 4th City Center in the very next turn passes the test with the old mark and wins at once. If it needs one turn more, the mark is switched off in between and the rule holds. (2) The mark "has won" (0x57e882) is cleared only when a game starts or is loaded from the start menu (0x4530fa, called at 0x443108) and when a network game is taken up again (0x4104fc). A colony that shared an earlier tie so survives a later tie of others for which it came too late, when it has at least as many City Centers as they have (0x45361e).
- **In play**: One turn after the message that the target went up, a rival wins, although it has not held the new number for a turn and nobody could answer.
- **Correction**: Step 7 of the test in MIS-6: after a tie the marks of all colonies are off, and the raised target must be reached and held for a turn like the first one. The mark "has won" is dropped; who survives a tie follows from the winners of this check alone.
- **Random draws**: none.
- **Goes with**: MIS-6 (the whole test), MIS-7, SET-17 (the marks after a load). Rule .962519 (these marks are state of the game and are saved).
- **Checked**: read in the code by two readers, and both cases were run in the small program of MIS-6.

### MIS-9 The cargo of a ship that is given away is reported twice

- **Original**: The mission that gives a unit to another colony (0x451431-0x4515f2) handles the cargo of a Sea Transport in two loops. The first (0x4514b1-0x451520) gives each carried unit to the receiver, with message 25 to the giver and 27 to the receiver. Then the ship follows (0x451522-0x451562). The second loop (0x45158d-0x4515ed) does the cargo again: new owner, mission ended, message 25 to the owner of the unit, who is the receiver by now, and 27 once more. Also, when the sea belongs to the receiver, only the ship goes from the list of the invaders to that of the defenders (0x451566-0x451579). Its cargo stays among the invaders until the lists are made new at the end of the turn. The battles of that turn come before that, and the attacker of a territory is the owner of the last unit in its list of invaders (0x42f3ec-0x42f444; covert units do not count, and missiles only when there is nothing else, 0x42f446-0x42f459), which can now be the receiver itself. Then, unless a missile is among the invaders (0x42f5b1), there is no battle, only message 42 to the receiver (0x42f59f-0x42f5ca), and the clean-up after the battles (0x4232da) removes all open units of the owner of a sea in which another colony still has an open ship among the invaders (0x42334f), and gives the sea to that colony (0x4233da).
- **In play**: You are given a ship with two squads and read for each squad "We got a gift!", then "Laser Squad has been given to the ... colony", then "We got a gift!" again. When the ship lies in your own sea, you can also read that your forces are in control of it, although nobody attacked. If an enemy fleet has come there in the same turn, you can lose the sea and all your ships in it, the gift included, without a battle.
- **Correction**: One pass, with MIS-14 included:
  1. Note the colony that gives (owner of the ship) before anything changes.
  2. For the cargo places 0, 1 and 2 of a Sea Transport that hold a unit: owner = receiver; mission (+0x25) = 0; message 25 (name of the unit, race name of the receiver) to the giver; message 27 (race name of the GIVER, name of the unit) to the receiver.
  3. The same for the ship itself. When the territory belongs to the receiver, the ship and each unit it carries go from the list of the invaders (+0x7a) to that of the defenders (+0x76), not the ship alone (0x451566-0x451579).
  4. The second loop falls away. Its only own work, ending the missions of the cargo, is in step 2.
  Message 26 for a gift that is not possible (0x4515f7) stays, and so does the mission of that unit: it is tried again every turn, unless the unit is damaged and so goes over to Repair at the end of the turn (0x4234f4-0x423505).
- **Random draws**: none by itself; a battle that the original leaves out is fought and makes its draws. The false message 42 falls away.
- **Goes with**: MIS-14 (the wrong name in message 27, same lines), BAT-44 (a unit that is given away starts without orders). Rule .437846.
- **Checked**: read in the code by two readers.

### MIS-10 The Skirineen hand over goods before they look at the credits

- **Original**: The routine for a purchase of resources (0x426620) adds the goods to the territory (0x42663c) and only then asks whether the treasury can pay (0x426659). If not, nothing is paid, but the goods stay and the deal is noted for a scandal (0x426677). The routine for a unit (0x427fc0) makes the unit (0x427ff5) before it asks (0x428004); if the credits are short, the unit stays, unpaid and under its standard name, the offer stays open (0x42806f) and the deal is not noted for a scandal (0x4280a0). Technology (0x427607) and information (0x45dbc5) ask first. The purchase boxes and the computer players ask beforehand (0x4267b6, 0x427e34, and 0x415b4d for the resources that computer players buy; 0x417b9b and 0x417bd4 belong to steps that no opening script has), so in the original this shows only in a network game, on a machine whose copy of the buyer's treasury is lower than the buyer saw it, because orders crossed (rules .79735, .80120).
- **In play**: In a network game a colony has goods or a unit from the black market that it never paid for.
- **Correction**: On the server, before anything changes:
  1. Purchase of resources: amount x price of the resource (table 0x4781e8) must not be above the credits. Sale of resources: the amount must not be above the stock of the territory.
  2. Purchase of a unit: its price (0x427a34) must not be above the credits, and the unit must find room (the test 0x422521, which 0x422656 makes before it creates the unit; the original needs a free unit record as well, 0x4226a6); only then take the credits.
  3. Technology and information: as now, credits first.
  4. The place must still be one that the box offers. Resources: a territory of the buyer. A unit: a territory of the buyer, or ocean without an owner next to one of the buyer (0x427065-0x4270f2). Information: a territory that the buyer sees below level 3 (0x426490).
  5. The offer must still be open for the buyer: a unit that this colony has already bought (its bit in the player record, +0x3e) or a technology that it already knows is gone. What other colonies buy does not matter. The original asks this neither for a unit (0x427fc0) nor for a technology (0x4275ed); there the buyer's own machine carries the purchase out at once and takes the offer away (0x4462b0, 0x4462fe, 0x427ee3, 0x42790c). In the remake the server answers later, so without this test two quick orders would buy the same mercenary twice, or pay twice for the same technology.
  If a test fails: nothing changes, nothing is noted for a scandal, the offer stays in the list, except when test 5 failed: then it is taken out (the original takes a technology offer out also when the purchase itself refuses, 0x42760a, 0x4278e5-0x42790c), and the player gets a box that says why: credits (the original text), no room (the original box "Nowhere To Place Unit", 0x427e82), or stock, territory or offer no longer there (new words).
- **Random draws**: none in these routines. A refused deal is not noted, so it also makes no scandal roll at the next turn start.
- **Goes with**: MIS-12 (the credits of the deal), MIS-13 (the price of a technology). Rules .79735, .80120.
- **Checked**: read in the code by two readers.

### MIS-11 A scandal strikes the wrong colony

- **Original**: Deals with the Skirineen are noted with a territory: resources (0x426670) and units (0x428099) with the territory of the deal, information (0x45dbe4-0x45dbf1) and technology (0x42762a-0x427633) with the buyer's home territory. The roll at the next turn start (0x448560) cuts the morale of that territory whoever owns it by then (0x448680; without effect where nobody lives, 0x4281df), and sends the riot and message 62 to its present owner; message 70 goes to the buyer. A colony that has lost its home has the home number -1, and the roll passes over every entry whose territory is not from 1 to the number of territories (0x4485d9-0x4485ef). A hired ship is noted with the sea where it appears. Nobody lives there, so its scandal costs only the smaller loss of morale in the buyer's other territories; a riot kills nobody there, but its message 62 still goes to the owner of the sea, or to nobody when the sea has none.
- **In play**: The Cyth buy a technology and lose their home in the same turn. The scandal strikes the territory that the Tarth have taken. After a conquest nobody lives there (0x441f9b), so nobody is angry; the Tarth can only get the message of a riot and damaged buildings (0x440045), and the Cyth lose a little morale in their other territories. From then on the Cyth can buy information and technologies without any risk.
- **Correction**: In 0x448560, for each noted deal and before the draw for its chance:
  1. When the noted territory is a sea (a ship was hired there, ground units straight onto a Sea Transport, 0x42807d-0x42808e, or resources were traded with an own sea, for example 0x426753): the draws for the chance (0x44860c) and for the cut in the noted territory (0x448677, without effect at sea) are made as now. When the chance hits, message 70 goes to the buyer, and the only effect is the loss of morale in the buyer's other territories, as strong as for any other deal of its kind. Its size goes by the severity (0x4486f7-0x448730): nothing and no draw at severity 1, 10 to 19 in each at severity 2, 25 to 49 at 3, 50 to 99 at 4, with one draw for each, other seas included, the noted one left out. In the original a hired unit has severity 2; with MIS-19 it has 4. The draws for the riot (0x4486bd, and 0x4486d4 when it hits) are made as now, but there is no riot and no message 62, because nobody lives there.
  2. Otherwise territory = the noted one, if the colony that made the deal owns it and it has colonists.
  3. Otherwise = the territory of that colony with the most colonists; on a tie the lowest number. This holds also for a noted number of -1.
  4. If the colony has no territory with colonists, or is out of the game: no scandal and no draw, also for a deal at sea.
  In cases 2 and 3 go on as now with this territory: draw for the chance, draw for the cut, message 70 to the buyer, draw for the riot with message 62 to the buyer as the owner, cuts in the buyer's other territories.
  A sale that a computer colony makes when it clears a territory without colonists is not noted as a deal (AI-38, step 3).
  Which territory replaces the lost one is a choice. The smaller change would be "no scandal when the territory is lost", but then a colony without its home still deals without risk.
- **Random draws**: one new draw of the second generator (below 100) for each kind of deal, information or technology, that a colony without a home has made in the turn (deals of one kind are one entry, MIS-12), and the following ones when it hits. None any more for a deal of a colony that has no colonists left. When the noted territory belongs to another colony or to nobody, one draw less for the other territories at severity 2 and up, because one of the buyer's own is now the struck one. When another territory is struck than the noted one, the riot draws by the colonists and the buildings of that territory (0x4486d4, 0x44006f), and its owner, when it is a computer colony, can draw for a comment on the damage (message 61, 0x415369). For a deal at sea the draws stay the same, except that a colony without colonists, or out of the game, makes none any more.
- **Goes with**: AI-38 (a sale that brings no scandal), MIS-2, MIS-12, MIS-19 (the severity of a hired unit, ships included). Rule .79735.
- **Checked**: read in the code by two readers.

### MIS-12 The size of a deal and earlier scandals do not count

- **Original**: The routine that notes a deal (0x448491) is given the credits as its fourth value and never reads them. The entry's place for them (+6) stays 0, and the scandal roll adds that place / 20, always 0, to the chance (0x4485c9-0x4485d7). An entry whose territory number is not one of the world is passed over (0x4485d9-0x4485ef, MIS-11). The roll also adds the colony's count of scandals (player +0xa) to the severity and holds the sum at 4 (0x448619-0x448648), but nothing ever raises that count. So the severities 3 and 4 of the table 0x4808c4 never occur.
- **In play**: A deal for 25 credits is as risky as one for 5,000, and the tenth scandal is no worse than the first. The manual says: "The more money that exchanges between you and the Skirineen, the more likely it is that there will be a scandal" and "Penalties get more severe each time you are caught."
- **Correction**:
  1. When a deal is noted, store its credits without a sign (a sale is passed as a negative number). Deals of the same colony, kind and territory in one turn are one entry (0x4484c3): add their credits up. The log has no limit (the original keeps 25 deals of a colony and drops the rest, 0x4484ce-0x44851a). Information passes 0, as in the code.
  2. Chance in percent at the roll = base x race factor / 100 + credits / 20, each division rounded down. Bases (0x4808b4): information 15, resources 30, technology 40, units 50. Race factor: row 45 of the race table, 150 for the Human, 100 for the others with Standard racial abilities.
  3. Severity = the smaller of 4 and (severity of the deal + the colony's count of scandals). Severity of the deal: information 1, resources 1, technology 2, units 2. With MIS-19: information chance 50 and severity 3, units severity 4.
  4. After a scandal has broken out, raise the colony's count by 1. It counts from the next scandal on, also for another deal in the same roll. The count is saved with the game.
  With the usual race factor: resources for 100 credits 35% (now 30%), from 1,400 credits on 100%; a technology for 450 credits 62% (now 40%), from 1,200 credits on 100%; a Laser Squad for 100 credits 55% (now 50%). A third resource scandal (severity 3) costs 50 to 99 points of morale there and 25 to 49 in every other territory; severity 4 costs 80 to 159 and 50 to 99, with a riot chance of 50%.
- **Random draws**: the roll makes the same draws. More scandals bring more of the draws that follow one (cut, riot, other territories).
- **Goes with**: AI-38 (a sale that is not noted), MIS-19 (chance and severity of information and units; build both together). MIS-2 (needed: the larger cuts wrap in one byte), MIS-10, MIS-11, MIS-13 (the price that counts). Rules .59302, .59443.
- **Checked**: read in the code by two readers.

### MIS-13 The Skirineen show one price for a technology and charge another

- **Original**: The list and the test of the purchase box use 4 x research cost + 250 (0x4274c3-0x4274d5, 0x427896). The purchase itself takes 5 x research cost, or nothing at all when the credits are below that (0x4275f9-0x427624). By level, shown / charged: 1: 450 / 250; 2: 650 / 500; 3: 1,250 / 1,250; 4: 2,250 / 2,500; 5: 4,250 / 5,000; 6: 8,250 / 10,000. The offer leaves the list in both cases, bought or not (0x4278e5-0x42790c). It stays only when the credits are below the shown price; then a message says so (0x427896-0x4278ce).
- **In play**: Cheap technologies cost less than the box says, expensive ones more. With 300 credits a technology of level 1 is refused, although only 250 would be charged. With 4,500 credits you can press OK for a technology shown at 4,250; nothing is bought, no message comes, and the offer is gone.
- **Correction**: One price for the list, the test, the payment and the credits that count for a scandal (MIS-12): 4 x research cost (technology record +0x1e) + 250. If the credits are below it, nothing changes and the offer stays (MIS-10).
- **Random draws**: none.
- **Goes with**: MIS-10, MIS-12. Rule .41820.
- **Checked**: read in the code by two readers. Prices worked out from the technology table.

### MIS-14 The gift message names the wrong colony

- **Original**: Message 27, "We got a gift!  The (race) colony has just given us this (unit)!", is posted to the receiver at three places (0x451508, 0x45154b, 0x4515db), each time with the race that receives (the mission number - 13) and the name of the unit (unit +0xb). The race that gives is at hand (0x45139d) but not used.
- **In play**: The Maug give the Humans a Sea Transport, and the Humans read "The Human colony has just given us this Maug Sea Transport #5!".
- **Correction**: Put the race name of the colony that owned the unit before the transfer into message 27. Message 25 to the giver ("... has been given to the ... colony") names the receiver and stays. The steps are written out in MIS-9.
- **Random draws**: none.
- **Goes with**: MIS-9 (same lines).
- **Checked**: read in the code by two readers.

### MIS-15 A full message log can stop a victory or a defeat

- **Original**: The log of a turn is full with 50 messages (0x437064) or when the next text would bring the characters, end marks counted, to 3,071 or more (0x436fac-0x436fb8), whichever comes first; with texts of usual length that is some 30 to 45 messages. When it is full, 0x436e83 puts the most important message first and compares it with the new one. If it is more important than the new one, the new one is refused. A message of victory that is in the log already can also be thrown out again by a more important one that comes after it (MIS-16). The messages of victory and defeat (92 to 94) have priority 80. Battle messages have 110 or 111, City Center messages (53, 54) 100, and "colony destroyed" (90) 90. The end of the game hangs on the handler of 92 to 94 (0x436d06), which runs only when the message is in the log and is shown.
- **In play**: In a busy turn with a battle you win or lose, and nothing tells you: the game simply goes on. A victory, your own or that of another colony, is looked at again at the end of every turn and, if it still holds then, told in the first turn whose log has room. The end of your own colony is told once only (92, or 93 when another colony wins at the end of a turn in which several have enough City Centers, and yours is taken out in the same step, 0x45360c-0x453685); when that message is refused, you are never told and go on without a colony.
- **Correction**: The game ends because the victory test says so (step 3 or 6 of MIS-6, or the elimination of the player's colony), not because a message was logged or shown. Its message and movie are always shown. With MIS-16 the log has no limit, so no message is refused any more.
- **Random draws**: none in the game. Messages that are now shown draw for the clip of the advisor, on the machine that shows them (0x436521, 0x43652a, 0x42a9e8; in the remake from the separate stream).
- **Goes with**: MIS-16, MIS-18, MIS-6, row End of the game.
- **Checked**: read in the code by two readers. Not seen in play.

### MIS-16 A full message log throws away the most important message

- **Original**: When the log is full (50 messages, 0x437064, or the new text would bring the characters, end marks counted, to 3,071 or more, 0x436fac-0x436fb8), 0x436e83 sorts it with the highest priority first and looks at the first entry, the most important one. If that is more important than the new message, the new one is refused. Otherwise the most important one is taken out to make room. The least important entries, such as "... has been built" (priority 10), are not touched as long as a more important one is there. The question "is this one less important than the new one?" only makes sense for the last entry.
- **In play**: In a turn with many messages a battle report is missing, while every finished building is listed.
- **Correction**: The log has no limit, neither in messages nor in characters. Every message whose viewing option is not off is kept. The box at the start of the turn shows those whose option is "show" (1), the Event Log those with "log only" (2) as well. When they are shown, the highest priority comes first, and messages of equal priority in the order in which they came.
- **Random draws**: none in the game (for the clip of the advisor see MIS-15).
- **Goes with**: MIS-15. In line with row Drawing faults ("nothing left out because a list is full"). Rule .496108.
- **Checked**: read in the code by two readers.

### MIS-17 The two messages about defectors are swapped

- **Original**: At every defection the code posts message 65 to the colony that gains the colonists, with (number of colonists, race name of the colony they left, territory they came to) (0x4402c3-0x4402da). When they brought a technology it also posts message 64 with (race name, name of the technology) and the number of the technology as the stored value (0x4402e1-0x440305). The texts are the other way round: 64 is "%d colonists have defected from the %s colony.  They joined our colonists at %s." and 65 is "The %s defectors brought us a gift -- %s technology!". So 65 gets a number where it wants a text, and the text routine (0x461e8c) reads memory at an address of at most 32,717. Windows does not allow that, so by the code the program stops for a human player who gains defectors with this message not switched off (“log only” is enough, 0x437056) and room in the log (MIS-15). The handler that offers a new research choice when the technology brought is the one being researched (0x436c85) belongs to 65 but never gets the technology's number.
- **In play**: The message about defectors who join you cannot be shown: by the code the program closes. If it goes on, you read a sentence with a meaningless number and the technology's name in place of the colony's.
- **Correction**: At a defection (0x4401ae), after the move:
  1. To the colony that gains them: message 64 with (number of colonists, race name of the colony they left, territory they came to). At every defection.
  2. Only when they brought a technology (not 0, MIS-3): message 65 with (race name of the colony they left, name of the technology), and the number of the technology as the stored value, so that its handler opens the research choice when just that technology was being researched.
  Message 63 to the colony that loses them stays. Where defectors go and how many is corrected in MIS-27; the rest of the rules for defections does not change.
- **Random draws**: computer players answer message 64 (50%, 0x415342) and not 65. So now a computer colony that gains colonists and has not yet answered a message this turn makes one draw of the first generator (below 100) at every defection, not only when a technology came, and one more for the choice of its text when it speaks.
- **Goes with**: MIS-3, MIS-27, row Messages 64 and 65. Rule .188461.
- **Checked**: read in the code by two readers. Not seen in play.

### MIS-18 The messages of victory and defeat depend on Change Borders

- **Original**: Every message has a category, and the player can switch categories on and off. Messages 90 to 96 have category -1, "always". That is let through when a message is logged (0x437051), but when messages are shown the category is used as a place in the list of switches (0x43650a, 0x43725e), and place -1 is the setting of Change Borders (0x47faf8). The messages are shown only when that setting is 1, the middle one of its three values (0, 1, 2), with which the program starts. Only Change Borders changes it (menu Map or key B, on the world map; 0x43235c-0x43237a), not a new game or a load. In play these are 90 and 92 to 95: nothing posts 91, and 96 belongs to the demo version (0x453501).
- **In play**: After you have used Change Borders once or twice, you are not told at the start of the turn that a colony was destroyed, that the target went up or that somebody has won (the Event Log still lists it), and a won or lost game goes on, because the end of the game hangs on the message being shown.
- **Correction**: Where messages are shown (0x4364c0 and 0x43722d), category -1 counts as switched on, whatever any setting says. The end of the game does not hang on the message (MIS-15). (0x43722d is also asked at 0x442739, when Auto End is off, whether there is anything to show; when there is nothing, message 69 "Please give us your new orders" comes. So with the correction it no longer comes in a turn with such a message.)
- **Random draws**: none.
- **Goes with**: MIS-15, MIS-6, row End of the game.
- **Checked**: read in the code by two readers.

### MIS-19 Buying information is the safest deal instead of a dangerous one

- **Original**: The help has a panel for each kind of deal: resources Low and Minor, technology Medium and Moderate, information High and Major, military units High and Severe (texts 506, 509, 512, 515). The table 0x4808b4 holds chance and severity: resources 30 and 1, technology 40 and 2, information 15 and 1, units 50 and 2. The four severities of the table 0x4808c4 (morale lost: 20; 30; 50; 80) are the four words of the help. Resources and technology fit the help in both columns, units only in the chance, information in neither. The manual also says that resources are the least likely to bring a scandal.
- **In play**: A look at a foreign territory is found out with a chance of 15% (one roll a turn, however many looks; times the race factor, row 45 of the race table, 0x4485b7: 22% for Humans) and costs the buyer 20 to 39 points of morale in his home territory (a buyer without one is never found out, 0x4485d9-0x4485ef). By the help it should be as risky as buying a unit and cost 50 to 99 there and 25 to 49 in each of his other territories. A scandal over a unit costs 30 to 59 in the territory of the deal and 10 to 19 in the others; by the help it should be 80 or more and 50 to 99, with a riot chance of 50% instead of 10%.
- **Correction**: In the table 0x4808b4: information 50 and 3 instead of 15 and 1; units 50 and 4 instead of 50 and 2. Units are all hired units, ships included (MIS-11, step 1).
- **Random draws**: the roll draws as before; more scandals bring more of the draws that follow one, and a scandal over information now also draws once for each other territory of the buyer (0x448728).
- **Goes with**: MIS-11 (a scandal over a ship), MIS-12 (with units at severity 4 the count of earlier scandals adds nothing there), MIS-2 (needed: the larger cuts). Rule .59302.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-20 Scouts of the Maug steal technologies no better than others

- **Original**: The game promises it several times (help texts 372: "Maug Scouts have less chance of being captured", and 579: "adept at stealing technologies"; also text 578 and the description of the race, 0x4a32e2). The success is row 44 of the race table (0x4518db), a number for each race, but it is 20 for all seven. The risk factor of the mission is 2 for everybody (0x4518bb). That they also catch foreign spies better (row 43) works.
- **In play**: In the land of another colony a Maug Scout without experience is caught with 20% a turn in a territory in which its owner has no units (warheads do not count here, 0x450f99-0x450fa0), with 40% where the owner has a unit and with 60% where one is on Patrol (20% more for each further one), and when it is not caught it steals a technology with 20%, if the owner has one that it lacks, all like a Human one.
- **Correction**: Row 44 of the race table: Maug 40. The risk factor of the mission (0x4518bb) becomes a row of its own in the race table: Maug 1, the six others and the neutral column 2, best value the lowest (as for row 42, 0x41f0cf). It is read for the race of the thief's colony, so both numbers follow the option Racial Abilities (0x41f02c). A saved game keeps the numbers it was saved with: 0x41f02c does not run after a load any more (AI-11; in the original it runs after a load from the start menu, 0x44310d). A save of the original has 20 in row 44 and no row for the risk factor: it is 2 for everybody there.
- **Random draws**: no new kind of draw. A Scout that is no longer caught goes on to the roll for success (below 100) and, with less than 500 points, for the experience (below 70), and each further success draws the technology (below 36). Message 8 to the owner of the land comes for a caught Scout only, so its answers by a computer colony (first generator, 0x415369, 0x4153a3) come less often.
- **Goes with**: ECO-24 and AI-11 (what a save of the original keeps). Rule .54301.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-21 Advanced Cloaking does not cloak Colonizers

- **Original**: Text 495 names three kinds of units. The test for the mission Spy allows only infantry (class 1) and the Sea Transport (type 12) with the technology (0x455cae-0x455cb4). (Scouts, Spyjets and the infantry of a race with that advantage may spy without it, 0x455c80-0x455c98; that stays.)
- **In play**: The list of missions of a Colonizer never shows Spy, and it cannot pass through a guarded territory unseen.
- **Correction**: At 0x455cae also allow the Colonizer (type 24). It has one mission at a time, so it settles only after its mission is changed back to Build Settlement. The computer colonies keep the old test without the Colonizer: for the mission of an idle unit (0x41405d), for the units that any of their task forces takes in place of a Scout (0x41c245), for a unit that joins a Ghosts task force when it boards its ship (0x41d6cd), and for the mark of a possible spy (0x4200c6).
- **Random draws**: a Colonizer on the mission Spy in another colony's territory makes the draw for being caught at the end of each turn, like every other spy (second generator, 0x45186c, 0x451202), and, when it is not caught and has less than 500 points, the draw for its experience (0x45188e, 0x451076). A Command Corps of another colony on Uncloak there draws for it too (0x45110b, 0x45113f). None as long as no Colonizer has the mission.
- **Goes with**: BAT-43. Rule .75724.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-22 A crop plague does not spread with moved food

- **Original**: Text 531 and the manual say so. The crop plague (0x448417) works only in a land territory that has an owner and food (0x44844a-0x44845b): it halves the food, sets the mark 0x40 of the territory (0x44847a) and is over. The mark stays until the end of that turn (0x44208c) or until a load, which runs the same routine. The mark is only drawn (0x431b8e). Neither moving food by hand (0x443bb7) nor the shipping at the end of the turn (0x4440a0) asks for it. The plague of the colonists has the rule: a move out of a territory with the plague starts one in the target (0x43f72c-0x43f749).
- **In play**: You can ship food out of the infected territory without any danger.
- **Correction**: When food (resource 1) is moved or shipped out of a territory whose mark 0x40 is set, by hand or by the game, into another territory of the same colony: draw below 100; below 50, put a crop plague for the target into the waiting events (0x447e60 with type 3). At most one draw for each target and turn: the targets already drawn are noted until the end of the turn, and the note is saved with the game. The mark 0x40 is saved too and stays after a load, except after that of a save of the original (SET-11). The draw and the note are made only where food is really moved: 0x4440a0 is also used to work out a price beforehand (0x444316, argument 0), and that does neither. A sale to another colony spreads nothing.
- **Random draws**: one draw of the second generator (below 100) for each target and turn, for a move by hand at the moment of the order (decision row Which random stream a draw uses).
- **Goes with**: MIS-1 (needed: waiting events run in every game, and their list has no limit), SET-11 (the start of the turn after a load).
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-23 Earthquakes kill nobody

- **Original**: Texts 542 and 543 of the help promise that an earthquake damages buildings and kills colonists. The routine 0x448271 (only in a territory with colonists) adds labor of damage to the buildings by chance (0x448333-0x44834b), assigns the workers again and posts message 75. The number of colonists (+0x30) is only tested for 0 (0x4482aa).
- **In play**: After "This settlement has suffered catastrophic amounts of damage" (the words for 100 percent) every colonist is still there. Only indirectly can people be lost: a damaged house has room for 400 until it is repaired, and the growth step at the end of the turn cuts the colonists to the room (0x43f7a9-0x43f7e8, 0x43f87e).
- **Correction**: After the damage percent is worked out (0x448357-0x448362: damage x 100 / labor built, 0 when nothing is built): lost = colonists x percent / 200, rounded down, but not more than colonists - 100 and not below 0. Take them off before the workers are assigned again (0x448379). Message 75 gets a second sentence with the number lost when it is above 0 (new words).
- **Random draws**: none.
- **Goes with**: UI-55.
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-24 A unit that moves goes on patrolling and suppressing without a pause

- **Original**: Texts 366 and 381 say so. For Suppress Population half of the rule is there: a unit that has moved cannot take the mission (0x455df6), and a move into land that is not its own ends it (0x422977-0x422988). But a unit that has the mission keeps it on a move within its own land, and 0x43fcd5 counts it in the same turn. For Patrol nothing asks: 0x450f95-0x450fb3 (the chance to catch a spy) and 0x43fd06 (morale) count every unit with mission 9.
- **In play**: One Assault Trooper on Suppress goes to the angriest territory every turn and always works at full strength.
- **Correction**: In these three counts a unit that stands in another territory than at the start of the turn (+0x3c is not +0x38, as at 0x413fac-0x413fb2) is not taken as on Patrol or on Suppress Population; a unit that a retreat has brought back is judged in the same way: in the territory where it began the turn it counts again, in another one it does not. For the chance to catch a spy it still counts as a unit that is there (the 10 of 0x450fbe). The move points left (+0xa) are no test for this: with BAT-34 a move can cost 0. The orders box must now offer Suppress Population also to a unit that has moved, when it already has this mission. (The original refuses it to a moved unit, 0x455df6-0x455dff, and takes the mission away as soon as the box is opened, 0x4562a1-0x4562b3; see BAT-15.)
- **Random draws**: no new kind of draw. The rolls against spies and for riots and defections have other chances, so the draws that follow them come more or less often.
- **Goes with**: BAT-34 (a move can cost 0 points), BAT-15 (the orders box).
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-25 Steal Resources does not always take the largest stock

- **Original**: When the mission succeeds in a territory that is not the thief's own (0x451aeb) and a territory of the thief's colony can take the goods (0x451b12-0x451b24), the routine goes over the ten resources from food to art objects. It keeps three quarters of the best stock found so far, which is what it would take (0x451b38-0x451b49), and compares the next stock with that number (0x451b2f). A later resource wins as soon as it has more than three quarters of the earlier one. The manual says that the largest stock is robbed.
- **In play**: A territory holds 1,000 food and 800 iron: the Scout takes 600 iron, not 750 food.
- **Correction**: Keep the largest stock itself for the comparison (the first one among equals), and take three quarters of it at the end, rounded down. When that is 0 (a largest stock of 1), nothing is taken, reported or learned, as in a territory without stocks (0x451b55).
- **Random draws**: none, except when the largest stock is 1. The original then takes nothing, but reports it (messages 18 and 19) and lets the Scout learn: a draw below 70 while it has less than 500 points of experience (second generator, 0x45107d), and the draws with which a computer colony answers message 19 (0x4153dd, Psycho Psusie 0x415138). All of these fall away.
- **Goes with**: item 4.4 (Steal Resources in a territory without an owner).
- **Checked**: read in the code by two readers.

### MIS-26 Computer colonies refuse every trade offer and never make one

- **Original**: Text 519 and the manual promise it. An offer to a computer colony is answered with No at once, by the host (0x434a64-0x434aa8 on its own machine, 0x446196 for offers from others). The command that carries an offer is sent only from a player's own screen (0x434a9f).
- **In play**: In a game against computers alone the whole feature never works.
- **Correction**: When the buyer is a computer colony, the server answers. (1) The price for one unit must not be above what the Skirineen charge (table 0x4781e8). (2) The colony must be short of the resource: missing = need - stock, above 0. Need = the sum of what its six ministers ask for since its last orders (0x412555); for food it is 5 for each full 100 colonists (0x415ae2-0x415aed), because the ministers never ask for food. Stock = what all its territories hold. Iron, steel, endurium and triidium count together: need = the request for iron, stock = iron + 5 x steel + 5 x endurium + 10 x triidium (0x4187cc-0x4187e5), and what is missing is divided by the value of the metal offered (1, 5, 5, 10), rounded up. Art objects are never needed. (3) An amount above what is missing is cut to it (MIS-5 names the amount sold). (4) Its credits must cover price and shipping for that amount. Otherwise it refuses. War between the two colonies does not matter, as between players. Computer colonies make no offers of their own.
- **Random draws**: none.
- **Goes with**: MIS-5, UI-25 (the same offer).
- **Checked**: the help text and the code were compared by two readers. Not tried in play.

### MIS-27 Defectors go where they cannot live

- **Original**: The territory that takes in the defectors is the nearest one by air that another colony owns (0x43ff99; every step costs 1; of several equally near ones the first in number order). Nothing asks whether it is land or has room, and the colonists are added without a limit (0x440288-0x440294). The next growth step cuts every territory to its housing; a sea has none.
- **In play**: You read that colonists have defected to a rival. They stand there for one turn. At the end of it they are cut to the housing (0x43f87e-0x43f88d), and the rival has no more people than before, or fewer than the message says.
- **Correction**: 1. In the search of 0x43ff99 (territories in the same order, lowest cost below 1,000, the first of equals) take only territories that are land (+0x21 not 0) and whose housing room (0x43f788) is above the number of their colonists.
  2. After it (at 0x440250) cut the number of defectors to the room that is left there.
  3. Without such a territory nothing happens, as in the original when no rival can be reached: nobody leaves, no message, no technology.
  The roll for a defection and the size of the group stay as they are.
- **Random draws**: the roll and the size of the group are drawn before the search, as now. The draw for a technology (0x450fc8) falls away when there is no territory with room. Another receiver can bring other draws of its own.
- **Goes with**: MIS-3 (the technology they bring), MIS-17 (which message says what; messages 63 and 64 name the number after the cut), MIS-24 (the chance). Rule .188461.
- **Checked**: read in the code by two readers. Not seen in play.

### MIS-28 Several plagues at once in one territory

- **Original**: A move of colonists out of a territory with the plague (mark 0x20 at territory +0x1c) puts a new plague (event type 1, length 2) for the target into the list of waiting events and sends message 73, at every move (0x43f72c-0x43f749). Neither this place nor the routine 0x447e60 asks whether the target has a plague already. At the next turn start every one of these events takes a quarter of the colonists who are left (0x447fc6-0x447fda). The random plague (0x447f22) draws its territory without asking either. A plague that finds fewer than 50 colonists ends at once, whatever its length (0x447f8b-0x447f93). And the first of several plagues that ends clears the mark of the territory (0x447f9f-0x447fa2) and sends message 72 ("The plague in %s has finally been cured."), though another still runs. (One that stands later in the list sets the mark again in the same step, 0x447fd3.)
- **In play**: You move three groups of 100 out of a plague territory into one that has 1,000 people afterwards. Next turn 250, 187 and 140 of them die. With one plague it would have been 250.
- **Correction**: A territory has at most one plague (event type 1), waiting or running.
  1. Move of colonists: when the list holds no plague for the target, as now. When it holds one, add none; when this one has fewer than 2 turns left (+0x8), it gets 2. Send message 73 only when a plague was added or made longer.
  2. Random plague: the draw for the territory stays (0x447f30). When the territory has no owner, is a sea or has 50 colonists or fewer, the event ends at once without a second draw (0x447f55-0x447f6d), as now. Otherwise the draw for the length stays too (0x447f6f). When the list already holds another plague for this territory, the new one is dropped, and the other one gets the drawn length, if it has fewer turns left: the whole length when its own step of this turn is still to come (it stands later in the list), the length less 1 when it has made that step.
  3. At each turn start a territory so loses a quarter at most once, and the mark and message 72 belong to its one plague.
  4. A save of the original holds no events, but it does hold the mark: it is cleared when the save is read (SET-12).
- **Random draws**: none added or left out.
- **Goes with**: MIS-1 (the list of waiting events), SET-12 (the list is saved), MIS-22 (the crop plague is another event, type 3, and not concerned), AI-54 (computer colonies that move people out of a plague). Rule .190828.
- **Checked**: read in the code by two readers; the numbers were worked out by hand. Not seen in play.

## Turn, setup and saved games

### SET-1 The computer skill has no effect on who lands first

- **Original**: In a single-player game 0x45c97e-0x45c9d1 chooses by the computer skill (0x47fb58) who picks a landing territory first. It works out a place for each skill: 0 for Hog Tied (0x45c992), players / 2 for Hindered (0x45c999), 3 x players / 4 for Fair Fight (0x45c9a5). But no case jumps to the end: each runs on into the random draw at 0x45c9bc, which overwrites the place. So the first picker is random at every skill. After each pick the turn goes one slot down, and from slot 0 to the last slot (0x45c7b5).
- **In play**: At the easy skills computer colonies often take the best territories before you, as at the hard ones.
- **Correction**: At 0x45c97e, in a single-player game only:
  1. Make the draw "random below the number of players" at every skill, as now.
  2. First place = 0 for Hog Tied (0); players / 2, rounded down, for Hindered (1); 3 x players / 4, rounded down, for Fair Fight (2); the drawn number for Boosted (3), Supercharged (4) and Custom (5).
  In a single-player game the place is the slot, and the human has slot 0. The turn goes down the slots, so the human picks as number (place + 1). For 2 / 3 / 4 / 5 / 6 / 7 players: Hog Tied 1 / 1 / 1 / 1 / 1 / 1; Hindered 2 / 2 / 3 / 3 / 4 / 4; Fair Fight 2 / 3 / 4 / 4 / 5 / 6.
  Network games keep their rule (0x45c9d3: the colony that picked its race last). The tutorial has the skill Hog Tied, so the player always picks first there. (In the original the second seed of the tutorial's own world decides, 0x499c10, 0x4398b2, the same way every time; so its start can change.)
- **Random draws**: none added or left out by the choice itself. The draw stays at every skill, so that the next draw (the personalities, 0x4417ea) gives the same number as before. Only its result is not used for the skills 0 to 2. But the colonies can then land in other territories, and an artifact is given only to a territory without an owner (0x43c462). So, with Random Events on (0x441945), artifacts and shrines can differ from the original's, and the draw below 10 for a shrine (0x43c47c) can come more or less often, which moves all later draws of the second generator. The personalities are given out by the way from the home of the human, the nearest first (0x441825-0x44186f; at an equal way the lower slot first), so another colony can get the same one.
- **Goes with**: replaces the row of 4.18 "Computer skill has no effect on who lands first". Rule .227714.
- **Checked**: read in the code by two readers.

### SET-2 The Last Player countdown does not start when a player leaves

- **Original**: The test for the Last Player countdown (0x4361eb: option on, no countdown running, colonies that have ended their turn = colonies in the game - 1) is made when a turn is ended (0x4464e8, 0x446497), when End Turn is taken back (0x4453bb) and after a load (0x4387e5). The routine that takes a colony out of the game (0x441d98) does not make it.
- **In play**: With Last Player on and Auto End off: four players, two have ended their turn, the third leaves the game. The fourth can think without limit, although all others are waiting for him.
- **Correction**: In 0x441d98, before the box “Opponent Surrenders” is shown (0x441eba-0x441f54 waits for a click, and the player who is still thinking could so hold up the countdown), after the colony's player type was set to 0 and, when only one person is left in a network game that nobody has won (0x441f61-0x441f7b), after 0x446d6c has gone over to local play and ended the turns of all computer colonies: make the same test 0x4361eb. If it holds and at least two colonies are still in the game, start the countdown (0x4360f7) with its full length (0x47fb84), counted from this moment. Do it only while orders are being given. A countdown that is already running is not started again. If all colonies that are left have ended their turn, the turn ends as now.
  The seconds on the toolbar, the stop at the end of the turn (0x43640f) and the end of all turns at 0 (0x43616a) stay as they are.
- **Random draws**: none.
- **Goes with**: SET-10 (the same test after a load). Replaces row 4.31 of the copied faults. Rule .149157.
- **Checked**: read in the code by two readers.

### SET-3 Yes in the Save Game Error box does not save again

- **Original**: When a save fails, the box "Save Game Error: Unable to save current game. Would you like to try again?" opens with Yes and No (0x438550). The code compares the answer with 6 (0x438555), but this box gives 1 for Yes and 2 for No (0x45a2cc). So Yes does the same as No: nothing is saved, and the step that wanted the save (New Game, Load Game, closing the window) is called off.
- **In play**: The disk is full, you make room and click Yes, and the game is not saved.
- **Correction**: Yes: start the save again from the file dialog, with the box again if it fails. Cancel in the file dialog, or No in the box: not saved. The result of the LAST attempt goes back to the caller, because New Game (0x435d24), Load Game (0x444e19), closing the window (0x444403) and the Re-synching box (0x4422ae) go on only after a success. The autosave (0x4432eb) shows no box, as now.
  Count only a real click on Yes: the box routine also gives 1 without showing anything while another box is open (0x45a68c), and then the attempts would never end. Every attempt writes from a copy of the game (SET-15). The same answer 1 without a box also reaches Quit Game in the Re-synching Machines box (0x4422be-0x4422dd, 0x45a607), but only when the game was started through MPLAYER or is not the full version; otherwise the question whether to save comes there (0x44226d-0x4422b3). With that box's own Advice box open, such a game leaves the network game unasked. The remake counts only a real click there too. In such a game another question also stands in place of the one about saving when the window is closed (0x444423); the remake has no such start and needs neither of these two questions (0x4422d3, 0x444423).
- **Random draws**: none.
- **Goes with**: SET-15, SET-24 (the copy that is written elsewhere when the disk is full). Replaces row 4.32 of the copied faults. Rule .498032.
- **Checked**: read in the code by two readers.

### SET-4 The game never offers a name for a saved game

- **Original**: The save dialog 0x43834f contains the code for a file name made of the short race name (0x4a17c5: ChCht, Cyth, Human, Maug, ReLu, Tarth, UvMsk), the turn number with three digits and ".SAV" (0x438363-0x4383d2). Two tests in front of it, of which one always jumps, pass over it in every case (0x43835b, 0x43835f). The name is also emptied once more before the dialog opens (0x4383f3).
- **In play**: The name box is empty, and you have to type a name for every save.
- **Correction**: When saving (not when loading), the name box starts with the short race name of the player's colony + the turn number with at least three digits + ".SAV", for example ChCht012.SAV. The player can change it. An existing file still brings the question whether to replace it. The autosave keeps its own name.
- **Random draws**: none.
- **Goes with**: nothing. Rule .498032.
- **Checked**: read in the code by two readers.

### SET-5 The sure first shrine is lost when it finds no place

- **Original**: When a new game with Random Events starts, 0x43c420 goes over the territories and gives each an artifact with 1 chance in 8 (only land in use without an owner, not marked as unused, 0x43c443-0x43c469; the draw is made for every number before these tests). The first territory with an artifact is also given a Native Shrine for sure, each later one with 1 chance in 10. The count of shrines (0x4dd7f0) goes up after every attempt (0x43c48d), also when 0x4294c2 found no place. A shrine needs a free block of 2 x 2 squares on land, and a territory with many water squares may have none.
- **In play**: Some worlds have no shrine at all, although every world with artifacts should have one.
- **Correction**: At 0x43c48d raise the count only when 0x4294c2 has really placed a shrine (its answer is not 0). As long as the count is 0, the next territory with an artifact gets its shrine for sure.
- **Random draws**: they change only in a world where the first attempt fails: the draw "below 10" (0x43c47c) is made only while the count is above 0, so each further attempt until a shrine stands does not make it. All later draws of the second generator then move by that number.
- **Goes with**: nothing. Rule .218638.
- **Checked**: read in the code by two readers.

### SET-6 The Oceans share is added to the plains

- **Original**: The five terrain sliders Oceans, Plains, Forests, Marshes and Mountains always add up to 100. For every territory 0x4394a1-0x4394da draws a number from 0 to 99 and goes through the four land sliders only. What is left over, exactly the share of Oceans, becomes Plains, because Plains is the value set beforehand (0x4394af). After that, Oceans percent of all territories in use are flooded, whatever their land was (0x43950c), but at most so many that one territory more than there are players stays dry (0x43951b-0x439555), and with at most 20 floods (0x4395ae); a flood that begins in a territory that is sea already does nothing, so it can be less. Example Medium (Oceans 25, Plains 25, Forests 15, Marshes 15, Mountains 20): the world gets about 25% ocean, 37.5% plains, 11% forest, 11% marsh and 15% mountains.
- **In play**: You set Oceans to 50 and Mountains to 50 in World Creation, and half of the land is plains, although Plains stands at 0.
- **Correction**: Only for worlds whose sliders were set in World Creation (planet type Custom, 0x47f3c4 = 4; the mark for this is set by OK in World Creation, 0x45eb98, and taken away by OK on a ready-made size, 0x43d855, not by the click alone, 0x43d7dc; it belongs to the world settings (0x47fb60) and goes wherever these go: into the settings file, so that a Quick Start with the same settings counts too, into the saved game and back with a load (0x4376ac), and the tutorial, which puts its own settings there (0x44d043-0x44d054), takes it away; a save of the original has no mark; in a network game the mark of the host counts for everybody and has to be sent, because the setup message of the original, 0x4466d8, lacks it): r = the same single draw 0 to 99; S = Plains + Forests + Marshes + Mountains. The terrain is the first of Plains, Forests, Marshes, Mountains for which r x S < 100 x (sum of the sliders from Plains up to this one). If S is 0: Plains. The flooding stays as it is. This also cures a second slip: the draw 0 to 99 is compared with "0 or less" instead of "below 0" (0x4394c3), which shows only with Oceans at 0: then Plains gets one value in a hundred too many, even with its slider at 0, and the last kind of land one too few. The tutorial's world is always made the original's way.
  The ready-made sizes Small, Medium, Large and Huge keep the original's way. The player sees the shares of these ready-made sizes only as the first position of the sliders in World Creation (0x45eb10-0x45eb21), and a seed keeps giving the original's world.
- **Random draws**: this step draws as often as before. In a corrected world the later draws differ, because their number depends on the terrain (0x43ec25, 0x43ec4c). Ready-made sizes: none.
- **Goes with**: SET-9 (the same sliders), rows Random numbers and Grid generation.
- **Checked**: read in the code by two readers. The shares of Medium were worked out by hand.

### SET-7 The victory condition 10 Cities turns into 3 Cities

- **Original**: When Game Options opens, the stored number of City Centers (0x47fb4c) is looked up in the list 2, 3, 5, 7, 10 (0x4af08c), but the loop ends after four entries (0x4592f2 compares with 4). For 10 nothing is found, so the choice stays at its value from before, and 0x4592f7-0x459303 writes the number of that choice over the stored 10. After a new start of the program that is the second entry, 3 cities (0x4af088 = 1). While the program runs, the choice made in the box is kept (0x459740).
- **In play**: You played with 10 Cities. The next day Game Options shows 3 Cities.
- **Correction**: At 0x4592f2 look at all five entries. A Quick Start uses the stored number directly and is right already.
- **Random draws**: none.
- **Goes with**: TUT-14 (what the tutorial does to the same settings).
- **Checked**: read in the code by two readers.

### SET-8 The settings of Custom skill are forgotten

- **Original**: The settings file DEADLOCK.PRF keeps the number of the computer skill (0x43cd7b, 0x43cee4; 5 = Custom) but not the switches of Custom Difficulty Settings (0x47fb5c). For the skills 0 to 4 the switches are taken from the table 0x4af074 when a game is made (0x4416ca) and when Game Options opens (0x45942e); for Custom nothing sets them. After a new start of the program they are all off, which is the same as Fair Fight. Whatever sets the switches while the program runs (another skill, the tutorial, a loaded game, a network game that is joined, 0x4465b2) stays in them too.
- **In play**: You set up your own difficulty. The next day the skill still reads Custom, but the computers play as at Fair Fight.
- **Correction**: Store the switches (0x47fb5c, bits 0 to 11) with the player's settings, next to the skill, and bring them back together with it when the skill is Custom. Every game (new, tutorial, loaded, joined) has its own copy of the game settings: players, City Centers, Random Events, Fast Production, skill and switches, timers, racial abilities, world settings. The stored settings of this list change only by the setup screens, never by a loaded game, the tutorial (TUT-14) or a network game that is joined (there the original takes over the settings of the game master, 0x44658b-0x4465f8). What else the file holds (among others the stats bar, the top-down view, the message switches and the volumes) counts wherever the player changes it, in the setup screens or during a game, as in the original; in the tutorial TUT-14 says what is kept.
- **Random draws**: none.
- **Goes with**: TUT-14. Rules .83458, .397667, .248611.
- **Checked**: read in the code by two readers.

### SET-9 Oceans can go past the end of its slider

- **Original**: In World Creation, moving one of the five terrain sliders spreads the rest of the 100 points over the sliders below it. Moving Mountains, the last one, spreads the rest over the other four in proportion to the values that they had when the mouse button was pressed (0x45e8ab-0x45e8cb, 0x45ea4b-0x45ea6d; when all four stood at 0 they stay at 0, and all of the rest goes back to Mountains, 0x45e8a7, 0x45e8c2, 0x45e8f3), without looking at their highest values (0x4af488 for Oceans: 75; 0x4af496, 0x4af4a4, 0x4af4b2 and 0x4af4c0 for Plains, Forests, Marshes and Mountains: 100). The slider that is moved by hand is held to its limits (0x45e79d-0x45e7df).
- **In play**: Oceans stands at 75 and Mountains at 25. Pull Mountains to 0, and Oceans shows 100.
- **Correction**: After the share is worked out (0x45e8c2-0x45e8c4): value = the smaller of the share and the highest value of that slider. What is left over goes back to Mountains (0x45e8f3, as the rounding rest does now), so the sum stays 100. The case in which all four stood at 0 stays as it is. In the example Oceans stays at 75 and Mountains goes back to 25.
- **Random draws**: none.
- **Goes with**: SET-6. Rule .229965.
- **Checked**: read in the code by two readers.

### SET-10 After a load the computer colonies play their turn a second time

- **Original**: At the start of the orders the game master goes over the slots and lets every computer colony play (0x43634e-0x4363bc). It asks only for the player type (0x43635c), not for the mark "turn ended" (player +0x8) that 0x4464b1 sets when the colony is finished. A saved game holds these marks, but the load starts the orders again from the beginning (0x4387bd, 0x4362df), so all computer colonies draw, plan and give orders once more.
- **In play**: Save and load in your turn, and every computer colony gives its orders a second time for the same turn: it can start more buildings and units, declare war or send you the next message.
- **Correction**: Give each colony a mark of its own, "has had its orders this turn". The loop at 0x43634e sets it for every slot that it has passed: for a computer colony when it has given its orders (0x4363a0), for any other at once. The mark is cleared for all colonies together with the marks "turn ended" at the start of the turn (0x4424f4), and it is saved with the game. (In a network game of the original only the machine of the game master runs this loop, 0x436330-0x43633b, so the other machines would not know the mark. In the remake the server runs it and holds the one state from which every save is made.) The loop leaves out a computer colony whose mark is set: no list of territories, no counts (0x4206f5), no change of personality, no orders and no draws for it.
  The mark "turn ended" cannot serve for this, because it is also set without a load: for all colonies when the time of Auto End or of Last Player is over (0x43616a-0x43619d; that of Auto End runs from the start of the turn, 0x442508, also while a box is open), and for all computer colonies when only one person is left in a network game (0x446dce, 0x4532a1) or when another machine becomes the game master there (0x446fc0). The original asks for the player type only, so a computer colony whose slot comes after that still plays, and that stays.
  In a save of the original the new mark of a computer colony is its mark "turn ended", which the original sets right after the orders (0x4363a5-0x4363a7).
  As an autosave counts every save in which all colonies that are still in the game have the mark "turn ended", whatever its name is. After a load of the autosave the marks "turn ended" of the human colonies are 0 and those of the computer colonies stay set (row Loading the autosave). A game saved during the orders keeps all marks as they are, also in a network load (where the original clears the mark "turn ended" of every colony that a player takes over, 0x410a64). A human colony that becomes a computer colony by the load gives its orders in this turn only when its mark "turn ended" was not set in the save: its new mark is taken from that one, and "turn ended" stays as it was saved. So after a load of the autosave work in this order: first the human colonies that nobody plays after this load become computer colonies, then the marks "turn ended" of the human colonies that are left are set to 0, then the turn countdowns begin as after every load of the original (0x4387c7-0x4387e5): Auto End with its full length, when it is switched on, and for Last Player the test 0x4361eb, once. A computer colony that a person takes over in a network load is a human colony from then on: in an autosave its mark "turn ended" becomes 0 with the others, so the person can still give orders in this turn, on top of those that the computer has given; in a game saved during the orders the mark stays set, and the person begins with the next turn. An autosave holds no running countdown, because the end of the orders stops it (0x43640d). The test must come after these marks: while all of them are still set, as at 0x4387e5, it starts nothing, and the computer colonies that are left out do not make it again.
- **Random draws**: the draws of the second round fall away. After a load the game draws as if it had never been closed.
- **Goes with**: SET-2 (the same test 0x4361eb), SET-11, rows Saved games and Loading the autosave.
- **Checked**: read in the code by two readers.

### SET-11 A load from the start menu runs the start of the turn again

- **Original**: A game loaded while another one is played goes on in the orders. A game loaded from the start menu first runs the steps that make a game ready, among them one step of morale for all territories with an owner (0x443127, 0x43fef6) and the clearing of the message log (0x44316f), and then the whole start of the turn (0x443188): the event step (0x448774: with Random Events on, outside the tutorial and from turn 9 a new random event and one more step of every running one, 0x44877d-0x448796), the marks "turn ended" cleared (0x4424f4), reports, the automatic choice of research and the question of surrender. No black-market scandal can come from it, because every load empties the log of the deals first (0x4386f6).
- **In play**: You load a game that was saved after turn 8 from the start menu, and an earthquake strikes at once, although no turn has passed. It is the same one at every such load, because the second generator starts again from the number of the world (0x438753-0x438759). Morale has moved too.
- **Correction**: Every load, also from the start menu, goes on in the orders step, where the game was saved. Nothing that belongs to the start of a turn or of the orders is run after a load: the event step 0x448774, the start messages 0x44269b (which the original runs only from turn 2 on, 0x4431bb), the shipment reports 0x443536, the automatic choice of research 0x442b65, the question of surrender 0x442929, the morale step 0x43fef6, the refresh of the territories 0x441fd2 (it would show other players what was built since the turn began, clear the crop plague sign and replace last turn's colonists), the reset of the victory marks 0x4530cc and the count of the territories and City Centers 0x453109 (SET-22), the look at whether a colony still owns its home territory 0x4428d6, the test for the last human player of a network game 0x443188-0x443199, the box Current Events 0x43727e, the race table 0x41f02c, the seen levels 0x441d36, the clearing of the messages that still wait 0x42b357 (SET-22 keeps them), the automatic workers with the cut of the stocks to 10,000 0x440456, the step of the tutorial 0x44275c (TUT-5), the setup of the computer colonies 0x4120a4 (AI-12), and of the orders step the copy check 0x42fe65, the moves toward a destination 0x4345df and the greeting or visit 0x42b532. What these steps work out is saved instead. Only for a save of the original, which does not hold everything, 0x441fd2 (with the argument 1, as at 0x4387ae, so that it pays and removes nothing), the count of the territories and City Centers 0x453109 (SET-22) and 0x4120a4 run once after reading; 0x4120a4 also for a colony that becomes a computer colony by the load. The message log, the marks "turn ended" and the marks of SET-10 stay as saved (after a load of the autosave the marks "turn ended" of the human colonies are set to 0, SET-10).
  The original also starts the Auto End countdown anew with its full length (0x4387da). In the remake the time already used of a running countdown is saved, Auto End and Last Player alike, and goes on from there. A save of the original does not hold it: there the countdowns begin as in the original (0x4387d1-0x4387e5), Auto End with its full length and for Last Player the test 0x4361eb, once, after the marks "turn ended" stand as SET-10 says.
- **Random draws**: the draws of a second start of the turn fall away. A load makes no draw (the picture of the world is made with a stream of its own, row Which random stream a draw uses), except when a network game is loaded for play outside a network: then the type of each colony that becomes a computer colony is drawn, and its setup may draw (row Which random stream a draw uses). A load inside a running network game can do so too: when slot 3, after the load has moved the colonies to the slots of the players' races (0x4102b6), holds the colony of a person and no player has claimed it, it becomes Techademus (0x41052a-0x410556), and his setup makes one draw (0x411eba; in the original also the one for the opening script, 0x4177a9, which falls away with AI-12). A colony that was a computer already keeps its personality (AI-12). A save of the original also draws the next visit of the Skirineen (SET-18) and, for every Techademus, his 1 in 2 for the research list (0x411eba, AI-12).
- **Goes with**: SET-10, SET-12, SET-13, AI-11, AI-12, row Saved games. Rules .52594, .967007, .968026.
- **Checked**: read in the code by two readers.

### SET-12 Running random events are neither saved nor cleared

- **Original**: The list of running events (0x5749a0, 25 records of 28 bytes) is not in the saved game, and nothing empties it: the reset before a new game or a load (0x44195c) clears only what lies behind it (from 0x574c5c on). Their traces are saved: the plague mark of a territory (+0x1c bit 0x20) and the ion storm (0x571da0 bit 0, saved in the header).
- **In play**: Load a game or start a new one, and the plagues of the game before go on in the territories with the same numbers (from turn 9 on, with Random Events on and outside the tutorial). Close the program, start it again and load: the plague sign of a territory stays until another plague there ends (0x447f9f-0x447fa2), and an ion storm lasts until the next one would begin (0x4483b8). An ion storm of the game before also blinds the satellites of a new game, until the first event step in turn 9, without Random Events for good (0x571da0 is written only at a load, 0x437623, and at the start and the end of a storm, 0x4483da and 0x448400). Such a mark without a plague is more than a sign: colonists who are moved out of the territory bring a real plague into the target (0x43f72c-0x43f749), and a computer colony that looks for people for a building passes over it (0x416be9; its other move does not ask, AI-54).
- **Correction**: The list of running events is part of the saved game: place in the list, type, territory, turns left and all other values of the record, in the same order. Poisonings that wait for their turn (MIS-1) are in the same list. A load puts the list back; a new game starts with an empty list and without an ion storm. A save of the original holds no events: the list is empty, and the plague marks (+0x1c bit 0x20) and the ion storm (0x571da0 bit 0) are cleared (for the mark of the crop plague see MIS-22).
- **Random draws**: none by itself. After a load the running events draw as they would have without it.
- **Goes with**: MIS-1, SET-11, row Saved games. Rules .958866, .959217, .540015.
- **Checked**: read in the code by two readers.

### SET-13 After a load the units have forgotten where they were going

- **Original**: When units are saved, the places at +0x38, +0x3c and +0x40 are written as territory numbers (0x437c69-0x437c99). The destination at +0x44 is left out and goes into the file as a raw memory address. The reader therefore clears it (0x437d98-0x437d9a).
- **In play**: A unit on a way of several turns still makes the step of the turn in which the game was saved, and then stands still until you send it again.
- **Correction**: Save the destination as a territory number (0 = none) and bring it back. (In a network game of the original only the machine of its player knows a destination, 0x4344c6, 0x4345a2, 0x4345b9; in the remake the server holds them all.) In a saved game of the original it can still be recovered: number = (value - 0x4f241e) / 0x6ce, if that is a whole number from 1 to the number of territories, otherwise none.
- **Random draws**: none. The computer players set no destinations.
- **Goes with**: row Saved games, SET-11 (the move 0x4345df is not made a second time). Rules .450021, .967447.
- **Checked**: read in the code by two readers.

### SET-14 After a load the colony in slot 0 counts one territory too many

- **Original**: The summary of a colony (0x43f4b5) looks at the right number of territory records but starts with record 0 (0x43f4bf, 0x43f510-0x43f53d), which is not on the map. In a new game that record has no owner. A load leaves it filled with zeros, and 0 reads as "owned by slot 0". Everything else in the record is 0, so only the number of territories (0x4b4ce8) is wrong. One rule reads that number (0x450ecd): an Attack or Ghosts task force of 6 or 7 units gets ready to split into two Suicide task forces (0x450b7e, after a wait of 3 to 10 turns) only when its colony has exactly one territory; from 8 units on it does so in any case (and once the wait has begun, 4 are enough, whatever the number of territories, 0x450ed6-0x450ee0). The search for the target of a computer colony's Spy units starts with record 0 too (0x41684e, 0x416912). After a load the record counts as land of slot 0, with a way that is too long, and wins every tie because it is met first.
- **In play**: Hardly visible. It shows only when a computer colony sits in slot 0, for example in a network game that is loaded alone by another player: down to its last territory it keeps its 6 or 7 units together, where it should send them out in two last attacks. And after a load the Scouts of the computers in the other slots can stand still, because they have chosen a place that is not on the map: when no foreign land is in reach this turn and none lies on their own continent, or, on the first continent (number 0), also when there is some farther away.
- **Correction**: Look at the territories of the map only, in both places: records 1 to the number of territories. No territory is missed today, because the record with the highest number is always empty.
- **Random draws**: none by the count itself. When the wait for the split begins, one draw of the first generator is made (0x450b90), as for every such task force. The Spy search draws one number for each foreign territory (0x41699a), once for each Spy task force whose first unit may spy; after a load the original draws one more each time for record 0, except for the colony in slot 0. This draw falls away.
- **Goes with**: item 4.7 (record 0). Rule .344005.
- **Checked**: read in the code by two readers.

### SET-15 A save that fails damages the running game

- **Original**: To save the task forces of the computer players, 0x4380d8 turns their destinations (task force +0x10) from memory addresses into territory numbers in the running game itself (0x43810a, 0x437ffe), writes three pieces, and turns them back (0x438168, 0x43806e). Before that it takes units that no longer exist or have another owner out of the task forces (0x4380e4-0x438108), also in the running game. This has no effect in play: the computers have already acted when a save is possible, and next turn every task force does the same before it acts. If one of the three writes fails, it returns at once (0x438127, 0x438144, 0x438164) and the numbers stay where addresses belong. This holds for the autosave too, which shows no box.
- **In play**: The disk becomes full while the last piece of the save, the task forces, is written (0x438525; when an earlier piece fails, nothing is damaged). The game goes on, but the armies of the computer colonies no longer know where they were going, or the program stops.
- **Correction**: Saving never changes the running game. Make a complete copy of the state first, turn addresses into numbers only in the copy, and write the copy. Whether the write succeeds or not, the running game is the same before and after.
- **Random draws**: none.
- **Goes with**: SET-3 (a second attempt would turn the numbers a second time), SET-24 (the old file), row Saved games. Rule .522741.
- **Checked**: read in the code by two readers.

### SET-16 A damaged saved game is loaded or destroys the running one

- **Original**: The reader of saved games (0x438579) asks only whether each read succeeded, not whether all bytes came, so a file that was cut off loads without a word, with zeros or old values at its end. Numbers in the file are used unchecked: among them the number of buildings (0x437b72), the number of units (0x437d3c) and the length of each message (0x437926-0x437938, read into 1,024 bytes on the stack), so a damaged file can write over other memory. Only two things are tested before anything changes: whether the file opens and whether it begins as a saved game of this version (0x4385b5-0x438627). After that the running game is reset (0x43862f) and the file is read straight into it. If a later read fails, or a message of the file does not fit into the log (0x437978-0x43797d), the box says that the file is corrupt and the quit flag is set (0x4386ae); the autosave is written before that flag is looked at (0x4432eb, 0x4432f5), so after such a load during play AUTOSAVE.SAV holds the half-loaded game.
- **In play**: You load a damaged file. The game you were playing ends, its autosave is overwritten and the start menu comes back (0x4386ae, 0x4432eb); or the game goes on broken; or the program stops. When the file was chosen in the start menu and the box called it corrupt, the first New Game, Quick Start, Tutorial or network game also falls back to the start menu, because the quit flag is still set.
- **Correction**:
  1. Read the whole file and check it before anything of the running game changes: right kind and version, every block there in full, every count and every text length within its limits, every number that serves as an index (territory, unit, building, owner, race, type, technology, number of colonies, size of the world) lies within its range. In a save of the original, unit and building numbers above 0x5fff and numbers found twice are no damage: BAT-5 gives them new ones. A reference to a unit or building that does not exist (any more) is no damage: it counts as none (only the transport of SET-20 goes on counting as remembered). Bytes after the last block are no damage either: the original writes a save over the old file without shortening it (0x438498-0x4384ab), so a good save can end with the rest of an older, longer one.
  2. If a check fails: show the "is corrupt" box. As now, a file of the wrong kind or version gets the box "is not a valid saved game" (0x4385f6), and one that cannot be opened "Could not open file" (0x4385ba). The running game goes on, no autosave is written, and in a network game nothing is sent and nobody leaves (the original sends the file to all machines before anybody has checked it, 0x410651, and a machine that finds no colony of its race in it leaves the session, 0x4105f8-0x410605).
  3. Only when all is well: end the running game and put the loaded one in its place, in one step.
  The original also writes the autosave when a game is left for a New Game or by Exit. That is useful and stays.
- **Random draws**: none.
- **Goes with**: SET-15, SET-24, row Saved games. Item 4.33 (the error box itself can stop the program). Rule .498032.
- **Checked**: read in the code by two readers. No damaged file was tried in the original.

### SET-17 A load takes back the higher City Center target

- **Original**: After a tie the number of City Centers to win goes up (0x57e870, 0x453695). The saved game holds only the number of Game Options (0x47fb4c), and Load Game copies that number over the running target (0x4387b8). The marks "reached the target at the last check" are in the file's header, but they are not read back: a load from the start menu clears them (0x4530cc, called at 0x443108), a load during play leaves the marks of the game played before (.962519), except in a network game, where the load clears them (0x4104eb-0x410501).
- **In play**: After a tie at 3 the message says that 4 are needed now. You save and load, and 3 are enough again. Or: you have held your City Centers for a turn, load the game from the start menu (or in a network game), and have to hold them one turn more. After a load during play the marks of the game played before count, so you can also win a turn too early.
- **Correction**: The running target and the marks are part of the saved game and come back with it. A new game starts with the number of Game Options and without marks. Three steps of loading must not undo this: 0x4387b8, which copies the number of Game Options over the target, is left out; 0x4530cc, which sets the target and clears the marks and is called at 0x443108 also after a load from the start menu, runs only for a new game, and the clearing of the marks after a load in a network game (0x4104eb-0x410501) is left out: when such a load gives the colonies other slots, each mark goes with its colony, as the owners and technologies do (0x4103a4, SET-25). The mark that the game is won (0x57e850), which 0x4530cc clears too, is saved as well; for a save of the original it is 0. For a save of the original the target is the number of Game Options, and the marks are read from its header (+0x5C).
- **Random draws**: none.
- **Goes with**: MIS-6, MIS-8, SET-25, row Saved games. Rules .962519, .966200.
- **Checked**: read in the code by two readers.

### SET-18 A load wipes out the black-market deals and puts off the Skirineen

- **Original**: Every load empties the list of the deals made with the Skirineen (0x441a40 and 0x4386f6, 0x448525) and sets their next visit anew, 20 turns or more ahead (0x4386fb-0x4386fd, 0x42b445). It draws that visit twice (0x441a76 and 0x4386fd), and the second one counts.
- **In play**: Make a deal, save and load: no scandal can come from it any more. And the Skirineen who would have come next turn stay away for a long time.
- **Correction**: The list of deals and the turn of the next visit are part of the saved game and come back with it. A load does not draw a new visit. Both are kept for each player. For a save of the original there are no deals, and the next visit is set as in the original (0x4386fd).
- **Random draws**: the draw for the next visit at a load (rand 0 to 4) is made only for a save of the original, and once.
- **Goes with**: MIS-11, MIS-12, SET-11 (the start of the turn after a load, with its scandals), row Saved games. Rules .965018, .965147.
- **Checked**: read in the code by two readers.

### SET-19 The technology offers of another game

- **Original**: The Skirineen draw their technology offers when the player looks at the list for the first time in a turn (0x42777d, 0x4273be), and remember the turn number (0x47823c). They draw again only when the number is another one (0x4273d2-0x4273dd). Neither a new game nor a load resets it.
- **In play**: Look at the offers in turn 30, load another game that is also in turn 30, and you see the offers of the first game.
- **Correction**: The offers and the turn of their draw are part of the saved game. A new game starts without offers, so the first look draws them. The offers are kept for each player. For a save of the original there are none.
- **Random draws**: the offers are drawn in every game at the first look of a turn. In the original this draw was missing in the case above.
- **Goes with**: row Saved games. Rule .963194.
- **Checked**: read in the code by two readers.

### SET-20 A load takes apart the task forces of the computers

- **Original**: A task force of the kind OwnSeas remembers the Sea Transport that it escorted last (+0x1c) as a memory address. The save writes the address as it stands (0x4380d8), the load takes it back unchanged (0x43817a), but the units have moved to the front of their list. The address can then stand for another unit or an empty place. When a transport is remembered, another one is found this turn, and there is also a sea to attack (one where units of the enemy are seen, or beside one of his Sea Transports, 0x41e9c2, 0x41ea32), the task force does not go with the transport that turn and makes no draw about it (0x41ecc5), where it would have drawn 1 in 2 (0x41ecbc). It then forgets the transport (0x41ece8-0x41ecf0), so the wrong address does harm once only. When none is remembered, it draws 1 in 4 (0x41eccb). Without such a sea in reach it goes with it without a draw (0x41ecae-0x41ecb2). A transport whose place is marked as refused (0x41ecac) is left out in every case. The load also sets the task force number of every unit (+0x36) to 0 (0x437d9d), although the file holds it. The War minister's next follow-up (0x41cc48) then takes all units out of their task forces.
- **In play**: Not visible as such: after a load the computer colonies' warships go other ways than they would have without it, and an army that a computer colony has gathered over many turns falls apart. Its units on land, aircraft and warships gather anew; units aboard a Sea Transport that belongs to no task force are disbanded in the same turn, and so are these ships themselves from the fourth on (0x41b903-0x41b963).
- **Correction**: 
  1. A task force of the kind OwnSeas (13): save the transport (+0x1c) by its unit number (0 = none) and find it again after a load. The number is kept also when that transport has been lost since: no other unit ever gets it (BAT-5), and a transport that is remembered but gone still counts as remembered, as without a load (0x41ecc5). In a saved game of the original the value of this kind cannot be trusted: take none.
  2. For all other kinds +0x1c is a plain number, not a unit: Soften and Pummel keep a mark there (0x41e445, 0x41e8e8), Transport Units the number of units it had last (0x41db85-0x41dba2). Save and load it as it stands, also from a save of the original.
  3. Keep the task force number +0x36 of every unit; a save of the original holds it too.
- **Random draws**: after a load the same as without it. After the load of a save of the original, the first draw about the transport is 1 in 4, because none is remembered (step 1).
- **Goes with**: BAT-5, SET-16 (a reference to a lost unit), row Saved games. Rules .524393, .967083.
- **Checked**: read in the code by two readers.

### SET-21 After a load the computers no longer cross the sea

- **Original**: Each continent has a list of the continents next to it (+0x8) and two steps away (+0xc) and its number of territories (+0x6), in the records from 0x4b8f78 on. They are worked out only when a world is made (0x41fbd8, called at 0x43c28f; 0x41f462, at the landing). The saved game does not hold them, and the reader (0x438579) does not work them out again. After a load they are those of the world made last while the program has been running, or 0.
- **In play**: Close the program, start it and load a game: the computer colonies send hardly any Colonizers or armies over the sea, War asks for no units for other continents (its Shipyards still build some, by the mask +0x5d4, which is saved), and Psycho Psusie and Spyder never change their personality. In the game that was not closed they would.
- **Correction**: After reading a saved game, also one of the original, work out from the map the continents next to each other and two steps away (as 0x41fbd8) and then the number of territories of each continent (as 0x41f462), in this order, because 0x41fbd8 clears the records first. For a save of the remake they can also be saved with the game.
- **Random draws**: none by itself; the computer colonies draw for actions they would otherwise not take.
- **Goes with**: item 4.23 (no limit of 32 continents), row Saved games. Rules .959873, .960712.
- **Checked**: read in the code by two readers. Not seen in play.

### SET-22 Small leftovers of the game played before

- **Original**: Neither a save, a load nor a new game touches these values: the counters of the power shares (0x4b5368), the marks "short of food" (0x4b58c8), War's building site (0x4b6804), the patrol flags (0x4b53c0), the log of shipments (0x5720ec, count 0x47ff74), the player named last by a diplomatic notice (0x478ea4, written and read for notices of kind 3 only, 0x42b12a), the selected unit (0x4d1e70) and how often each diplomacy clip was played (0x4a7724). A load during play also leaves the reaction flags (0x4b53c8), the messages that still wait (0x4bf91c) and the counts of territories and City Centers (0x4a7590, 0x57e854). A running turn countdown (0x47a748, its start 0x4d1e88) goes on too, unless the loaded game has Auto End on: with Last Player on it is counted with the seconds of the loaded game, but from its old start (0x436142-0x436151); when the loaded game has no timer at all, the time counts as used up and the next check ends everybody's turn (0x436140-0x436194).
- **In play**: Small things: the first reports after a new start name shipments of the game before, a message of the old game is shown in the loaded one, a unit is selected that you did not choose, and a computer colony builds one Farm more or less in the first turn in which its ministers work (not while its opening script runs).
- **Correction**: All of them belong to the game: they are saved with it and come back with it, and a new game starts with 0 or empty, the player named last by a diplomatic notice with -1 (nobody). The same holds for a save of the original; the counts of territories and City Centers are worked out again (0x453109). A countdown of the game played before ends with the load; that of the saved game goes on (SET-11). How often a clip was played may be kept for the player instead; it changes nothing but the choice of clips. The selected unit is not saved: nothing is selected after a load.
- **Random draws**: none by itself.
- **Goes with**: AI-23, AI-29, SET-12, SET-18, SET-19 (the same kind), SET-11 (the countdowns), UI-62 (the selected unit), row Saved games. Rules .958866 to .964310.
- **Checked**: the list of the rules (.958866) was made from every writer of these cells; read by two readers.

### SET-23 Sending a saved game to the other machines goes wrong without a word

- **Original**: The host's routine for sending a saved game opens the progress box (dialog 18500) before it opens the file (0x410689). When the file cannot be opened, it shows "Could not open file" and returns without closing the box (0x410850-0x41087d). That text is put together in 100 bytes on the stack without a limit (0x41085d); a path of 83 characters or more overwrites the return address, and the file dialog accepts names of files that do not exist (0x43842c). When nothing of a part of 1 KB can be read, the part is skipped without a message (0x410736, 0x410801); when only some of it comes, it is sent whole, with old bytes at its end (0x410752-0x410769). The other machines load the damaged file.
- **In play**: The host types a wrong file name: the box stands at 0% until it is closed by hand, and in a deeply nested folder the game can crash. After a read error on the disk the machines play different games.
- **Correction**: The remake has no such transfer: a saved game is read by the server and checked completely first (SET-16). When it cannot be read, the player who asked for it gets the message, no box stays open, and the running game goes on.
- **Random draws**: none.
- **Goes with**: SET-16, item 4.33 (the same text in 100 bytes), row Saved games. Interface text .79324.
- **Checked**: read in the code by two readers. Not seen in play.

### SET-24 A save that fails destroys the old save

- **Original**: Save Game and the autosave open the file that is already there and write into it from the beginning (0x438498-0x4384ab). When a write fails halfway, for example because the disk is full, the routine stops (0x43852f). On a full disk the file then holds the new game with its end missing; after another write error the rest of the old, longer one can follow.
- **In play**: You save over your only saved game and read "Unable to save current game". The old game is gone: the file loads as the new game with its end missing, as a mixture of the two, or not at all (SET-16).
- **Correction**: Write the new save completely to another place first, and let it replace the old one only when everything has been written. If a write fails, remove the unfinished one; the old save stays as it was. (Both need room for a moment, so on an almost full disk a save can fail that the original could still write.) The autosave (0x4432eb) does the same.
- **Random draws**: none.
- **Goes with**: SET-3 (trying again), SET-15 (the running game after a failed save), SET-16 (damaged files), row Saved games.
- **Checked**: read in the code by two readers. Not tried in the original.

### SET-25 After a network load in other seats the wars and task forces stay with the old slots

- **Original**: A network load puts every colony into the slot of the player who has chosen its race in the new session; a colony whose race nobody has chosen gets a slot that became free. 0x4102b6 exchanges the player records two at a time, and 0x4103a4 gives the territories (+0x20), the units (+0x8) and the technologies the new numbers of their owners. Three tables that come from the same file (0x43817a-0x4381e2) are left as they were: the enemy masks (0x4b5330, one number for each slot, with one bit in it for each enemy), the odds of the colonies toward each other (0x4b526c, 7 x 7) and the task forces (0x4b6904, 8 for each slot, with their owner at +0xa and their enemy at +0x8). The refuel marks of the territories (+0x6d, one for each slot) are worked out by the load before the change (0x4387ae) and not again after it; only the seen levels are (0x41063d).
- **In play**: A computer colony in slot 1 is at war with you in slot 2 when the game is saved. In the next session you sit in slot 1, so the computer colony moves to slot 2: it is at peace with you and has no task force. Another computer colony that was at war with you is now at war with that computer colony instead. In the first turn the game also judges your aircraft by the refuel places of the colony that had your slot before.
- **Correction**: when the load moves the colonies, everything that belongs to a colony goes with it, by the table old slot to new slot that 0x4103a4 makes (0x4103ca-0x4103fb): the enemy masks (the place and each bit), the odds (row and column), the task forces (the place, the owner +0xa and the enemy +0x8; -1 stays -1), the seen levels and refuel marks of the territories, and every other value or slot number that the save of the remake holds for a colony (among them those of SET-10, SET-17, SET-22, AI-12, AI-53, ECO-1, ECO-10 and MIS-12). A bit or an enemy number of a colony that has left the game is dropped. Only the counters of the unit and building numbers (0x571da4) stay with their slot, because a number that was given out does not change (BAT-5) and the next one of the slot must be higher. For a save of the original the three tables are moved in the same way, and the refuel marks are worked out once more after the change (0x423210).
- **Random draws**: none of its own. After such a load the computer colonies act differently.
- **Goes with**: AI-12 (the opening scripts in the same load), SET-17 (the victory marks), SET-20 (what else a load does to the task forces), UI-20 (the territory selected after such a load), BAT-5. Rule .150875.
- **Checked**: read in the code by two readers. Not tried in play; it needs a network game.

## Interface, sound and pictures

### UI-1 Shut Down does not change the figures shown

- **Original**: the tick handler of Building Production (0x4577e4) changes only the box's own tick (0x57e9d0) and draws the box again. The labor limit uses the tick (0x4571f8, 0x45723b: ticked = 0), but the output figures (0x429d62, test at 0x429d8a) and the limit of an unticked building (0x4280c8, test at 0x4280e1) read the building's own flag (building +2, the bit with the value 4: set while the building works, cleared when it is shut down; housing keeps its limit without it, 0x4280e1-0x4280f0). That flag is written only when the box is closed (0x4574ea-0x457504), before the workers are assigned again (0x4281d3): on OK from the tick, on Cancel from its old value, which is put back first (0x4573cd-0x457446). (The box is there only for a building that uses energy, stands still or waits for materials, 0x457a19-0x457a46.) So a tick on a working building sets only the limit to 0, and clearing the tick of a shut-down building changes no figure at all.
- **In play**: you tick Shut Down and the box goes on showing the full production. You clear the tick of a closed building and it still shows a limit of 0 and no production.
- **Correction**: when the box opens, make one copy of the territory together with its building records (the squares of a territory only point to them). As long as the box is open, every change made in it goes into this copy: the tick, the bars, plus and minus (0x45692e), the locks (0x45784b), Circular Queue (0x4577d5) and Set Port (0x457810). Workers, labor limit, output (0x429d62) and the other readouts of the box are shown from the copy. At every change of the tick:
  1. In the copy, clear this flag of the building when the tick is set, and set it when the tick is cleared.
  2. Take the workers (+0x18) of all buildings of the territory again from the real territory, so that a second change of the tick does not start from the assignment that the first one made.
  3. Run the automatic assignment of workers (0x4281d3) on the copy.
  Bars, locks and the other settings already made in the box stay as they are. As long as the tick is set, plus and minus work out their step from the output that the building would have without the tick, with the workers that it would get then: the output of a closed building is always 0, and 0x456fac, which looks for the share with one step more or less, would answer 100 for plus and 0 for minus. A unit that is added to the queue or taken out of it is still paid or paid back at once in the real building, as now, and goes into the copy too, also where Add Unit raises the units bar to 50 (0x457665-0x457698). For a Colonizer 100 colonists leave the territory or come back to it (0x42977d, 0x429824): the copy then gets the new population (+0x30), and steps 2 and 3 are done again. The energy text stays the table value, as now. Apart from the queue the real building changes only on OK: it gets the settings of the copy in the same order as now (flag, bars 0x445cb7, settings 0x445d30, then the assignment). The tests of Add Unit (the building is not under construction, 0x45759b, it lacks no materials of its own, 0x4575ab, it is not shut down, 0x4575ba) read the copy as well. The tests of the tutorial at OK (steps 20 and 34, 0x457464-0x4574bf) read the copy. Cancel throws the copy away and sends nothing.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-2 A demolished building stays visible to others

- **Original**: what other players remember of a territory is refreshed square by square at 0x441fee-0x442072 (remembered building type at square +0x1a, remembered workers at +0x1d). For an empty square both are cleared, a building one square wide is stored, and a building two squares wide is stored at its top-right square. For the square that holds the record of a two-wide building the routine jumps away (0x442012-0x442013 to 0x442060) and writes neither type, race, labor nor workers (the roads and the kind of the square are still written, 0x442060-0x44206a). If another building stood on that square before, its type stays there. It shows when a building is demolished and a 2 x 2 building is started with its record square on the same place before the next refresh.
  The same mistake stands a second time in the routine 0x42f361. It keeps the building types that the replays of battles draw (square +0x18), for all territories after the orders (0x4432d1) and for a land territory right before its battle (0x42f498). For the record square of a two-wide building it writes nothing (0x42f38f to 0x42f3c1), so an earlier type stays there.
- **In play**: a rival who sees your territory without full sight sees the old building standing inside the new one, in the settlement and in Statistics, as long as the new building stands. In the replays of battles in that settlement everybody sees it so, the owner too.
- **Correction**: in the refresh, for the record square of a two-wide building write +0x1a = 0 and +0x1d = 0, and in 0x42f361 write +0x18 = 0 for it. Everything else stays: the new building is still remembered at its top-right square.
- **Random draws**: none.
- **Goes with**: UI-52 (the same remembered squares; the steps for both together stand there).
- **Checked**: read in the code by two readers.

### UI-3 Details of the last building stay when the list is empty

- **Original**: when a filter that is changed while the box is open leaves the Select Building list empty, 0x45bfc7 fills the list again and calls the detail routine 0x45bd3c with place 0. That routine leaves at once when the place is not below the number of entries (0x45bd4e, count at 0x4af284), so nothing is cleared. OK with an empty list closes the box without a choice (0x45c1ba).
- **In play**: the list is empty, but name, price and materials of a building that cannot be chosen are still shown.
- **Correction**: when the count is 0, the detail routine empties the name (control 14), price (20), labor (21), materials (22 to 26), products (28 to 31) and energy (32), and sets their colors back to normal. OK still closes without a choice. (In the tutorial the tests of the steps 14 and 37 come first, 0x45c16a-0x45c1b0, and keep the box open.)
- **Random draws**: none.
- **Goes with**: UI-26 (the colors of the same fields).
- **Checked**: read in the code by two readers.

### UI-4 Names in the report on battles run together

- **Original**: message 30 is put together at 0x44269c-0x442725: the opening text “We have urgent reports for you from the following battles:” (0x4a16c4), then, for each territory in which the player took part in a battle, its name (once) followed by the text at 0x47fe53. That text is empty; a line end was meant. (It is made from turn 2 on, 0x4431bb. Without such a territory the message does not come, 0x442714.)
- **In play**: with battles in two or more territories the names stand in one string without a space, for example “AlphaBeta”.
- **Correction**: put a line end after each name. Order of the names as now (by territory number).
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-5 Statistics hide the buildings of a territory without owner

- **Original**: the list is made at 0x45803b for the owners -1 (nobody) to 6. For owner -1 the race variable keeps its start value 0, which is ChCh-t (0x45805f), and the race filter for buildings is tested with it (0x45837c). The line with the territory's name is added for such a territory only when units were listed there first (0x4581ff-0x45820d, 0x4582c1-0x458306). A territory without owner has buildings when a Native Shrine stands there from the start (0x43c485), or when its last colonists and units are gone (0x4420aa-0x4420ba).
- **In play**: Native Shrines and abandoned buildings appear in the list only while ChCh-t is ticked, and then at the top of the list, without the name of the place.
- **Correction**: for owner -1 skip the race test at 0x45837c. Before the first building of such a territory add its name line, if View Territories is ticked and the line has not been added yet. The other conditions stay: View Buildings ticked, seen level 3 or more.
- **Random draws**: none.
- **Goes with**: UI-37 (the race filter of the same box).
- **Checked**: read in the code by two readers.

### UI-6 Waiting for players counts those already there

- **Original**: the waiting box writes “Waiting for %d players. Including you, the game now has %d players.” with the wanted number of players (0x47fb48) as first number (0x45a8a1), not the number still missing. The first text, before anyone has joined (“Deadlock is waiting for %d players. Only you have joined so far.”, 0x45a762), does the same. With a start from Mplayer the numbers in both texts are right, but the words of the first one are wrong as soon as somebody has joined, and then the two texts come in turn: the second one has a branch that subtracts (0x45a877-0x45a883), and a timer writes the first one anew every second, for the first 30 seconds, with the number of the service less one (0x410fb2, 0x410ed8-0x410f15), also when others have joined already; the wanted number comes from the service there (0x574970).
- **In play**: a game for four with three present says “Waiting for 4 players”, although only one is missing. In v1.31 practically only a start from TEN comes here: a start from Mplayer subtracts, and the button for a network game of one's own is disabled in the start menu.
- **Correction**: first number = wanted players (0x47fb48) minus players present (0x4dd92c), in both texts; in the first text that is wanted minus 1. With 1 write “1 player”. When the number of players present falls back to 1, write the first text again: the original writes the second one only while more than 1 is present (0x45a865) and the first one only when the box opens (0x45a762), so the old line would stay.
- **Random draws**: none.
- **Goes with**: UI-54.
- **Checked**: read in the code by two readers.

### UI-7 View Combat plays the wrong battle

- **Original**: before the map of the Combat Report opens, 0x435801-0x435829 looks up the battle of the lowest-numbered territory that has one the player may watch. OK (the button View Combat) plays that battle (0x4358e9-0x4358fe). (With the developer switch 0x4d1d14 on, it always takes the first battle of the turn, 0x4357f1-0x4357fa.) A click on the map stores the territory in 0x4af4d4 (0x45f03c), but only the double-click branch (0x43589e) uses it.
- **In play**: with two or more battles you pick one on the map, press View Combat and see another one.
- **Correction**: OK does the steps of the double-click: battle = 0x42f6c7(territory in 0x4af4d4, local player), then play it. Without any click 0x4af4d4 is the first marked territory (0x457e46), so OK then plays the same battle as now. Territories without a battle to watch cannot be picked, as now (0x45f00b).
- **Random draws**: none in the choice. A replay draws for its sounds as before, in the separate stream (row “Timer and interface random draws”).
- **Goes with**: UI-35.
- **Checked**: read in the code by two readers.

### UI-8 The fourth City Center clip never plays

- **Original**: after a new City Center (message 53 for a rival's, 54 for an own one) 0x43658a compares the numbers of City Centers and, when the advisor speaks at all (0x43650a-0x43653a), picks a clip: the player leads 0, level 1, behind 2. For “behind, but this one is ours” clip 3 was meant. The test at 0x4365ec compares the situation number, which is always 10 here (0x43654c), with 54 instead of the message number, so clip 3 is never chosen.
- **In play**: a colony that finishes a City Center and still has fewer than the best other colony hears “We're behind!” instead of “This center is done. We're catching up!”.
- **Correction**: at 0x4365ec compare the message number. Still behind and message 54: clip 3. Still behind and message 53: clip 2. Leading (0) and level (1) are decided first, as now.
- **Random draws**: none.
- **Goes with**: ECO-16 (a repaired City Center brings no message 54).
- **Checked**: read in the code by two readers.

### UI-9 Wrong text for the price of moving colonists

- **Original**: moving colonists costs (amount + 3) / 4 credits, rounded down (0x4347f4-0x434817). The amount is 100, or all of them when the territory has fewer than 200 colonists (0x43471e-0x434731), cut to the room in the target (0x434734-0x434753). When there is no room it is 0 or less. The box for a full territory (0x434838-0x434844) comes only after the test of the credits. When the credits are not enough the box says “You need 25 credits to move each colonist.” (text 0x4a159c), whatever the amount.
- **In play**: the text names 25 credits for one colonist; the true price is 25 for 100.
- **Correction**: write “You need %d credits to move %d colonists.” with the price and the amount of this move. Price, amount and test stay as they are. A full territory gets its own box (text 0x4a15a0), as now: with no room the price is 0 or less, and credits never fall below 0 (0x43fa67).
- **Random draws**: none.
- **Goes with**: ECO-18 (the order of all tests of this move).
- **Checked**: read in the code by two readers.

### UI-10 A drag from the toolbar presses squares on the map

- **Original**: while the mouse moves with the left button held and Shift up, and no picture hangs on the pointer, 0x425b61-0x425b71 calls the press routine 0x425a5b for the point under the pointer. It does not ask where the button went down.
- **In play**: press on the toolbar or the satellite map and slide onto the big map: on the world map a territory is selected, or its units, goods or colonists are picked up, as if clicked (0x434c97-0x434eb5; from the marker of an own territory colonists come onto the pointer, and a release over another own one moves 100 of them, or all when there are fewer than 200, as far as there is room, 0x434649); in a settlement a colonist can be lifted off a building (0x433f18-0x433f81).
- **Correction**: when the button goes down, remember the part of the screen under it (as 0x424ff8 finds it; none for the toolbar and for every other window that lies over the map), also at the second press of a double-click (0x425de4). During the drag repeat the press only while the pointer is in that same part, and not with Shift held, as now. When the button is released, forget the part, and also when the view changes: the second press of a double-click on the world map opens the settlement while the button is still down (0x425e65, 0x434fc5), and the next movement must not press a square there. A picture on the pointer is handled as now.
- **Random draws**: none in the game. A drag onto the satellite map no longer lays out the view anew, so the draws for its moving pictures fall away (first generator, 0x44ac60; in the remake the separate stream).
- **Goes with**: UI-11 (the toolbar side), UI-13 (which part counts), TUT-3.
- **Checked**: read in the code by two readers.

### UI-11 Toolbar buttons react to the wrong clicks

- **Original**: button down (0x44c375) marks every toolbar button that contains the point and is not gray (0x44c396) and stores its id in 0x4816d8; toggles act at once and store no id (0x44c3d2-0x44c3e0). Neighbors overlap by one column of pixels, so two can be marked. While the mouse moves (0x44c564), every button under the pointer that is not gray and has the stored id gets its whole flag word set to 1 (0x44c586-0x44c5d5). Most buttons have id 0, so the press walks along. Toggle Units/Stockpiles shares id 99 with Demolish Building; it loses its toggle bit (0x8000) that way and is no toggle until the program ends. (That needs a press on Demolish Building that ends outside the toolbar, and then the world view: button up on the toolbar always clears the stored id, 0x44c547.) Pause Battle in the battle view (0x481584) has the same id and can lose its bit in the same way. Button up (0x44c48b) runs every button at the point that is not gray, has the stored id and is marked as pressed (its flag word is 1, 0x44c4fd-0x44c502), which the press or the moving pointer has done. The toolbar does not hold the mouse, so a release outside is not noticed.
- **In play**: slide from one button to another one with the same id (0 for most of them) and release: the second one runs. A click exactly between two can run both. Release outside and the button stays pressed.
- **Correction**: remember the button itself, not its id. A point belongs to one button only; the shared column belongs to the right-hand one, which is drawn last, for the balloon help too (0x44c701 takes the left-hand one there). Gray buttons take no press, as now. Toggles act at the press, as now, wherever the button is released. Any other button acts only when the mouse is released on the same button; every other release, also outside the toolbar, cancels it and draws it unpressed. Moving changes only the pressed look, never the toggle bit.
- **Random draws**: none.
- **Goes with**: UI-10, UI-47, UI-63 (the pressed look of Toggle Units/Stockpiles), UI-64 (quick clicks).
- **Checked**: read in the code by two readers.

### UI-12 Menu items stay gray or become active wrongly

- **Original**: when the menu opens, 0x44465d-0x444672 grays Load Game (command 120) if the game is a network game (0x4dd928) and another player is the host (0x47fab8). Nothing makes it active again. New Game (110) is grayed next to it (0x44467e), but only when the program was started from Mplayer. Separately, the end of a battle replay makes all menus active (0x4357a8) without asking whether the tutorial runs, which had grayed every menu except File (0x44d021). The same menus also stay gray when, during the tutorial, a game saved in the tutorial's world is loaded: the load ends the tutorial (0x4419c0), but the part that would make them active (0x440fdf, 0x44d139) is passed over for a save of the same world (0x438712-0x43871c).
- **In play**: after a network game hosted by someone else you cannot use Load Game in a new game until the program is restarted. In the tutorial, a battle replay, should there be a battle to watch, opens all the menus that should be closed.
- **Correction**: do not store gray states. Each time a menu is shown, work out every item from the present game: Load Game is gray only in a running network game in which the player is not the host. While the tutorial runs, its rule for the menus applies, also after a replay. While a battle replay runs, all menus but Map are gray (0x435773), and in Map the nine items of 0x4446b3-0x44475d, as now. (New Game is gray only in a game started from Mplayer, which the remake does not have.)
- **Random draws**: none.
- **Goes with**: TUT-4 (which items the tutorial leaves active), TUT-5 (a tutorial that goes on after a load).
- **Checked**: read in the code by two readers.

### UI-13 The hidden stats bar still answers

- **Original**: 0x424ff8 finds the part of the screen under the pointer by testing the rectangles of the five parts (0x477edc + 0x20 x part). It does not test whether the part is shown (0x477ed4 + 0x20 x part). (In the battle view it always answers "none", 0x425000.) Hiding a part clears only that mark (0x424eac-0x424ebe); its rectangle keeps the old place.
- **In play**: with the stats bar switched off, clicks (only those on the satellite map, 0x425a5b, 0x425de4), right-click help (not in the tutorial, 0x425b99) and balloons still work at places where it used to be, wherever the map does not cover them.
- **Correction**: 0x424ff8 skips every part that is not shown.
- **Random draws**: none.
- **Goes with**: UI-10.
- **Checked**: read in the code by two readers.

### UI-14 Stats bar: numbers and stockpiles out of place

- **Original**: 0x424691-0x42469b measures the height of the colonist count before the number is written (0x4246ac), so it measures what happened to be in memory. The count of unhappy icons beside it stands at the same height. In the stockpile part each number is written into 8 bytes (0x4249ce-0x4249e4). A number that needs more, from 1,000,000 on (a territory holds 10,000 of a resource at most, so this takes 100 full ones), runs into the step between the rows, and the stockpiles after it are drawn in wrong places.
- **In play**: the colonist count sits a little too high or too low now and then. With a million or more of one resource the rest of the stockpiles jumps away.
- **Correction**: write the text first, then measure and center it. Give the numbers as much room as they need.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-16 The gray pattern on End Turn and on some waiting units is shifted

- **Original**: a disabled toolbar button is covered with a pattern of 32 x 32 pixels (0x484314, row length 0x484310). 0x44c0b1-0x44c0d8 copies it in one piece as wide as the button less 4. End Turn is a wide button, so the copy is more than 32 pixels wide, and every column past the 32nd shows the pattern's next row. The settlement view does the same with the picture of a finished unit that waits in its building (0x4313c6-0x4313ed): the copy is as wide as the picture plus 4. Four pictures are wider than 28 pixels: the SAM Trooper of the ChCh-t (29) and of the Tarth (31), the Assault Trooper of the Tarth (31) and the Shockwave Carrier (29).
- **In play**: while End Turn is disabled, the right part of its gray pattern does not fit the left part. On the four waiting units it is only the last 1 to 3 columns.
- **Correction**: repeat the pattern every 32 pixels across (and down, if ever needed), starting at the same corner as now, at both places. The other buttons and pictures look as before.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-17 The selected unit of a stack is drawn twice

- **Original**: on the world map the normal pass draws unit i of the n units of a stack at place n - 1 - i (0x4310b4, 0x43110f, 0x43118a, 0x4311e5). After that 0x430fb5 draws the selected unit again, but at place i (0x430ffb-0x431068). The frame and the number of moves stand at a fixed point of the stack, whichever unit is selected (0x430db8-0x430ddc). Only the middle unit of an odd stack has both places the same.
- **In play**: select a unit in a stack of two: its picture lies over the other unit too, so the selected one is seen twice.
- **Correction**: in 0x430fb5 use place n - 1 - i, where n is the number of units of the same stack (same kind of stack and same side, as counted at 0x430f04).
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-18 The crop plague sign is missing without Wood

- **Original**: the stockpile view of the world map (0x431a73-0x431c02, for a territory that the player sees at level 2 or more, 0x431e08 in the view from above, 0x43311c in the other) goes through ten places. It skips a place with an amount of 0 (0x431b4a). The crop plague sign (territory +0x1c bit 0x40, tested at 0x431b8e) is drawn inside the drawing of place 1 (counted from 0), which is Wood, so it is skipped with it.
- **In play**: a territory with a crop plague and no Wood in stock shows no plague sign.
- **Correction**: at place 1 test the plague flag also when the amount is 0, and draw the sign at the same point as now: the point of place 1, less 32 pixels across and 16 up, plus the picture's own offset (0x431b9e-0x431bc5). Picture and number of Wood are still left out at 0. The sign shows only in the stockpile view and from seen level 2 on, as now.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-19 A race marker at the top edge of a map in a box is cut wrongly

- **Original**: 0x44b5d8 draws a marker with its lower edge at a given row. When its top would lie above row 0, 0x44b5ee-0x44b5f9 cuts the height and sets the row to 0, but still copies from the first row of the picture. So the lower rows are lost and the upper ones move down.
- **In play**: on the maps of the Combat Report and of the boxes in which a territory is chosen (0x44b6e9, 0x44b719), markers of territories at the upper edge stand too low and lack their lower part. On the satellite map (0x44b732) it does not come up, because that map begins 12 rows below the edge of the window (0x424ed6) and its markers are only 11 rows high.
- **Correction**: when the top row y is negative, begin the copy -y rows further down in the picture, draw at row 0 and shorten the height by -y. This holds for all three kinds of marker (calls at 0x44b6e9, 0x44b719, 0x44b732).
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-20 The wrong territory is highlighted after loading

- **Original**: the highlight on the world map is a mark in the territory record (+0x1c bit 0) and is saved with it (the satellite map frames the selected territory by its number, 0x44b825, and is right). After loading (0x437ec8), 0x4427f7 makes the home territory the selected one (0x478014) but does not touch the marks. Selecting another territory (0x435117) clears only the mark of the one selected before, and changes no mark when the same one is chosen again (0x435120); a press on the world map sets the mark of the pressed one in any case (0x434ece-0x434ee8). So the old mark stays until that territory has been selected and left once. In a network load this choice (0x4427d3-0x442824) also comes too early: the file is read and the territory chosen at 0x410578, and only then are the colonies moved to the places of their players (0x41057d).
- **In play**: after a load that builds the world anew, the territory selected when the game was saved is still bright, while the reports and commands work on the home territory. After a load of the game that is being played they work on the territory selected before the load. After a network load in which the players sit in other places than before, the selected territory is the home of the colony that stood in the player's place in the saved game, not the player's own.
- **Correction**: do not save the highlight. Show it always on the player's selected territory and on no other. When a load builds the world anew, select the home territory of the player's own colony and center the map on it; without a home territory, the choice at 0x44282c-0x442886 stays. A load of the game that is being played does not come there (0x43871c) and keeps the territory selected before the load, as now; the highlight goes to that one.
- **Random draws**: none.
- **Goes with**: UI-60 (the same load), SET-25 (what else moves with the colonies), decision row “Saved games”.
- **Checked**: read in the code by two readers.

### UI-21 Roads look different when selected

- **Original**: a road piece has two pictures. The plain isometric map (0x432459-0x432465) and the top-down map (0x4315c7-0x4315d9) choose with (x * y * links) & 1, where x and y are the place of the cell on the screen and links is the road byte of the cell. The highlighted isometric drawing (the selected territory, or one that is marked in a choice of territories, 0x432fdc) uses (x + y + links) & 1 (0x4327ce-0x4327d9). It also lightens road pixels at the start of every second row (0x43281b-0x432851) but no others. (The top-down map asks whether the territory is the player's own, 0x431d89-0x431da3, and the isometric map does not, 0x432fe5, 0x43302d. That makes no difference: links are laid only in the player's own territories, 0x448b3e-0x448b48, 0x4489de, and all of them are laid anew at every end of turn, 0x448c8b.)
- **In play**: roads change their shape when you select their territory and get a few light dots at the edge.
- **Correction**: in the highlighted drawing choose the picture with (x * y * links) & 1, as the other two do. Never lighten a road pixel; only the ground under and beside it is lightened. Both maps go on showing the roads of the player's own territories only; the server sends no others.
- **Random draws**: none.
- **Goes with**: decision row “Drawing faults” (no missing roads).
- **Checked**: read in the code by two readers.

### UI-22 Two extra pixels under some map diamonds

- **Original**: 0x454d8d draws one column of a raised diamond. For a height of n + 1 rows, after the cuts at what is already drawn in this column (0x454dbd-0x454dcc) and at the edge of the view (0x454dcd-0x454ddd), with n even and at least 2 it draws one pixel and then n / 2 + 1 pairs (0x454e04-0x454e22), two pixels more than the column has. The highlighted map cells, the cells with roads and the settlement ground use this routine; the plain cells do not.
- **In play**: here and there two dots too many show below a column of the ground, for example when a territory is selected.
- **Correction**: draw exactly as many rows as the column has: one pixel and n / 2 pairs.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-23 The energy shortage sign shows today's state

- **Original**: 0x44aa8f-0x44aad5 draws the sign from the real building (square +0x14) and the present energy supply (0x44a026). It asks neither whether the player has full sight nor whether a replay runs (0x478f44), although the building pictures right before it do (0x44a961, 0x44a9ac). Nor does it ask whether the building is finished (0x44a054 reads the energy use from the building table), while a building counts as switched on from its start (0x42910c) and the energy use is added up for finished ones only (0x43fac0). (A replay comes here only for a battle on a settlement; one in the open field ends before, 0x44a6ee-0x44a712.)
- **In play**: on a rival's settlement you know only from an older report, the sign shows what is true now. In a battle replay it shows today's shortage in a battle of the past. Even over a building that is still under construction the sign can stand, although such a building uses no energy yet.
- **Correction**: draw the sign only when no replay runs, the player's seen level of the territory is 4 and the building is finished (+0x14 is 0). The tests of the sign itself stay (the building is switched on and uses energy, and the supply is below 100 percent, 0x44a035-0x44a05b). For this sign the server sends the state of the supply only in that case. The energy icon beside a settlement on the world map is another picture (0x431a22-0x431a63): it needs the same number from seen level 2 on, for the territories of rivals too (0x4318cc), and stays as it is.
- **Random draws**: none.
- **Goes with**: UI-59 (the icons on the world map).
- **Checked**: read in the code by two readers.

### UI-24 Colonists hidden behind their building

- **Original**: the figures in front of a housing building get the depths D + 99, D + 98 and so on downward, one each (0x44ae38, 0x44ac1c-0x44ac25), where D is the base depth of the square. Everything up to depth D + 75 is drawn before the building (0x44a94f, 0x4219d9). So the 25th figure and all after it are covered by the building.
- **In play**: a full ChCh-t Luxury Housing has 30 colonists but shows 24.
- **Correction**: draw all figures of a building after the building and after its moving picture, which is drawn over it (D + 76, 0x44ae03; there is one only while the building is switched on and Show Flat Buildings is off, 0x44adb6-0x44adc3), in the same order among themselves as now: the last one placed first, the first one placed last, on top.
- **Random draws**: none.
- **Goes with**: decision row “Drawing faults” (every colonist).
- **Checked**: read in the code by two readers.

### UI-25 An accepted sale offer can still end as declined

- **Original**: when the buyer presses OK, answer 2 is sent and the box stays open with both buttons active (0x455633-0x45564b). Cancel after that sends answer 1 (0x45564d) and overwrites the same cell (0x57e9a0 + 4 x seller). The seller's computer looks at that cell only every half second (0x4553b8-0x455400): 1 means declined, 2 makes it send 4 and carry out the sale.
- **In play**: you accept, press Cancel before the seller's computer has looked, and the sale is refused although you accepted.
- **Correction**: the server keeps one state for each offer: open, accepted, declined or withdrawn. The first valid answer that reaches it decides; every later one is ignored. After OK both buttons of the buyer are inactive until the result comes. At “accepted” the server carries out the sale at once and tells both sides the result. A buyer who leaves counts as declined, a seller who leaves or presses Cancel first counts as withdrawn. An offer that is still open when the turn ends counts as withdrawn, and open offers are not saved.
- **Random draws**: none.
- **Goes with**: MIS-5 (what both sides are told).
- **Checked**: read in the code by two readers.

### UI-26 Select Building colors a City Center by the wrong amounts

- **Original**: the amounts shown come from 0x4295cd, which for a City Center (type 0x21) multiplies the credits and materials by the number of City Centers the colony has, and halves the credits when it has none. The colors are worked out from the base table 0x497f1c instead (credits 0x45c361 and 0x45c38a, materials 0x45c431-0x45c45f).
- **In play**: with two or more City Centers the next one can stand there in the color for “you can pay this” although the credits or materials do not reach. The first one can be red although the credits do.
- **Correction**: compare with the amounts shown. Price: red when the credits are below it, yellow when they cover the price but not price and shipping (0x57f3d8) together, otherwise normal. Each material: normal when the stock of the territory covers it, yellow when only the stock of the whole colony does (0x4436ab), otherwise red. The needed technology, which stands after the materials, keeps its own color: red as long as the colony does not know it, otherwise normal (0x45c3bd-0x45c3fa). For metal compare its value (0x443684: iron 1, steel 5, endurium 5, triidium 10), as now.
- **Random draws**: none.
- **Goes with**: UI-27, ECO-6 (the shipping fee shown).
- **Checked**: read in the code by two readers.

### UI-27 Build Unit does not warn about the shipping

- **Original**: the price shown includes the shipping (0x447862-0x44788f; none is added when some material cannot be brought at all, 0x44786f), but 0x447cb8 colors it red only when the credits are below the price without shipping, and knows no other color.
- **In play**: with credits for the unit but not for the shipping the price looks affordable.
- **Correction**: the price is red when the credits are below the unit's price, yellow when they cover the price but not price and shipping together, otherwise normal.
- **Random draws**: none.
- **Goes with**: UI-26, ECO-6.
- **Checked**: read in the code by two readers.

### UI-28 Advice in Build Unit reads “%d Labor”

- **Original**: the Advice button gives the message box the text at 0x4a1900 (“%d Labor”, 0x447c02-0x447c17). The help text written for the box stands right after it at 0x4a1904 and is used nowhere.
- **In play**: Advice shows the two words “%d Labor”.
- **Correction**: show the text of 0x4a1904: “To add a unit to your buildings unit queue, highlight the unit and select Build.” and, after an empty line, “To view all units in the game, select 'view all units'”.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-29 Wrong firing rate and range in the unit information

- **Original**: the lines about a unit are written by one routine (0x455e35) in three boxes: the unit information (0x456205), Build Unit (0x4478e8) and the Skirineen's units for hire (0x427bad). It takes the firing delay and range from the routines the battle uses. These raise the delay -1 of a warhead (types 16 to 18) to 0 (0x423f50) and its range 0 to 2 (0x423fbc). So it shows the list entry “500” with “ round/sec.” and “0.3 squares”; the two texts “Does Not Shoot” (lists 0x4a1860 and 0x4a1888) are never reached. The ending without s is given to list place 1, which is “500” (0x455ef1), and not to the entry “1” (firing delay 5).
- **In play**: a warhead, which never shoots, reads “500 round/sec.” and “0.3 squares”; some units read “1 rounds/sec.”.
- **Correction**: in 0x455e35, so in all three boxes. If the unit table has firing delay -1 (0x498540 + 24 x type, +0x16), write “Does Not Shoot” without a unit. If it has range 0 (+0x17), write “Does Not Shoot” for the range. For “No Unit” (type 0, which Build Unit shows when its list is empty) leave these lines empty. Use “ round/sec.” only after the text “1” and “ rounds/sec.” after every other number. The battle routines 0x423eab, 0x423f19 and 0x423f6e stay as they are.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-30 Health below 0%

- **Original**: the box Unit Orders shows 100 - damage x 100 / defense (0x456180-0x4561a5). The defense used is halved while the colony cannot pay its units (0x423e81), but the damage is not. A unit with damage above half its full defense gets a negative number.
- **In play**: a badly damaged unit of a bankrupt colony reads, for example, “-40%”.
- **Correction**: show 0 when the result is below 0.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-31 Dragging from one production bar onto another changes both

- **Original**: the five bars of Building Production share one mark “button is held” (0x4aef8c). It is set at a press on any bar (0x456b9b) and cleared when the button is released over a bar (0x456baa) or the box is opened again (0x457905). While it is set and the button is held, every bar the pointer crosses takes the share under the pointer, as far as the locked bars leave it (0x456bb6-0x456bcd, 0x4569af-0x4569d2), except a locked one (0x45694d-0x456955) and one beside which all others are locked (0x4569a7), or the locked ones fill the 100 already (0x4569af). The bars do not hold the mouse.
- **In play**: drag from the food bar down to the wood bar and both change. Release beside the bars, come back with the button held for something else, and the bar moves again.
- **Correction**: a drag belongs to the bar where the button went down. Until the button is released, anywhere, only that bar follows the pointer: left of it 0 percent, right of it 100 percent, above and below it the share of the pointer's column. The routine that shares out the rest among the other bars (0x45692e) stays.
- **Random draws**: none.
- **Goes with**: TUT-11 (bars that refuse a click in the tutorial must not begin a drag).
- **Checked**: read in the code by two readers.

### UI-32 The construction readout could say “-1 turns”

- **Original**: with an output of 0 the text is “Never” before anything else is looked at (0x45686b-0x456882). Otherwise, for a building that is finished, the turns to its upgrade are (labor needed - labor done + output - 1) / output (0x4568a6-0x4568c1); for one under construction (labor left + output - 1) / output (0x456893-0x4568a0). 0 reads “Finished”, 1 “1 turn”, others the number and “turns”. The labor needed comes from 0x42864f, which gives -1 when no further upgrade is possible. With an output of 1 the result is then -1.
- **In play**: not to be seen in v1.31: the wrong number stands only in the formula. For a finished building the row with the readout exists only while an upgrade is possible (0x429b15-0x429b2e, 0x4570d7-0x45711c), and this is worked out anew before the orders (0x443265), after a load (0x4420df) and when a site is finished (0x42a65c). The correction keeps a game that is built from the formula from showing “-1 turns”, or a number still lower when labor was already spent on an upgrade that is no longer possible (0x4285cf).
- **Correction**: when nothing is left to build (labor needed less labor done is 0 or less, also for the -1 of 0x42864f) the text is “Finished”, whatever the output is. Otherwise “Never” with an output of 0, else as now.
- **Random draws**: none.
- **Goes with**: UI-45 (the same readout for research).
- **Checked**: read in the code by two readers.

### UI-33 Esc does nothing in About Deadlock

- **Original**: the box closes only on the button with id 1 (0x455bba). Esc and the close box send id 2, which is ignored.
- **In play**: About Deadlock can be closed only with OK.
- **Correction**: id 2 closes the box in the same way as id 1.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-34 Two misspelled texts

- **Original**: the text at 0x4a14a0 reads “ResearchCost” (used at 0x42771e). The title at 0x4a1220 reads “Oolans Advice” (used at 0x457625, for the box “Only four units may be queued”), while the same title elsewhere reads “Oolan's Advice” (0x4a1054).
- **In play**: the two words are printed that way.
- **Correction**: write “Research Cost” and “Oolan's Advice”.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-35 Previous Battle skips battles in which the colony only took part

- **Original**: Next Battle (0x452de5) stops at a battle in which the player defended (record +6) or attacked (+8), or in which a unit of the player took part on another colony's side (bit of the player in +0xa, 0x452e12-0x452e23; set for the owner of every unit on the field, 0x42bdbf). Previous Battle (0x452e42) tests only +6 and +8. The same routine decides at the start of a replay whether there is a previous battle (0x452ee5).
- **In play**: going forward you see a battle between two other colonies in which a unit of yours took part, for example a missile you had fired at that territory. Going back you do not, and at the battle after it the button for going back may be inactive.
- **Correction**: give 0x452e42 the same three tests. The button Previous Battle is active when this search finds one.
- **Random draws**: none.
- **Goes with**: UI-7.
- **Checked**: read in the code by two readers.

### UI-36 Cancel in Personal Settings keeps the changed volume

- **Original**: the two volumes are written at once at every change (0x45d2db, 0x45d2f4), so that one can hear them. All other settings of the box have working copies that only OK writes back (0x45d5ad-0x45d61f). Cancel just closes the box (0x45d625).
- **In play**: change the volume, press Cancel, and the new volume stays.
- **Correction**: remember both volumes when the box opens. A change still sounds at once. Cancel and Esc put both back and set the sound output to them.
- **Random draws**: none.
- **Goes with**: UI-48, UI-49 (the same box).
- **Checked**: read in the code by two readers.

### UI-37 Statistics opens on the race of an earlier game

- **Original**: the race filter of Statistics (0x4af04c) is set to the player's own race only the first time the box is opened after the start of the program (mark 0x4af054, 0x458471-0x45848e). Nothing clears that mark for a new game.
- **In play**: play as Tarth and open Statistics, then begin a new game as Humans and open it again: it lists the Tarth, or nothing when no Tarth play.
- **Correction**: at the start of every game (new, tutorial, joined, and after every load) set the race filter to the player's own race. Within one game the player's choice is kept, as now.
- **Random draws**: none.
- **Goes with**: UI-5.
- **Checked**: read in the code by two readers.

### UI-38 Hits on buildings and explosions sound from the left

- **Original**: the direction of a sound is worked out from the place on the screen (0x452074). For explosions of buildings and warheads (0x45254c, 0x4525c4) and hits on buildings (0x452b24, 0x452b38) the place is read from the new effect picture's field +0xe, which is filled only when the picture is drawn (0x421569). A new picture has 0 there, because its record is emptied when it is freed (0x4213b6). So the place is always the left edge of the screen, or a little outside the view. The hit on a unit works it out correctly (0x4526dd-0x4526e9), and so does the end of a unit (0x452b50).
- **In play**: in a battle replay, in stereo, every hit on a building and every explosion of a building or warhead comes from the left loudspeaker, also at the right edge of the screen. Only the blow of a Juggernaut on a building has its right place (0x452a38).
- **Correction**: at the three places take x = (field +6) / 256 plus the x offset of the effect's first picture (first word of the record at +0x16), as at 0x4526dd-0x4526e9 (that record is always there for these effects, 0x4217ef), and give it to 0x452074.
- **Random draws**: none. The sounds draw their pitch as before.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-39 The Juggernaut's engine goes on after Mind Control

- **Original**: when Mind Control succeeds, 0x42ec71-0x42ec7c should end the engine sound of the unit that is taken over. It tests and names the unit that used Mind Control (always a Command Corps, never a Juggernaut), so nothing is ended.
- **In play**: in a battle that is watched the engine sound of a Juggernaut can go on after it has changed sides.
- **Correction**: test and end the sound for the unit that is taken over, before its side changes (0x42eca4 or 0x42ecbd). Its new side decides whether it is still a Juggernaut (0x424132 reads the race of the new side): with the standard race abilities the Re'Lu have none, so it goes on as infantry without this sound. With other race abilities (All have best, 0x41f0cd) the new side can have Juggernauts too; then an attacking unit stays one, and its sound begins again when it next chooses a target away from its building (0x42d6e8-0x42d6f6). One that now defends does not, because its order becomes Attack Normal (step 2 of BAT-1).
- **Random draws**: none in the battle itself. In a battle that is watched only two engine sounds can run at a time, so another Juggernaut can now start its own, with draws of the first generator (0x452902-0x45294b; in the remake the separate stream).
- **Goes with**: BAT-1 (which side the unit joins).
- **Checked**: read in the code by two readers.

### UI-40 The ChCh-t advisor names the wrong eliminated colony

- **Original**: when a colony is eliminated, the ChCh-t advisor, when it speaks at this message (0x436521-0x43653a; the message is shown only while Change Borders stands as at the start of the program, MIS-18), plays one of the clips 75 to 81, chosen by the race that is gone (table 0x47853c, situation 29). Clip 79 is played for the Re'Lu and says “Say farewell to the Tarth!” (file CELIMB). Clip 80 is played for the Tarth and says “The Re'Lu flee!” (file CELIMF). A third slip is in the words shown: clip 76, played when the Cyth are gone, has the text 1069 “Good-bye Chcht!  Good-bye!” (UI-61).
- **In play**: a ChCh-t player can read (what the voice says was not heard for this list) that the Tarth are gone when it was the Re'Lu, and the other way round.
- **Correction**: exchange the two: Re'Lu gone plays CELIMF, Tarth gone plays CELIMB, each with the words that belong to its film. The other five stay.
- **Random draws**: none.
- **Goes with**: UI-61.
- **Checked**: read in the code by two readers; texts compared with the clip list.

### UI-41 No music after loading a game of another world during play

- **Original**: after loading, 0x43870c-0x43871c compares the 20 bytes of world settings (0x47fb60) with those of the running game. These bytes hold the number of the world too, so they differ for practically every game but the one being played. Then everything is closed and built again (0x440fac), and that also stops the music (0x440fd0). The music of the race is started only at the beginning of a game, which includes a load from the start menu (0x443174), and at the end of a replay (0x452f8e), not after a load during play (0x444e26).
- **In play**: during a game, load a saved game of another world, and there is silence until a battle is replayed or a new game begins.
- **Correction**: after every successful load call the start of the race music, as at 0x443174 (0x44f52c), also when music is switched off. This routine notes that the race music is to play (0x4a04b4 = 2), ends the pause, and ends music of another kind that is playing (0x44f592); whether music is switched on is asked later, when a track is to begin (0x44f60b). So nothing sounds while it is off, and a player who switches it on after the load hears it (UI-49). When the race music is noted already, the routine does nothing, and the music goes on.
- **Random draws**: one for each track picked (0x44f66f) and one for each pause (0x44f62f), all from the separate stream; the course of the game does not change.
- **Goes with**: UI-49, decision row “Saved games”.
- **Checked**: read in the code by two readers.

### UI-42 A key closes a later clip too

- **Original**: 0x454402 sets the mark 0x47fa8c to 1, plays a pop-up clip and waits. A key or click clears the mark and closes all clips (0x4411fb-0x44121d). When the clip ends by itself (0x45445b-0x45446d), or is not shown at all (Video Playback off, 0x45401f, or not opened, 0x454439-0x45446b), the mark stays 1. So the next key or click still counts as “close the clip”, whatever is playing then.
- **In play**: Seldom seen. The mark is read only where the program waits outside its boxes (0x4411b8, 0x43cb2d, 0x454452), not in the boxes in which the advisor speaks. A case worked out from the code: the victory movie has ended by itself, you begin a new game, and a key pressed while the world is being made stops the movie shown there.
- **Correction**: set the mark to 0 on every way out of 0x454402: closed by the player, ended by itself, not opened, or program ending.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-43 A settlement keeps its old background sounds

- **Original**: the background sounds depend on the size of the settlement: 8 or more buildings with a finished one of family 2 to 4 among them, 5 or more buildings, 3 or more, or fewer (0x44efd4; unfinished ones count). They are chosen when the settlement view opens, but only if another settlement was shown last, in a replay too (0x44b31a-0x44b34f), or at the turn change while the view is open (0x442124-0x44213c).
- **In play**: you look at a small settlement, spend some turns on the world map while it grows into a town, open it again and still hear the wilderness.
- **Correction**: choose the sounds (0x44f431) every time the settlement view opens, whichever settlement it is. If the choice is the same as the one playing, the sounds go on without a break.
- **Random draws**: none in the choice. The sounds themselves draw as before, in the separate stream (row “Timer and interface random draws”).
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-44 Use Enlarged Talking Heads is not remembered

- **Original**: the setting (0x47fadc) is written to the settings file (byte +7, 0x43cdd7) but not read back at the start (0x43ce4f reads its neighbors only). The program starts with its default, on.
- **In play**: switch it off, start the program again, and it is on.
- **Correction**: read it with the other settings. Without a stored value it is on.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-45 A finished research project shows "Never" or "1 turn"

- **Original**: 0x44dd4f works out the turns: cost less progress; 0 left gives -1 (0x44dd8a, 0x44ddb0), no research points gives 0, points at or above the rest gives 1 (also when the progress is already above the cost, so the rest is below 0), else the rest divided by the points, rounded up. The Research box writes "Never" for every result of 0 or less (0x45ab39) and looks for "Finished" (0x4a11f8, result below 1) only among the results above 0 (0x45ab3d), so that text can never show. The Statistics report writes "Never" for 0 and "No Project" for -1 (0x458ba8-0x458c22).
- **In play**: a finished technology shows "Never", or "1 turn" when more points were spent on it than it cost and the labs still make some. Statistics would read "No Project" for it or, when more points were spent on it than it cost, "1 turn" (when the labs make some) or "Never" (when they make none); but it shows only the present project, and a finished one is replaced before the player can open it (0x442b65), so this is hardly ever seen there. When every technology is learned and the labs still work, Statistics shows "Current Project: Nothing, ETA: 1 turn".
- **Correction**: four separate results, in this order, for the Research box and for Statistics: (1) only in Statistics: nothing is being researched (player +0x3a = 0): "No Project"; (2) the colony knows the technology, or the progress is at or above the cost: "Finished", whatever the points are; (3) no research points: "Never"; (4) else (cost less progress) / points, rounded up, at least 1: "1 turn" or "N turns". Progress, points and the moment a technology is learned stay as they are. The copy of the number in the colony summary (+0x1c, 0x43f569) is read by nothing, so no computer player is affected.
- **Random draws**: none.
- **Goes with**: UI-46. Once the box describes the marked technology, a learned one is no longer described there, so "Finished" will be seldom seen; the change in Statistics stays visible. ECO-1 (a known technology gets no more points).
- **Checked**: read in the code by two readers. 0x44dd4f was run on its own with twelve cases (progress below, at and above the cost, with and without points, and with no project): results as described.

### UI-46 The Research box describes the learned technology

- **Original**: when the box opens, it lists the technologies the colony can research and marks the present choice if it has a row, else row 0 (0x45ae86-0x45aed6). But the text and picture beside the list are made for the present choice (0x57f2a4) as long as that is not 0 (0x45aedb-0x45aefb), also when it has no row any more. That is the normal case after a project ends: the message "technology learned" (46) in Current Events opens the box while the choice is still the learned technology (0x436b1f, 0x436bb3), because the automatic choice comes later in the turn start (0x443229). (All these messages open the box only when there is still a technology to research, 0x436b2d-0x436b34, 0x436c2f-0x436c36, 0x436cb0-0x436cb7.) The message for a technology from an artifact opens it in the same way when it is the present choice (0x436c04). The one for a technology from defectors was meant to (0x436c85), but it comes without the number of the technology (MIS-17) and so opens the box only when nothing is being researched. OK sends the marked row (0x45af56). The Research Report (0x43561d) and the purchase of the technology that is being researched (0x427651-0x42767d) open the box in the same way.
- **In play**: after "you have learned Electronics" the box shows Electronics again, with "Never" or "1 turn", while the first technology of the list is marked. Press OK and you research that first one, which you were told nothing about.
- **Correction**: in the opening of the box: if the present choice is not 0 and has a row in the list, mark that row; else mark row 0. Then always describe the technology of the marked row, not the present choice. If the list is empty, close the box with its message as now (0x45ae57; the choice "nothing" goes out before that, 0x45ae5f) and describe nothing. OK sends the marked row and nothing when it equals the present choice, as now. Cancel after message 46 or 47 still takes the automatic choice (0x436b07, 0x436bbd).
- **Random draws**: none.
- **Goes with**: UI-45, TUT-2 (same box).
- **Checked**: read in the code by two readers.

### UI-47 Right-click help of six toolbar buttons opens the wrong page

- **Original**: a right-click on a toolbar button opens the help page whose number stands in the button's record (first byte, 0x44c465). The help list (0x47d9a0) has its pages in the order 11 Buildings, 12 Demolish, 13 Zoom In, 14 Zoom Out, 15 Help, 16 End Turn. The records carry the numbers of another order: Zoom In 11, Help 12, End Turn 13, Start Construction 14, Demolish 15, Zoom Out 16. The numbers 2 to 10 (Combat Report to Toggle Units/Stockpiles) are right, and the battle buttons have no page (-1).
- **In play**: right-click End Turn and you read about Zoom In; right-click Demolish and you read about Help.
- **Correction**: give the buttons these page numbers, in the world list (0x480c84) and in the settlement list (0x4810a4): Start Construction 11, Demolish 12, Zoom In 13, Zoom Out 14, Help 15, End Turn 16. Combat Report 2, Statistics 3, Research Report 4, Current Events 5, Send Message 6, Skirineen 7, Taxes 8, Morale 9 and Toggle Units/Stockpiles 10 stay. The number has no other use.
- **Random draws**: none.
- **Goes with**: UI-11 (one point belongs to one button, also for a right-click on the line between two buttons).
- **Checked**: read in the code by two readers; all records and the names of the help pages were read from the exe.

### UI-48 The volume reads lower than it was set

- **Original**: a click on a volume readout, or a drag over it (0x45d349-0x45d35a), stores percent x 127 / 100, rounded down (0x45d2bf-0x45d2cc); the readout shows the stored value x 100 / 127, rounded down again (0x45d379-0x45d39c). Every setting from 1 to 99 percent is therefore shown one lower. The first music volume, 100 of 127, shows as 78 percent.
- **In play**: click in the middle of the bar and it reads 49.
- **Correction**: show (stored value x 100 + 126) / 127, rounded down. This gives back exactly the percent that was clicked, for every value from 0 to 100. The stored value (0 to 127), the loudness and the settings already saved stay as they are. The first values then read 79 percent for music and 100 percent for sound effects. The colored bar uses the same number as the text.
- **Random draws**: none.
- **Goes with**: UI-36 (Cancel puts both volumes back).
- **Checked**: read in the code by two readers; both formulas were worked out for all 101 values.

### UI-49 Switching off music or sound does not stop what is playing

- **Original**: OK in Personal Settings only stores the two switches (0x45d5b9-0x45d5cb). With Background Music off no new track starts (0x44f60b) and the track that plays gets no new pieces (0x44e6e6), so it goes on until its two loaded pieces have been played. With Sound Effects off no new effect starts (0x44ec64), but effects that play go on to their end, a looping background sound of the settlement through its whole fade (0x44f098), and the engine sound of a Juggernaut until something stops it (in practice this does not come up: during a replay the box cannot be opened, 0x43576f, and the sound ends with the replay).
- **In play**: you switch the music or the sounds off, press OK, and still hear them for some seconds.
- **Correction**: at OK compare each switch with its value before. Music switched off: end the track and close its file (0x44eee3). Music switched on: set both cells for the pause between tracks to 0 (0x57e150, 0x57e14c), as at the start of the race music (0x44f549), so that the next sound tick picks and starts a track for the present screen (0x4a04b4: 1 title, 2 race, 3 combat, 0 none) without a pause. Sound Effects switched off: stop the settlement sounds (0x44f3c6), the Juggernaut loops (0x4529e9) and every other effect channel. Sound Effects switched on: nothing to do; the background sounds of an open settlement start again by themselves at the next update. A switch that did not change does nothing, and Cancel changes nothing. While a movie or a clip has paused all sound (0x4a04b8 not 0), the music starts when the pause ends.
- **Random draws**: the draws for the music come at other moments: when it is switched on, the draw for the pause (0x44f62f) falls away and only the pick of the track is left (0x44f66f), and when it is switched off and on again before the track would have ended, there is one pick more. With the effects switched off there are more draws than now: the draws for the kind, the side and the pitch of a sound (0x44f29f, 0x44f2d5, 0x44edea) come before it is refused (0x44ec64), and a background sound that never starts is tried again and again. By the decision of 2026-12-23 sounds and music draw from the separate stream, so the course of the game does not change.
- **Goes with**: UI-36, UI-39 (stopping the engine sound), UI-41 (music after loading a game).
- **Checked**: read in the code by two readers. Not run in the game.

### UI-50 The south side of the ground patches takes the wrong height

- **Original**: the settlement ground is built from small patches, 5 x 5 for each square, and from Settlement Detail Low (2) on each patch is raised at its four sides toward a higher neighbor (0x44916e). North, west and east test the difference to their own neighbor and use it. The south side tests the difference to the south (ebx) but uses the difference to the north (esi) for the amount, in all five steps (0x4492cf-0x449388). Its last step also begins at a difference of 3 (jle at 0x44936e), the other sides at 2.
- **In play**: where the ground rises toward the front, the slope is missing, or the edge even sinks, so small steps and notches show in the ground of the settlement and of the battle field.
- **Correction**: in 0x44916e use the difference to the south (height of the south neighbor less the patch's own height, called s) for the amounts too. Row 5 of the 10 x 10 patch: s / 10, when s is 10 or more. Row 6: s / 5, from 5 on. Row 7: 3 x s / 10, from 4 on. Row 8: 4 x s / 10, from 3 on. Row 9: s / 2, from 2 on. Each amount is rounded toward zero and added to all ten points of its row. This is the mirror image of the north side (rows 4 to 0).
- **Random draws**: none.
- **Goes with**: UI-22 and UI-51 (same ground picture). The picture will differ from captures of the original there; put it on the list of known differences.
- **Checked**: read in the code by two readers. The routine was run on its own: north 40 and south 40 higher gives rows 20, 16, 12, 8, 4, 4, 8, 12, 16, 20; only south 40 higher gives no rise at all; south 40 higher and north 40 lower gives 0, 0, 0, 0, 0, -4, -8, -12, -16, -20.

### UI-51 Wrong dots at the left edge of the settlement ground

- **Original**: at Settlement Detail High (4) a last pass cleans single dots of a wrong ground color (0x4497d7, called at 0x449e07). It looks at each point with its eight neighbors, in a window of 3 x 3 points that moves along the row. At the start of a row the window is not filled anew (0x44985f-0x449881): at column 1 the left and middle points of its upper two rows, also the point to be tested, still come from the right edge of the same two rows, columns width - 3 and width - 2 (for the first row they are filled, but one column off), and at column 2 the left points of these two rows do. The pass also ends at column width - 3 (0x449a3e), while the smoothing pass before it goes to width - 2 (0x4497b0).
- **In play**: at the left edge of the ground picture some dots have the color of the ground at the right edge, and at the right edge one column keeps its stray dots.
- **Correction**: in 0x4497d7, at the start of each row (1 to height - 2), fill the window from the picture: columns 0 and 1 of the row above, of the row itself and of the row below; column 2 is then read by the loop as now. Let the loop run over the columns 1 to width - 2. All else stays: the pass works in place, row by row from the top and from left to right; the row above is seen as already cleaned, the point to the left as it was before cleaning; a point of color ramp 0x40, 0x10 or 0x20 with five or more neighbors of other ramps takes the ramp of its upper left neighbor; any other point with five or more neighbors of ramp 0x40, else 0x10, else 0x20, takes that ramp; the shade (lowest three bits) is kept.
- **Random draws**: none.
- **Goes with**: UI-50 (same ground picture; also on the list of known differences). The same pass makes the battle ground.
- **Checked**: read in the code by two readers. The pass was run on its own on 40 random pictures of 14 x 10 points: a model of the original gave the same picture in all 40; the corrected one differs at the left edge (columns 1 to 3 most, then fading out, because a changed dot can change the next) and in the last inner column.

### UI-52 A rival's construction site shows the wrong stage

- **Original**: at the end of the turn (and at the start of play and after a load, 0x4430ee, 0x4387ae) each square keeps a copy for players who see the territory below level 4. Of the labor left on a building it keeps only the lowest byte (square +0x1b, 0x442024, 0x44204a), and the drawing reads it with a sign (0x44a625). From 128 on the number is wrong: 128 to 255 reads as less than nothing left, so the site shows the last stage; at 256 and 512 it reads as 0 and the site is drawn as a finished building. Statistics also takes a byte of 0 for a finished building (0x45894b). Sites with 128 or more labor are the buildings that need much labor, up to 600 for the City Center.
- **In play**: a rival begins a City Center (600 labor), and from outside it looks nearly finished at once. With exactly 256 or 512 labor left it looks finished and is listed under its name.
- **Correction**: at 0x441fd2, for each square with a building, work out from the whole number of labor left what others see: 0 finished (no labor left), 1 below 30 percent done, 2 below 60 percent, 3 from 60 percent on, with percent done = (total less left) x 100 / total, rounded down, and the total from the price of the building as for an own site (0x449ed5). Together with UI-2 the copy of each square is made so: (a) the square holds the record of a building one square wide: its type, race, workers and stage; (b) it holds the record of a building two squares wide: type 0, workers 0, stage 0; (c) it holds no record but is the top-right square of a building two squares wide (mark at +3, bit 0x80): type, race, workers and stage of the building recorded at this square + 5; (d) otherwise type 0, workers 0, stage 0. Everything else of the copy as now. For a save of the original work the stage out once after reading. Keep this stage with the copy and in the saved game; send only the stage to the player's browser, not the number. The settlement view (0x44a625, 0x44ad56) shows the picture of the stage: groups 93, 94, 95, for 2 x 2 buildings 96, 97, 98; stage 0 the finished building. With Show Flat Buildings on (0x480b10) the view writes a caption instead: “Construction Site” (0x44a115) for stages 1 to 3, the name of the building (0x44a164) for stage 0. Statistics (0x45894b) lists stage 0 under the name of the building and 1 to 3 as "Construction Site". A site whose materials are not all in has 0 percent done, so it is stage 1 for others. (Now that is so only when its whole labor is below 128.) Own sites and seen level 4 are not touched.
- **Random draws**: none.
- **Goes with**: UI-2 (the same copy, 0x442013; build both together).
- **Checked**: read in the code by two readers; the examples were worked out by hand.

### UI-53 The construction-site box shows the wrong race

- **Original**: the box for a site whose materials are not all in shows the picture of the building. It adds a race to the picture number only for the Art Complex (22) and the City Center (33) (0x45b46d-0x45b495). Housing (1), Apartment Complex (2) and Luxury Housing (3) also have a picture for each race, three per race, but get none, so the first race, the ChCh-t, is shown. For types 22 and 33 it takes the race of the player. Building Production adds the race for all five types and takes the race of the building itself (+0x6, 0x456cef-0x456d35), which is what the settlement view draws.
- **In play**: An Art Complex or a City Center whose site was taken over from another colony shows the picture of the player's race in this box, although it is built as one of the other race. With houses the error cannot come up: they cost only credits (price rows 0x497f48, 0x497f74, 0x497fa0), so such a site never waits for materials, and the box opens only for one that does (0x433fc1-0x43401a).
- **Correction**: in 0x45b442 use the rule of Building Production: picture number = table byte 6 of the type; for types 1, 2 and 3 add 3 x race; for types 22 and 33 add race; race = the building's own race (+0x6). For the player's own sites this is the player's race. It differs only for a site taken over from another colony, which goes on to become a building of that other race.
- **Random draws**: none.
- **Goes with**: nothing.
- **Checked**: read in the code by two readers.

### UI-54 A new player in the waiting room takes the place of another

- **Original**: The host counts the players in the waiting room of a network game (0x4dd92c). A new player gets the place with this number (0x4464f7-0x446532), as long as it is below the number of players the game was set up for (0x4464ff); otherwise nothing happens. When a player leaves, the place is freed (0x446e6c), and on the machine of the host the number goes down by 1 (0x4470cd-0x4470da), but the others do not move up. With players in places 0, 1 and 2, when 1 leaves the next one gets place 2, which is taken.
- **In play**: When the only guest leaves, the box “Opponent Surrenders” comes over the waiting room, and by the code the network is then shut down (0x441f59-0x441f7b, 0x446d7c-0x446d86): the host waits, and nobody can join any more. In a network game with two or more guests, when one leaves who had joined before another one who stays, and then a new one joins, two machines have the same place, and one place stays empty. By the code only one of the two gets a colony when the game starts, and the other waits (0x446518, 0x4467c0-0x4467f6).
- **Correction**: While the waiting room is open, a player who leaves only frees the place: no box and no other step of 0x441d98, and the network stays up, also when only the host is left. A new player gets the first free place; when all places are taken, none. When a waiting room is opened, all places but the host's are free. The count of players is the number of places in use. Without effect if the remake has a waiting room of its own that follows this rule.
- **Random draws**: none.
- **Goes with**: UI-6 (the texts of the waiting room).
- **Checked**: read in the code by two readers. That a player who leaves in the waiting room, and not later in the game, comes through the second routine was read in the network library DLNET.DLL (at 412049 and 4117f0 of that file) by one reader; it was not tried.

### UI-55 Help texts that say something else than the game does

- **Original**: The help and the message texts were compared with the program, 337 statements. The table lists those where the program does what it should and only the text is wrong. Promises where the program may be at fault have entries of their own (BAT-34, BAT-41, BAT-42, MIS-19 to MIS-26, ECO-22 to ECO-24).
- **In play**: You plan with a rule that does not exist.
- **Correction**: The help of the remake, and the three tutorial messages 5003, 5025 and 5040, are written anew from this table and the rules.
  | Text | The original's text says | The game does |
  | --- | --- | --- |
  | 435 | Hoverway makes every transport route one credit cheaper | Only the way inside your own land, from 2 to 1 credit for each unit of goods (Humans: from 1 to 0) |
  | 498 | A Command Corps uncloaks all units | Only a Command Corps on the mission Uncloak, and only in the territory where it stands: each unit of another colony on a covert mission, with a chance of 1 in 2 a turn for each such Command Corps |
  | 251, 252, 465 | The Anti-Colony Assault Silo launches satellites | The technology alone shows the planet, except while an ion storm lasts |
  | 350, 351 | Experience improves attack and defense | In battle it improves only the chance to hit, by 15 for each rank. A unit on a covert mission is also caught half as often with each rank |
  | 378 | A unit on Repair does not fight and is whole the next turn | It is repaired before the battles of the same turn (0x443373, 0x443395) and fights in them. The game itself gives this order to every damaged unit that is not on a covert mission (0x4234f4-0x423505) |
  | 392, 393 | Mind Blast kills units quickly | 3 points of damage a hit from up to 3 squares away, and never against fortifications and warheads |
  | 657 | Two workers do more than twice the work of one | Twice the work (in a building with 8 places 12 and 25 percent, by rounding) |
  | 663 | Territories that are 50 to 75% full grow fastest | The growth in percent is highest in an empty territory; the number of new colonists rises until the room is used up |
  | 8 | Food helps the population to grow | Growth does not depend on food |
  | 42 | Moving resources by hand costs more | On the same route it costs the same. Only by hand can goods also cross enemy land, for 5 credits a unit before the discounts |
  | 159 | A bonus square nearly doubles the yield | One covered square gives half as much again |
  | 144, 5003 | Forests give little of anything | They give much wood |
  | 156 | Light forest has much endurium | Dense forest gives the most. Only the squares with an endurium bonus are always light forest |
  | 123 | At most 400 colonists (4 icons) can make culture in a Culture Center | 500 (5 icons) |
  | 137, 138, 5025 | Three buildings make culture | The Native Shrine does too |
  | 216 | The Dreadnought needs Molecular Bonding, the Carrier Ionic Beams | Shockwave Projector; Ion Weapons |
  | 326 | The Scatterpack Warhead needs no technology | Rocketry |
  | 399 | The Shaman can bring a bonus for four resources | Five; wood too |
  | 516 | The Skirineen offer other units each turn | Eleven offers, each open from a certain turn on until your colony has bought it |
  | 686 | Better metal makes building faster | Less has to be shipped; the labor is the same |
  | 528 | Moving colonists might spread the plague | It always does; where fewer than 50 colonists live after the growth of that turn, the plague is over at the next turn start, without a death |
  | 246, 342, 480 | The Anti-Matter Defense wipes out Disruptor Cannons | It is the strongest fortification. It shoots farther and stands a little more than a Disruptor Cannon, but has about half its attack (8 against 15) and fires more slowly |
  | 353, 356, 359, 365, 374, 377, 380, 522 | Orders and missions for "All Units" | Ships have only Attack Normal, warheads only Attack Forts, and warheads no missions. Repair is only for a damaged unit, and Repair and Suppress Population can be given only to one that has not moved this turn (one that already suppresses keeps the mission when it moves inside its own colony, and in the remake pauses for that turn, MIS-24) |
  | 66 | The Skirineen prices are slightly inflated | They sell for 1.7 to 12.5 times what they pay |
  | 464 | The technology is called Anti-Matter Defense | Anti-Matter Deflectors |
  | 123, 137, 138, 229, 230, 231, 234, 5025 | The building is called Culture Center | The building itself has the name Cultural Center |
  | 581, 582 | Re'Lu units are very weak | Only their artillery (defense) and their fortifications are weaker |
  | 240, 295, 296, 297, 336, 5040 | Laser Tank, Laser Trooper | The units are called Laser Cannon and Laser Squad |
- **Random draws**: none.
- **Goes with**: the entries named above.
- **Checked**: the texts were compared with the program by one reader; the entries with their own numbers by two.

### UI-56 A file that cannot be read switches the sound or the music off for good

- **Original**: When the file of a sound cannot be read, the routine that loads it switches the setting Sound Effects off (0x44ea92-0x44eaa2). The same happens to Background Music when a music file cannot be opened (0x44efb8-0x44efba). The settings are kept from game to game, so all sounds stay off until the player switches them on again.
- **In play**: After one sound file that cannot be read, or one music file that cannot be opened (a CD that is not in the drive for a moment is enough), the game has no sound effects, or no music, any more until you switch it on again in the settings, also after the next start (the settings are written whenever a game is left, 0x44341c).
- **Correction**: leave out both places. A sound that cannot be read is not played, and the next call tries again. For a music file of the title or of a battle replay that cannot be read the next track is picked after 15 seconds; without a pause a missing file would be tried again 15 to 30 times a second. In the music of a race the pause of 0 to 75 seconds that the original makes between two pieces (0x44f626-0x44f645) comes after such a file as well, because its mark is set when the track is picked (0x44f69c), so nothing is added there.
- **Random draws**: none in the game's own numbers. The pick of another track draws from the separate stream.
- **Goes with**: UI-49 (the same two settings). Rule .123644.
- **Checked**: read in the code by two readers. Not seen in play.

### UI-57 Hits, deaths and explosions repeat the same sound

- **Original**: The sounds hit (24), death (25) and explosion (31: a building or warhead, and the end of the units of one class, 0x452be1) have 12, 13 and 7 files, one of which is drawn when the sound is loaded into a channel (0x44e95a). For the hit two draws are made: 1 in 100 takes one of 3 files, otherwise one of the 9 others (0x44e9c5-0x44ea36). But an idle channel (its sound has ended, 0x44e8bf) that last held the same sound and still has its file is taken first (0x44e8bf-0x44e8e2) and then keeps its file without a draw (0x44ecde-0x44ece7). The channels are also counted one too few (0x44e8b1-0x44e8b4 and the four loops after it, and in the routine that stops a sound, 0x44f6fb), so the last one that was opened is never used for a sound; in a game started from the Mplayer service the voice chat gets it (0x44e57e-0x44e5b1).
- **In play**: In a battle the same cry or explosion is heard again and again, and with many sounds at once one more is lost than need be.
- **Correction**: for the sounds 24, 25 and 31 draw the file at every start, also when the channel held the same sound, the hit with its two draws as now. For all other sounds nothing changes. Use the channels from 1 to the last one opened (without the one that a voice chat has taken), also in the routine that stops a sound (0x44f6c5).
- **Random draws**: more draws than now for these three sounds, all from the separate stream; the course of the game does not change.
- **Goes with**: UI-49, UI-56. Rules .124164, .123776.
- **Checked**: read in the code by two readers. Not seen in play.

### UI-58 The help topic Diplomacy plays the clip of another topic

- **Original**: Each topic of the help names a clip. Unit Orders and Missions (0x47f082) and Diplomacy (0x47f09e) both name clip 1365, NCATAG (the page of the Disruptor Cannon, 0x47e4b2, names it too; that one is no topic). The next clip, 1366 NCATAH, is on the CD and is named nowhere.
- **In play**: Open Diplomacy in the help, and the advisor speaks about missions and orders for battle.
- **Correction**: the topic Diplomacy names clip 1366.
- **Random draws**: none.
- **Goes with**: nothing. Rule .115091.
- **Checked**: the two numbers were read from the program's table by two readers. The words of the clips fit: 1365 says "You can give your military both missions and combat orders", 1366 "Speak to and even ally with other colonies".

### UI-59 Settlements and building icons vanish at the edge of the map view

- **Original**: The icons beside a settlement on the world map (0x4318af) (shown when the map shows units and not stockpiles, 0x4318bf, from seen level 2 on, 0x4318cc) are drawn only when the corner point from which they are placed lies inside the view (0x431932-0x431962). The settlement itself has the same test, in the view from above (0x431664-0x431694) and in the isometric view (0x432b81-0x432bb1). The routine that draws each picture cuts it at the edge of the view anyway (0x43a60f). The routine for texts (0x44f783) cuts them at the lower edge, but leaves out a text whose first row lies above the view (0x44f826-0x44f82f), and at the sides it draws a letter whole or not at all, by the place of its left column (0x44f846-0x44f856).
- **In play**: Scroll the map cell by cell: a settlement and its icons disappear at once, although part of them would still lie in the view: in the view from above mostly at the left and upper edge, in the isometric view mostly at the lower edge and at the sides.
- **Correction**: leave out the test at all three places. Each picture and the number of colonists are drawn and cut at the edge of the view, the number pixel by pixel at all four edges.
- **Random draws**: none.
- **Goes with**: nothing. Interface text .62664.
- **Checked**: read in the code by two readers. Not seen in play.

### UI-60 After a load the world map has the buttons of the settlement

- **Original**: Every load sets the view to the world map (0x4419c7). The screen is laid out for it only when the world is built anew (0x43877d, 0x44279a). When the saved game belongs to the same world as the one being played, that part is passed over (0x438712-0x43871c). The orders step then draws the map and the toolbar (0x4362df-0x436307), but nothing picks the toolbar's list for the world view (0x4253ce is not called), so the list of the settlement view stays. (A load in a network game does it at its end, 0x410647.)
- **In play**: Open a settlement and load a save of the same game: you see the world map with Start Construction and Demolish Building beside it. Zoom Out there leads into a settlement instead of out of it (0x434f00; when the player does not see the territory at level 3, only a box comes). Page Up, Page Down, Space or F7 puts it right; the next turn puts only the toolbar right (0x443276).
- **Correction**: after every load lay out the map area and the toolbar for the world view, as 0x4253ce does, also when the world was not built anew. Only a game that was saved in the tutorial comes back in the view in which it was saved (TUT-5); the map area and the toolbar are then laid out for that view.
- **Random draws**: none.
- **Goes with**: UI-20 (the same load; which territory is selected), UI-12, SET-11, TUT-5 (the view of a saved tutorial).
- **Checked**: read in the code by two readers. Not seen in play; it is easy to try.

### UI-61 The ChCh-t advisor says good-bye to the ChCh-t

- **Original**: When a colony is eliminated, the ChCh-t advisor, when it speaks at this message (UI-40), plays one of the clips 75 to 81 by the race that is gone (table 0x47853c). Clip 76 is the one for the Cyth. It plays the same film as clip 75 (CH\CELIMD) and shows the same words, text 1069 “Good-bye Chcht!  Good-bye!”. Clip 75, for the ChCh-t themselves, can never be asked for. For the other advisors too the record of their own race repeats a neighbor.
- **In play**: A ChCh-t player can read that the ChCh-t are gone when it was the Cyth. What the voice says was not heard for this list.
- **Correction**: clip 76 gets a text of its own: “Good-bye Cyth!  Good-bye!”. The film and its voice stay.
- **Random draws**: none.
- **Goes with**: UI-40 (the same row of clips).
- **Checked**: the clip list and the texts were compared by two readers. The film was not listened to.

### UI-62 The selection outlives the unit

- **Original**: The selected unit is kept as the address of its record (0x4d1e70). Only the player's own clicks and the Delete key change it (0x434bdb, 0x434be2, 0x434dd9, 0x434eaf, 0x434ec9, 0x4336cf). 0x42228d, which takes a unit out of the game, clears its record and puts it first in the list of free ones (0x4222d6-0x4222f7), but leaves the selection as it is, also over the end of the turn. A new unit gets the first free record (0x422204). So the selection goes to the next new unit of any colony, or, when other units were taken out after the selected one, to a later one. A unit that goes to another colony by Mind Control, by a sabotage (only a missile changes sides there, 0x45169c-0x4516a7) or by the mission Transfer (0x45155f) stays selected too.
- **In play**: Your selected squad falls in a battle. Next turn you press Delete on the world map without a click before: the box asks whether you want to disband the unit, and with OK nothing happens, because the place is still empty: the new units of the turn were built before the battles (0x443384, 0x443395). But a unit can stand in the place already: one that a colony has hired from the Skirineen since (0x427ff5), one built at the end of the next turn, or one built in the same turn, when your unit was lost before that, in a sabotage (0x4512ad, 0x4516c3). OK then disbands this unit, although you have not chosen it: a new one of yours or even one of another colony (0x44575c does not ask whose it is, BAT-33).
- **Correction**: Keep the selection as the number of the unit. As soon as no unit of the player has this number any more, because it was destroyed, disbanded, given away or taken over (the places named in BAT-44), nothing is selected, and the marks of the territories that it could reach are cleared (0x4350f5 with 2, as at 0x4336d6). Delete then does nothing, as it does now without a selection (0x43369c).
- **Random draws**: none.
- **Goes with**: BAT-5 (numbers that belong to one unit only), BAT-33 (whose units can be selected), BAT-44 (units that change their colony), SET-22 (nothing is selected after a load). Rule .964157.
- **Checked**: read in the code by two readers. Not seen in play. To try it, select a unit, let it die, and in the next turn press Delete on the world map without clicking first: the box comes, although nothing is selected on the map. Cancel in it changes nothing.

### UI-63 Toggle Units/Stockpiles looks pressed after a battle replay

- **Original**: The map shows stockpiles in place of units while 0x47fa98 is 1. The button Toggle Units/Stockpiles (id 99) has a pressed bit of its own in the button list of the world view (0x480c84), and a click turns both over, each by itself (0x44c3d8, 0x435a39). At the start of each orders step 0x44c899 sets the map to units and clears the bit (call at 0x4362e3). At the start of a battle replay 0x44c8c2 (call at 0x452edb) sets the map to units too, but clears the bit in the list of the battle view (0x4814f4), where id 99 is Pause Battle. In the world view the bit stays.
- **In play**: You let the map show the stockpiles, watch a battle and come back to the map. It shows the units, but the button is drawn pressed. A click shows the stockpiles, and the button is drawn unpressed. This lasts until the next turn's orders begin.
- **Correction**: do not store the pressed look of this button. Draw it pressed exactly while the map shows the stockpiles. A replay sets the map to units, as now, and Pause Battle begins unpressed, as now.
- **Random draws**: none.
- **Goes with**: UI-11 (the same button can lose its toggle bit), TUT-7 (the button in the tutorial). Rules .62235, .81654.
- **Checked**: read in the code by two readers.

### UI-64 The second press of a quick double-click on the toolbar is lost

- **Original**: All windows of the game are registered with double-clicks (class style 0x2b, 0x4408fc). When a button is pressed twice within the double-click time of Windows, the second press therefore arrives as a double-click (0x203) and not as a press (0x201). The toolbar's window procedure 0x44c61f knows move, press, release and right press (0x44c639-0x44c664), but no double-click, and passes it on to Windows (0x44c6f1). The release after it finds no button that was pressed (0x4816d8 was set to -1 by the first release, 0x44c547), and nothing happens. The map area has a case for the double-click.
- **In play**: Two quick clicks on Next Battle go one battle on, not two. Two quick clicks on Toggle Units/Stockpiles or on Pause Battle switch once.
- **Correction**: the toolbar knows no double-clicks. Every press is a press, whatever the time since the last one.
- **Random draws**: none.
- **Goes with**: UI-11 (what a press and a release do). Rule .241078.
- **Checked**: read in the code by two readers. That Windows sends the second press this way is known from its documentation; it was not tried in the game.

## Tutorial

### TUT-1 A refusal box with three useless buttons at step 33

- **Original**: at step 33 (double-click on the Farm) 0x434129 sends a double-click on a square without a building to the refusal for buildings of other colonies (0x434144, then 0x433f8f): “You are not able to change the production of your opponent's buildings.” (0x4a1580; a second sentence congratulates the player on the clever idea). There the values for help page and buttons stand in the wrong order (0x434033-0x434048), so the box shows OK, Cancel and Advice, and each of them only closes it. Outside the tutorial this refusal can never come: an empty square, or any square with Shift held, opens the information box (0x4340d7-0x4340e1), a building of another colony gives no answer below seen level 4, and Statistics passes on only own buildings.
- **In play**: in the tutorial a double-click beside the Farm speaks of the opponent's buildings, although there is no opponent there.
- **Correction**: at step 33 a double-click on a square without a building, or with a building other than a Farm (type 4), shows the message of the step again (0x44d4b6), as at the other steps. The refusal box is then used nowhere and can be left out.
- **Random draws**: none.
- **Goes with**: TUT-11.
- **Checked**: read in the code by two readers.

### TUT-2 The word “Text” in Assign Research Project

- **Original**: control 5 of the box (template 10250) holds the word “Text” as a placeholder for what the advisor says. In the tutorial the box shows a still picture of the advisor and jumps over the line that empties control 5 (0x45ad65 to 0x45ada8, past 0x45ad9b).
- **In play**: in the tutorial the word “Text” stands at the upper left of the advisor's frame, the place control 5 has in the template. Whether his picture covers part of it was not seen.
- **Correction**: empty control 5 when the box opens, in the tutorial too, before a clip writes its words into it (0x4548e5). Do not hide it: outside the tutorial the words of the advisor stand there.
- **Random draws**: none.
- **Goes with**: UI-46 (the same box).
- **Checked**: read in the code by two readers.

### TUT-3 The satellite map refuses the click the text asks for

- **Original**: message 5005 says "Click on this map to change the world view". While the tutorial runs (0x499c20 set), every press on the satellite map only shows the current message again (0x425ab5-0x425ac3; with a picture on the pointer the press only drops it, 0x425a77-0x425a87). Without the tutorial a press there finds the world cell (0x44b740) and, in the world view, centers and selects the territory at that place (0x43532a, 0x435117); in the settlement view it changes to the settlement of that territory (0x425069), if the player sees it at level 3 or more (0x42508e-0x42509c).
- **In play**: the tutorial tells you to click on the satellite map, you do it, and you only get a message again, at first the next one, about zooming in (0x44d5d9-0x44d5f1).
- **Correction**: at 0x425ab5, when the tutorial runs, test the view (0x47fa9c). World view (0): run the press as outside the tutorial (find the cell, center the view there and select that territory), at every step. Settlement view (1): show the current message and change nothing, as now. A double-click on the satellite map (0x425e25-0x425e63) follows the same rule: in the world view it selects and then runs Zoom In, which has its own check for the step. Nothing can get stuck: Zoom In and Zoom Out at the steps 11, 23, 30 and 43 want the home territory, and when another one is selected its refusal shows the message and, in the world view, centers the home territory and selects it (0x434f13-0x434f8b, 0x435335). In the settlement view (steps 23 and 43) only the message comes, but there the home territory is the selected one anyway.
- **Random draws**: none.
- **Goes with**: TUT-5 (which button works at which step), TUT-4 (the way back to the home territory), UI-10 (a drag belongs to the part of the screen where it began).
- **Checked**: read in the code by two readers.

### TUT-4 "Press C" does nothing

- **Original**: message 5006 says that your territory should be in the middle of the map, and to press C when you cannot see it. C is only the key of Map, Center on Territory (command 409, 0x43540d), and the tutorial grays the menus 1 to 5 as a whole (counted from 0: all but File, 0x44d01c-0x44d036), so the key does nothing. Command 409 works only in the world view and centers the territory that is selected at the moment (0x478014), not the home territory.
- **In play**: you press C as the text says, and nothing happens.
- **Correction**: while the tutorial runs, the menu item Center on Territory and the key C are active in the world view at every step; all other items of the grayed menus stay gray. In the tutorial the command centers and selects the HOME territory (player record 0x47fa78, +6), with the same steps as the refusal of Zoom In (0x434f55-0x434f8b), but without showing the message again (0x434f50). This is needed because a click on the satellite map (TUT-3) can select another territory, and the text promises the home territory. Outside the tutorial the command stays as it is: it centers the selected territory. In the settlement view it does nothing, as in the original.
- **Random draws**: none.
- **Goes with**: TUT-3.
- **Checked**: read in the code by two readers. The dead key was also seen in play.

### TUT-5 The button of the step goes gray for good, and at a turn start all buttons work

- **Original**: each time the toolbar picks its list of buttons during the tutorial, all its buttons are turned off (0x44c1d0-0x44c1de, call 0x44c7a0 with 999). The step turns its one button on only once, when it begins. Every new layout of the map area picks the list again (0x4253ce, 0x424d2f, 0x44b0d5): Page Up and Page Down (0x4250ef, 0x425111; not in the battle view), a new window size (0x4256d7) and, in the settlement view, OK in Personal Settings after a change of the settlement's detail (0x45d66d) all do this, and no step turns its button on again. At the start of turns 2 and 3 (and of turn 4, TUT-9) the opposite happens: 0x4362e8 calls 0x44b09d without a test for the tutorial, and this turns every button of every list on (when a settlement was shown before, 0x577f7c, and is seen at level 4, as it always is here), until the next tick of the step machine (in turn 2 as long as a movie runs, 0x44d85f). In turn 1 it can happen too, when the settlement that was shown last in an earlier game stood in the territory that is the home now, because a new game does not clear 0x577f7c; then it lasts until no movie runs and the three messages of step 8 are closed (0x44d5bd, 0x44d5f9). The other place that calls 0x44b09d has the test (0x44b125).
- **In play**: close the text that says "Press this button to end your turn" and press Page Down, and End Turn is gray for good; only End Tutorial is left. For a moment at the start of turns 2 and 3 every button can be pressed.
- **Correction**: while the tutorial runs, never store which button is on. Work it out from the step (0x499c34) each time the toolbar is drawn and each time a click on it arrives. Exactly the button of this table is active, all others are gray and a click on them does nothing. 0x4362e8 must not turn buttons on while the tutorial runs. When the tutorial ends all buttons are active again (0x44d126). The complete table of the steps:
  | Step | Turn | The step waits for | Button that works (id, view) |
  | --- | --- | --- | --- |
  | 5, 6, 7 | before turn 1 | race, planet and landing screens | none (no toolbar) |
  | 8 | 1 | no movie running; then shows 5004, 5005, 5006 and goes to 11 | none |
  | 11 | 1 | the settlement view; then 5007, 5008 | Zoom In (11, world) |
  | 13 | 1 | Select Building is open; then 5009 | Start Construction (12, settlement) |
  | 14 | 1 | Farm chosen, it hangs on the pointer; then 5010 | Start Construction (12, settlement) |
  | 15 | 1 | Farm placed; then 5011, 5012, 5013 | none |
  | 17 | 1 | double-click on the City Center (0x434116 goes to 18) | none |
  | 18 | 1 | Building Production is open; then 5014 | none |
  | 19 | 1 | Colonizer picked in Build Unit; then 5015 | none |
  | 20 | 1 | OK in Building Production with the Colonizer first in the queue and the Build Units bar at 100; then 5016 | none |
  | 21 | 1 | a colonist dragged to the Farm, after which it has 2 or more workers (TUT-8; the original asks for exactly one before the drop, 0x433c0f); then a clip and 5017 | none |
  | 23 | 1 | the world view; then 5018 | Zoom Out (22, settlement) |
  | 24 | 1 | the end of the turn | End Turn (23, world and settlement) |
  | 25 | 2 | no movie running; then shows 5019, 5020 (the step number reads 24 while they are open, 0x44d876) and goes to 26 | none |
  | 26 | 2 | Unit Orders of the Colonizer is open (for another unit the message comes again, 0x43508a-0x43509b); then 5021 | none |
  | 27 | 2 | Build Settlement chosen; then 5022 | none |
  | 28 | 2 | Colonizer moved to a territory that is not the player's (the exact test: TUT-8, rule 3 of its correction); then a clip and 5023 | none |
  | 30 | 2 | the settlement view; then 5024 | Zoom In (11, world) |
  | 31 | 2 | the Morale box was opened; then 5025 | View Territory Morale (30, settlement) |
  | 32 | 2 | the Morale box is closed; then 5026 | none |
  | 33 | 2 | Building Production of the Farm is open; then 5027 | none |
  | 34 | 2 | OK in it with the food bar at 100; then 5028, 5029 | none |
  | 36 | 2 | Select Building is open; then 5030 | Start Construction (12, settlement) |
  | 37 | 2 | University chosen, it hangs on the pointer; then 5031 | Start Construction (12, settlement) |
  | 38 | 2 | University placed; then a clip and 5032 | none |
  | 39 | 2 | the end of the turn | End Turn (23, world and settlement) |
  | 40 | 3 | the start of the turn; then 5033, 5034, 5017 | none |
  | 43 | 3 | the world view; then 5035 | Zoom Out (22, settlement) |
  | 44 | 3 | colonists moved into the new territory; then a clip, 5036, 5038 | none |
  | 48 | 3 | the Research box is open; then 5039 | Research Report (47, world), and Toggle Units/Stockpiles (99, world) by TUT-7 |
  | 49 | 3 | a technology chosen; then 5040, 5041 and a clip, and the tutorial ends | none, then all |
  | 9, 10, 12, 16, 22, 29, 35, 41, 42, 45, 46, 47 | | never waited in: numbers of messages between two steps (46 is not even that; 50 and 51 are messages of step 49). The original also sets 47 at the start of turn 4 (0x44278f), and no step follows from there; in the remake turn 4 cannot come in the tutorial, because End Turn is gray in turn 3 | none |
  Take care in turn 2: the step number 24 is only a passing value while its first two messages are open. End Turn must stay gray then; test the turn as well, or give this place a number of its own.
  A double-click on a territory of the world map stays allowed as Zoom In at the two steps where that button works (11 and 30), as in the original. A press on the satellite map follows TUT-3: in the world view it moves the map and selects the territory at every step, and a double-click there then runs Zoom In with its check for the step; in the settlement view a press only shows the message again. No double-click zooms out. The buttons (steps 11, 23, 30 and 43) and the double-click work only while the home territory is selected; otherwise the message is shown again and, in the world view, the map goes to the home territory (0x434f1c-0x434f50, 0x43533c).
  The tutorial flag, the step (0x499c34), the number of the last message (0x499c2c; it is not always the number of the step) and the marks 0x499c30 and 0x499c38 are saved with the game, and so is the view (0x47fa9c: world map or settlement). After a load the tutorial goes on at the same step and in the same view, in the settlement view with the settlement of the home territory, and shows its message again. (Every step also has a counter of how often its message was shown, 0x499c3c + 10 times the number, and the step machine does nothing while the counter of the current step is not 0, 0x44d502-0x44d513. The original sets the counters to 0 only when the tutorial starts or ends, 0x44d0d8 and 0x44d113. Set all of them to 0 at every load; otherwise a tutorial that is loaded after one of its later steps was played stands still for good.) At the steps 8, 25 and 40, which begin a turn, no old message is shown, but the first one of the step comes. The step is not set anew by the number of the turn (0x44275c), because every load goes on in the orders (SET-11). At the steps 15 and 38 TUT-6 puts the building on the pointer again. (Every load of the original goes to the world map, 0x4419c7. A tutorial saved in the settlement, at the steps 13 to 21, 31 to 34 and 36 to 38, could not go on from there, because Zoom In and the double-click work only at steps 11 and 30.) A save of the original does not hold them and goes on as an ordinary game.
- **Random draws**: none.
- **Goes with**: TUT-3 (the satellite map), TUT-6, TUT-7 (the second button of step 48), TUT-8 (when a step counts as done), UI-12 (the menus Map to Help, which are gray in a loaded tutorial too), TUT-9 and TUT-12 (both can be reached only while all buttons are on, or after a battle replay has opened the menus, UI-12), UI-16 (the pattern on a gray button), UI-60 (the screen after a load), SET-11 (what a load runs).
- **Checked**: read in the code by two readers; the table was compared line by line with the step machine 0x44d4c6. Not run in the game.

### TUT-6 The Farm or University on the pointer is lost

- **Original**: at step 15 the Farm and at step 38 the University hangs on the pointer and must be placed. 0x430a1d takes whatever is on the pointer away without its drop routine. It is called by Esc (0x445021, 0x4444d1), by every new layout of the map area (0x4253d1: Page Up, Page Down, a new window size; the stats bar, 0x4450cb, and the view from above, 0x4450e9, do it too, but they belong to the menu Map, which is gray in the tutorial, TUT-4, as long as no battle replay opens the menus, UI-12), and whenever the main window stops being the active window (WM_ACTIVATE, 0x4452bf, 0x44452d, 0x4444c2). The last case includes every box that opens, also the tutorial's own reminder after 10 seconds (0x44d4f5), and a change to another program. (Its other callers, help, pictures of boxes and the change of the view 0x435b25, come at these steps only together with a box or not at all. The key D takes the building off too, because it hangs the sign for Demolish on the pointer, 0x444fcc, 0x433abe, 0x430a66; TUT-11 turns this key off.) Only after a refused place does the program put the building back (0x435fdc-0x43600a). Start Construction is off at these steps and Select Building is refused, so the building cannot be got back.
- **In play**: after closing the text wait a little more than ten seconds before you place the Farm. The message comes up again, and when you close it the Farm is gone from the pointer and the tutorial cannot go on.
- **Correction**: at steps 15 and 38, whenever no box is open, the settlement view is shown and nothing is on the pointer, put the building of the step on the pointer: type 4 (Farm) at step 15, type 17 (University) at step 38, in the same way as after a refused place (0x435fff, 0x436008). Test this on every tick, not only at the events named above. It ends when the building has been started (TUT-8).
- **Random draws**: none.
- **Goes with**: TUT-5, TUT-8, TUT-10, TUT-11 (the key D); the row on refused Select Building in the tutorial (D005): a refusal leaves the pointer empty at every step, and at steps 15 and 38 this correction then puts the building of the step back.
- **Checked**: read in the code by two readers. That a box takes the building off the pointer follows from the code and from how Windows sends WM_ACTIVATE; it was not run in the game.

### TUT-7 The Toggle button the text tells you to press is off

- **Original**: message 5036 tells the player to press Toggle Resources/Military Units and to drag a resource into another territory. After 5036 and 5038 only the button Research Report (47) is turned on (0x44dbde-0x44dc01, 0x44dbf8). The map itself would allow the drag: neither picking up a stock (0x434cf8), nor dropping it (0x434904-0x434b27), nor the box for the amount (0x44ff1b) tests for the tutorial.
- **In play**: the text explains how to move resources and names a button, but the button is gray.
- **Correction**: at step 48 two buttons work: Research Report and Toggle Units/Stockpiles (id 99 of the world list, 0x480f54, routine 0x435a36; the same number stands for Demolish Building in the settlement list, 0x4813a4, and for Pause Battle in the battle list, 0x481584). With the stockpiles shown, a resource can be dragged to another own territory and sent as outside the tutorial. It is not required: step 48 still waits only for the Research box. The toggle exists only in the world list, and step 48 is always reached in the world view.
- **Random draws**: none.
- **Goes with**: TUT-5 (its table has this button already).
- **Checked**: read in the code by two readers.

### TUT-8 A step counts as done although its action failed

- **Original**: the mark "the action was done" (0x499c30) is set before the action, or without a look at its result: step 28 for any unit dropped on any territory that is not the player's (0x434444-0x434450); step 31 also after a refusal of Morale (0x433908-0x433911); step 19 before the test for a full queue (0x457600); step 21 before the move is sent, and only when the Farm held exactly one worker (0x433c0f-0x433c16); step 44 before the move (0x43488c); steps 15 and 38 before the building is started (0x435f21); steps 14 and 37 before the test whether it can be paid (0x45c184-0x45c1a4). The mark is not cleared when steps 30, 40, 43 and 48 end (nor at 8, 15, 17, 23, 24, 25 and 39, where it does no harm), so the steps after them can begin with it set, while Morale (0x433788) and OK in the Research box (0x45af4c) set it at any step. The mark for the last opened box (0x499c38) stays from earlier boxes too (only Select Building clears it when it closes, 0x45c235-0x45c277).
  The case that hurts is step 28. A Colonizer dropped on a place it cannot reach this turn normally walks toward it and stands in the free land next to home, so all goes well. When no way over land leads to the place and neither the seas around it nor the seas and islands beyond them lead to free land that can be reached, the order is refused (0x412293 gives 0), it stays at home, and the step is done all the same. In turn 3 the advisor says "you now own two territories" (clip 1327), step 44 wants colonists moved into the new one, and End Turn is off.
- **In play**: drop the Colonizer in turn 2 on an island from which no chain of seas and islands leads to free land that it can reach, and the tutorial goes on as if it had settled. In turn 3 it asks for something you cannot do; only End Tutorial is left.
- **Correction**:
  1. When a step begins, clear 0x499c30 and 0x499c38, at the moment at which the new step number is written. (Step 18 begins in the double-click itself, 0x434116, and the box that opens then sets its mark, 0x4578f9; cleared later, the step would wait for ever.)
  2. Set the mark only for the action of the present step and only after it succeeded. 14 and 37: the box was closed with the Farm (4) or the University (17) chosen. 15 and 38: that building was started (0x4457ff gave no refusal). 19: the Colonizer stands in the queue. 21: after a drop on the Farm it has 2 or more workers, whether or not this drop moved one. 20, 27 and 34: as now (0x457480, 0x4565b0, 0x4574b3). 31: the Morale box opened. 32: the Morale box was closed again. 44: colonists were moved from one own territory to another own territory. 48 and 49: the Research box opened; OK in it at step 49.
  3. Step 28: after the drop and its move order, look at the unit. The step is done when it is a Colonizer (type 24) with the mission Build Settlement (8) and the territory it stands in now (+0x3c) is land (+0x21 not 0) and has no owner (+0x20 = -1). Otherwise clear its destination (+0x44 = 0) if it still stands at home, show the current message again and wait; the Colonizer can be dragged again. A drop of any other unit shows the message and moves nothing.
  4. So that rule 3 cannot block the player: when step 28 begins, search with the Colonizer from home (0x422f48, 3 move points, path mode 1). If no free land territory can be reached, any drop completes the step.
  5. When turn 3 begins and the colony still has only one territory (nothing could be reached, or somebody else took the land in the same turn), show texts 5033 and 5017 as now (Zoom Out is needed, because the buttons of step 48 are in the world list only), leave out 5034 and 5035 and step 44, and in the world view show 5036 and 5038 and go to step 48.
  6. Select Building does not list a building that cannot be paid, unless Show All Buildings is ticked (0x45c00a), so a player without the money could never choose the University. Test its price when step 34 ends and again when the box opens in step 36. When it cannot be paid, close the box, leave out steps 36 to 38 and the messages 5029 to 5031 that have not been shown yet, and the clip before 5032, show 5032 ("Press this button to end your turn.") and go to step 39. Nothing is put on the pointer. For the Farm this cannot happen, because the tutorial's start is fixed (500 credits); if it does, end the tutorial (0x44d0f5).
- **Random draws**: none of its own. A second drag sends a second move order, which draws nothing.
- **Goes with**: BAT-34 (a Colonizer dropped on a sea beside its home stays at home), TUT-5 (Zoom Out at step 43), TUT-6, TUT-12.
- **Checked**: read in the code by two readers. The move order 0x412293 was run on its own with a small made-up map of nine territories: far land, land behind it, and a sea next to reachable land all brought the Colonizer to the free land next to home (with BAT-34 the sea no longer does so when it touches home too); an island, a far sea and a sea that touches only an island were refused and it stayed at home.

### TUT-9 Turn 4 of the tutorial has no step

- **Original**: at the start of each turn 0x44275c sets the step: 8 in turn 1, 25 in turn 2, 40 in turn 3, 47 in turn 4 (0x44278f). The step machine (0x44d4c6) goes to no further step from turn 4 on (0x44d52c); it only repeats the last message (TUT-10). The refusals of single orders stay in force, but the buttons that were turned on at the start of the turn (0x4362e8) stay on until the toolbar picks its list again (Page Up, Page Down, a new window size, Personal Settings as in TUT-5, or Combat Report when there was a battle to watch, 0x435933); then all are gray (0x44c1d0). Turn 4 can be reached only when End Turn is pressed in the moment when all buttons work (TUT-5), because End Turn is off in turn 3.
- **In play**: whoever is quick enough to end turn 3 sits in a tutorial that says nothing new and refuses most orders.
- **Correction**: with TUT-5 End Turn cannot be pressed in turn 3 before the tutorial has ended at step 49. To be safe, the start of a turn sets a step only in turns 1, 2 and 3; if turn 4 should begin while the tutorial runs, end the tutorial (0x44d0f5) instead.
- **Random draws**: none.
- **Goes with**: TUT-5.
- **Checked**: read in the code by two readers.

### TUT-10 The message comes back every 10 seconds, over anything

- **Original**: the step machine counts its ticks in 0x499c24 and shows the last message again at 300, which is about 10 seconds (0x44d4d6-0x44d4fb). It asks only whether the tutorial runs and whether a message is open (0x44d4c9, 0x44d4d6), and counts before any other test. Steps 8 and 25 do wait for a movie (0x454219), the reminder does not. The count goes back to 0 only when a message opens and closes (0x44d472, 0x44d49a), not when a turn begins. The Current Events box opens at the start of a turn (0x443218) before the new step is set (0x44329d).
- **In play**: the reminder opens over a movie, over the Current Events box, over Load Game or Personal Settings. At the start of turns 2 and 3 it can say "Press this button to end your turn" once more, although you have just done so, when the 10 seconds run out before the first message of that turn comes (in turn 2 it waits for the end of a movie, 0x44d85f).
- **Correction**: advance the count only when no movie runs and either no box is open or the open box is one a step works in: Select Building, Build Unit, Building Production, Unit Orders, Territory Morale, Research, or one of the race, planet and landing screens of steps 5 to 7. In every other box (Current Events, message boxes, the amount box, the file boxes, Personal Settings, help) the count stands still. Set it to 0 when a message opens, when a message closes, when a turn begins (0x44275c), when a game is loaded and when the tutorial starts (0x44d018; the original leaves the count and the last message, 0x499c2c, of a tutorial that was left before). At 300 ticks show the current message, as now.
- **Random draws**: none in the game. Each box less leaves out the draws for the moving picture of the advisor (first generator, 0x42aafe; in the remake the separate stream).
- **Goes with**: TUT-6 (the reminder takes the building off the pointer).
- **Checked**: read in the code by two readers. The reminder over an open Current Events box was also seen in play.

### TUT-11 Keys and bars get past the tutorial

- **Original**: these have no test for the tutorial (0x499c20): D, which arms Demolish in the settlement view (0x433abe); Delete, which disbands the selected unit in the world view after a question (0x433690); Alt+1 to Alt+6, which set the taxes (0x435d61). In Building Production a press on a bar the step does not ask for shows the message (0x456b5a) but goes on into the change of the bar (0x456b77-0x456b96) and also starts a drag (0x4aef8c, 0x456b9b), so moving the pointer changes the bar further.
- **In play**: you can demolish the Farm or disband the Colonizer the next step needs, and then be stuck. A click on the wrong production bar is refused with a message, and the bar moves all the same.
- **Correction**: (The keys of End Turn, Set Tax Rates, Statistics, the black market and the other items of these menus have no test of their own either (only Next Territory, Previous Territory and the two Zoom items have one, 0x435b4f, 0x435bfa, 0x434f13). They do nothing because the tutorial grays all menus but File, 0x44d01c-0x44d036; the keys of File go on working. A program whose keys do not go through the menus must hold them back as well.) While the tutorial runs, D, Delete and Alt+1 to Alt+6 show the current message and do nothing else. A press on a production bar is accepted only for the fifth bar (Build Units, index 4) at step 20 and the second bar (food, index 1) at step 34; any other press shows the current message, does not set the bar and does not begin a drag. The plus and minus buttons, the locks, Circular Queue and Shut Down stay as in the original: they are not refused there and cannot block a step. (Shut Down is not even in the box of a City Center or Farm: it is left out for a building that works, has all its materials and uses no energy, 0x457a19-0x457a46. The University uses energy, but in the original its box can be opened only through Statistics near the end, 0x4584b5, with TUT-5 not at all, and no step needs its work.)
- **Random draws**: none.
- **Goes with**: UI-31 (a drag belongs to the bar where it began).
- **Checked**: read in the code by two readers. That D arms Demolish in the tutorial was also seen in play.

### TUT-12 A refused Unit Orders box still changes the unit

- **Original**: when Unit Orders opens at a step that does not want it, the opening routine shows the message and closes the box (0x4564de-0x4564e6), but then runs on: it sets the mark "Unit Orders was opened" (0x4564eb) and fills the box (0x45615a). The fill can reset the mission (0x4562ae) and the battle order (0x456403, 0x456412) of the unit. It is reached only through a double-click on an own unit in Statistics (0x4584b5); the double-click on the map refuses before the box opens (0x434fc5), except for a Colonizer at step 26, where the box is wanted (0x43508a-0x43509b).
- **In play**: rarely seen. While all buttons work for a moment (TUT-5), or after a battle replay has opened the menus (UI-12), a unit opened from Statistics is refused, but the box counts as opened (0x499c38 = 4). When this happens before step 26, that step is over at once (0x44d8aa), and at step 27 the box can no longer be opened (0x43507d-0x4350a4, 0x4564d4-0x4564e6): only End Tutorial is left.
- **Correction**: test the step before anything else. When the box is refused, show the current message (0x44d4b6), close the box and stop: no mark, no fill, no change to the unit.
- **Random draws**: none.
- **Goes with**: TUT-5 (Statistics is then off during the whole tutorial), BAT-15 (opening Unit Orders never changes the unit; only OK does).
- **Checked**: read in the code by two readers.

### TUT-13 The start menu never offers the tutorial first

- **Original**: the start menu makes Tutorial its default button while the mark "tutorial done" (0x47fac4) is 0, else Quick Start (0x45e0de-0x45e0ec). The mark starts as 0 and is kept in DEADLOCK.PRF at +0x5e. But before every start menu 0x43d27f calls the routine that ends the tutorial (0x44d0f5), and this sets the mark to 1 (0x44d100) whether a tutorial was running or not. So it is 1 before the menu is ever drawn. Nothing else reads it.
- **In play**: Enter in the start menu always means Quick Start, also for someone who has never played.
- **Correction**: set the mark only when a tutorial that is running ends (0x499c20 was 1 at that moment): at its last step, by End Tutorial, or by leaving it for another game or leaving the program. (Look at the flag before 0x44195c clears it: a load does that first, 0x43862f, 0x4419c0, and ends the old game only later, if at all, 0x438720.) Write the settings after that: the original writes them first (0x44341c) and ends the tutorial afterwards (0x440fdf). Keep the mark with the player's settings. While it is 0 the default button is Tutorial, afterwards Quick Start.
- **Random draws**: none.
- **Goes with**: TUT-14 (the tutorial and the player's settings).
- **Checked**: read in the code by two readers.

### TUT-14 The tutorial overwrites the player's settings

- **Original**: The tutorial sets its options directly in the player's settings (0x44d018-0x44d0cc): 2 players, 5 City Centers, Random Events on, Hog Tied, no turn timer, its own world (0x44d04f), racial abilities Standard, the stats bar shown (0x44d083), Video Playback on (0x44d0cc), the message switches from a table of its own (0x44d059). They are not put back at its end (0x44d0f5), and after every game the settings are written to DEADLOCK.PRF (0x44341c).
- **In play**: After the tutorial, Game Options and Quick Start have the tutorial's settings instead of yours, and the messages you had switched off come again.
- **Correction**: The tutorial has settings of its own: 2 players, 5 City Centers, Random Events on, Fast Production off (its default; the original takes the player's), Hog Tied, racial abilities Standard, no timers, its own world (0x499c0c), its table of message switches, stats bar shown, Video Playback on. The player's settings are not touched by them, neither when it ends nor when it is left. Kept are only the mark of TUT-13 and what the player changes in Personal Settings during the tutorial. Changes made in another way, for example the message switches by Message Filter (0x4373ba), end with the tutorial, at its last step or when it is left. A game saved in the tutorial holds the tutorial's settings, and they come back when it is loaded (TUT-5); the player's own are not touched by that either.
- **Random draws**: none.
- **Goes with**: TUT-13, SET-7, SET-8 (the other settings that get lost).
- **Checked**: read in the code by two readers.
