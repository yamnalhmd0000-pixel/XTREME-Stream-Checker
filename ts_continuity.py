"""Analyze aligned 188-byte TS packets; no network or playback claims."""

def analyze_packets(data, offset=0):
    if not 0 <= offset < 188:
        raise ValueError("Invalid packet offset")
    previous = {}
    errors = duplicates = invalid = discontinuities = 0
    for pos in range(offset, len(data) - 187, 188):
        packet = data[pos:pos + 188]
        if packet[0] != 0x47:
            previous.clear()
            invalid += 1
            continue
        pid = ((packet[1] & 31) << 8) | packet[2]
        control = (packet[3] >> 4) & 3
        cc = packet[3] & 15
        if packet[1] & 128 or control == 0 or (
            control == 2 and packet[4] != 183
        ) or (control == 3 and packet[4] > 182):
            invalid += 1
            previous.pop(pid, None)
            continue
        if pid == 8191:
            continue
        if control & 2 and packet[4] and packet[5] & 128:
            discontinuities += 1
            previous.pop(pid, None)
        old = previous.get(pid)
        repeated_now = False
        if old is not None:
            old_cc, old_packet, repeated = old
            expected = (old_cc + bool(control & 1)) & 15
            if control & 1 and cc == old_cc and packet == old_packet:
                duplicates += 1
                repeated_now = True
                if repeated:
                    errors += 1
            elif cc != expected:
                errors += 1
        previous[pid] = (cc, bytes(packet), repeated_now)
    return {"continuity_errors": errors, "duplicate_packets": duplicates,
            "invalid_packets": invalid, "discontinuities": discontinuities}
