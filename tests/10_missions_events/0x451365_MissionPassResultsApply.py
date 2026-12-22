# Formula of 0x451365 MissionPassResultsApply, from
# rewrite\pseudocode\10_missions_events\0x451365_MissionPassResultsApply.md
# Stubbed on both sides (each answers 0 and writes nothing; the calls and their arguments are compared):
#   0x437021 EventMessagePost and 0x437118 EventMessagePostWithLogValues (every message the passes post);
#   0x4227fb UnitRemoveWithCargo (a destroyed sabotage target; also the caught unit in 0x4511dc);
#   0x422029 UnitListValidateAll and 0x430287 DebugLogMessageWrite (called by 0x422318);
#   0x422f48 ReachableTerritoriesSearch (the route search of 0x45115a: the reached flags + 0x1c and the
#     route costs + 0x662 are the case's);
#   0x4294c2 AutomaticBuildingPlace (the Housing of a new settlement: site search, building records, roads);
#   0x4227a4 UnitDisband (the Colonizer: housing room, worker assignment, unit removal).
# Run as their formula files: 0x4510df (0x422ff1, 0x440678), 0x422318, 0x4511dc (0x450f50), 0x4512c9, 0x45130a,
# 0x4295cd (0x42958a), 0x440678, 0x4512c2, 0x43c4a4, 0x451067 (0x4239d9), 0x450fc8, 0x44de3b (0x44dd0e and the
# version limits routine 0x42fdf4 through the pointer 0x479338), 0x447e60, 0x45115a, 0x41f3e0, 0x441f8e, 0x428d62,
# 0x42306f (0x441aea).
# The price buffer [ebp - 0x6c] is on the exe's stack; the formula keeps it at a scratch heap address (PRICE) that
# the exe never touches, left out of the comparison by IGNORE_WRITES.
ADDRESS = 0x451365
KEEP = 16
STUBS = {0x437021: 0, 0x437118: 0, 0x4227fb: 0, 0x422029: 0, 0x430287: 0, 0x422f48: 0, 0x4294c2: 0, 0x4227a4: 0}
PRICE = 0x203fd000
IGNORE_WRITES = [(PRICE, 0x34)]
ORDER_LIST = 0x4de8e8                   # i32 x 560 record numbers
UNITS = 0x56545e                        # unit records of 0x5c bytes
PLAYER_RECORDS = 0x4ed50c
PLAYER_IN_GAME = 0x4ed50d               # u8, player records + 1
PLAYER_RACE = 0x4ed50e                  # i8, player records + 2
MOVE_TYPE = 0x498551                    # i8, unit table (0x498540 + 24 x type) byte 17
BUILDING_NAME = 0x4979a4                # ptr, building table (40-byte records)
TECHNOLOGIES = 0x498be4
TECHNOLOGY_NAME = 0x498bf8              # ptr, technology table + 0x14
RACE_NAMES = 0x4a1068
RESOURCE_NAMES = 0x4a10c4               # ptr by resource code
RESOURCE_NAMES_WITH_UNITS = 0x4a111c    # ptr by resource number
SHAMAN_CODES = 0x4808a0                 # i32 x 5 bonus codes
STEAL_TECHNOLOGY_ROW = 0x4b8868         # i16, race table row 44
SHAMAN_ROW = 0x4b88ca                   # i16, race table row 51
RACE_ROW_42 = 0x4b884c                  # i16, spy caught base (read by 0x450f50)
STOCKS = 0x4f2458                       # territory records + 0x3a
TERRITORIES = 0x4f241e
TERRITORY_COUNT = 0x47fb68
LIMITS_POINTER = 0x479338
EVENTS = 0x5749a0


def race_name(m, race):
    return m.u32(RACE_NAMES + race * 4)


