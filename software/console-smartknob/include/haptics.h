#pragma once
#include <cmath>
#include <cstdint>

namespace console_knob {
constexpr float turn = 6.28318530718f;
constexpr uint32_t watchdog_ms = 150;
constexpr float volts_max = 0.35f;  // bring-up ceiling, not a phase-current limit
constexpr uint8_t sync = 0xc7;
constexpr uint8_t host_tag = 0x31, knob_tag = 0x32;
enum class Profile : uint8_t { Off, Master, Scenes };
enum State : uint8_t { Ready = 1, Active = 2, Fault = 4 };

inline float bounded(float x, float low, float high) {
    return x < low ? low : (x > high ? high : x);
}

struct Output { int16_t index; float volts; };
struct Detents {
    Profile profile = Profile::Off;
    float origin = 0;
    float span = 0;
    int16_t index = 0, count = 0;

    // Establish the detent nearest the user's current angle. Never command a
    // spin when changing profile. Absolute shaft angle can span many turns.
    void reset(Profile p, float angle, uint8_t initial) {
        profile = p;
        count = p == Profile::Master ? 21 : (p == Profile::Scenes ? 4 : 0);
        span = p == Profile::Master ? turn/24 : turn/12;
        index = !count ? 0 : (initial < count ? initial : count-1);
        origin = angle - span*index;
    }

    Output update(float angle, float velocity) {
        if (!count || !std::isfinite(angle) || !std::isfinite(velocity) || std::fabs(velocity) > 18)
            return {index, 0};
        const float loc = (angle-origin)/span;
        // Hysteresis around the midpoints; do not stick after skipping a notch.
        if (loc > index+.58f) index = static_cast<int16_t>(bounded(std::floor(loc+.42f), 0, count-1));
        else if (loc < index-.58f) index = static_cast<int16_t>(bounded(std::ceil(loc-.42f), 0, count-1));
        const bool end = loc < 0 || loc > count-1;
        const float err = bounded(loc-index, -1, 1);
        const float raw = -(end ? .48f : .43f)*err - .015f*velocity;
        return {index, bounded(raw, -volts_max, volts_max)};
    }
};

struct Frame { uint8_t tag, seq, mode, value, flags; };
constexpr unsigned frame_size = 7;
inline uint8_t checksum(const uint8_t* p, unsigned size) {
    uint8_t crc = 0;
    while (size--) {
        crc ^= *p++;
        for (int i=0; i<8; ++i) crc = (crc & 0x80) ? (crc << 1)^0x07 : crc << 1;
    }
    return crc;
}
inline void encode(Frame f, uint8_t (&out)[frame_size]) {
    out[0] = sync; out[1] = f.tag; out[2] = f.seq; out[3] = f.mode;
    out[4] = f.value; out[5] = f.flags; out[6] = checksum(out+1, 5);
}
struct Parser {
    uint8_t buf[frame_size]{};
    unsigned n = 0;
    bool read(uint8_t b, uint8_t expected_tag, Frame& out) {
        if (!n && b != sync) return false;
        buf[n++] = b;
        if (n < frame_size) return false;
        if (buf[1] == expected_tag && checksum(buf+1,5) == buf[6]) {
            out = {buf[1],buf[2],buf[3],buf[4],buf[5]};
            n = 0;
            return true;
        }
        // Keep a possible sync within a damaged frame; payload may contain sync.
        n = 0;
        for (unsigned i=1; i<frame_size; ++i) if (buf[i] == sync) {
            for (unsigned j=i; j<frame_size; ++j) buf[j-i]=buf[j];
            n = frame_size-i;
            break;
        }
        return false;
    }
};
struct Link {
    bool seen = false;
    uint32_t last = 0;
    Frame command{};
    bool live(uint32_t now) const { return seen && now-last <= watchdog_ms; }
    bool accept(Frame in, uint32_t now) {
        if (in.mode > static_cast<uint8_t>(Profile::Scenes) || (in.flags & ~1u)) return false;
        // A stuck/repeated byte stream must not keep the motor enabled.
        if (live(now) && command.seq == in.seq) return false;
        command = in; last = now; seen = true;
        return true;
    }
    bool enabled(uint32_t now) const { return live(now) && (command.flags & 1) && command.mode; }
};
}
