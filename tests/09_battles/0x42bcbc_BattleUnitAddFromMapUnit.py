# Formula of 0x42bcbc BattleUnitAddFromMapUnit, from
# rewrite\pseudocode\09_battles\0x42bcbc_BattleUnitAddFromMapUnit.md
# Stubbed on both sides (calls and arguments logged and compared):
#   TerritoryHasRoomForUnitType 0x422521, reached through BattleUnitRetreatTerritoryChoose 0x42bb67: the same
#   answer as in 0x42bb67's formula file (0 when (territory number + unit type) % 4 == 0, else 1 or the address).
# Run as the exe's own code and as their formula files: UnitIsOnCovertMission 0x422ff1, DefenseOfBattleUnit
# 0x423d6c (with 0x4240f3 and 0x424132), BattleUnitRetreatTerritoryChoose 0x42bb67, BattleUnitStartCellChoose
# 0x42b985 (with 0x42dd0c), MoveDelayOfBattleUnit 0x423eab, FireDelayOfBattleUnit 0x423f19 (with 0x42408a and
# 0x42402a). The C runtime float-to-integer 0x4632ac runs in the exe; the formula does the x87 steps exactly with
# fractions (64-bit significand, round to nearest even, the x87's state at reset: 64-bit precision). lstrcmpA
# (the harness's fake in the exe) is a text equality test in the formula, the only use the routine makes of it.
from fractions import Fraction
import struct

ADDRESS = 0x42bcbc
KEEP = 30
TERRITORIES = 0x4f241e          # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce


def room_answer(a):
    n = (a[0] - TERRITORIES) // TERRITORY_SIZE
    return (0, 1, 1, a[0])[(n + a[1]) % 4]


STUBS = {0x422521: room_answer}
BATTLE = 0x4d10c4               # ptr, current battle record
POOL_INDEX = 0x4cb594           # u32, next battle unit index
POOL_LIMIT = 0x4cb598           # u32, battle unit index limit (839)
POOL = 0x4bfdd4                 # battle unit pool, 840 entries of 56 bytes
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records)
UNIT_MOVE_TYPE = 0x498551       # i8, unit table byte 17
PLAYER_FLAGS = 0x4ed515         # u8, player records + 9 (0x25e-byte records)
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 race
CONNECTION = 0x47fab0           # u32, connection kind (-1 no network)
BATTLE_UNIT_SIZE = 0x38
MAP_UNIT_SIZE = 0x60


def round_extended(x):
    """x (a Fraction) rounded to a 64-bit significand, to nearest, ties to even (x87 at 64-bit precision)."""
    if x == 0:
        return x
    sign = -1 if x < 0 else 1
    a = abs(x)
    e = a.numerator.bit_length() - a.denominator.bit_length()
    if Fraction(2) ** e > a:
        e -= 1
    scale = Fraction(2) ** (63 - e)
    y = a * scale
    n = y.numerator // y.denominator
    rest = y - n
    if rest > Fraction(1, 2) or (rest == Fraction(1, 2) and n % 2 == 1):
        n += 1
    return sign * Fraction(n) / scale


def extended_constant(m, address):
    data = m.bytes(address, 10)
    significand = int.from_bytes(data[:8], 'little')
    exponent = int.from_bytes(data[8:10], 'little') & 0x7fff
    sign = -1 if data[9] & 0x80 else 1
    return sign * Fraction(significand) * Fraction(2) ** (exponent - 16383 - 63)


def float32_constant(m, address):
    return Fraction(struct.unpack('<f', m.bytes(address, 4))[0])


