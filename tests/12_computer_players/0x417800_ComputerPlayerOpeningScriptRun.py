# Formula of 0x417800 ComputerPlayerOpeningScriptRun, from
# rewrite\pseudocode\12_computer_players\0x417800_ComputerPlayerOpeningScriptRun.md
# Callees run as the exe's code and as their formula files: ComputerPlayerBuildingSiteChoose 0x4176bd (with
# BuildingOfFamilyFind 0x428d62), SendBuildingStart 0x4457ff, ComputerPlayerBuildingOfTypeFind 0x417676,
# ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741 (with 0x4280c8, 0x44597f and 0x4284af),
# ComputerPlayerColonistMoveSourceFind 0x416bb5 (with 0x42868d), ComputerPlayerBuildingBarIndexOfKind 0x412e57,
# SendBuildingBarShares 0x445cb7 (with BuildingBarSharesApply 0x4284eb), ComputerPlayerFinishedBuildingOfTypeFind
# 0x417628, ComputerTaskForceCreate 0x41cec4 (with 0x41bf98, 0x41cf43 and the memset 0x45f34c) and
# SkirineenMercenaryPrice 0x427a34 (with WholeSquareRoot 0x43f2bc).
# Stubbed on both sides (calls and arguments compared), answers built from the arguments:
#   ComputerTaskForceExpandForPurposeRequest 0x41bc04 (203 bytes, many callees): 1 when purpose + lowest score is
#     even, else 0; ComputerTaskForcesActionsRun 0x41d000 (the whole task-force tree): no answer;
#   the send routines SendMoveColonistsBetweenTerritories 0x445dd5 (1 when bit 4 of the source address is set, else
#     0), SendQueueUnit 0x445b6b (0 for an even unit type, else -1), SendResearchChoice 0x445e48,
#     SendColonyTaxLevel 0x445e95, SendSkirineenResourceTrade 0x446234, SendSkirineenMercenaryPurchase 0x44628f
#     (answer 0), SendCommand 0x446945 (answer 0);
#   the stubs of the callees' own files: ComputerPlayerBuildingSiteScore 0x412f75 (0x4176bd's score_stub),
#     BuildingStart 0x429329 (0x4457ff's building_start), ComputerTaskForceFill 0x41c2f8 (no answer),
#     TerritoryWorkersAssignAutomatically 0x4281d3 (no answer), StrengthOfNewUnitOfType 0x423a76 (0x427a34's).
# The stack locals territory (local_0x8), square (local_0x10) and the shares (local_0x34, with local_0x24 the share
# itself right after them) are kept at scratch places low in the machine's stack; IGNORE_WRITES leaves the stack out.
# The square: the stubbed score routine never writes the best square, so 0x4176bd hands back its never-written
# local 0xCDCDCDCD (as its formula file says). That holds only while that stack slot is fresh, so each script's
# operation-0 entry is its first entry (a later one would read what an earlier callee left in the slot).
# An accepted colonist move (0x445dd5 answers 1) is followed by a second 0x428741 that finds the same state as the
# first (a stub cannot move colonists), so the "placed after the move" branch (0x417967-0x41796c) is not reached.
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x417800
KEEP = 20


def _load(name):
    path = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), name)
    spec = _importlib_util.spec_from_file_location('lot_c_' + _os.path.basename(name)[:8], path)
    module = _importlib_util.module_from_spec(spec)
    module.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
    spec.loader.exec_module(module)
    return module


_site_choose = _load(_os.path.join('12_computer_players', '0x4176bd_ComputerPlayerBuildingSiteChoose.py'))
_building_start = _load(_os.path.join('03_territories', '0x4457ff_SendBuildingStart.py'))
_price = _load(_os.path.join('10_missions_events', '0x427a34_SkirineenMercenaryPrice.py'))


def expand_request(arguments):
    return 1 if (arguments[2] + arguments[3]) % 2 == 0 else 0