def first_pass(m, unit, territory):
    mission = m.i8(unit + 0x25)                                      # 0x4513aa
    if u32(mission) > 19:                                            # 0x4513ae-0x4513b1
        return
    if mission == 10:                                                # Repair, 0x4513f5
        if m.u16(unit + 0x2c) != 0:                                  # 0x4513f5-0x4513fa
            m.set_u16(unit + 0x2c, 0)                                # 0x4513fc
            m.call(0x437021, m.i8(unit + 0x8), 24, unit + 0xb, 0, 0, 0, site=0x451413)   # 0x451402-0x451413
        m.set_u8(unit + 0x25, 0)                                     # 0x451418
        return
    if mission == 11:                                                # Uncloak, 0x451421
        m.call(0x4510df, m.i8(unit + 0x8), territory, site=0x451427)     # 0x451421-0x451427
        return
    if 13 <= mission <= 19:                                          # Transfer, 0x451431
        receiver = -1                                                # 0x451431
        receiver_race = m.i8(unit + 0x25) - 13                       # 0x451438-0x45143f
        player = 0                                                   # 0x451442
        while True:
            if m.u8(PLAYER_IN_GAME + player * 0x25e) != 0 and m.i8(PLAYER_RACE + player * 0x25e) == receiver_race:   # 0x451444-0x451465
                receiver = player                                    # 0x451467
                break                                                # 0x45146a
            player = player + 1
            if not player < 7:                                       # 0x45146c-0x451470
                break
        if receiver == -1:                                           # 0x451472-0x451476
            return
        owner = m.i8(territory + 0x20)
        if (owner == -1 or owner == receiver) and not (m.i8(MOVE_TYPE + m.i8(unit + 0x6) * 24) == 1
                                                       and m.u8(territory + 0x21) == 0):     # 0x45147c-0x4514a6
            slot = 0                                                 # 0x4514ac-0x4514ae
            while True:
                if m.u32(unit + 0x48 + slot * 4) != 0 and m.i8(unit + 0x7) == 4:     # 0x4514b1-0x4514c2
                    m.set_u8(m.u32(unit + 0x48 + slot * 4) + 0x8, receiver)          # 0x4514c4-0x4514ce
                    m.call(0x437021, m.i8(unit + 0x8), 25, m.u32(unit + 0x48 + slot * 4) + 0xb,
                           race_name(m, receiver_race), 0, 0, site=0x4514f1)          # 0x4514d1-0x4514f1
                    m.call(0x437021, receiver, 27, race_name(m, receiver_race),
                           m.u32(unit + 0x48 + slot * 4) + 0xb, 0, 0, site=0x451514)  # 0x4514f6-0x451514
                slot = slot + 1
                if not slot < 3:                                     # 0x451519-0x451520
                    break
            m.call(0x437021, m.i8(unit + 0x8), 25, unit + 0xb, race_name(m, receiver_race), 0, 0,
                   site=0x45153b)                                    # 0x451522-0x45153b
            m.call(0x437021, receiver, 27, race_name(m, receiver_race), unit + 0xb, 0, 0, site=0x451557)   # 0x451540-0x451557
            m.set_u8(unit + 0x8, receiver)                           # 0x45155c-0x45155f
            m.set_u8(unit + 0x25, 0)                                 # 0x451562
            if m.i8(territory + 0x20) == receiver:                   # 0x451566-0x45156d
                m.call(0x422318, unit, territory, territory + 0x7a, territory + 0x76, site=0x451579)   # 0x45156f-0x451579
            if m.i8(unit + 0x6) != 12:                               # 0x45157e-0x451585
                return
            cargo_slot = 0                                           # 0x45158b
            while True:
                cargo = m.u32(unit + 0x48 + cargo_slot * 4)
                if cargo != 0:                                       # 0x45158d-0x451592
                    m.set_u8(cargo + 0x8, receiver)                  # 0x451594-0x45159b
                    m.set_u8(cargo + 0x25, 0)                        # 0x45159e-0x4515a2
                    m.call(0x437021, m.i8(cargo + 0x8), 25, cargo + 0xb, race_name(m, receiver_race), 0, 0,
                           site=0x4515c7)                            # 0x4515a6-0x4515c7
                    m.call(0x437021, receiver, 27, race_name(m, receiver_race), cargo + 0xb, 0, 0,
                           site=0x4515e7)                            # 0x4515cc-0x4515e7
                cargo_slot = cargo_slot + 1
                if not cargo_slot < 3:                               # 0x4515ec-0x4515f0
                    break
            return
        m.call(0x437021, m.i8(unit + 0x8), 26, unit + 0xb, race_name(m, receiver_race), race_name(m, receiver_race),
               0, site=0x451618)                                     # 0x4515f7-0x451618
        return
    if mission == 6:                                                 # Mechanical Sabotage, 0x451622
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x451622-0x451628
            return
        if m.i8(territory + 0x20) == -1:                             # 0x45162e-0x451633
            return
        if m.call(0x4511dc, territory, unit, 4, site=0x45163d) != 0:     # 0x451639-0x451644
            return
        target_unit = m.call(0x4512c9, territory, site=0x45164b)     # 0x45164a-0x451650
        if target_unit != 0:                                         # 0x451653-0x451657
            m.call(0x437021, m.i8(unit + 0x8), 20, unit + 0xb, target_unit + 0xb, territory, 0, site=0x45166e)
            m.call(0x437118, m.i8(territory + 0x20), 21, territory, target_unit + 0xb, 0, 0, m.i8(unit + 0x8),
                   m.i16(territory + 0x1a), site=0x451690)           # 0x451673-0x451690
            if m.i8(target_unit + 0x7) == 9:                         # 0x451695-0x45169f
                m.set_u8(target_unit + 0x8, m.u8(unit + 0x8))        # 0x4516a1-0x4516a7
                m.call(0x422318, target_unit, territory, territory + 0x76, territory + 0x7a, site=0x4516b6)
            else:
                m.call(0x4227fb, target_unit, site=0x4516c3)         # 0x4516c0-0x4516c8
        else:
            building = m.call(0x45130a, territory, site=0x4516ce)    # 0x4516cd-0x4516d3
            if building != 0:                                        # 0x4516d6-0x4516da
                name = m.u32(BUILDING_NAME + m.i8(building + 0x4) * 40)
                m.call(0x437021, m.i8(unit + 0x8), 20, unit + 0xb, name, territory, 0, site=0x4516ff)   # 0x4516e0-0x4516ff
                m.call(0x437118, m.i8(territory + 0x20), 21, territory, m.u32(BUILDING_NAME + m.i8(building + 0x4) * 40),
                       0, 0, m.i8(unit + 0x8), m.i16(territory + 0x1a), site=0x45172b)    # 0x451704-0x45172b
                m.call(0x4295cd, u32(PLAYER_RECORDS + m.i8(territory + 0x20) * 0x25e), m.i8(building + 0x4),
                       m.i8(territory + 0x21), PRICE, site=0x451752)  # 0x451730-0x451752
                while True:
                    raised = m.i16(building + 0x14) + 50             # 0x451757-0x451761
                    full = m.i32(PRICE)
                    m.set_u16(building + 0x14, full if full < raised else raised)    # 0x451764-0x451779
                    if m.i16(building + 0x14) >= m.i32(PRICE):       # 0x45177d-0x451787
                        break
                    if not u32(m.call(0x440678, 100, 0x4a72c6, site=0x451790)) < 25:     # 0x451789-0x451798 'Sabotage'
                        break
        m.call(0x4512c2, unit, 0x4a72cf, site=0x4517a0)              # 0x45179a-0x4517a0 'sabotaged'
        return
    # cases 0 to 5, 7 to 9 and 12: nothing in the first pass