def formula(m, map_unit):
    unit_class = m.i8(u32(UNIT_CLASS + m.i8(map_unit + 0x6) * 24))           # 0x42bcc6-0x42bccd
    if (m.call(0x422ff1, map_unit, site=0x42bcd6) != 0                       # 0x42bcd5-0x42bcf4
            or (unit_class == 9 and m.i8(map_unit + 0x8) == m.i16(m.u32(BATTLE) + 0x6))):
        return 0                                                             # 0x42bcf6-0x42bcf8
    if m.u32(POOL_INDEX) == m.u32(POOL_LIMIT):                               # 0x42bcfd-0x42bd08
        return 0                                                             # 0x42bd0a-0x42bd0c
    battle_unit = u32(POOL + m.u32(POOL_INDEX) * 0x38)                       # 0x42bd11-0x42bd18
    m.set_u32(POOL_INDEX, u32(m.u32(POOL_INDEX) + 1) % 0x348)                # 0x42bd1e-0x42bd2d
    if m.u32(m.u32(BATTLE) + 0x5c) != 0:                                     # 0x42bd33-0x42bd3c
        m.set_u32(m.u32(m.u32(BATTLE) + 0x5c) + 0x30, battle_unit)           # 0x42bd3e-0x42bd49
    else:
        m.set_u32(m.u32(BATTLE) + 0x58, battle_unit)                         # 0x42bd4b-0x42bd50
    m.set_u32(m.u32(BATTLE) + 0x5c, battle_unit)                             # 0x42bd53-0x42bd58
    m.set_u32(battle_unit + 0x30, 0)                                         # 0x42bd5b-0x42bd5d
    m.set_u32(battle_unit + 0x4, u32(m.i8(map_unit + 0x6)))                  # 0x42bd60-0x42bd64
    is_warhead = m.i8(u32(UNIT_CLASS + m.u32(battle_unit + 0x4) * 24)) == 9  # 0x42bd67-0x42bd7b
    if (is_warhead and m.i8(map_unit + 0x8) != m.i16(m.u32(BATTLE) + 0x6)
            and m.i8(map_unit + 0x8) != m.i16(m.u32(BATTLE) + 0x8)):         # 0x42bd7e-0x42bda4
        side = m.u8(m.u32(BATTLE) + 0x8)                                     # 0x42bda6-0x42bdab
        m.set_u8(battle_unit + 0x18, side)                                   # 0x42bdae
        m.set_u8(battle_unit + 0x8, side)                                    # 0x42bdb1-0x42bdb4
    else:
        side = m.u8(map_unit + 0x8)                                          # 0x42bdb6
        m.set_u8(battle_unit + 0x18, side)                                   # 0x42bdb9
        m.set_u8(battle_unit + 0x8, side)                                    # 0x42bdbc
    battle = m.u32(BATTLE)
    m.set_u8(battle + 0xa, m.u8(battle + 0xa) | ((1 << (m.u8(map_unit + 0x8) & 31)) & 0xff))   # 0x42bdbf-0x42bdcc
    if ((m.u8(battle_unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8) and m.i8(map_unit + 0x24) == 0x13)
            or (m.u8(battle_unit + 0x18) == m.i16(m.u32(BATTLE) + 0x6) and m.i8(map_unit + 0x24) == 2)):   # 0x42bdcf-0x42be15
        m.set_u8(battle_unit + 0x9, 0)                                       # 0x42be17-0x42be1b
    else:
        m.set_u8(battle_unit + 0x9, m.u8(map_unit + 0x24))                   # 0x42be1d-0x42be20
    m.set_u16(battle_unit + 0xa, m.u16(map_unit + 0x28))                     # 0x42be23-0x42be27
    m.set_u16(battle_unit + 0x10, m.u16(map_unit + 0x2c))                    # 0x42be2b-0x42be2f
    defense = i32(m.call(0x423d6c, battle_unit, site=0x42be34))              # 0x42be33-0x42be34
    product = i32(defense * m.i8(map_unit + 0x26))                           # 0x42be39-0x42be3f
    st0 = Fraction(product)                                                  # 0x42be42 fild
    st0 = round_extended(st0 * extended_constant(m, 0x42c014))               # 0x42be45-0x42be4b fld tbyte, fmulp
    st0 = round_extended(st0 + float32_constant(m, 0x42c020))                # 0x42be4d fadd 0.5
    retreat_damage = u32(int(st0))                                           # 0x42be53 0x4632ac: truncate, low 32 bits
    m.set_u16(battle_unit + 0x12, retreat_damage & 0xffff)                   # 0x42be58
    if m.i8(map_unit + 0x26) > 0 and m.u16(battle_unit + 0x12) == 0:         # 0x42be5c-0x42be67
        m.set_u16(battle_unit + 0x12, 1)                                     # 0x42be69
    m.set_u16(battle_unit + 0x14, m.call(0x42bb67, battle_unit, site=0x42be70) & 0xffff)   # 0x42be6f-0x42be75
    unpaid = 0xff                                                            # 0x42be79
    if (m.u8(u32(PLAYER_FLAGS + m.i8(map_unit + 0x8) * 0x25e)) & 1) == 0:   # 0x42be7b-0x42be8d
        unpaid = (unpaid + 1) & 0xff                                         # 0x42be8f
    m.set_u8(battle_unit + 0x16, unpaid)                                     # 0x42be94
    if unit_class != 0xa:                                                    # 0x42be97-0x42be9a
        m.set_u32(battle_unit + 0x0, map_unit)                               # 0x42be9c
    if m.u32(battle_unit + 0x4) != 0x16 and unit_class != 0xa:               # 0x42be9e-0x42bea7
        m.call(0x42b985, battle_unit, site=0x42beaa)                         # 0x42bea9-0x42beaa
    heading = 8                                                              # 0x42beaf
    if m.u8(battle_unit + 0x18) != m.i16(m.u32(BATTLE) + 0x8):               # 0x42beb1-0x42beca
        heading = heading - 6                                                # 0x42becc
    m.set_u8(battle_unit + 0xe, heading)                                     # 0x42becf
    m.set_u8(battle_unit + 0x17, 1)                                          # 0x42bed2
    m.set_u8(battle_unit + 0x18, m.u8(battle_unit + 0x8))                    # 0x42bed6-0x42bed9
    m.set_u8(battle_unit + 0x1b, m.u8(battle_unit + 0xc))                    # 0x42bedc-0x42bedf
    m.set_u8(battle_unit + 0x19, m.u8(battle_unit + 0xc))                    # 0x42bee2
    m.set_u8(battle_unit + 0x1c, m.u8(battle_unit + 0xd))                    # 0x42bee5-0x42bee8
    m.set_u8(battle_unit + 0x1a, m.u8(battle_unit + 0xd))                    # 0x42beeb
    m.set_u8(battle_unit + 0x1d, m.u8(battle_unit + 0xe))                    # 0x42beee-0x42bef1
    m.set_u16(battle_unit + 0x1e, m.u16(battle_unit + 0x10))                 # 0x42bef4-0x42bef8
    m.set_u32(battle_unit + 0x28, 0)                                         # 0x42befc-0x42befe
    m.set_u32(battle_unit + 0x2c, 0)                                         # 0x42bf01-0x42bf03
    m.set_u8(battle_unit + 0x20, m.call(0x423eab, battle_unit, site=0x42bf07) & 0xff)   # 0x42bf06-0x42bf0c
    m.set_u8(battle_unit + 0x21, m.call(0x423f19, battle_unit, site=0x42bf10) & 0xff)   # 0x42bf0f-0x42bf15
    m.set_u8(battle_unit + 0x22, 0)                                          # 0x42bf18
    if unit_class == 9:                                                      # 0x42bf1c-0x42bf1f
        m.set_u16(battle_unit + 0x12, m.call(0x423d6c, battle_unit, site=0x42bf22) & 0xff)   # 0x42bf21-0x42bf2c
        m.set_u8(battle_unit + 0x9, 0x12)                                    # 0x42bf30
        if m.u32(CONNECTION) == 0xffffffff:                                  # 0x42bf34-0x42bf3b
            if m.text(map_unit + 0xb) == m.text(0x4792f7):                   # 0x42bf3d-0x42bf4d lstrcmpA
                m.set_u16(battle_unit + 0xa, 0x56ce)                         # 0x42bf4f
    if m.u32(battle_unit + 0x4) == 0xf:                                      # 0x42bf55-0x42bf59
        if m.u8(battle_unit + 0x18) == m.i16(m.u32(BATTLE) + 0x6):           # 0x42bf5b-0x42bf74
            m.set_u8(m.u32(BATTLE) + 0xc, 1)                                 # 0x42bf76-0x42bf7f
        else:
            m.set_u8(m.u32(BATTLE) + 0xd, 1)                                 # 0x42bf81-0x42bf86
        if m.u32(CONNECTION) == 0xffffffff:                                  # 0x42bf8a-0x42bf91
            if m.text(map_unit + 0xb) == m.text(0x4792d8):                   # 0x42bf93-0x42bfa3 lstrcmpA
                m.set_u16(battle_unit + 0xa, 0x56ce)                         # 0x42bfa5
    if (m.i8(u32(UNIT_MOVE_TYPE + m.u32(battle_unit + 0x4) * 24)) != 3
            and m.u32(battle_unit + 0x4) != 0x16 and unit_class != 0xa):     # 0x42bfab-0x42bfc7
        cell = u32(FIELD + m.i8(battle_unit + 0x1a) * 27 + m.i8(battle_unit + 0x19))
        m.set_u8(cell, m.u8(cell) | 1)                                       # 0x42bfc9-0x42bfdc
    if m.u8(battle_unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):               # 0x42bfe0-0x42bff9
        m.set_u32(ATTACKERS_ALIVE, m.u32(ATTACKERS_ALIVE) + 1)               # 0x42bffb-0x42c001
    else:
        m.set_u32(DEFENDERS_ALIVE, m.u32(DEFENDERS_ALIVE) + 1)               # 0x42c003
    return battle_unit                                                       # 0x42c009


