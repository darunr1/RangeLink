#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_VL53L0X.h>
#include "aerodock.h"

// NUCLEO-F401RE default ST-LINK virtual COM uses USART2.
// The board variant maps Serial to USART2 (PA2 TX / PA3 RX).
Adafruit_VL53L0X sensor;
static bool ready = false;
static uint32_t next_retry = 0;
static uint32_t last_sample = 0;
static uint32_t sequence = 0;
static ad_state state = AD_UNKNOWN;
static constexpr uint32_t SAMPLE_MS = 100;
static constexpr uint32_t RETRY_MS = 2000;

static void emit_sample(bool valid, uint16_t mm) {
    char line[160];
    state = ad_classify(valid, mm, state);
    int n = ad_format(line, sizeof line, sequence++, millis(), valid, mm, state);
    if (n > 0) Serial.write(reinterpret_cast<const uint8_t *>(line), n);
}

void setup() {
    Serial.begin(115200);
    // Use the Nucleo Arduino I2C pins D15 (SCL) and D14 (SDA).
    Wire.setSCL(D15);
    Wire.setSDA(D14);
    Wire.begin();
    ready = sensor.begin();
    next_retry = millis() + RETRY_MS;
}

void loop() {
    uint32_t now = millis();
    if (!ready && static_cast<int32_t>(now - next_retry) >= 0) {
        ready = sensor.begin();
        next_retry = millis() + RETRY_MS;
    }
    if (static_cast<uint32_t>(now - last_sample) < SAMPLE_MS) return;
    last_sample = now;
    if (!ready) {
        emit_sample(false, 0);
        return;
    }
    VL53L0X_RangingMeasurementData_t measurement = {};
    VL53L0X_Error result = sensor.rangingTest(&measurement, false);
    bool valid = result == VL53L0X_ERROR_NONE && measurement.RangeStatus == 0;
    emit_sample(valid, valid ? measurement.RangeMilliMeter : 0);
    // Retry initialization after a run of API failures. Ordinary out-of-range
    // measurements do not force reinitialization.
    static unsigned failures = 0;
    failures = result == VL53L0X_ERROR_NONE ? 0 : failures + 1;
    if (failures >= 3) {
        ready = false;
        failures = 0;
        next_retry = millis() + RETRY_MS;
    }
}