def second_pass(m, unit, territory, owner_race):
    mission = m.i8(unit + 0x25)                                      # 0x4517aa
    if u32(mission) > 8:                                             # 0x4517ae-0x4517b1
        return
    if mission == 7:                                                 # Shaman Dance, 0x4517e2
        if u32(m.call(0x440678, 100, 0x4a72d9, site=0x4517e9)) >= u32(m.i16(SHAMAN_ROW + owner_race * 2)):   # 0x4517e2-0x4517fb
            return
        kind = m.call(0x440678, 5, 0x4a72d9, site=0x451808)          # 0x451801-0x45180d
        if m.call(0x43c4a4, territory, m.i32(SHAMAN_CODES + kind * 4), site=0x45181b) == 0:   # 0x451810-0x451822
            return
        m.call(0x437021, m.i8(unit + 0x8), 15, unit + 0xb, m.u32(RESOURCE_NAMES + m.i32(SHAMAN_CODES + kind * 4) * 4),
               territory, 0, site=0x451847)                          # 0x451828-0x451847
        return
    if mission == 1:                                                 # Spy, 0x451851
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x451851-0x451857
            return
        if m.i8(territory + 0x20) == -1:                             # 0x45185d-0x451862
            return
        if m.call(0x4511dc, territory, unit, 1, site=0x45186c) != 0:     # 0x451868-0x451873
            return
        m.call(0x437021, m.i8(unit + 0x8), 5, unit + 0xb, territory, 0, 0, site=0x451889)    # 0x451879-0x451889
        m.call(0x451067, unit, site=0x45188f)                        # 0x45188e-0x45188f
        m.call(0x4512c2, unit, 0x4a72e0, site=0x45189a)              # 0x451894-0x45189a 'spied'
        return
    if mission == 4:                                                 # Steal Technology, 0x4518a4
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x4518a4-0x4518aa
            return
        if m.i8(territory + 0x20) == -1:                             # 0x4518b0-0x4518b5
            return
        if m.call(0x4511dc, territory, unit, 2, site=0x4518bf) != 0:     # 0x4518bb-0x4518c6
            return
        if u32(m.call(0x440678, 100, 0x4a72e6, site=0x4518d3)) < u32(m.i16(STEAL_TECHNOLOGY_ROW + owner_race * 2)):   # 0x4518cc-0x4518e5
            technology = m.call(0x450fc8, m.i8(unit + 0x8), m.i8(territory + 0x20), site=0x4518f5)    # 0x4518eb-0x4518fa
            if technology != 0:                                      # 0x4518fd-0x451901
                m.call(0x44de3b, m.i8(unit + 0x8), u32(TECHNOLOGIES + technology * 40), site=0x451918)   # 0x451903-0x451918
                m.call(0x437021, m.i8(unit + 0x8), 9, unit + 0xb, m.u32(TECHNOLOGY_NAME + technology * 40),
                       race_name(m, m.i8(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e)), territory,
                       site=0x45194f)                                # 0x45191d-0x451954
            else:
                m.call(0x437021, m.i8(unit + 0x8), 10, unit + 0xb, territory,
                       race_name(m, m.i8(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e)), 0, site=0x45197d)    # 0x451956-0x45197d
            m.call(0x4512c2, unit, 0x4a72f1, site=0x451988)          # 0x451982-0x451988 'stole tech'
        m.call(0x451067, unit, site=0x45198e)                        # 0x45198d-0x45198e
        return
    if mission == 2:                                                 # Subvert, 0x451998
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x451998-0x45199e
            return
        if m.i8(territory + 0x20) == -1:                             # 0x4519a4-0x4519a9
            return
        if m.call(0x4511dc, territory, unit, 2, site=0x4519b3) != 0:     # 0x4519af-0x4519ba
            return
        m.call(0x437021, m.i8(unit + 0x8), 13, unit + 0xb, race_name(m, m.i8(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e)),
               territory, 0, site=0x4519e7)                          # 0x4519c0-0x4519e7
        m.call(0x437118, m.i8(territory + 0x20), 14, race_name(m, m.i8(PLAYER_RACE + m.i8(unit + 0x8) * 0x25e)),
               territory, 0, 0, m.i8(unit + 0x8), m.i16(territory + 0x1a), site=0x451a1b)     # 0x4519ec-0x451a1b
        lowered = m.i8(territory + 0x27) - 20                        # 0x451a20-0x451a27
        m.set_u8(territory + 0x27, lowered if lowered >= 0 else 0)   # 0x451a2a-0x451a41
        m.call(0x451067, unit, site=0x451a45)                        # 0x451a44-0x451a45
        m.call(0x4512c2, unit, 0x4a72fc, site=0x451a50)              # 0x451a4a-0x451a50 ' subverted'
        return
    if mission == 3:                                                 # Poison Land, 0x451a5a
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x451a5a-0x451a60
            return
        if m.i8(territory + 0x20) == -1:                             # 0x451a66-0x451a6b
            return
        if m.call(0x4511dc, territory, unit, 4, site=0x451a75) != 0:     # 0x451a71-0x451a7c
            return
        m.call(0x437021, m.i8(unit + 0x8), 17, unit + 0xb, territory, 0, 0, site=0x451a92)   # 0x451a82-0x451a92
        m.call(0x437118, m.i8(territory + 0x20), 16, race_name(m, m.i8(PLAYER_RACE + m.i8(unit + 0x8) * 0x25e)),
               territory, 0, 0, m.i8(unit + 0x8), m.i16(territory + 0x1a), site=0x451ac6)     # 0x451a97-0x451ac6
        m.call(0x447e60, 3, territory, 2, site=0x451ad0)             # 0x451acb-0x451ad0
        m.call(0x451067, unit, site=0x451ad6)                        # 0x451ad5-0x451ad6
        m.call(0x4512c2, unit, 0x4a7307, site=0x451ae1)              # 0x451adb-0x451ae1 'poisoned'
        return
    if mission == 5:                                                 # Steal Resources, 0x451aeb
        if m.u8(territory + 0x20) == m.u8(unit + 0x8):               # 0x451aeb-0x451af1
            return
        if m.call(0x4511dc, territory, unit, 4, site=0x451afb) != 0:     # 0x451af7-0x451b02
            return
        best = 0                                                     # 0x451b08-0x451b0a
        picked = 0                                                   # 0x451b0d-0x451b0f
        destination = m.call(0x45115a, m.i8(unit + 0x8), territory, site=0x451b18)    # 0x451b12-0x451b18
        if destination == -1:                                        # 0x451b1d-0x451b24
            return
        resource = 1                                                 # 0x451b2a
        while True:
            stock = m.i32(territory + 0x3a + resource * 4)
            if stock > best:                                         # 0x451b2f-0x451b36 (signed)
                best = quotient(i32(stock * 3), 4)                   # 0x451b38-0x451b49
                picked = resource                                    # 0x451b4c
            resource = resource + 1
            if not resource < 11:                                    # 0x451b4f-0x451b53
                break
        if picked == 0:                                              # 0x451b55-0x451b59
            return
        amount = sx16(best & 0xffff)
        place = territory + 0x3a + picked * 4
        m.set_u32(place, m.i32(place) - amount)                      # 0x451b5f-0x451b66
        place = u32(STOCKS + destination * 0x6ce + picked * 4)
        m.set_u32(place, m.i32(place) + amount)                      # 0x451b6a-0x451b7f
        m.call(0x437021, m.i8(unit + 0x8), 18, unit + 0xb, best, m.u32(RESOURCE_NAMES_WITH_UNITS + picked * 4),
               territory, site=0x451b9b)                             # 0x451b82-0x451b9b
        m.call(0x437118, m.i8(territory + 0x20), 19, best, m.u32(RESOURCE_NAMES_WITH_UNITS + picked * 4), territory, 0,
               m.i8(unit + 0x8), m.i16(territory + 0x1a), site=0x451bc1)    # 0x451ba0-0x451bc1
        m.call(0x451067, unit, site=0x451bc7)                        # 0x451bc6-0x451bc7
        m.call(0x4512c2, unit, 0x4a7310, site=0x451bd2)              # 0x451bcc-0x451bd2 'stole resources'
        return
    if mission == 8:                                                 # Build Settlement, 0x451bd9
        if m.call(0x41f3e0, territory, site=0x451bda) == 0:          # 0x451bd9-0x451be1
            return
        if m.u8(territory + 0x20) != m.u8(unit + 0x8) and m.i8(territory + 0x20) != -1:   # 0x451be3-0x451bf0
            return
        if m.u8(territory + 0x20) != m.u8(unit + 0x8):               # 0x451bf2-0x451bf8
            m.call(0x441f8e, territory, m.i8(unit + 0x8), site=0x451c00)     # 0x451bfa-0x451c00
        if m.call(0x428d62, territory, 13, 0, site=0x451c0a) == -1:  # 0x451c05-0x451c10
            m.call(0x42306f, territory, site=0x451c13)               # 0x451c12-0x451c13
            m.call(0x437021, m.i8(unit + 0x8), 22, territory, 0, 0, 0, site=0x451c26)    # 0x451c18-0x451c26
            m.call(0x4294c2, territory, 1, site=0x451c2e)            # 0x451c2b-0x451c33
        else:
            m.call(0x437021, m.i8(unit + 0x8), 23, territory, 0, 0, 0, site=0x451c43)    # 0x451c35-0x451c43
        m.call(0x4227a4, unit, site=0x451c49)                        # 0x451c48-0x451c49
        return
    # cases 0 and 6: nothing in the second pass


