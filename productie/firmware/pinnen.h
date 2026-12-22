// Gegenereerd uit elektronica/ontwerp.py. Pocketprinter hoofdprint rev A, ESP32-S3-WROOM-1-N8.
#pragma once

#define PIN_VBAT_SNS    4   // accuspanning / 2 (ADC)
#define PIN_HEAD_TH     5   // NTC printkop, 10k naar AUX (ADC)
#define PIN_LABEL_SNS   6   // label onder de sensor (ADC)
#define PIN_NIP_SNS     7   // klem dicht (ADC)
#define PIN_VBUS_SNS   15   // USB aangesloten, VBUS / 2; analoog lezen (ADC2), 2,5 V is te laag als digitale 1
#define PIN_VH_ON      16   // kopspanning naar de kop schakelen, hoog = aan
#define PIN_PWR_EN     17   // step-up en motordriver aan, hoog = aan
#define PIN_VH_TRIM    18   // PWM: 0 % = circa 7,9 V, 100 % = circa 4,2 V
#define PIN_BTN         8   // printknop, laag = ingedrukt
#define PIN_USB_DM     19   // USB
#define PIN_USB_DP     20   // USB
#define PIN_SENS_LED    3   // LED's van de sensoren, hoog = aan
#define PIN_M_CLK       9   // kop: klok
#define PIN_M_DI       10   // kop: data
#define PIN_M_LAT      11   // kop: latch
#define PIN_M_STB1     12   // kop: strobe 1
#define PIN_M_STB2     13   // kop: strobe 2
#define PIN_M_STB3     14   // kop: strobe 3
#define PIN_ENC_A      21   // encoder A
#define PIN_ENC_B      47   // encoder B
#define PIN_LED        48   // statuslampje
#define PIN_BOOT        0   // alleen meetpunt TP1
#define PIN_SDA        35   // display
#define PIN_SCL        36   // display
#define PIN_MOT_IN1    37   // motor vooruit (PWM)
#define PIN_MOT_IN2    38   // motor achteruit (PWM)
#define PIN_AUX        39   // voeding encoder en NTC, hoog = aan

// Zet VH_ON pas hoog als NIP_SNS een gesloten klem meldt, en laag bij elke fout of watchdog-reset.