def move_colonists(arguments):
    return 1 if arguments[0] & 0x10 else 0


def queue_unit(arguments):
    return 0 if arguments[3] % 2 == 0 else u32(-1)


STUBS = {0x41bc04: expand_request, 0x41d000: None,
         0x445dd5: move_colonists, 0x445b6b: queue_unit, 0x445e48: 0, 0x445e95: 0, 0x446234: 0, 0x44628f: 0,
         0x446945: 0, 0x412f75: _site_choose.score_stub, 0x429329: _building_start.building_start, 0x41c2f8: None,
         0x4281d3: None, 0x423a76: _price.strength_of_new_unit}

TERRITORY_OUT = 0x0FE00400              # scratch place for local_0x8
SQUARE = 0x0FE00410                     # scratch place for local_0x10
SHARES = 0x0FE00420                     # scratch place for local_0x34 (four shares), local_0x24 (share) at + 0x10
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
RUNNING = 0x4b56fc                      # i32 per player
POSITION = 0x4b56c4                     # u32 per player
PLAYERS = 0x4ed50c
RING = 0x4b4d60
ZERO_SHARES = 0x4768e4
PURCHASE_PRICE = 0x4781e8
TERRITORIES = 0x4f241e


def formula(m, player):
    turn_ended = 0                                                           # 0x41780c-0x41780e
    player_record = u32(i32(player * 0x25e) + PLAYERS)                       # 0x417811-0x41781d
    flag = u32(RUNNING + player * 4)
    while m.i32(flag) != 0 and turn_ended == 0:                              # 0x417820, 0x417c27-0x417c35
        entry = m.u32(u32(POSITION + player * 4))                            # 0x417825
        operation = m.i8(entry + 0x0)                                        # 0x41782c
        b = [m.i8(entry + k) for k in range(12)]
        if u32(operation) > 11:                                              # 0x41782f-0x417838
            operation = 11
        if operation == 0:
            minister_slot = u32(i32(b[2] * 0x56) + player_record + 0x5a)     # 0x41786f-0x417879
            territory = m.call(0x4176bd, b[1], b[3], RING, SQUARE, -1, site=0x417896)   # 0x41787c-0x417896
            if territory != 0:                                               # 0x417899-0x41789b
                building = m.call(0x4457ff, territory, b[1], m.u32(SQUARE), site=0x4178ad)   # 0x41789d-0x4178ad
                if building != 0:                                            # 0x4178b0-0x4178b2
                    m.set_u8(building + 0xe, m.u8(minister_slot + 0x0))      # 0x4178b4-0x4178b9
                else:
                    m.set_u32(flag, 0)                                       # 0x4178c1-0x4178c3
            else:
                m.set_u32(flag, 0)                                           # 0x4178cf-0x4178d1
        elif operation == 1:
            workers_left = b[2]                                              # 0x4178dd-0x4178e1
            building = m.call(0x417676, b[1], RING, TERRITORY_OUT, site=0x4178f7)   # 0x4178e4-0x4178f7
            if building != 0:                                                # 0x4178fa-0x4178fe
                if workers_left != 0:                                        # 0x417904-0x417908
                    while True:
                        placed = 0                                           # 0x41790a
                        territory = m.u32(TERRITORY_OUT)
                        if m.call(0x428741, territory, building, site=0x417914) != 0:   # 0x41790c-0x417919
                            placed = 1                                       # 0x41791b
                            workers_left = i32(workers_left - 1)             # 0x417920-0x417923
                        elif m.i32(player_record + 0xc) >= 25:               # 0x417925-0x41792c
                            source = m.call(0x416bb5, player, territory, RING, site=0x41793c)   # 0x41792e-0x41793c
                            if source != 0:                                  # 0x41793f-0x417943
                                if m.call(0x445dd5, source, territory, 100, 0, site=0x417951) != 0:   # 0x417945-0x417956
                                    if m.call(0x428741, territory, building, site=0x417960) != 0:     # 0x417958-0x417965
                                        placed = 1                           # 0x417967
                                        workers_left = i32(workers_left - 1)  # 0x41796c
                        if not (placed != 0 and workers_left != 0):          # 0x41796f-0x417977
                            break
                if workers_left != 0 and m.i8(building + 0x5) != 13:         # 0x417979-0x41798d
                    m.set_u32(flag, 0)                                       # 0x417993-0x417995
            else:
                m.set_u32(flag, 0)                                           # 0x4179a1-0x4179a3
        elif operation == 2:
            building = m.call(0x417676, b[1], RING, TERRITORY_OUT, site=0x4179c2)   # 0x4179af-0x4179c2
            if building != 0:                                                # 0x4179c5-0x4179c9
                pair_offset = 0                                              # 0x4179cf
                bar_kind = m.i8(entry + pair_offset + 0x2)                   # 0x4179d1-0x4179d6
                m.set_u32(SHARES + 0x10, u32(m.i8(entry + pair_offset + 0x3)))   # 0x4179d9-0x4179de share
                for k in range(4):                                           # 0x4179e1-0x4179f3
                    m.set_u32(SHARES + 4 * k, m.u32(ZERO_SHARES + 4 * k))
                while bar_kind != 0 and pair_offset < 8:                     # 0x4179f4, 0x417a2b-0x417a34
                    bar_index = m.call(0x412e57, building, bar_kind, site=0x4179fc)   # 0x4179f6-0x4179fc
                    if bar_index == -1:                                      # 0x417a01-0x417a04
                        m.set_u32(flag, 0)                                   # 0x417a06-0x417a08
                        break                                                # 0x417a0f
                    m.set_u32(u32(SHARES + bar_index * 4), m.u32(SHARES + 0x10))   # 0x417a11-0x417a14
                    pair_offset = pair_offset + 2                            # 0x417a18
                    bar_kind = m.i8(entry + pair_offset + 0x2)               # 0x417a1b-0x417a20
                    m.set_u32(SHARES + 0x10, u32(m.i8(entry + pair_offset + 0x3)))   # 0x417a23-0x417a28
                if m.i32(flag) != 0:                                         # 0x417a36-0x417a3e
                    m.call(0x445cb7, m.u32(TERRITORY_OUT), building, SHARES, site=0x417a4e)   # 0x417a44-0x417a4e
            else:
                m.set_u32(flag, 0)                                           # 0x417a58-0x417a5a
        elif operation == 3:
            building = m.call(0x417628, b[1], RING, TERRITORY_OUT, site=0x417a79)   # 0x417a66-0x417a79
            if building != 0:                                                # 0x417a7c-0x417a80
                if m.call(0x445b6b, m.u32(TERRITORY_OUT), player_record, building, b[2], site=0x417a97) != 0:   # 0x417a82-0x417a97
                    m.set_u32(flag, 0)                                       # 0x417a9d-0x417a9f
            else:
                m.set_u32(flag, 0)                                           # 0x417aab-0x417aad
        elif operation == 4:
            if m.call(0x41bc04, player, 1, b[2], b[3], site=0x417acd) == 0:  # 0x417ab9-0x417acd
                m.set_u32(flag, 0)                                           # 0x417ad3-0x417ad5
        elif operation == 5:
            if m.call(0x41cec4, player, -1, -1, 0, b[2], 100, site=0x417af6) == 0:   # 0x417ae1-0x417af6
                m.set_u32(flag, 0)                                           # 0x417afc-0x417afe
        elif operation == 6:
            m.call(0x445e48, player, b[2], site=0x417b10)                    # 0x417b0a-0x417b10
        elif operation == 7:
            m.call(0x445e95, player, b[2], site=0x417b20)                    # 0x417b1a-0x417b20
        elif operation == 8:
            home_territory = u32(i32(m.i16(player_record + 0x6) * 0x6ce) + TERRITORIES)   # 0x417b2a-0x417b3d
            if b[3] < 0:                                                     # 0x417b40-0x417b44
                if m.i32(u32(home_territory + 0x3a + b[2] * 4)) >= b[3]:     # 0x417b46-0x417b57
                    m.call(0x446234, player_record, b[2], b[3], m.i16(home_territory + 0x1a), site=0x417b6e)   # 0x417b59-0x417b6e
                else:
                    m.set_u32(flag, 0)                                       # 0x417b78-0x417b7a
            else:
                cost = i32(b[3] * m.i32(u32(PURCHASE_PRICE + b[2] * 4)))     # 0x417b86-0x417b8e
                if cost <= m.i32(player_record + 0xc):                       # 0x417b95-0x417b9b
                    m.call(0x446234, player_record, b[2], b[3], m.i16(home_territory + 0x1a), site=0x417bb2)   # 0x417b9d-0x417bb2
                else:
                    m.set_u32(flag, 0)                                       # 0x417bb9-0x417bbb
        elif operation == 9:
            price = m.call(0x427a34, player_record, b[2], site=0x417bcc)     # 0x417bc4-0x417bcc
            if price <= m.i32(player_record + 0xc):                          # 0x417bd1-0x417bd7
                m.call(0x44628f, player_record, b[2], m.i16(player_record + 0x6), site=0x417be9)   # 0x417bd9-0x417be9
            else:
                m.set_u32(flag, 0)                                           # 0x417bf0-0x417bf2
        elif operation == 10:
            turn_ended = 1                                                   # 0x417bfb
        else:
            m.set_u32(flag, 0)                                               # 0x417c04-0x417c06
        if m.i32(flag) != 0:                                                 # 0x417c0d-0x417c15
            position = u32(POSITION + player * 4)
            m.set_u32(position, u32(m.u32(position) + 12))                   # 0x417c17-0x417c1f
    if m.i32(flag) != 0:                                                     # 0x417c3b-0x417c43
        m.call(0x41d000, player, site=0x417c46)                              # 0x417c45-0x417c46
    return m.i32(flag)                                                       # 0x417c4b


