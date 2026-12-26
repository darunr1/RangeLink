#include "aerodock.h"
#include <assert.h>
#include <string.h>
int main(void) {
    assert(ad_classify(false, 10, AD_NEAR) == AD_UNKNOWN);
    assert(ad_classify(true, 100, AD_FAR) == AD_NEAR);
    assert(ad_classify(true, 115, AD_NEAR) == AD_NEAR);
    assert(ad_classify(true, 121, AD_NEAR) == AD_APPROACH);
    assert(ad_classify(true, 521, AD_APPROACH) == AD_FAR);
    char line[160];
    assert(ad_format(line, sizeof line, 1, 20, true, 75, AD_NEAR) > 0);
    assert(strstr(line, "\"distance_mm\":75") != 0);
    assert(ad_format(line, 3, 1, 20, true, 75, AD_NEAR) == -1);
    assert(ad_format(line, sizeof line, 1, 20, false, 75, AD_NEAR) > 0);
    assert(strstr(line, "\"distance_mm\":null") != 0);
    return 0;
}
