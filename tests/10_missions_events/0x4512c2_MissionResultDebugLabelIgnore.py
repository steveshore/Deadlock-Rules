# Formula of 0x4512c2 MissionResultDebugLabelIgnore, from
# rewrite\pseudocode\10_missions_events\0x4512c2_MissionResultDebugLabelIgnore.md
ADDRESS = 0x4512c2
KEEP = 10


def formula(m, unit, label):
    # 0x4512c2-0x4512c6: push ebp; mov ebp, esp; pop ebp; ret 8: neither argument is read
    return None


def cases(random, runs):
    for unit, label in ((0, 0), (0x56545e, 0x4a72cf), (0xffffffff, 0xffffffff)):
        yield {'arguments': {'unit': unit, 'label': label}, 'note': 'unit 0x%x, label 0x%x' % (unit, label)}
    for _ in range(runs):
        yield {'arguments': {'unit': random.getrandbits(32), 'label': random.getrandbits(32)}}