def formula(m, pass_):
    order_index = 0                                                  # 0x45136e
    while True:
        unit = u32(UNITS + i32(m.i32(ORDER_LIST + order_index * 4) * 0x5c))     # 0x451370-0x451378
        if m.u8(unit + 0x6) != 0:                                    # 0x45137e-0x451382
            territory = m.u32(unit + 0x3c)                           # 0x451388
            owner_race = m.i8(PLAYER_RACE + i32(m.i8(unit + 0x8) * 0x25e))      # 0x45138b-0x45139d
            if pass_ == 1:                                           # 0x4513a0-0x4513a4
                first_pass(m, unit, territory)
            else:
                second_pass(m, unit, territory, owner_race)
        order_index = order_index + 1                                # 0x451c4e
        if not order_index < 560:                                    # 0x451c4e-0x451c55
            break
    return None


# ---------------------------------------------------------------- cases

def unit_address(n):
    return UNITS + n * 0x5c


def territory_address(n):
    return TERRITORIES + n * 0x6ce


class World:
    """Builds one case: units in game memory (records 1 to 559), territories in game memory (records 1 to 15),
    buildings as heap records."""

    def __init__(self, random, count=12):
        self.random = random
        self.g = [[TERRITORY_COUNT, 'i16', count], [LIMITS_POINTER, 'u32', 0x42fdf4]]
        self.records = {}
        self.order = []
        self.next_unit = random.randrange(1, 400)
        self.lists = {}                 # (territory, offset) -> [unit numbers]
        self.territories = {}
        for p in range(7):
            self.player(p, 1, p)

    def player(self, p, in_game, race):
        self.g += [[PLAYER_RECORDS + p * 0x25e, 'u8', p], [PLAYER_IN_GAME + p * 0x25e, 'u8', in_game],
                   [PLAYER_RACE + p * 0x25e, 'i8', race]]

    def territory(self, n, owner, terrain=1, morale=50, stocks=None, flags=0, buildings=(), squares=None):
        base = territory_address(n)
        self.territories[n] = owner
        self.g += [[base + 0x1a, 'i16', n], [base + 0x1c, 'u32', flags], [base + 0x20, 'i8', owner],
                   [base + 0x21, 'i8', terrain], [base + 0x27, 'i8', morale]]
        if stocks is not None:
            self.g += [[base + 0x3a + 4 * r, 'i32', v] for r, v in enumerate(stocks, 1)]
        for square, word in (squares or {}).items():
            self.g.append([base + 0x142 + square * 32, 'u16', word])
        for k, (square, number, type_, family, labor) in enumerate(buildings):
            name = 't%db%d' % (n, k)
            self.records[name] = {'size': 0x30, 'fields': [[0, 'u16', number], [2, 'u8', 6], [4, 'i8', type_],
                                                            [5, 'i8', family], [0x14, 'u16', labor]]}
            self.g.append([base + 0x154 + square * 32, 'ptr', {'record': name}])
        return base

    def unit(self, territory, owner, mission, type_=5, unit_class=1, damage=0, experience=0, rank=0,
             cargo=(), listed=True, act=True, number=None, defender=None):
        n = self.next_unit
        self.next_unit += 1 + self.random.randrange(3)
        base = unit_address(n)
        self.g += [[base + 0, 'u16', self.random.randrange(1, 3000) if number is None else number],
                   [base + 6, 'i8', type_], [base + 7, 'i8', unit_class], [base + 8, 'i8', owner],
                   [base + 0x25, 'i8', mission], [base + 0x28, 'i16', experience], [base + 0x2a, 'i16', rank],
                   [base + 0x2c, 'u16', damage], [base + 0x3c, 'ptr', territory_address(territory)]]
        for k, c in enumerate(cargo):
            self.g.append([base + 0x48 + 4 * k, 'ptr', unit_address(c) if c else 0])
        if listed:
            if defender is None:
                defender = self.territories.get(territory) == owner
            self.lists.setdefault((territory, 0x76 if defender else 0x7a), []).append(n)
        if act:
            self.order.append(n)
        return n

    def case(self, pass_, shuffle=True):
        g = list(self.g)
        for (t, offset), members in self.lists.items():
            g.append([territory_address(t) + offset, 'ptr', unit_address(members[0])])
            for k, n in enumerate(members):
                g.append([unit_address(n) + 0x54, 'ptr', unit_address(members[k + 1]) if k + 1 < len(members) else 0])
                g.append([unit_address(n) + 0x58, 'ptr', unit_address(members[k - 1]) if k > 0 else 0])
        order = list(self.order)
        if shuffle:
            self.random.shuffle(order)
        positions = sorted(self.random.sample(range(560), len(order)))
        g += [[ORDER_LIST + 4 * p, 'i32', n] for p, n in zip(positions, order)]
        return {'arguments': {'pass': pass_}, 'records': self.records, 'globals': g,
                'second_seed': self.random.getrandbits(64)}


