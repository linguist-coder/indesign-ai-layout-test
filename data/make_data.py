"""Products for the three sets. Fictional stationery. ** ** marks the one emphasised phrase."""
import json
from pathlib import Path
H = Path(__file__).parent

def p(code, name, desc, price, specs, sale=None, image=True):
    d = dict(code=code, name=name, description=desc, price=price, specs=specs)
    if sale: d["sale_price"] = sale
    d["image"] = f"{code}.png" if image else None
    return d

SAMPLE = dict(title="Writing Tools", products=[
 p("WT-201", "Hexa Drafting Pencil", "A six-sided pencil that stays put on a sloped desk. The **0.5 mm lead sleeve** retracts fully, so it is safe in a shirt pocket.", "$12.00", [["Length","142 mm"],["Lead","0.5 mm, HB"],["Body","Aluminum"],["Pack","1 pencil, 12 leads"]]),
 p("WT-202", "Broad Nib Pen", "A pen for headings and labels. The **stub nib** gives wide downstrokes and thin cross strokes without extra pressure.", "$28.00", [["Nib","1.1 mm stub"],["Ink","Standard cartridge"],["Body","Resin"],["Pack","1 pen, 2 cartridges"]]),
 p("WT-203", "Twin Tip Marker", "A fine tip at one end and a chisel tip at the other. The **water-based ink** does not bleed through office paper.", "$4.50", [["Tips","0.4 mm and 4 mm"],["Ink","Water-based"],["Colors","Black, red, blue"],["Pack","3 markers"]]),
 p("WT-204", "Pocket Sharpener", "A two-hole sharpener with a closed shell. The **shavings drawer** slides out and empties in one move.", "$7.00", [["Holes","8 mm and 11 mm"],["Blade","Carbon steel"],["Body","Magnesium"],["Pack","1 sharpener"]]),
 p("WT-205", "Soft Block Eraser", "A large eraser for pencil and charcoal. It leaves **long, rolled crumbs** that are easy to pick up.", "$3.00", [["Size","60 x 24 x 12 mm"],["Material","PVC-free vinyl"],["Color","White"],["Pack","2 erasers"]]),
 p("WT-206", "Cork Pen Roll", "A roll with six narrow pockets and one wide pocket. The **elastic loop** closes it with one hand.", "$19.00", [["Open size","300 x 200 mm"],["Pockets","7"],["Outside","Cork fabric"],["Pack","1 roll"]]),
])

PRACTICE = dict(title="Paper Goods", products=[
 p("PG-301", "Grid Notepad", "A tear-off pad with a light 5 mm grid. The **stiff back board** lets you write without a desk.", "$6.00", [["Size","A5"],["Sheets","80"],["Paper","80 g/m2"],["Pack","1 pad"]]),
 p("PG-302", "Extra Wide Landscape Project Planner with Monthly, Weekly and Daily Pages", "A planner for work that runs over several months. The **fold-out year view** sits inside the front cover.", "$24.00", [["Size","297 x 210 mm"],["Pages","192"],["Binding","Sewn"],["Pack","1 planner"]]),
 p("PG-303", "Index Card Box", "A box of ruled cards for notes, recipes or study. Each card has a blank header line and eight ruled lines, and the back is plain. The **tabbed dividers** are cut from the same board as the box, so they wear at the same rate. The lid lifts off and fits under the base while you work. The box holds all the cards that come with it and about 40 more. Refill cards are sold in the same shade of white. The corners are rounded so that the cards do not catch when you flip through them. The base has a thin cork sheet that keeps the box from sliding.", "$15.00", [["Card size","127 x 76 mm"],["Cards","200"],["Dividers","6"],["Pack","1 box"]]),
 p("PG-304", "Kraft Envelope Set", "Plain envelopes with a peel-and-seal flap. The **recycled kraft paper** takes pencil, ink and stamps.", "$9.00", [["Size","C5"],["Paper","120 g/m2"],["Closure","Peel and seal"],["Pack","25 envelopes"]], image=False),
 p("PG-305", "Desk Blotter Pad", "A large pad that protects the desk and gives you space for notes. The **glued bottom edge** keeps the sheets flat.", "$18.00", [["Size","A2"],["Sheets","30"],["Paper","90 g/m2"],["Pack","1 pad"]], sale="$13.50"),
 p("PG-306", "Sticky Page Flags", "Narrow flags for marking pages. The **clear lower half** lets you read the text underneath.", "$5.00", [["Size","12 x 44 mm"],["Colors","5"],["Flags","125"],["Pack","1 dispenser"]]),
])

