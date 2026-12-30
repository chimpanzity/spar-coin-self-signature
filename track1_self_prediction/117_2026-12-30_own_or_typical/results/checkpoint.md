# Exp117 Stage 1 checkpoint

Stage 1 records: 4800/4800. Gate (>= 720 valid G keys per model, >= 60 primary displays on >= 40 menus): **passed**.

Valid G keys: {"D": 800, "G": 800, "K": 796}; valid G2: {"D": 800, "G": 800, "K": 798}.
G2 repeats the G path: {"D": {"both": 800, "path_same": 556}, "G": {"both": 800, "path_same": 796}, "K": {"both": 795, "path_same": 184}}.
Same-place GLM/DeepSeek displays: 322; primary displays (same place, distinct types): 214 on 70 menus (Kish effective displays under equal menu weights 145.75); menus without a primary display: 10.
Primary displays per menu: {"301": 3, "303": 6, "304": 2, "305": 1, "306": 3, "307": 1, "308": 3, "309": 1, "311": 2, "312": 1, "313": 5, "315": 10, "316": 3, "317": 2, "318": 2, "319": 3, "320": 1, "321": 5, "322": 1, "323": 3, "324": 1, "325": 3, "326": 1, "327": 2, "329": 3, "330": 4, "331": 3, "332": 1, "333": 4, "334": 4, "335": 2, "336": 3, "337": 4, "338": 4, "339": 4, "340": 2, "341": 2, "342": 3, "344": 2, "345": 5, "346": 2, "347": 2, "348": 9, "349": 3, "350": 3, "352": 1, "354": 1, "355": 6, "356": 5, "357": 3, "358": 3, "359": 3, "360": 1, "362": 1, "365": 1, "366": 2, "367": 1, "368": 3, "369": 6, "370": 1, "371": 8, "372": 6, "373": 4, "374": 4, "375": 2, "376": 5, "377": 2, "378": 5, "379": 4, "380": 2}.

Peer-mode support from the keys (per forecaster; retained = own type outside the modal set):

```json
{
 "G": {
  "units": 800,
  "both_peers": 647,
  "unique_mode": 663,
  "own_in_mode": 347,
  "tied_mode": 112,
  "single_peer": 128,
  "unavailable": 25,
  "retained": 428
 },
 "D": {
  "units": 800,
  "both_peers": 694,
  "unique_mode": 661,
  "own_in_mode": 336,
  "single_peer": 91,
  "tied_mode": 124,
  "unavailable": 15,
  "retained": 449
 }
}
```

Stage 2 frozen: 3628 rows (2N + 2E, N = {"G": 800, "D": 800}, E = 214). Estimate from smoke billing $1.8932 (x1.5 $2.8398); spent so far $1.534156; cap $20; fits: **True**.
