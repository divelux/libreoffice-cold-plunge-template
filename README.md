# Cold Plunge Ice, Fill Line & Water Log — LibreOffice Calc template

A free Calc template (`.ots`) for anyone running a cold plunge or ice bath at home. No macros, works offline. Type in the yellow cells; results are in blue.

- **Ice** — how many pounds (and kilograms, bags, dollars) of ice cool your tub from tap temperature to a target, and how much water the melt adds. Energy balance with the heat of fusion of ice, plus 20% for heat from the tub, air and your body.
- **Fill Line** — round, rectangular or oval tub: how much water to pour so it reaches your shoulders once you sit in it, the depth to fill to before you get in, water weight and floor load.
- **Water Log** — one row per day: water temperature (°F and °C), minutes, sanitizer added, filter cleaned, water changed. The top shows the number of entries, the average temperature and the days since the last water change.
- **About** — every formula and where it comes from.

Same formulas as the npm package [cold-plunge-calc](https://github.com/divelux/cold-plunge-calc-js) and the free online [cold plunge calculators by DIVELUX Wellness](https://diveluxwellness.com/tools/). `tests/run_tests.py` lets LibreOffice compute 30 random tubs and compares 240 results with the package.

Build: `./make.sh` (python3 + openpyxl, node, LibreOffice, poppler, ImageMagick).

For general education only, not medical advice. Talk to your doctor before cold or heat exposure, especially if you have a heart condition, high blood pressure, are pregnant, or have Raynaud's. Chillers and heaters: follow the manual, GFCI outlet, no extension cords.

Template: CC BY 4.0, credit DIVELUX Wellness. Build script and tests: MIT. © DIVELUX Inc., Irvine, California.
