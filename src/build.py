#!/usr/bin/env python3
"""Build the Calc template "Cold Plunge Ice, Fill Line & Water Log" (DIVELUX Wellness).

Writes an .xlsx with real formulas (openpyxl); make.sh lets LibreOffice convert it to
.ots so the template carries computed values. Formulas are a one-to-one port of the
npm package cold-plunge-calc (iceNeeded, tubVolume), US units in, metric shown alongside.

  python3 build.py OUT.xlsx [--inputs JSON]     (--inputs: tests override yellow cells)
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

HUB = "https://diveluxwellness.com/tools/"
DISC = ("For general education only, not medical advice. Talk to your doctor before cold or heat exposure, especially if you "
        "have a heart condition, high blood pressure, are pregnant, or have Raynaud's.")
YEL = PatternFill("solid", fgColor="FFF4C2"); OUT = PatternFill("solid", fgColor="E3F1F7")
B = Font(bold=True); H1 = Font(bold=True, size=15, color="0B4F6C"); SM = Font(size=9, color="555555")
thin = Side(style="thin", color="BBBBBB"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")

ICE = {"vol": 100, "start": 65, "target": 50, "bag": 10, "price": 3, "icet": 25, "loss": 0.2}
TUB = {"shape": "Rectangle", "height": 28, "depth": 24, "diam": 0, "len": 60, "wid": 26, "body": 180}


def inp(ws, ref, v, fmt=None):
    c = ws[ref]; c.value = v; c.fill = YEL; c.border = BOX
    if fmt: c.number_format = fmt


def out(ws, ref, f, fmt="0.0"):
    c = ws[ref]; c.value = f; c.fill = OUT; c.border = BOX; c.number_format = fmt; c.font = B


def build(path, ice=ICE, tub=TUB):
    wb = Workbook()
    # ---------------- Ice ----------------
    ws = wb.active; ws.title = "Ice"
    ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 14; ws.column_dimensions["C"].width = 12; ws.column_dimensions["D"].width = 60
    ws["A1"] = "How much ice for an ice bath"; ws["A1"].font = H1
    ws["A2"] = "Type in the yellow cells. Results are in blue. Energy balance with the heat of fusion of ice."; ws["A2"].font = SM
    rows = [("Water in the tub (gallons)", "vol", "0.0"), ("Starting water temperature (°F)", "start", "0.0"),
            ("Target water temperature (°F)", "target", "0.0"), ("Ice bag size (lb)", "bag", "0.0"),
            ("Price of one bag ($)", "price", "0.00"), ("Ice temperature (°F, bagged ice is about 25)", "icet", "0.0"),
            ("Extra heat from tub, air and body (share)", "loss", "0%")]
    for i, (lab, k, fmt) in enumerate(rows):
        r = 4 + i; ws[f"A{r}"] = lab; inp(ws, f"B{r}", ice[k], fmt)
    ws["C5"] = "=ROUND((B5-32)*5/9,1)"; ws["C6"] = "=ROUND((B6-32)*5/9,1)"; ws["C4"] = "=ROUND(B4*3.785411784,0)"
    ws["D4"] = "liters"; ws["D5"] = "°C"; ws["D6"] = "°C"
    # hidden helpers in column F
    ws["F4"] = "=(B5-32)*5/9"; ws["F5"] = "=(B6-32)*5/9"; ws["F6"] = "=MIN((B9-32)*5/9,0)"
    ws["F7"] = "=B4*3.785411784*4.18*(F4-F5)*(1+MAX(0,B10))"
    ws["F8"] = "=F7/(2.05*(0-F6)+333.55+4.18*MAX(F5,0))"
    ws.column_dimensions["F"].hidden = True
    ws["A12"] = "Ice needed (lb)"; out(ws, "B12", '=IF(OR(B4<=0,B6>=B5),"",F8/0.45359237)')
    ws["A13"] = "Ice needed (kg)"; out(ws, "B13", '=IF(B12="","",F8)')
    ws["A14"] = "Bags of ice"; out(ws, "B14", '=IF(OR(B12="",B7<=0),"",ROUNDUP(B12/B7,0))', "0")
    ws["A15"] = "Cost of the ice ($)"; out(ws, "B15", '=IF(OR(B14="",B8<0),"",ROUND(B14*B8,2))', "0.00")
    ws["A16"] = "Water the melt adds (gallons)"; out(ws, "B16", '=IF(B12="","",F8/3.785411784)')
    ws["A17"] = "Heat to remove (BTU)"; out(ws, "B17", '=IF(B12="","",F7/1.05506)', "0")
    ws["A18"] = "Message"
    ws["B18"] = ('=IF(B4<=0,"Type the water volume.",IF(B6>=B5,"The target must be colder than the starting water.",'
                 'IF(F5<=0.5,"Ice alone rarely gets water much below 33 °F. Colder water needs a chiller.","")))')
    ws["B18"].alignment = WRAP; ws.merge_cells("B18:D18"); ws.row_dimensions[18].height = 30
    ws["A20"] = "Leave room for the melt water: a full tub overflows. " + DISC; ws["A20"].alignment = WRAP; ws["A20"].font = SM
    ws.merge_cells("A20:D20"); ws.row_dimensions[20].height = 45
    ws["A21"] = "Free online version: " + HUB; ws["A21"].hyperlink = HUB; ws["A21"].font = SM
    # ---------------- Fill line ----------------
    t = wb.create_sheet("Fill Line")
    t.column_dimensions["A"].width = 46; t.column_dimensions["B"].width = 14; t.column_dimensions["C"].width = 12; t.column_dimensions["D"].width = 50
    t["A1"] = "How much water to pour"; t["A1"].font = H1
    t["A2"] = "Inside sizes in inches. A seated person displaces about 0.9 × body weight in water."; t["A2"].font = SM
    dv = DataValidation(type="list", formula1='"Round,Rectangle,Oval"', allow_blank=False); t.add_data_validation(dv)
    rows = [("Tub shape (Round, Rectangle or Oval)", "shape", None), ("Inside height (in)", "height", "0.0"),
            ("Water depth you want while seated (in)", "depth", "0.0"), ("Inside diameter, round tubs (in)", "diam", "0.0"),
            ("Inside length, rectangle and oval (in)", "len", "0.0"), ("Inside width, rectangle and oval (in)", "wid", "0.0"),
            ("Your weight (lb, 0 for an empty tub)", "body", "0")]
    for i, (lab, k, fmt) in enumerate(rows):
        r = 4 + i; t[f"A{r}"] = lab; inp(t, f"B{r}", tub[k], fmt)
    dv.add("B4")
    t["F4"] = '=IF(B4="Round",PI()*B7^2/4,IF(B4="Rectangle",B8*B9,IF(B4="Oval",PI()*B8*B9/4,0)))'
    t["F5"] = "=F4*B6/231-0.9*B10/8.345"; t.column_dimensions["F"].hidden = True
    ok = 'OR(F4<=0,B5<=0,B6<=0,F5<=0)'
    t["A12"] = "Volume to the brim (gallons)"; out(t, "B12", f'=IF({ok},"",F4*B5/231)')
    t["A13"] = "Water to pour (gallons)"; out(t, "B13", f'=IF({ok},"",F5)'); t["C13"] = '=IF(B13="","",ROUND(B13*3.785411784,0))'; t["D13"] = "liters"
    t["A14"] = "Fill to this depth before you get in (in)"; out(t, "B14", f'=IF({ok},"",F5*231/F4)')
    t["A15"] = "Water weight (lb)"; out(t, "B15", f'=IF({ok},"",F5*8.345)', "0")
    t["A16"] = "Floor load with you in it (lb per sq ft)"; out(t, "B16", f'=IF({ok},"",(F5*8.345+B10)/(F4/144))', "0")
    t["A17"] = "Message"
    t["B17"] = ('=IF(F4<=0,"Type the sizes for this shape.",IF(F5<=0,"The water depth is too low for this body weight.",'
                'IF(B6>B5,"The water depth is above the tub height: it will overflow.","")))')
    t.merge_cells("B17:D17")
    t["A19"] = ("Water weighs about 8.3 lb per gallon. Indoors or on a deck, check that the floor can carry the load. " + DISC)
    t["A19"].alignment = WRAP; t["A19"].font = SM; t.merge_cells("A19:D19"); t.row_dimensions[19].height = 45
    # ---------------- Water log ----------------
    w = wb.create_sheet("Water Log")
    widths = [12, 11, 9, 9, 26, 12, 12, 40]
    for i, x in enumerate(widths): w.column_dimensions[chr(65 + i)].width = x
    w["A1"] = "Cold plunge water log"; w["A1"].font = H1
    w["A2"] = "One row per day you use or service the tub. Your tub's manual comes first for water care."; w["A2"].font = SM
    w["A3"] = "Entries"; w["B3"] = '=COUNTA(A7:A400)'
    w["C3"] = "Avg °F"; w["D3"] = '=IF(COUNT(B7:B400)=0,"",ROUND(AVERAGE(B7:B400),1))'
    w["E3"] = "Last water change"; w["F3"] = '=IF(COUNTIF(G7:G400,"Y")=0,"",MAXIFS(A7:A400,G7:G400,"Y"))'; w["F3"].number_format = "yyyy-mm-dd"
    w["G3"] = "Days since"; w["H3"] = '=IF(F3="","",TODAY()-F3)'
    for c in "ABCDEFGH": w[f"{c}3"].font = B
    hdr = ["Date", "Water °F", "°C", "Minutes", "Sanitizer added (what, how much)", "Filter cleaned (Y/N)", "Water changed (Y/N)", "Notes"]
    for i, h in enumerate(hdr):
        c = w.cell(row=6, column=i + 1, value=h); c.font = B; c.fill = OUT; c.border = BOX; c.alignment = WRAP
    yn = DataValidation(type="list", formula1='"Y,N"', allow_blank=True); w.add_data_validation(yn); yn.add("F7:G400")
    for r in range(7, 400):
        w[f"C{r}"] = f'=IF(B{r}="","",ROUND((B{r}-32)*5/9,1))'
        w[f"A{r}"].number_format = "yyyy-mm-dd"
    w.freeze_panes = "A7"
    w.print_area = "A1:H40"
    # ---------------- About ----------------
    a = wb.create_sheet("About"); a.column_dimensions["A"].width = 110
    lines = [
        ("Cold Plunge Ice, Fill Line & Water Log — free Calc template by DIVELUX Wellness", H1),
        ("Ice: heat to remove = water mass × 4.18 kJ/kg·°C × temperature drop × (1 + extra heat share, 20% by default). "
         "Each kilogram of ice takes 2.05 kJ/kg·°C to warm to 0 °C, 333.55 kJ to melt and 4.18 kJ/kg·°C to warm to the target. "
         "Bagged ice is taken at 25 °F. Ice alone can't get water much below 33 °F.", None),
        ("Fill line: tub area × depth (231 cubic inches per gallon), minus the water a seated person pushes up "
         "(about 0.9 × body weight; water 8.345 lb per gallon).", None),
        ("Same formulas as the npm package cold-plunge-calc and the free online calculators at " + HUB, None),
        ("Safety: start with short sessions, keep your head above water, don't plunge alone the first times and never after alcohol. " + DISC, None),
        ("Electric chillers and heaters: follow the manual, use a GFCI outlet, no extension cords.", None),
        ("License: CC BY 4.0 (credit: DIVELUX Wellness). Made in Irvine, California. https://diveluxwellness.com/", None),
    ]
    for i, (txt, f) in enumerate(lines):
        c = a.cell(row=1 + i * 2, column=1, value=txt); c.alignment = WRAP
        if f: c.font = f
        a.row_dimensions[1 + i * 2].height = 15 if f else 45
    a["A13"].hyperlink = "https://diveluxwellness.com/"
    for s in wb.worksheets:
        s.page_setup.orientation = "landscape"; s.page_setup.fitToWidth = 1; s.sheet_properties.pageSetUpPr.fitToPage = True; s.page_setup.fitToHeight = 0
    wb.properties.title = "Cold Plunge Ice, Fill Line & Water Log"; wb.properties.creator = "DIVELUX Wellness"
    wb.save(path)


if __name__ == "__main__":
    ice, tub = dict(ICE), dict(TUB)
    if "--inputs" in sys.argv:
        j = json.loads(sys.argv[sys.argv.index("--inputs") + 1]); ice.update(j.get("ice", {})); tub.update(j.get("tub", {}))
    build(sys.argv[1], ice, tub)