def case(random, unit_type, owner, attacking, defending, index=None, limit=839, mission=0, order=None, setting=None,
         name=b'', network=0xffffffff, unpaid=None, last=False, neighbour=None, stale=None, settlement=None,
         race=None, attackers=None, defenders=None, mask=None, number=None):
    index = random.randrange(0, 839) if index is None else index
    battle_fields = [[0x2, 'ptr', {'record': 'here'}], [0x6, 'i16', defending], [0x8, 'i16', attacking],
                     [0xa, 'u8', random.randrange(256) if mask is None else mask],
                     [0xb, 'u8', random.choice([0, 1]) if settlement is None else settlement]]
    records = {'battle': {'size': 0x68, 'fields': battle_fields},
               'map_unit': {'size': MAP_UNIT_SIZE, 'fields': [
                   [0x0, 'u16', random.randrange(0x10000) if number is None else number],
                   [0x6, 'i8', unit_type], [0x8, 'i8', owner],
                   [0x24, 'i8', random.choice([0, 1, 2, 3, 19, random.randrange(25)]) if order is None else order],
                   [0x25, 'i8', mission],
                   [0x26, 'i8', random.choice([0, 25, 50, 100, random.randrange(-128, 128)]) if setting is None else setting],
                   [0x28, 'u16', random.randrange(0x10000)], [0x2c, 'u16', random.randrange(0x10000)]]}}
    for k, b in enumerate(name):
        records['map_unit']['fields'].append([0xb + k, 'u8', b])
    if last:
        records['last'] = {'size': BATTLE_UNIT_SIZE, 'fields': [[0x30, 'u32', random.getrandbits(32)]]}
        battle_fields.append([0x5c, 'ptr', {'record': 'last'}])
    else:
        battle_fields.append([0x58, 'u32', random.getrandbits(32)])
    here = []
    g = [[BATTLE, 'ptr', {'record': 'battle'}], [POOL_INDEX, 'u32', index], [POOL_LIMIT, 'u32', limit],
         [CONNECTION, 'u32', network],
         [ATTACKERS_ALIVE, 'u32', random.randrange(60) if attackers is None else attackers],
         [DEFENDERS_ALIVE, 'u32', random.randrange(60) if defenders is None else defenders]]
    if 0 <= owner < 8:
        g.append([PLAYER_FLAGS + owner * 0x25e, 'u8', random.randrange(256) if unpaid is None else unpaid])
        g.append([PLAYER_RACE + owner * 0x25e, 'i8', random.randrange(7) if race is None else race])
    side_byte = owner & 0xff
    if 0 <= attacking < 8 and attacking != owner:
        g.append([PLAYER_RACE + attacking * 0x25e, 'i8', random.randrange(7)])
    if neighbour is not None:
        n = neighbour
        here.append([0x5c0 + 2 * (n // 16), 'u16', 1 << (n % 16)])
        a = TERRITORIES + n * TERRITORY_SIZE
        g += [[a + 0x20, 'i8', sx8(side_byte)], [a + 0x7e, 'u8', 1], [a + 0x1a, 'u16', n]]
    records['here'] = {'size': TERRITORY_SIZE, 'fields': here}
    if stale is not None and index < 840:
        entry = POOL + index * 0x38
        g += [[entry + 0xc, 'u8', stale[0]], [entry + 0xd, 'u8', stale[1]], [entry + 0x16, 'u8', stale[2]]]
    return {'arguments': {'map_unit': {'record': 'map_unit'}}, 'globals': g, 'records': records}


def cases(random, runs):
    for mission in (1, 2, 3, 4, 5, 6):
        c = case(random, 1, 2, 2, 3, mission=mission)
        c['note'] = 'covert mission %d: refused, 0' % mission
        yield c
    for mission in (0, 7, -1):
        c = case(random, 1, 2, 2, 3, mission=mission)
        c['note'] = 'mission %d: added' % mission
        yield c
    for unit_type in (16, 17, 18):
        c = case(random, unit_type, 3, 2, 3)
        c['note'] = 'warhead type %d of the defending player: refused' % unit_type
        yield c
        c = case(random, unit_type, 2, 2, 3, name=b'\x05')
        c['note'] = 'warhead type %d of the attacking player, name 05: experience 22222' % unit_type
        yield c
        c = case(random, unit_type, 4, 0x102, 3, name=b'\x05', network=0)
        c['note'] = 'warhead of a third player, attacking 0x102: side = low byte 2; network game'
        yield c
    for index, limit, note in ((839, 839, 'index at the limit: refused'), (838, 839, 'index 838: wraps to 839'),
                               (0, 839, 'index 0'), (5, 5, 'index equal to another limit'),
                               (839, 840, 'index 839 below a limit of 840: wraps to 0'),
                               (838, 0, 'limit 0 (never set): index 838')):
        c = case(random, 1, 2, 2, 3, index=index, limit=limit)
        c['note'] = note
        yield c
    for unit_type in range(25):
        c = case(random, unit_type, 1, 1, 2, last=True, settlement=1, neighbour=17)
        c['note'] = 'unit type %d, attacker, after a last unit, one neighbor' % unit_type
        yield c
        c = case(random, unit_type, 2, 1, 2, settlement=0, name=b'\x06', neighbour=17)
        c['note'] = 'unit type %d, defender, first unit, name 06' % unit_type
        yield c
    for owner, attacking, defending, note in ((2, 2, 3, 'Command Corps attacker, name 06'),
                                              (3, 2, 3, 'Command Corps defender, name 06'),
                                              (4, 2, 3, 'Command Corps of a third player')):
        c = case(random, 15, owner, attacking, defending, name=b'\x06')
        c['note'] = note
        yield c
    c = case(random, 15, 2, 2, 3, name=b'\x06', network=1)
    c['note'] = 'Command Corps, name 06, network game: experience kept'
    yield c
    c = case(random, 15, 2, 2, 3, name=b'\x06\x01')
    c['note'] = 'Command Corps, name 06 01: experience kept'
    yield c
    for order, owner, note in ((19, 2, 'attacker order 19: 0'), (2, 3, 'defender order 2: 0'),
                               (2, 2, 'attacker order 2 kept'), (19, 3, 'defender order 19 kept'),
                               (19, 4, 'third player order 19 kept'), (-1, 2, 'order -1')):
        c = case(random, 1, owner, 2, 3, order=order)
        c['note'] = note
        yield c
    for setting in (0, 1, -1, 2, 49, 50, 51, 99, 100, 127, -128, -50, -51):
        for unit_type in (1, 9, 19):
            c = case(random, unit_type, 2, 2, 3, setting=setting, unpaid=random.choice([0, 1]))
            c['note'] = 'retreat setting %d, unit type %d' % (setting, unit_type)
            yield c
    for unpaid in (0, 1, 0xfe, 0xff):
        c = case(random, 4, 2, 2, 3, unpaid=unpaid)
        c['note'] = 'player byte + 9 = 0x%02x' % unpaid
        yield c
    for owner in (0, 6, 7):
        c = case(random, 1, owner, 1, 2, mask=0)
        c['note'] = 'owner %d: mask bit' % owner
        yield c
    for unit_type in (22, 19, 20, 21):
        c = case(random, unit_type, 2, 2, 3, stale=(random.randrange(27), random.randrange(18), random.choice([0, 1])))
        c['note'] = 'type %d: no start cell; the pool entry\'s stale + 0xc, + 0xd, + 0x16 are read' % unit_type
        yield c
    c = case(random, 1, 2, 2, 3, stale=(3, 4, 1))
    c['note'] = 'stale + 0x16 = 1 halves the first defense'
    yield c
    for count in (53, 54, 72, 100):
        c = case(random, 1, 2, 2, 3, attackers=count, settlement=1)
        c['note'] = 'attackers alive %d (start list runs out)' % count
        yield c
    for _ in range(runs):
        unit_type = random.choice([random.randrange(25), random.randrange(25), 15, 16, 22, 19, 9])
        owner = random.randrange(7)
        attacking = random.choice([owner, random.randrange(7)])
        defending = random.choice([owner, random.randrange(7)])
        yield case(random, unit_type, owner, attacking, defending,
                   index=random.choice([None, None, 839, 838]), mission=random.choice([0, 0, 0, random.randrange(8)]),
                   name=random.choice([b'', b'\x05', b'\x06', b'ab']), network=random.choice([0xffffffff, 0xffffffff, 0, 1]),
                   last=random.random() < 0.6, neighbour=random.choice([None, random.randrange(112)]),
                   stale=random.choice([None, (random.randrange(27), random.randrange(18), random.choice([0, 1]))]))
