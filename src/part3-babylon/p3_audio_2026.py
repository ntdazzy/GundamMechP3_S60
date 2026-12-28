# -*- coding: utf-8 -*-
"""
Bộ tổng hợp Âm Thanh Hiệu Ứng Sci-Fi Mecha (.wav PCM chuẩn J2ME MMAPI audio/x-wav)
& Nhạc Nền Đa Kênh General MIDI (.mid SMF Format-1) phiên bản 2026 Remastered cho PHAN3-E72.jar!

Hỗ trợ phần cứng Nokia E72 (Symbian S60v3.2 FP2 - bộ trộn âm phần cứng MixSE phát song song MIDI + WAV):
- 10 hiệu ứng âm thanh chiến đấu & giao diện thời gian thực (playSE_1):
  1. sfx_ui.wav        : Tiếng bíp tinh thể mở/chọn Menu Hologram
  2. sfx_laser.wav     : Tiếng súng bắn tỉa quang tuyến / Beam Rifle
  3. sfx_cannon.wav    : Tiếng đại pháo plasma hạng nặng (Bá Vương Hiệu)
  4. sfx_slash.wav     : Tiếng chém kiếm ánh sáng Beam Saber xé gió
  5. sfx_hit.wav       : Tiếng va chạm giáp kim loại & tia lửa điện
  6. sfx_boom.wav      : Tiếng nổ chiến giáp nhiều tầng trầm hùng
  7. sfx_ult.wav       : Tiếng kích hoạt Cut-In Tất Sát Kỹ cộng hưởng lượng tử
  8. sfx_overdrive.wav : Tiếng bùng nổ Lõi Quá Tải & sóng xung kích EMP phá giáp
  9. sfx_upgrade.wav   : Tiếng rèn đúc Chiến Giáp / Thức tỉnh Mark-II / Thay Skin Gundam
  10. sfx_win.wav      : Tiếng chuông chiến thắng / nhận báu vật & lên cấp
- 5 bản nhạc nền đa kênh General MIDI (Trống, Synth Bass, Brass Lead, Strings, Bell Arpeggio)
  được biên soạn riêng cho Phần 3 Babylon 2026:
  * 0001.mid : Khúc Khải Hoàn Tinh Vân Babylon (Màn hình tiêu đề 320x240 mới)
  * 0012.mid : Fanfare Chiến Thắng Huy Hoàng (thay bản gốc 1KB cụt ngủn bằng bản giao hưởng 4 kênh!)
  * 0014.mid : Hải Cảng Tự Do & Khoang Chiến Giáp Gundam (Synthwave Spaceport)
  * 0015.mid : Xung Kích Chiến Trường Tinh Vân (High-Octane Gundam Battle Theme)
  * 0016.mid : Phán Quyết Tối Thượng Thần Máy Marduk (Epic Final Boss Symphony)
"""
import math
import random
import struct

SAMPLE_RATE = 11025


def _pack_pcm8_wav(samples_float: list) -> bytes:
    """Đóng gói mảng biên độ [-1.0..1.0] thành chuẩn RIFF WAVE 8-bit unsigned mono 11025Hz tương thích 100% Nokia S60v3."""
    pcm = bytearray(len(samples_float))
    for i, v in enumerate(samples_float):
        if v > 1.0:
            v = 1.0
        elif v < -1.0:
            v = -1.0
        pcm[i] = int(round((v * 0.5 + 0.5) * 255.0))
    data_len = len(pcm)
    hdr = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_len,
        b"WAVE",
        b"fmt ",
        16,
        1,              # PCM
        1,              # Mono
        SAMPLE_RATE,
        SAMPLE_RATE,    # ByteRate (8-bit mono = 1 byte/sample)
        1,              # BlockAlign
        8,              # BitsPerSample = 8-bit unsigned (nhẹ, không bao giờ lỗi endian trên Symbian MMAPI!)
        b"data",
        data_len,
    )
    return hdr + bytes(pcm)


def _env_adsr(t: float, dur: float, a: float = 0.01, d: float = 0.06, s: float = 0.55, r: float = 0.08) -> float:
    if t < 0.0 or t >= dur:
        return 0.0
    if t < a:
        return t / max(1e-5, a)
    if t < a + d:
        return 1.0 - (1.0 - s) * ((t - a) / max(1e-5, d))
    if t < dur - r:
        return s
    return s * max(0.0, (dur - t) / max(1e-5, r))