SAFE_RANK = 31                          # a rank of 31 shifts the caught chance to 0: never caught


def noted(c, note):
    c['note'] = note
    return c


def edge_cases(random):
    # ---- pass 1
    w = World(random)
    w.territory(1, 2)
    w.unit(1, 2, 10, damage=37)
    w.unit(1, 2, 10, damage=0)
    w.unit(1, 2, 9, damage=5)
    yield noted(w.case(1), 'pass 1: Repair damaged and undamaged; mission 9 does nothing')
    w = World(random)
    w.territory(2, 3)
    w.unit(2, 3, 1, act=False)
    w.unit(2, 4, 11)
    w.unit(2, 5, 2, act=False)
    w.unit(2, 5, 4, act=False)
    w.unit(2, 6, 7, act=False)
    yield noted(w.case(1), 'pass 1: Uncloak among enemy covert units')
    for receiver_race, owner, terrain, type_, unit_class, note in (
            (3, -1, 1, 5, 1, 'Transfer to race 3, unowned land'),
            (3, 3, 1, 5, 1, 'Transfer to race 3 in the receiver\'s territory: moved to the defenders'),
            (3, 4, 1, 5, 1, 'Transfer refused: another colony\'s territory'),
            (3, -1, 0, 1, 1, 'Transfer refused: ground unit (type 1) at sea'),
            (3, -1, 0, 12, 4, 'Transfer of a Sea Transport at sea')):
        w = World(random)
        w.territory(4, owner, terrain=terrain)
        cargo = []
        if type_ == 12:
            cargo = [w.unit(4, 2, 0, type_=1, act=False, listed=False), 0, w.unit(4, 2, 1, type_=3, act=False, listed=False)]
        w.unit(4, 2, 13 + receiver_race, type_=type_, unit_class=unit_class, cargo=cargo)
        yield noted(w.case(1), 'pass 1: ' + note)
    w = World(random)
    w.player(5, 0, 5)
    w.territory(4, -1)
    w.unit(4, 2, 13 + 5)
    yield noted(w.case(1), 'pass 1: Transfer to race 5 whose colony is out of the game: nothing')
    w = World(random)
    w.player(1, 1, 6)
    w.territory(4, -1)
    w.unit(4, 2, 13 + 6)
    yield noted(w.case(1), 'pass 1: Transfer to race 6: slot 1 comes first')
    w = World(random)
    w.territory(4, 3)
    w.unit(4, 2, 13 + 3, type_=7, unit_class=4, cargo=[w.unit(4, 2, 3, act=False, listed=False)])
    yield noted(w.case(1), 'pass 1: a class-4 unit not of type 12: cargo given in the first loop only')
    # sabotage
    for note, targets, buildings in (
            ('Sabotage: oldest warhead captured', [(9, 40), (2, 50)], []),
            ('Sabotage: oldest artillery destroyed', [(2, 30), (9, 50), (3, 31)], []),
            ('Sabotage: a mine under the full labor', [], [(3, 7, 9, 2, 0)]),
            ('Sabotage: a missile building', [], [(3, 7, 30, 10, 0)]),
            ('Sabotage: no target', [], [(3, 7, 9, 2, 5)])):
        w = World(random)
        w.territory(6, 1, buildings=buildings)
        for unit_class, number in targets:
            w.unit(6, 1, 0, unit_class=unit_class, number=number, act=False)
        w.unit(6, 3, 6, rank=SAFE_RANK)
        yield noted(w.case(1), 'pass 1: ' + note)
    w = World(random)
    w.territory(6, 3)
    w.unit(6, 3, 6)
    w.territory(7, -1)
    w.unit(7, 3, 6)
    yield noted(w.case(1), 'pass 1: Sabotage in the own and an unowned territory: nothing')
    w = World(random)
    w.territory(6, 1)
    w.g.append([RACE_ROW_42 + 3 * 2, 'i16', 100])
    w.unit(6, 3, 6, rank=0)
    yield noted(w.case(1), 'pass 1: Sabotage, the saboteur caught')
    # ---- pass 2
    for pass_ in (2, 0, 3, -1):
        w = World(random)
        w.territory(1, 4)
        w.territory(2, -1)
        w.unit(1, 2, 1, rank=SAFE_RANK, experience=random.randrange(0, 600))
        w.unit(2, 2, 1, rank=SAFE_RANK)
        w.unit(1, 4, 1, rank=SAFE_RANK)
        w.unit(1, 2, 10, damage=3)
        yield noted(w.case(pass_), 'pass %d: Spy in another colony\'s, an unowned and the own territory' % pass_)
    for row, note in ((100, 'Steal Technology succeeds'), (0, 'Steal Technology fails (experience still given)')):
        w = World(random)
        w.territory(1, 4)
        w.g.append([STEAL_TECHNOLOGY_ROW + 2 * 2, 'i16', row])
        w.g += [[TECHNOLOGIES + t * 40, 'i16', 1 << 4] for t in range(1, 36)]
        w.unit(1, 2, 4, rank=SAFE_RANK)
        yield noted(w.case(2), 'pass 2: ' + note)
    w = World(random)
    w.territory(1, 4)
    w.g.append([STEAL_TECHNOLOGY_ROW + 2 * 2, 'i16', 100])
    w.g += [[TECHNOLOGIES + t * 40, 'i16', 0] for t in range(0, 36)]
    w.unit(1, 2, 4, rank=SAFE_RANK)
    yield noted(w.case(2), 'pass 2: Steal Technology, nothing to steal (message 10)')
    for morale in (50, 20, 19, 0, -5, 127):
        w = World(random)
        w.territory(3, 5, morale=morale)
        w.unit(3, 1, 2, rank=SAFE_RANK)
        yield noted(w.case(2), 'pass 2: Subvert, morale %d' % morale)
    w = World(random)
    w.territory(3, 5)
    w.unit(3, 1, 3, rank=SAFE_RANK)
    w.unit(3, 6, 3, rank=SAFE_RANK)
    yield noted(w.case(2), 'pass 2: Poison Land twice: two crop plague events')
    w = World(random)
    w.territory(3, 5)
    w.g += [[EVENTS + s * 0x1c, 'u32', 1] for s in range(50)]
    w.unit(3, 1, 3, rank=SAFE_RANK)
    yield noted(w.case(2), 'pass 2: Poison Land with all 50 event slots taken')
    for note, stocks, owner, reached in (
            ('Steal Resources: the largest of the stocks', [100, 400, 30, 900, 0, 0, 5, 0, 0, 1], 5, True),
            ('Steal Resources: 3/4 rule (later stock above 3/4 of the picked)', [100, 80, 76, 0, 0, 0, 0, 0, 0, 0], 5, True),
            ('Steal Resources: every stock 0 or less', [0, -5, 0, 0, 0, 0, 0, 0, 0, -100], 5, True),
            ('Steal Resources: no own territory reached', [100] * 10, 5, False),
            ('Steal Resources: in an unowned territory', [10, 20, 30, 40, 50, 60, 70, 80, 90, 100], -1, True),
            ('Steal Resources: stock 100000 (low 16 bits of 75000 moved)', [100000] + [0] * 9, 5, True),
            ('Steal Resources: stock 2^30 (3 x stock wraps)', [2 ** 30] + [0] * 9, 5, True)):
        w = World(random)
        w.territory(3, owner, stocks=stocks)
        w.territory(8, 1, stocks=[random.randrange(0, 1000) for _ in range(10)], flags=(0x1000 << 1) if reached else 0)
        w.g.append([territory_address(8) + 0x662 + 2, 'i16', 7])
        w.unit(3, 1, 5, rank=SAFE_RANK)
        yield noted(w.case(2), 'pass 2: ' + note)
    w = World(random)
    w.territory(3, 1, stocks=[100] * 10)
    w.unit(3, 1, 5, rank=SAFE_RANK)
    yield noted(w.case(2), 'pass 2: Steal Resources in the own territory: nothing')
    for row, note in ((100, 'Shaman Dance succeeds'), (0, 'Shaman Dance fails')):
        w = World(random)
        w.territory(2, 4)
        w.g.append([SHAMAN_ROW + 3 * 2, 'i16', row])
        w.unit(2, 3, 7)
        w.unit(2, 3, 7)
        yield noted(w.case(2), 'pass 2: ' + note)
    w = World(random)
    w.territory(2, 4, squares={s: 0xfff for s in range(36)})
    w.g.append([SHAMAN_ROW + 3 * 2, 'i16', 100])
    w.unit(2, 3, 7)
    yield noted(w.case(2), 'pass 2: Shaman Dance, no square fits')
    for note, owner, squares, buildings, flags in (
            ('Build Settlement: unowned, no Housing: claimed, Housing placed', -1, None, [], 0),
            ('Build Settlement: own territory with a Housing', 2, None, [(5, 3, 1, 13, 0)], 0),
            ('Build Settlement: own, unfinished Housing (still found)', 2, None, [(5, 3, 1, 13, 40)], 0),
            ('Build Settlement: another colony\'s territory', 4, None, [], 0),
            ('Build Settlement: no building squares', -1, {s: 0xfff for s in range(36)}, [], 0),
            ('Build Settlement: a shrine and the artifact flag', -1, None, [(9, 4, 30, 11, 0)], 0x10)):
        w = World(random)
        w.territory(9, owner, squares=squares, buildings=buildings, flags=flags)
        w.unit(9, 2, 8, type_=2)
        yield noted(w.case(2), 'pass 2: ' + note)
    w = World(random)
    w.territory(1, 4)
    for mission in (0, 6, 9, 10, 11, 12, 19, -1, 127):
        w.unit(1, 2, mission)
    yield noted(w.case(2), 'pass 2: missions 0, 6, 9 to 12, 19, -1 and 127 do nothing')
    w = World(random)
    w.territory(1, 4)
    for mission in (0, 1, 2, 3, 4, 5, 7, 8, 12, 20, -1, 127):
        w.unit(1, 2, mission)
    yield noted(w.case(1), 'pass 1: missions 0 to 5, 7, 8, 12, 20, -1 and 127 do nothing')


