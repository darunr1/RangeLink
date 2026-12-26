#ifndef AERODOCK_H
#define AERODOCK_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif
typedef enum { AD_UNKNOWN, AD_FAR, AD_APPROACH, AD_NEAR } ad_state;
/* Thresholds are demo values in mm, not validated landing criteria. */
ad_state ad_classify(bool valid, uint16_t distance_mm, ad_state previous);
const char *ad_state_name(ad_state state);
/* Returns bytes written excluding NUL, or -1 if buffer is too small. */
int ad_format(char *out, size_t capacity, uint32_t seq, uint32_t t_ms,
              bool valid, uint16_t distance_mm, ad_state state);
#ifdef __cplusplus
}
#endif
#endif
