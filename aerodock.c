#include "aerodock.h"
#include <inttypes.h>
#include <stdio.h>

ad_state ad_classify(bool valid, uint16_t mm, ad_state previous) {
    if (!valid) return AD_UNKNOWN;
    /* Hysteresis prevents rapid switching near the 100 mm boundary. */
    if (mm <= 100 || (previous == AD_NEAR && mm <= 120)) return AD_NEAR;
    if (mm <= 500 || (previous == AD_APPROACH && mm <= 520)) return AD_APPROACH;
    return AD_FAR;
}

const char *ad_state_name(ad_state s) {
    switch (s) {
    case AD_FAR: return "far";
    case AD_APPROACH: return "approach";
    case AD_NEAR: return "near";
    default: return "unknown";
    }
}

int ad_format(char *out, size_t cap, uint32_t seq, uint32_t t,
              bool valid, uint16_t mm, ad_state state) {
    if (!out || !cap) return -1;
    int n;
    if (valid) {
        n = snprintf(out, cap, "{\"seq\":%" PRIu32 ",\"t_ms\":%" PRIu32
                     ",\"valid\":true,\"distance_mm\":%u,\"state\":\"%s\"}\n",
                     seq, t, (unsigned)mm, ad_state_name(state));
    } else {
        n = snprintf(out, cap, "{\"seq\":%" PRIu32 ",\"t_ms\":%" PRIu32
                     ",\"valid\":false,\"distance_mm\":null,\"state\":\"unknown\"}\n", seq, t);
    }
    return n < 0 || (size_t)n >= cap ? -1 : n;
}