# ---------------------------------------------------------------- cases

TASK_FORCES = 0x4b6904


def world(random, player, script, running=1, credits=1000, ring=None, home=5, stocks=None, slot_positions=None,
          start_entry=0, task_force_weights=None):
    """script: 12-byte entries (lists of up to 12 numbers); ring: per territory
    {'buildings': [(square, type, family, labor, workers, codes)], 'housing': [(square, workers)], 'population',
    'continent'}."""
    ring = ring if ring is not None else [{}]
    records = {'script': {'size': 12 * len(script) + 12,
                          'fields': [[12 * k, 'i8', (list(e) + [0] * 12)[:12], 1] for k, e in enumerate(script)]}}
    pr = PLAYERS + 0x25e * player
    g = [[RUNNING + 4 * player, 'i32', running],
         [POSITION + 4 * player, 'ptr', {'record': 'script', 'offset': 12 * start_entry}],
         [pr + 0x6, 'i16', home], [pr + 0xc, 'i32', credits], [pr + 0, 'i8', player]]
    positions = slot_positions or [random.choice([0, 1, 2, 3, 4, 5, 9]) for _ in range(6)]
    g += [[pr + 0x5a + 0x56 * s, 'u8', v] for s, v in enumerate(positions)]
    home_record = TERRITORIES + 0x6ce * home
    g.append([home_record + 0x1a, 'i16', home])
    for r, v in enumerate(stocks or [random.choice([0, 50, 1000]) for _ in range(11)]):
        g.append([home_record + 0x3a + 4 * r, 'i32', v])
    weights = task_force_weights or [random.choice([0, 50, 100, 150, 200]) for _ in range(8)]
    for s, w in enumerate(weights):
        g.append([TASK_FORCES + 0x420 * player + 0x84 * s + 0xe, 'i16', w])
    count = len(ring)
    g.append([RING, 'ptr', {'record': 'territory0'}])
    g.append([RING + 4, 'ptr', {'record': 'node1'}] if count > 1 else [RING + 4, 'u32', RING])
    for k in range(1, count):
        nxt = [4, 'ptr', {'record': 'node%d' % (k + 1)}] if k + 1 < count else [4, 'u32', RING]
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}], nxt]}
    for k, t in enumerate(ring):
        fields = [[0x1a, 'i16', 20 + k], [0x20, 'i8', player], [0x22, 'i8', t.get('continent', 0)],
                  [0x30, 'i16', t.get('population', 100)]]
        for j, (square, kind, family, labor, workers, codes) in enumerate(t.get('buildings', [])):
            name = 'building%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', 6], [4, 'i8', kind],
                                                      [5, 'i8', family], [8, 'i16', 1], [0x14, 'u16', labor],
                                                      [0x18, 'i8', workers], [0x19, 'i8', [20] * 5, 1],
                                                      [0x1e, 'i8', codes, 1]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        for j, (square, workers) in enumerate(t.get('housing', [])):
            name = 'housing%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', 6], [4, 'i8', 3],
                                                      [5, 'i8', 13], [8, 'i16', 1], [0x18, 'u8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    return {'arguments': {'player': player}, 'globals': g, 'records': records}


FARM = (3, 4, 1, 0, 0, [0, 12, 13, 0, 0])
PLANT = (4, 10, 3, 0, 0, [0, 15, 16, 0, 0])
SITE = (6, 10, 3, 40, 0, [0, 15, 16, 0, 0])
TOWN = {'buildings': [FARM, PLANT, SITE], 'housing': [(0, 30)], 'population': 500}
EMPTY_HOMES = {'buildings': [FARM, PLANT], 'housing': [(0, 0)], 'population': 100}
SOURCE = {'housing': [(1, 9)], 'population': 500}
END = [11]
TURN = [10]


def noted(c, note):
    c['note'] = note
    return c


def random_entry(random):
    op = random.choice([1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11, 12, -1])
    e = [op] + [0] * 11
    if op == 1:
        e[1] = random.choice([4, 10, 3, 13, 22]); e[2] = random.choice([0, 1, 2, 5, -1])
    elif op == 2:
        e[1] = random.choice([4, 10, 22])
        for p in range(random.randrange(0, 6)):
            if 2 + 2 * p < 12:
                e[2 + 2 * p] = random.choice([12, 13, 15, 16, 0, 7])
            if 3 + 2 * p < 12:
                e[3 + 2 * p] = random.choice([0, 25, 50, 100, -10])
    elif op == 3:
        e[1] = random.choice([4, 10, 22]); e[2] = random.randrange(0, 20)
    elif op == 4:
        e[2] = random.randrange(0, 10); e[3] = random.randrange(-5, 30)
    elif op == 5:
        e[2] = random.choice([1, 3, 4, 5, 6, 9, 12])
    elif op in (6, 7):
        e[2] = random.randrange(-1, 40)
    elif op == 8:
        e[2] = random.randrange(0, 11); e[3] = random.choice([-50, -1, 0, 1, 10, 100, 127, -128])
    elif op == 9:
        e[2] = random.randrange(0, 11)
    return e


def cases(random, runs):
    yield noted(world(random, 0, [END], running=0), 'not running: returns 0, nothing called')
    yield noted(world(random, 0, [END]), 'operation 11: the script ends')
    yield noted(world(random, 1, [TURN, END]), 'operation 10: the turn ends, position + 12, task forces run, 1')
    yield noted(world(random, 1, [[12], END]), 'operation 12: as 11')
    yield noted(world(random, 1, [[-1], END]), 'operation -1 (unsigned above 11): as 11')
    yield noted(world(random, 1, [[127], END]), 'operation 127: as 11')
    yield noted(world(random, 2, [[6, 0, 17], [7, 0, 3], TURN]), 'research 17, tax 3, end of turn')
    yield noted(world(random, 2, [[6, 0, 17], [7, 0, 3], TURN, [6, 0, 5], END], start_entry=3),
                'started at the fourth entry: research 5, end of script')
    # operation 0
    for kind, purpose in ((13, 9), (10, 0), (4, 3), (33, 1)):
        yield noted(world(random, 3, [[0, kind, 2, purpose], TURN], ring=[TOWN, {'housing': [(3, 5)]}], slot_positions=[0, 1, 7, 3, 4, 5]),
                    'operation 0: building type %d for minister 2 (position 7), purpose %d' % (kind, purpose))
    yield noted(world(random, 3, [[0, 4, 2, 0], TURN], ring=[{'buildings': [FARM]}]), 'operation 0: no housing anywhere, no site')
    yield noted(world(random, 3, [[0, 8, 1, 0], TURN], ring=[TOWN]), 'operation 0: type 8 (two low bits 0): not started')
    yield noted(world(random, 3, [[0, 5, -1, 0], TURN], ring=[TOWN]), 'operation 0: minister -1 (the byte before slot 0)')
    # operation 1
    yield noted(world(random, 4, [[1, 4, 3], TURN], ring=[TOWN]), 'operation 1: three workers into the farm')
    yield noted(world(random, 4, [[1, 4, 40], TURN], ring=[TOWN]), 'operation 1: 40 asked, the farm fills at 8: the script ends')
    yield noted(world(random, 4, [[1, 3, 40], TURN], ring=[TOWN]), 'operation 1: housing (family 13) not filled: no end')
    yield noted(world(random, 4, [[1, 4, 0], TURN], ring=[TOWN]), 'operation 1: 0 workers')
    yield noted(world(random, 4, [[1, 4, -1], TURN], ring=[TOWN]), 'operation 1: -1 workers: counts down from -1')
    yield noted(world(random, 4, [[1, 22, 3], TURN], ring=[TOWN]), 'operation 1: no building of type 22: the script ends')
    yield noted(world(random, 4, [[1, 4, 2], TURN], ring=[EMPTY_HOMES, SOURCE], credits=24),
                'operation 1: nobody at home, credits 24: no move, the script ends')
    for credits in (25, 5000):
        yield noted(world(random, 4, [[1, 4, 2], TURN], ring=[EMPTY_HOMES, SOURCE], credits=credits),
                    'operation 1: nobody at home, credits %d: a source, the move (stub by address), still none placed' % credits)
        yield noted(world(random, 4, [[1, 4, 2], TURN], ring=[EMPTY_HOMES, {'housing': [(1, 0)], 'population': 500}, {}],
                          credits=credits), 'operation 1: nobody at home, no source')
    # operation 2
    yield noted(world(random, 5, [[2, 4, 12, 60, 13, 40], TURN], ring=[TOWN]), 'operation 2: food 60, wood 40')
    yield noted(world(random, 5, [[2, 4, 0, 60], TURN], ring=[TOWN]), 'operation 2: no pair: all shares 0')
    yield noted(world(random, 5, [[2, 4, 15, 60], TURN], ring=[TOWN]), 'operation 2: the farm has no energy bar: the script ends')
    yield noted(world(random, 5, [[2, 4, 12, 10, 12, 20, 13, 30, 13, -5, 7, 9], TURN], ring=[TOWN]),
                'operation 2: four pairs, repeated kinds; bytes 10 and 11 read after the fourth')
    yield noted(world(random, 5, [[2, 10, 15, 100, 16, -128], TURN], ring=[TOWN]), 'operation 2: the plant, share -128')
    yield noted(world(random, 5, [[2, 13, 12, 10], TURN], ring=[TOWN]), 'operation 2: no building of type 13 found by type')
    yield noted(world(random, 5, [[2, 3, 0, 0], TURN], ring=[TOWN]), 'operation 2: the housing (type 3), no pairs')
    # operation 3
    for unit in (4, 5):
        yield noted(world(random, 6, [[3, 4, unit], TURN], ring=[TOWN]), 'operation 3: queue unit %d at the farm' % unit)
    yield noted(world(random, 6, [[3, 10, 2], TURN], ring=[{'buildings': [SITE]}]), 'operation 3: only an unfinished plant: the script ends')
    # operations 4 and 5
    yield noted(world(random, 0, [[4, 0, 2, 4], TURN]), 'operation 4: the expand stub answers 1')
    yield noted(world(random, 0, [[4, 0, 2, 3], TURN]), 'operation 4: the expand stub answers 0: the script ends')
    yield noted(world(random, 0, [[5, 0, 3], TURN], task_force_weights=[50, 150, 0, 200, 100, 0, 50, 300]),
                'operation 5: a task force of kind 3 in the slot of lowest weight')
    yield noted(world(random, 0, [[5, 0, 4], TURN], task_force_weights=[101, 150, 120, 200, 101, 102, 150, 300]),
                'operation 5: kind 4 (no fill); every weight above 100: no slot, the script ends')
    # operation 8
    yield noted(world(random, 1, [[8, 0, 3, -20], TURN], stocks=[0, 0, 0, 25] + [0] * 7), 'operation 8: a sale of 20, stock 25')
    yield noted(world(random, 1, [[8, 0, 3, -20], TURN], stocks=[0, 0, 0, -30] + [0] * 7), 'operation 8: stock -30 below -20: ends')
    yield noted(world(random, 1, [[8, 0, 3, -128], TURN], stocks=[0, 0, 0, -128] + [0] * 7), 'operation 8: stock equal to b3')
    yield noted(world(random, 1, [[8, 0, 2, 10], TURN], credits=0), 'operation 8: a purchase, credits 0')
    yield noted(world(random, 1, [[8, 0, 2, 10], TURN], credits=100000), 'operation 8: a purchase, credits 100000')
    yield noted(world(random, 1, [[8, 0, 2, 0], TURN], credits=0), 'operation 8: amount 0 costs 0')
    yield noted(world(random, 1, [[8, 0, 2, 10], TURN], credits=100000, home=0), 'operation 8: home territory 0')
    # operation 9
    for credits in (0, 99, 100000):
        yield noted(world(random, 2, [[9, 0, 4], TURN], credits=credits), 'operation 9: mercenary 4, credits %d' % credits)
    yield noted(world(random, 3, [[1, 4, 2], [2, 4, 12, 50], [3, 4, 2], [4, 0, 1, 1], [5, 0, 6], [6, 0, 9],
                                  [7, 0, 2], [8, 0, 1, 1], [9, 0, 0], TURN], ring=[TOWN, SOURCE], credits=100000),
                'operations 1 to 9 in one turn')
    for _ in range(runs):
        player = random.randrange(7)
        script = [random_entry(random) for _ in range(random.randrange(1, 7))]
        if random.random() < 0.3:
            script = [[0, random.choice([4, 10, 13, 8, 33]), random.randrange(-1, 6), random.randrange(0, 10)]] + script
        script.append(random.choice([TURN, END]))
        ring = []
        for _ in range(random.randrange(1, 4)):
            t = random.choice([TOWN, EMPTY_HOMES, SOURCE, {}])
            ring.append(dict(t, continent=random.choice([0, 1])))
        yield world(random, player, script, running=random.choice([1, 1, 1, 0, 5]),
                    credits=random.choice([0, 24, 25, 100, 1000, 100000, i32(random.getrandbits(32))]), ring=ring,
                    home=random.randrange(0, 30))