def build_all_sfx_wavs() -> dict:
    rng = random.Random(202603)
    out = {}

    # 1. sfx_ui.wav: Bíp tinh thể đôi trong trẻo (C6 -> G6, 0.11s)
    dur = 0.11
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 1046.5 if t < 0.045 else 1567.98
        env = math.exp(-t * 24.0)
        val = (0.65 * math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * f * 2.0 * t)) * env
        s.append(val * 0.82)
    out["sfx_ui.wav"] = _pack_pcm8_wav(s)

    # 2. sfx_laser.wav: Gundam Beam Rifle (quét tần số cao 2400Hz -> 340Hz + biến điệu FM sắc bén, 0.28s)
    dur = 0.28
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 320.0 + 2250.0 * math.exp(-t * 14.5)
        ph += 2 * math.pi * f / SAMPLE_RATE
        fm = math.sin(2 * math.pi * 85.0 * t) * 1.4
        env = _env_adsr(t, dur, 0.004, 0.05, 0.65, 0.09)
        noise = (rng.random() * 2.0 - 1.0) * 0.18 * math.exp(-t * 22.0)
        s.append((0.75 * math.sin(ph + fm) + noise) * env * 0.92)
    out["sfx_laser.wav"] = _pack_pcm8_wav(s)

    # 3. sfx_cannon.wav: Đại pháo đôi Bá Vương (cộng hưởng sub-bass + sóng xung kích plasma, 0.44s)
    dur = 0.44
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 75.0 + 680.0 * math.exp(-t * 9.5)
        ph += 2 * math.pi * f / SAMPLE_RATE
        raw_n = rng.random() * 2.0 - 1.0
        lp = lp * 0.72 + raw_n * 0.28
        sq = 0.6 if math.sin(ph) >= 0 else -0.6
        env = _env_adsr(t, dur, 0.005, 0.10, 0.72, 0.15)
        s.append((0.55 * sq + 0.65 * lp + 0.30 * math.sin(ph * 0.5)) * env * 0.88)
    out["sfx_cannon.wav"] = _pack_pcm8_wav(s)

    # 4. sfx_slash.wav: Kiếm ánh sáng Beam Saber chém xé gió (0.26s)
    dur = 0.26
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    bp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 520.0 + 1450.0 * math.sin(min(1.0, t / dur) * math.pi)
        ph += 2 * math.pi * f / SAMPLE_RATE
        raw_n = rng.random() * 2.0 - 1.0
        bp = bp * 0.45 + raw_n * 0.55
        env = _env_adsr(t, dur, 0.006, 0.06, 0.68, 0.08)
        s.append((0.52 * bp + 0.48 * math.sin(ph)) * env * 0.90)
    out["sfx_slash.wav"] = _pack_pcm8_wav(s)

    # 5. sfx_hit.wav: Va chạm giáp kim loại đanh gọn + tia lửa điện (0.22s)
    dur = 0.22
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        clang = (
            0.45 * math.sin(2 * math.pi * 430.0 * t)
            + 0.35 * math.sin(2 * math.pi * 685.0 * t)
            + 0.25 * math.sin(2 * math.pi * 1190.0 * t)
        ) * math.exp(-t * 19.0)
        spark = (rng.random() * 2.0 - 1.0) * 0.55 * math.exp(-t * 16.0)
        s.append((clang + spark) * 0.92)
    out["sfx_hit.wav"] = _pack_pcm8_wav(s)

    # 6. sfx_boom.wav: Vụ nổ Chiến Giáp 2 tầng rền vang (0.62s)
    dur = 0.62
    n = int(SAMPLE_RATE * dur)
    s = []
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        raw_n = rng.random() * 2.0 - 1.0
        lp1 = lp1 * 0.82 + raw_n * 0.18
        lp2 = lp2 * 0.92 + lp1 * 0.08
        sub = math.sin(2 * math.pi * (52.0 + 90.0 * math.exp(-t * 6.0)) * t)
        burst2 = math.exp(-max(0.0, t - 0.14) * 7.5) if t >= 0.14 else 0.0
        env = math.exp(-t * 4.6) * 0.75 + burst2 * 0.45
        s.append((0.68 * lp1 + 0.55 * lp2 + 0.42 * sub) * min(1.0, env) * 0.90)
    out["sfx_boom.wav"] = _pack_pcm8_wav(s)

    # 7. sfx_ult.wav: Kích hoạt Cut-In Tất Sát Kỹ SRW (hợp âm tăng tốc + cộng hưởng tinh thể, 0.48s)
    dur = 0.48
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    notes = [523.25, 659.25, 783.99, 1046.50, 1318.51, 1567.98]
    for i in range(n):
        t = i / SAMPLE_RATE
        idx = min(len(notes) - 1, int(t / (dur / len(notes))))
        f = notes[idx] * (1.0 + 0.08 * math.sin(2 * math.pi * 24.0 * t))
        ph += 2 * math.pi * f / SAMPLE_RATE
        env = _env_adsr(t, dur, 0.01, 0.06, 0.82, 0.10)
        val = 0.62 * math.sin(ph) + 0.28 * math.sin(ph * 1.5) + 0.18 * math.sin(ph * 2.0)
        s.append(val * env * 0.88)
    out["sfx_ult.wav"] = _pack_pcm8_wav(s)

    # 8. sfx_overdrive.wav: Quá Tải Lõi Lượng Tử & Phá Giáp EMP (xung tăng áp + nổ từ trường, 0.42s)
    dur = 0.42
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        if t < 0.24:
            f = 220.0 + 1650.0 * (t / 0.24) ** 1.6
            ph += 2 * math.pi * f / SAMPLE_RATE
            val = 0.72 * math.sin(ph) + 0.28 * math.sin(ph * 2.0)
        else:
            dt = t - 0.24
            f = 980.0 * math.exp(-dt * 12.0) + 95.0
            ph += 2 * math.pi * f / SAMPLE_RATE
            emp = (rng.random() * 2.0 - 1.0) * 0.40 * math.exp(-dt * 14.0)
            val = (0.68 * math.sin(ph) + emp) * math.exp(-dt * 6.5)
        s.append(val * 0.90)
    out["sfx_overdrive.wav"] = _pack_pcm8_wav(s)

    # 9. sfx_upgrade.wav: Đúc Chiến Giáp / Thức Tỉnh Mark-II / Thay Skin Gundam (arpeggio C5-E5-G5-B5-C6, 0.45s)
    dur = 0.45
    n = int(SAMPLE_RATE * dur)
    s = []
    chord = [523.25, 659.25, 783.99, 987.77, 1046.50]
    for i in range(n):
        t = i / SAMPLE_RATE
        idx = min(len(chord) - 1, int(t / 0.075))
        lt = t - idx * 0.075
        f = chord[idx]
        env = math.exp(-lt * 8.5) * _env_adsr(t, dur, 0.005, 0.05, 0.85, 0.10)
        val = 0.65 * math.sin(2 * math.pi * f * t) + 0.28 * math.sin(2 * math.pi * f * 2.0 * t)
        s.append(val * env * 0.88)
    out["sfx_upgrade.wav"] = _pack_pcm8_wav(s)

    # 10. sfx_win.wav: Fanfare nhận báu vật / lên cấp (G5 -> C6 -> E6 -> G6 ngân vang, 0.50s)
    dur = 0.50
    n = int(SAMPLE_RATE * dur)
    s = []
    steps = [(0.0, 783.99), (0.09, 1046.50), (0.18, 1318.51), (0.27, 1567.98)]
    for i in range(n):
        t = i / SAMPLE_RATE
        f = steps[0][1]
        lt = t
        for st_t, st_f in steps:
            if t >= st_t:
                f = st_f
                lt = t - st_t
        env = math.exp(-lt * 6.0) * _env_adsr(t, dur, 0.005, 0.04, 0.88, 0.10)
        val = 0.62 * math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * f * 2.0 * t) + 0.15 * math.sin(2 * math.pi * f * 1.5 * t)
        s.append(val * env * 0.88)
    out["sfx_win.wav"] = _pack_pcm8_wav(s)

    # 11. sfx_cursor.wav: Tiếng tick Hologram siêu gọn khi di chuyển con trỏ D-Pad (0.055s)
    dur = 0.055
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 1396.91 if t < 0.022 else 1760.0
        s.append(0.58 * math.sin(2 * math.pi * f * t) * math.exp(-t * 48.0))
    out["sfx_cursor.wav"] = _pack_pcm8_wav(s)

    # 12. sfx_cancel.wav: Tiếng đóng / lùi menu êm gọn (G5 -> C5, 0.095s)
    dur = 0.095
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 783.99 if t < 0.042 else 523.25
        s.append(0.64 * math.sin(2 * math.pi * f * t) * math.exp(-t * 25.0))
    out["sfx_cancel.wav"] = _pack_pcm8_wav(s)

    # 13. sfx_charge.wav: Tụ năng lượng Lò Phản Ứng Chiến Giáp đầu hoạt cảnh tung chiêu (0.32s)
    dur = 0.32
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 240.0 + 1380.0 * ((t / dur) ** 1.45)
        ph += 2 * math.pi * f / SAMPLE_RATE
        vib = 0.30 * math.sin(2 * math.pi * 38.0 * t)
        env = _env_adsr(t, dur, 0.015, 0.05, 0.80, 0.06)
        s.append((0.68 * math.sin(ph + vib) + 0.26 * math.sin(ph * 2.0)) * env * 0.86)
    out["sfx_charge.wav"] = _pack_pcm8_wav(s)

    # 14. sfx_boost.wav: Động cơ phản lực Vernier bứt tốc lao vào tung chiêu / di chuyển (0.24s)
    dur = 0.24
    n = int(SAMPLE_RATE * dur)
    s = []
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        raw_n = rng.random() * 2.0 - 1.0
        lp = lp * 0.62 + raw_n * 0.38
        jet = math.sin(2 * math.pi * (180.0 + 460.0 * math.exp(-t * 8.0)) * t)
        env = _env_adsr(t, dur, 0.012, 0.05, 0.70, 0.08)
        s.append((0.65 * lp + 0.38 * jet) * env * 0.86)
    out["sfx_boost.wav"] = _pack_pcm8_wav(s)

    # 15. sfx_gatling.wav: Liên thanh pháo Vulcan 5 phát dồn dập (0.35s)
    dur = 0.35
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        lt = t % 0.068
        pulse = math.exp(-lt * 46.0)
        bang = (rng.random() * 2.0 - 1.0) * 0.62 + 0.48 * math.sin(2 * math.pi * (165.0 + 420.0 * math.exp(-lt * 35.0)) * lt)
        s.append(bang * pulse * 0.90)
    out["sfx_gatling.wav"] = _pack_pcm8_wav(s)

    # 16. sfx_missile.wav: Phóng chùm tên lửa dẫn đường (0.36s)
    dur = 0.36
    n = int(SAMPLE_RATE * dur)
    s = []
    bp = 0.0
    ph = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 920.0 - 480.0 * (t / dur) + 140.0 * math.sin(2 * math.pi * 16.0 * t)
        ph += 2 * math.pi * f / SAMPLE_RATE
        bp = bp * 0.50 + (rng.random() * 2.0 - 1.0) * 0.50
        env = _env_adsr(t, dur, 0.008, 0.06, 0.74, 0.09)
        s.append((0.56 * bp + 0.42 * math.sin(ph)) * env * 0.88)
    out["sfx_missile.wav"] = _pack_pcm8_wav(s)

    # 17. sfx_beam_heavy.wav: Luồng Siêu Quang Pháo Tất Sát Kỹ quét xuyên màn hình (0.50s)
    dur = 0.50
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 190.0 + 1680.0 * math.exp(-t * 9.0) + 55.0 * math.sin(2 * math.pi * 42.0 * t)
        ph += 2 * math.pi * f / SAMPLE_RATE
        lp = lp * 0.68 + (rng.random() * 2.0 - 1.0) * 0.32
        env = _env_adsr(t, dur, 0.006, 0.07, 0.82, 0.12)
        val = 0.55 * math.sin(ph) + 0.30 * math.sin(ph * 0.5) + 0.40 * lp
        s.append(val * env * 0.92)
    out["sfx_beam_heavy.wav"] = _pack_pcm8_wav(s)

    # 18. sfx_dodge.wav: Né đòn siêu tốc / lướt phản lực thoát ly khi trượt đòn (0.20s)
    dur = 0.20
    n = int(SAMPLE_RATE * dur)
    s = []
    ph = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 640.0 + 1100.0 * math.sin(min(1.0, t / dur) * math.pi)
        ph += 2 * math.pi * f / SAMPLE_RATE
        env = _env_adsr(t, dur, 0.01, 0.05, 0.65, 0.06)
        s.append(0.74 * math.sin(ph) * env)
    out["sfx_dodge.wav"] = _pack_pcm8_wav(s)

    # 19. sfx_spirit.wav: Phát động Tinh Thần Phi Công (ngân chuông pha lê A5 -> C#6 -> E6 -> A6, 0.36s)
    dur = 0.36
    n = int(SAMPLE_RATE * dur)
    s = []
    notes_sp = [880.0, 1108.73, 1318.51, 1760.0]
    for i in range(n):
        t = i / SAMPLE_RATE
        idx = min(3, int(t / 0.08))
        f = notes_sp[idx]
        lt = t - idx * 0.08
        env = math.exp(-lt * 7.5) * _env_adsr(t, dur, 0.005, 0.04, 0.84, 0.08)
        s.append((0.64 * math.sin(2 * math.pi * f * t) + 0.28 * math.sin(2 * math.pi * f * 2.0 * t)) * env * 0.86)
    out["sfx_spirit.wav"] = _pack_pcm8_wav(s)

    # 20. sfx_radio.wav: Tín hiệu bộ đàm Hologram Codec / cập nhật Nhiệm Vụ mới (0.15s)
    dur = 0.15
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        gate = 1.0 if (t < 0.055 or t >= 0.085) else 0.0
        f = 1318.51 if t < 0.085 else 1567.98
        s.append(gate * 0.66 * math.sin(2 * math.pi * f * t) * math.exp(-(t % 0.085) * 18.0))
    out["sfx_radio.wav"] = _pack_pcm8_wav(s)

    return out