TEST = dict(title="Desk Essentials", products=[
 p("DE-101", "Ridge Letter Tray", "A tray for A4 paper with a ribbed floor. The **cut-out front edge** lets you lift a single sheet.", "$22.00", [["Size","320 x 245 x 60 mm"],["Material","Recycled ABS"],["Color","Graphite"],["Pack","1 tray"]]),
 p("DE-102", "Adjustable Two-Level Monitor Stand with Keyboard Shelf and Cable Channel", "A stand that raises the screen and clears the desk below it. The **rear cable channel** takes up to four cables.", "$64.00", [["Size","560 x 240 x 130 mm"],["Material","Birch plywood"],["Load","15 kg"],["Pack","1 stand"]]),
 p("DE-103", "Weighted Tape Dispenser", "A dispenser that stays on the desk when you pull the tape with one hand. The **sand-filled base** weighs 900 grams and sits on four rubber feet. The blade is set back behind a lip, so fingers do not touch it when you reach for the tape. The hub takes rolls with a 25 mm or a 76 mm core. To change the roll, lift the hub out, push the new roll on and drop the hub back into its slots. The body is one casting with no seams, and dust wipes off with a dry cloth. A roll of clear tape is already fitted, and the end of the tape is folded so that you can find it.", "$17.00", [["Size","155 x 65 x 80 mm"],["Weight","900 g"],["Tape width","Up to 19 mm"],["Pack","1 dispenser, 1 roll"]]),
 p("DE-104", "Felt Desk Mat", "A mat that quiets the keyboard and warms a cold desk. The **cork backing** holds it in place.", "$32.00", [["Size","800 x 300 mm"],["Material","Wool felt, cork"],["Thickness","4 mm"],["Pack","1 mat"]], image=False),
 p("DE-105", "Clamp Desk Lamp", "A lamp that leaves the desk free. The **padded clamp** fits tops from 10 to 50 mm thick.", "$58.00", [["Arm","2 x 350 mm"],["Light","4000 K, 600 lm"],["Power","USB-C, 10 W"],["Pack","1 lamp, 1 cable"]], sale="$44.00"),
 p("DE-106", "Magnetic Clip Bar", "A steel bar with six sliding clips. The **adhesive strip** comes off without marks on painted walls.", "$14.00", [["Length","400 mm"],["Clips","6"],["Material","Steel, silicone"],["Pack","1 bar"]]),
])

def de(title, rows):
    out = []
    for code, name, desc, price, sale, specs in rows:
        d = dict(code=code, name=name, description=desc, price=price, specs=specs)
        if sale: d["sale_price"] = sale
        out.append(d)
    return dict(title=title, products=out)

TEST_DE = de("Alles für den Schreibtisch", [
 ("DE-101","Briefablage Ridge","Eine Ablage für A4-Papier mit geripptem Boden. Dank der **ausgesparten Vorderkante** lässt sich ein einzelnes Blatt herausnehmen.","22,00 $",None,[["Maße","320 x 245 x 60 mm"],["Material","Recyceltes ABS"],["Farbe","Graphit"],["Lieferumfang","1 Ablage"]]),
 ("DE-102","Verstellbarer Monitorständer mit zwei Ebenen, Tastaturablage und Kabelkanal","Ein Ständer, der den Bildschirm erhöht und darunter Platz auf dem Schreibtisch schafft. Der **rückseitige Kabelkanal** nimmt bis zu vier Kabel auf.","64,00 $",None,[["Maße","560 x 240 x 130 mm"],["Material","Birkensperrholz"],["Tragkraft","15 kg"],["Lieferumfang","1 Ständer"]]),
 ("DE-103","Klebebandabroller mit Gewicht","Ein Abroller, der auf dem Schreibtisch stehen bleibt, wenn Sie das Klebeband mit einer Hand abziehen. Der **mit Sand gefüllte Sockel** wiegt 900 Gramm und steht auf vier Gummifüßen. Die Klinge sitzt zurückversetzt hinter einer Kante, sodass die Finger sie beim Griff nach dem Band nicht berühren. Die Nabe passt für Rollen mit einem Kern von 25 mm oder 76 mm. Zum Wechseln der Rolle heben Sie die Nabe heraus, schieben die neue Rolle auf und setzen die Nabe wieder in die Führungen ein. Das Gehäuse ist aus einem Stück ohne Fugen gegossen, und Staub lässt sich mit einem trockenen Tuch abwischen. Eine Rolle transparentes Klebeband ist bereits eingesetzt, und das Bandende ist umgefaltet, damit Sie es leicht finden.","17,00 $",None,[["Maße","155 x 65 x 80 mm"],["Gewicht","900 g"],["Bandbreite","Bis 19 mm"],["Lieferumfang","1 Abroller, 1 Rolle"]]),
 ("DE-104","Schreibtischunterlage aus Filz","Eine Unterlage, die das Tippgeräusch dämpft und einen kalten Schreibtisch wärmer macht. Die **Korkunterseite** hält sie an ihrem Platz.","32,00 $",None,[["Maße","800 x 300 mm"],["Material","Wollfilz, Kork"],["Dicke","4 mm"],["Lieferumfang","1 Unterlage"]]),
 ("DE-105","Schreibtischleuchte mit Klemme","Eine Leuchte, die den Schreibtisch frei lässt. Die **gepolsterte Klemme** passt an Tischplatten mit 10 bis 50 mm Dicke.","58,00 $","44,00 $",[["Arm","2 x 350 mm"],["Licht","4000 K, 600 lm"],["Strom","USB-C, 10 W"],["Lieferumfang","1 Leuchte, 1 Kabel"]]),
 ("DE-106","Magnetische Klemmleiste","Eine Stahlleiste mit sechs verschiebbaren Klemmen. Der **Klebestreifen** lässt sich von gestrichenen Wänden entfernen, ohne Spuren zu hinterlassen.","14,00 $",None,[["Länge","400 mm"],["Klemmen","6"],["Material","Stahl, Silikon"],["Lieferumfang","1 Leiste"]]),
])

for n, d in dict(sample=SAMPLE, practice=PRACTICE, test=TEST, test_de=TEST_DE).items():
    for x in d["products"]:
        assert x["description"].count("**") == 2, x["code"]
        assert len(x["specs"]) == 4
    (H / f"{n}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
for a, b in zip(TEST["products"], TEST_DE["products"]):
    assert a["code"] == b["code"] and ("sale_price" in a) == ("sale_price" in b)
    print(a["code"], len(a["description"]), len(b["description"]), len(a["name"]), len(b["name"]))
