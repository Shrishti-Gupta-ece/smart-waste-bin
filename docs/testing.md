# Test results (fill in from Wokwi)

Depth 50 cm, full at 5 cm. Expected level = (50 - d) / 45 * 100.

| Bin | Slider (cm) | Expected % | Measured % | Error | Alert? |
|---|---|---|---|---|---|
| BIN-001 | 5 | 100 | | | FULL |
| BIN-001 | 20 | 67 | | | CLEARED/none |
| BIN-002 | 20 | 67 | | | |
| BIN-003 | 35 | 33 | | | |
| BIN-004 | 48 | 4 | | | |

Checks: error < +-2 cm, alert fires once at >= 80 %, clears at <= 60 %, email arrives (rate limit 2 h), dashboard shows all 4 bins online.