# ==============================================================================
# BỘ SOẠN NHẠC ĐA KÊNH GENERAL MIDI (.MID SMF FORMAT-1) CHO NOKIA E72
# ==============================================================================
def _vlq(val: int) -> bytes:
    buf = [val & 0x7F]
    val >>= 7
    while val > 0:
        buf.append((val & 0x7F) | 0x80)
        val >>= 7
    buf.reverse()
    return bytes(buf)


def _build_midi_track(events: list) -> bytes:
    """events: danh sách (abs_tick, raw_bytes). Tự sắp xếp ổn định & gắn End-of-Track."""
    ev_sorted = sorted(events, key=lambda x: (x[0], 0 if (x[1][0] & 0xF0) == 0x80 else 1))
    body = bytearray()
    cur = 0
    for tick, data in ev_sorted:
        dt = max(0, tick - cur)
        cur = tick
        body.extend(_vlq(dt))
        body.extend(data)
    body.extend(b"\x00\xFF\x2F\x00")
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def _compose_smf1(bpm: int, tracks_spec: list, tpq: int = 240) -> bytes:
    """
    tracks_spec: danh sách dict {'ch': 0..15, 'prog': 0..127, 'vol': 0..127, 'notes': [(start_beat, dur_beat, pitch, vel), ...]}
    """
    us_per_beat = int(round(60_000_000 / bpm))
    t0 = _build_midi_track([
        (0, b"\xFF\x58\x04\x04\x02\x18\x08"),
        (0, b"\xFF\x51\x03" + struct.pack(">I", us_per_beat)[1:]),
    ])
    trks = [t0]
    for sp in tracks_spec:
        ch = sp["ch"] & 0x0F
        evs = []
        if ch != 9:
            evs.append((0, bytes([0xC0 | ch, sp.get("prog", 0) & 0x7F])))
        evs.append((0, bytes([0xB0 | ch, 7, sp.get("vol", 110) & 0x7F])))
        evs.append((0, bytes([0xB0 | ch, 10, sp.get("pan", 64) & 0x7F])))
        for sb, db, pitch, vel in sp["notes"]:
            t_on = int(round(sb * tpq))
            t_off = max(t_on + 15, int(round((sb + db) * tpq)))
            p = max(0, min(127, pitch))
            v = max(1, min(127, vel))
            evs.append((t_on, bytes([0x90 | ch, p, v])))
            evs.append((t_off, bytes([0x80 | ch, p, 0])))
        trks.append(_build_midi_track(evs))
    hdr = b"MThd" + struct.pack(">IHHH", 6, 1, len(trks), tpq)
    return hdr + b"".join(trks)