def random_case(random):
    w = World(random)
    pass_ = random.choice([1, 2, 2, 1, 0, 3])
    for n in range(1, 10):
        owner = random.choice([-1, random.randrange(0, 7), random.randrange(0, 7)])
        w.territory(n, owner, terrain=random.choice([0, 1, 1, 2, 3]), morale=random.randrange(-10, 101),
                    stocks=[random.choice([0, random.randrange(0, 2000), random.randrange(-50, 50)]) for _ in range(10)],
                    flags=random.getrandbits(32) & random.choice([0, 0x10, 0x7f000, 0xffffffff]),
                    buildings=[(s, random.randrange(0, 1000), random.randrange(1, 35), random.choice([2, 3, 4, 10, 2, 13, 11, 1]),
                                random.choice([0, 0, 0, random.randrange(0, 200)]))
                               for s in random.sample(range(36), random.randrange(0, 4))])
        for p in range(7):
            if random.random() < 0.3:
                w.g.append([territory_address(n) + 0x662 + 2 * p, 'i16', random.randrange(0, 1100)])
    for p in range(7):
        if random.random() < 0.1:
            w.player(p, 0, p)
        elif random.random() < 0.1:
            w.player(p, 1, random.randrange(0, 7))
    for row in (STEAL_TECHNOLOGY_ROW, SHAMAN_ROW, RACE_ROW_42):
        for race in range(7):
            if random.random() < 0.4:
                w.g.append([row + race * 2, 'i16', random.choice([0, 50, 100, 100])])
    for t in random.sample(range(1, 36), random.randrange(0, 12)):
        w.g.append([TECHNOLOGIES + t * 40, 'i16', random.getrandbits(7)])
    missions = [10, 11, 6] + list(range(13, 20)) if pass_ == 1 else [1, 2, 3, 4, 5, 7, 8]
    for _ in range(random.randrange(1, 6)):
        t = random.randrange(1, 10)
        mission = random.choice(missions + [random.randrange(-1, 21)])
        type_ = random.choice([random.randrange(1, 30), 12, 1, 2])
        unit_class = 4 if type_ == 12 else random.choice([1, 2, 3, 6, 7, 9, 4])
        cargo = ()
        if unit_class == 4:
            cargo = [random.choice([0, w.unit(t, random.randrange(7), random.randrange(0, 12), act=False, listed=False)])
                     for _ in range(3)]
        w.unit(t, random.randrange(0, 7), mission, type_=type_, unit_class=unit_class,
               damage=random.choice([0, random.randrange(0, 100)]), experience=random.choice([0, random.randrange(0, 600)]),
               rank=random.choice([0, 1, 2, SAFE_RANK, SAFE_RANK]), cargo=cargo)
    for _ in range(random.randrange(0, 5)):
        w.unit(random.randrange(1, 10), random.randrange(0, 7), random.choice([0, 0, 1, 9, 5]),
               unit_class=random.choice([1, 2, 3, 9]), act=random.random() < 0.3)
    return w.case(pass_)


def cases(random, runs):
    yield from edge_cases(random)
    for _ in range(runs):
        yield random_case(random)