def _add_rock_drums(bars: int, intensity: int = 2) -> list:
    notes = []
    for b in range(bars):
        base = b * 4.0
        for step in range(8):
            t = base + step * 0.5
            # Hi-hat (42 closed, 46 open cuối ô nhịp)
            hh = 46 if step == 7 else 42
            notes.append((t, 0.22, hh, 86 if step % 2 == 0 else 68))
            if step in (0, 4):
                notes.append((t, 0.35, 36, 118))  # Kick drum
            elif intensity >= 2 and step in (3, 5):
                notes.append((t, 0.25, 36, 102))
            if step in (2, 6):
                notes.append((t, 0.35, 38, 115))  # Snare drum
        if b % 4 == 0:
            notes.append((base, 0.8, 49, 112))    # Crash cymbal đầu đoạn!
        if b % 4 == 3 and intensity >= 2:
            for f_i, tom in enumerate((48, 47, 45, 43)):
                notes.append((base + 3.0 + f_i * 0.25, 0.22, tom, 110))
    return notes


def build_remastered_midis() -> dict:
    """Biên soạn 5 bản nhạc nền Mecha Anime / Super Robot Wars đa kênh phong phú cho Babylon 2026."""
    mids = {}

    # 1. 0012.mid: Fanfare Chiến Thắng Huy Hoàng (152 BPM, 8 ô nhịp: Brass + Strings + Synth Lead + Drums)
    v_mel = [
        (0.0, 0.33, 67, 118), (0.33, 0.33, 67, 115), (0.66, 0.34, 67, 118), (1.0, 1.0, 72, 124),
        (2.0, 1.0, 68, 118), (3.0, 1.0, 70, 120),
        (4.0, 0.75, 72, 125), (4.75, 0.25, 70, 114), (5.0, 2.8, 72, 126),
        (8.0, 0.5, 72, 118), (8.5, 0.5, 74, 120), (9.0, 1.0, 75, 122), (10.0, 1.0, 77, 124), (11.0, 1.0, 79, 125),
        (12.0, 1.5, 80, 126), (13.5, 0.5, 79, 120), (14.0, 1.0, 77, 122), (15.0, 1.0, 79, 124),
        (16.0, 3.8, 84, 127),
    ]
    v_chords = []
    for sb, chd in [(0.0, (48, 55, 60, 64)), (2.0, (44, 51, 56, 60)), (3.0, (46, 53, 58, 62)),
                    (4.0, (48, 55, 60, 64)), (8.0, (48, 55, 60, 63)), (10.0, (41, 48, 53, 56)),
                    (12.0, (44, 51, 56, 60)), (14.0, (43, 50, 55, 59)), (16.0, (48, 55, 60, 64, 67))]:
        dur = 3.8 if sb in (4.0, 16.0) else (2.0 if sb in (0.0, 8.0, 10.0, 12.0, 14.0) else 1.0)
        for p in chd:
            v_chords.append((sb, dur, p, 98))
    mids["0012.mid"] = _compose_smf1(152, [
        {"ch": 0, "prog": 61, "vol": 120, "pan": 56, "notes": v_mel},       # Brass Section
        {"ch": 1, "prog": 81, "vol": 108, "pan": 74, "notes": [(s, d, p + 12, v - 8) for s, d, p, v in v_mel]},  # Sawtooth Lead
        {"ch": 2, "prog": 48, "vol": 102, "pan": 64, "notes": v_chords},    # String Ensemble
        {"ch": 9, "vol": 114, "notes": _add_rock_drums(5, intensity=2)},
    ])

    # 2. 0001.mid: Khúc Khải Hoàn Tinh Vân Babylon - Màn Hình Tiêu Đề 2026 (138 BPM, 16 ô nhịp D-minor Heroic Gundam Anthem!)
    prog_dm = [
        (50, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67]), (45, [57, 61, 64]),
        (50, [62, 65, 69]), (43, [55, 58, 62]), (46, [58, 62, 65]), (45, [57, 61, 64]),
        (46, [58, 62, 65]), (48, [60, 64, 67]), (50, [62, 65, 69]), (53, [65, 69, 72]),
        (43, [55, 58, 62]), (45, [57, 61, 64]), (50, [62, 65, 69]), (50, [62, 65, 69]),
    ]
    t_lead = [
        # Đoạn A: Khởi hành giữa biển sao Babylon
        (0.0, 1.5, 74, 120), (1.5, 0.5, 76, 114), (2.0, 1.0, 77, 122), (3.0, 1.0, 81, 125),
        (4.0, 1.5, 79, 120), (5.5, 0.5, 77, 114), (6.0, 2.0, 76, 118),
        (8.0, 1.5, 76, 120), (9.5, 0.5, 77, 116), (10.0, 1.0, 79, 122), (11.0, 1.0, 74, 118),
        (12.0, 1.5, 73, 120), (13.5, 0.5, 74, 116), (14.0, 2.0, 76, 122),
        # Đoạn A': Cao trào Bá Vương & Thiên Vũ tung cánh
        (16.0, 1.5, 74, 122), (17.5, 0.5, 77, 118), (18.0, 1.0, 81, 124), (19.0, 1.0, 86, 127),
        (20.0, 1.5, 84, 124), (21.5, 0.5, 82, 120), (22.0, 2.0, 81, 124),
        (24.0, 1.0, 79, 122), (25.0, 1.0, 81, 124), (26.0, 1.0, 82, 125), (27.0, 1.0, 79, 120),
        (28.0, 3.8, 81, 126),
        # Đoạn B: Điệp khúc hào hùng Tinh Vân Babylon
        (32.0, 1.5, 82, 124), (33.5, 0.5, 81, 118), (34.0, 1.0, 79, 120), (35.0, 1.0, 77, 122),
        (36.0, 1.5, 84, 125), (37.5, 0.5, 82, 120), (38.0, 1.0, 81, 122), (39.0, 1.0, 79, 120),
        (40.0, 1.5, 86, 127), (41.5, 0.5, 84, 122), (42.0, 1.0, 81, 124), (43.0, 1.0, 77, 120),
        (44.0, 1.5, 84, 125), (45.5, 0.5, 86, 126), (46.0, 2.0, 88, 127),
        (48.0, 1.0, 82, 124), (49.0, 1.0, 81, 122), (50.0, 1.0, 79, 122), (51.0, 1.0, 77, 120),
        (52.0, 1.5, 76, 122), (53.5, 0.5, 77, 124), (54.0, 2.0, 79, 125),
        (56.0, 3.5, 74, 127), (60.0, 3.8, 86, 127),
    ]
    t_bass, t_pad, t_arp = [], [], []
    for bar_i, (root, triad) in enumerate(prog_dm):
        b0 = bar_i * 4.0
        for s_i in range(8):
            t_bass.append((b0 + s_i * 0.5, 0.42, root - 12 if s_i % 2 == 0 else root, 108))
        for p in triad:
            t_pad.append((b0, 3.85, p, 88))
        arp_seq = [triad[0] + 12, triad[1] + 12, triad[2] + 12, triad[1] + 24]
        for s_i in range(16):
            t_arp.append((b0 + s_i * 0.25, 0.22, arp_seq[s_i % 4], 84))
    mids["0001.mid"] = _compose_smf1(138, [
        {"ch": 0, "prog": 61, "vol": 122, "pan": 58, "notes": t_lead},      # Heroic Brass
        {"ch": 1, "prog": 81, "vol": 106, "pan": 72, "notes": t_arp},       # Crystal Synth Arpeggio
        {"ch": 2, "prog": 48, "vol": 96,  "pan": 64, "notes": t_pad},       # Symphonic Strings
        {"ch": 3, "prog": 38, "vol": 114, "pan": 64, "notes": t_bass},      # Synth Bass 1
        {"ch": 9, "vol": 112, "notes": _add_rock_drums(16, intensity=2)},
    ])

    # 3. 0014.mid: Hải Cảng Tự Do & Khoang Chiến Giáp Gundam (118 BPM, 12 ô nhịp Futuristic Synthwave)
    prog_hub = [
        (48, [60, 63, 67]), (44, [56, 60, 63]), (46, [58, 62, 65]), (43, [55, 59, 62]),
        (48, [60, 63, 67]), (41, [53, 56, 60]), (44, [56, 60, 63]), (43, [55, 59, 62]),
        (44, [56, 60, 63]), (46, [58, 62, 65]), (48, [60, 63, 67]), (43, [55, 59, 62]),
    ]
    h_lead = [
        (0.0, 1.5, 72, 110), (1.5, 0.5, 74, 106), (2.0, 1.0, 75, 112), (3.0, 1.0, 79, 115),
        (4.0, 1.5, 75, 110), (5.5, 0.5, 74, 105), (6.0, 2.0, 72, 108),
        (8.0, 1.5, 74, 110), (9.5, 0.5, 75, 108), (10.0, 1.0, 77, 114), (11.0, 1.0, 74, 110),
        (12.0, 3.8, 79, 116),
        (16.0, 1.5, 84, 116), (17.5, 0.5, 82, 112), (18.0, 1.0, 79, 114), (19.0, 1.0, 75, 110),
        (20.0, 1.5, 77, 114), (21.5, 0.5, 75, 110), (22.0, 2.0, 72, 112),
        (24.0, 1.0, 75, 112), (25.0, 1.0, 77, 114), (26.0, 1.0, 79, 116), (27.0, 1.0, 80, 116),
        (28.0, 3.8, 79, 118),
        (32.0, 1.5, 80, 116), (33.5, 0.5, 79, 112), (34.0, 2.0, 75, 112),
        (36.0, 1.5, 82, 118), (37.5, 0.5, 80, 114), (38.0, 2.0, 77, 114),
        (40.0, 1.5, 84, 120), (41.5, 0.5, 82, 116), (42.0, 2.0, 79, 116),
        (44.0, 3.8, 74, 114),
    ]
    h_bass, h_pad, h_arp = [], [], []
    for bar_i, (root, triad) in enumerate(prog_hub):
        b0 = bar_i * 4.0
        for s_i in range(8):
            h_bass.append((b0 + s_i * 0.5, 0.40, root - 12 if s_i % 4 in (0, 2) else root, 98))
        for p in triad:
            h_pad.append((b0, 3.9, p, 82))
        arp_seq = [triad[0] + 12, triad[1] + 12, triad[2] + 12, triad[1] + 12]
        for s_i in range(8):
            h_arp.append((b0 + s_i * 0.5, 0.42, arp_seq[s_i % 4], 80))
    mids["0014.mid"] = _compose_smf1(118, [
        {"ch": 0, "prog": 80, "vol": 112, "pan": 54, "notes": h_lead},      # Square Synth Lead
        {"ch": 1, "prog": 98, "vol": 98,  "pan": 76, "notes": h_arp},       # Crystal Bell Arp
        {"ch": 2, "prog": 89, "vol": 92,  "pan": 64, "notes": h_pad},       # Warm Synth Pad
        {"ch": 3, "prog": 38, "vol": 106, "pan": 64, "notes": h_bass},      # Synth Bass
        {"ch": 9, "vol": 96,  "notes": _add_rock_drums(12, intensity=1)},
    ])

    # 4. 0015.mid: Xung Kích Chiến Trường Tinh Vân (162 BPM, 12 ô nhịp E-minor High-Speed Gundam Combat!)
    prog_btl = [
        (52, [64, 67, 71]), (48, [60, 64, 67]), (50, [62, 66, 69]), (47, [59, 63, 66]),
        (52, [64, 67, 71]), (48, [60, 64, 67]), (45, [57, 60, 64]), (47, [59, 63, 66]),
        (48, [60, 64, 67]), (50, [62, 66, 69]), (52, [64, 67, 71]), (47, [59, 63, 66]),
    ]
    b_lead = [
        (0.0, 0.75, 76, 124), (0.75, 0.25, 78, 118), (1.0, 1.0, 79, 125), (2.0, 1.0, 83, 126), (3.0, 1.0, 79, 122),
        (4.0, 1.5, 84, 126), (5.5, 0.5, 83, 120), (6.0, 2.0, 79, 122),
        (8.0, 1.0, 81, 124), (9.0, 1.0, 83, 125), (10.0, 1.0, 86, 127), (11.0, 1.0, 81, 122),
        (12.0, 3.8, 83, 126),
        (16.0, 0.75, 76, 124), (16.75, 0.25, 79, 120), (17.0, 1.0, 83, 125), (18.0, 1.0, 88, 127), (19.0, 1.0, 86, 125),
        (20.0, 1.5, 84, 126), (21.5, 0.5, 83, 122), (22.0, 2.0, 79, 122),
        (24.0, 1.0, 81, 124), (25.0, 1.0, 79, 122), (26.0, 1.0, 76, 120), (27.0, 1.0, 81, 124),
        (28.0, 3.8, 83, 126),
        (32.0, 1.5, 84, 126), (33.5, 0.5, 83, 122), (34.0, 1.0, 79, 122), (35.0, 1.0, 76, 120),
        (36.0, 1.5, 86, 127), (37.5, 0.5, 84, 124), (38.0, 1.0, 81, 124), (39.0, 1.0, 78, 120),
        (40.0, 1.5, 88, 127), (41.5, 0.5, 86, 125), (42.0, 1.0, 83, 125), (43.0, 1.0, 79, 122),
        (44.0, 2.0, 83, 126), (46.0, 1.8, 87, 127),
    ]
    b_bass, b_gtr = [], []
    for bar_i, (root, triad) in enumerate(prog_btl):
        b0 = bar_i * 4.0
        for s_i in range(16):
            b_bass.append((b0 + s_i * 0.25, 0.22, root - 12 if s_i % 2 == 0 else root, 114))
        for s_i in range(4):
            for p in (triad[0], triad[2]):
                b_gtr.append((b0 + s_i * 1.0, 0.85, p, 102))
    mids["0015.mid"] = _compose_smf1(162, [
        {"ch": 0, "prog": 81, "vol": 124, "pan": 58, "notes": b_lead},      # Sawtooth Synth Lead
        {"ch": 1, "prog": 30, "vol": 108, "pan": 72, "notes": b_gtr},       # Distortion Guitar Power Chords
        {"ch": 2, "prog": 61, "vol": 110, "pan": 52, "notes": [(s, d, p - 12, v - 10) for s, d, p, v in b_lead]},
        {"ch": 3, "prog": 38, "vol": 116, "pan": 64, "notes": b_bass},      # Galloping Synth Bass
        {"ch": 9, "vol": 118, "notes": _add_rock_drums(12, intensity=3)},
    ])

    # 5. 0016.mid: Phán Quyết Tối Thượng Thần Máy Marduk (168 BPM, 12 ô nhịp C-minor Choir + Organ + Brass Boss Symphony!)
    prog_boss = [
        (48, [60, 63, 67]), (49, [61, 65, 68]), (48, [60, 63, 67]), (43, [55, 59, 62]),
        (44, [56, 60, 63]), (41, [53, 56, 60]), (42, [54, 57, 60]), (43, [55, 59, 62]),
        (48, [60, 63, 67]), (44, [56, 60, 63]), (41, [53, 56, 60]), (43, [55, 59, 62]),
    ]
    m_lead = [
        (0.0, 1.0, 72, 126), (1.0, 1.0, 75, 124), (2.0, 1.5, 79, 127), (3.5, 0.5, 78, 124),
        (4.0, 1.5, 80, 127), (5.5, 0.5, 77, 122), (6.0, 2.0, 73, 124),
        (8.0, 1.0, 72, 125), (9.0, 1.0, 79, 126), (10.0, 2.0, 84, 127),
        (12.0, 2.0, 83, 126), (14.0, 1.8, 79, 124),
        (16.0, 1.5, 80, 126), (17.5, 0.5, 79, 122), (18.0, 1.0, 75, 124), (19.0, 1.0, 72, 122),
        (20.0, 1.5, 77, 126), (21.5, 0.5, 75, 122), (22.0, 2.0, 72, 124),
        (24.0, 1.0, 78, 126), (25.0, 1.0, 80, 126), (26.0, 2.0, 84, 127),
        (28.0, 3.8, 83, 127),
        (32.0, 1.0, 84, 127), (33.0, 1.0, 86, 126), (34.0, 1.0, 87, 127), (35.0, 1.0, 84, 125),
        (36.0, 1.5, 87, 127), (37.5, 0.5, 86, 125), (38.0, 2.0, 80, 126),
        (40.0, 1.5, 89, 127), (41.5, 0.5, 87, 126), (42.0, 2.0, 84, 126),
        (44.0, 2.0, 83, 127), (46.0, 1.8, 86, 127),
    ]
    m_bass, m_choir, m_arp = [], [], []
    for bar_i, (root, triad) in enumerate(prog_boss):
        b0 = bar_i * 4.0
        for s_i in range(16):
            m_bass.append((b0 + s_i * 0.25, 0.22, root - 12 if s_i % 2 == 0 else root, 118))
        for p in triad:
            m_choir.append((b0, 3.85, p, 104))
        arp_seq = [triad[0] + 12, triad[2] + 12, triad[1] + 12, triad[2] + 24]
        for s_i in range(16):
            m_arp.append((b0 + s_i * 0.25, 0.22, arp_seq[s_i % 4], 94))
    mids["0016.mid"] = _compose_smf1(168, [
        {"ch": 0, "prog": 19, "vol": 124, "pan": 56, "notes": m_lead},      # Church Pipe Organ + Brass
        {"ch": 1, "prog": 61, "vol": 120, "pan": 74, "notes": m_arp},       # Rapid Brass Ostinato
        {"ch": 2, "prog": 52, "vol": 112, "pan": 64, "notes": m_choir},     # Choir Aahs
        {"ch": 3, "prog": 38, "vol": 120, "pan": 64, "notes": m_bass},      # Heavy Synth Bass
        {"ch": 9, "vol": 122, "notes": _add_rock_drums(12, intensity=3)},
    ])

    return mids


if __name__ == "__main__":
    wavs = build_all_sfx_wavs()
    mids = build_remastered_midis()
    print("P3_AUDIO_2026_OK:", {k: len(v) for k, v in wavs.items()}, {k: len(v) for k, v in mids.items()})
