"""The regions of the Napoleonic Wars page and who held them, month by month. Read by napoleon.py.

Every region is a set of today's provinces from Natural Earth ("Country/Province", "Country/@Group" for a group of
provinces such as an Italian region, "Country/*" for the rest of a country), sometimes cut along a line (CUTS).

A region's timeline `tl` lists changes: (first month, owner, note, status). The row holds until the next one; the
note and the status are optional. Without a status the owner's own timeline in STATES is used. Statuses describe the
relation to France at the END of the month:

    F  France itself (the republic, later the empire) and land annexed to it
    V  a dependent state: a sister republic, a kingdom under a Bonaparte, the Confederation of the Rhine
    A  allied with France
    K  at war with France
    N  neutral, or at peace with France

`occ` lists occupations as (first month, last month, side, note): side F is France and its allies, side K is the
powers at war with France. An occupied region keeps its owner and is drawn hatched.
"""

FIRST, LAST = "1799-11", "1815-11"
# Map frame: Iceland to the Urals, the Sahara to the North Cape.
BBOX = (-28.0, 27.0, 62.0, 72.0)


# ---------- states: (first month, status) ----------

def last_wars(*head):
    """The end shared by the powers that fought in 1813-14 and again in 1815."""
    return list(head) + [("1814-04", "N"), ("1815-03", "K"), ("1815-07", "N")]


STATES = {
    "Frankrig": [("1799-11", "F")],
    "Storbritannien": last_wars(("1799-11", "K"), ("1801-10", "N"), ("1803-05", "K")),
    "Østrig": last_wars(("1799-11", "K"), ("1801-02", "N"), ("1805-08", "K"), ("1805-12", "N"), ("1809-04", "K"),
                        ("1809-10", "N"), ("1812-03", "A"), ("1813-02", "N"), ("1813-08", "K")),
    "Preussen": last_wars(("1799-11", "N"), ("1806-10", "K"), ("1807-07", "N"), ("1812-02", "A"), ("1813-03", "K")),
    "Rusland": last_wars(("1799-11", "N"), ("1805-08", "K"), ("1807-07", "A"), ("1812-06", "K")),
    "Kongeriget Polen": [("1815-06", "N")],
    "Danmark-Norge": [("1799-11", "N"), ("1807-10", "A"), ("1814-01", "N")],
    "Danmark": [("1799-11", "N"), ("1807-10", "A"), ("1814-01", "K"), ("1814-04", "N")],
    "Sverige": [("1799-11", "N"), ("1805-10", "K"), ("1810-01", "N"), ("1813-03", "K"), ("1814-04", "N")],
    "Spanien": [("1799-11", "A"), ("1808-05", "K"), ("1814-04", "N")],
    "Portugal": [("1799-11", "K"), ("1801-10", "N"), ("1807-11", "K"), ("1814-04", "N")],
    "Osmannerriget": [("1799-11", "K"), ("1801-10", "N")],
    "Bataviske Republik": [("1799-11", "V")],
    "Kongeriget Holland": [("1806-06", "V")],
    "Nederlandene": last_wars(("1813-11", "K")),
    "Helvetiske Republik": [("1799-11", "V")],
    "Schweiz": [("1803-03", "V"), ("1813-12", "N")],
    "Cisalpinske Republik": [("1799-11", "V")],
    "Italienske Republik": [("1802-01", "V")],
    "Kongeriget Italien": [("1805-03", "V")],
    "Liguriske Republik": [("1799-11", "V")],
    "Kongeriget Etrurien": [("1801-03", "V")],
    "Republikken Valais": [("1802-08", "V")],
    "Sardinien": [("1799-11", "K"), ("1800-07", "N"), ("1815-03", "K"), ("1815-07", "N")],
    "Kirkestaten": [("1799-11", "N")],
    "Napoli (Bourbon)": [("1799-11", "K"), ("1801-03", "N"), ("1805-11", "K"), ("1815-05", "N")],
    "Kongeriget Napoli": [("1806-02", "V"), ("1814-01", "K"), ("1814-04", "N"), ("1815-03", "A"), ("1815-05", "N")],
    "Sicilien (Bourbon)": [("1799-11", "K"), ("1801-03", "N"), ("1805-11", "K"), ("1814-04", "N")],
    "Bayern": last_wars(("1799-11", "K"), ("1801-02", "N"), ("1805-09", "A"), ("1806-07", "V"), ("1813-10", "K")),
    "Baden og Württemberg": last_wars(("1799-11", "K"), ("1801-02", "N"), ("1805-10", "A"), ("1806-07", "V"),
                                      ("1813-11", "K")),
    "Sachsen": [("1799-11", "N"), ("1806-10", "K"), ("1806-12", "V"), ("1815-06", "N")],
    "Hannover": last_wars(("1799-11", "N"), ("1813-11", "K")),
    "Nordtyske stater": last_wars(("1799-11", "N"), ("1813-11", "K")),
    "Hessen-Kassel": last_wars(("1799-11", "N"), ("1813-10", "K")),
    "Hessen-Darmstadt og Nassau": last_wars(("1799-11", "N"), ("1806-07", "V"), ("1813-11", "K")),
    "De thüringske stater": last_wars(("1799-11", "N"), ("1806-12", "V"), ("1813-11", "K")),
    "Mecklenburg": last_wars(("1799-11", "N"), ("1808-03", "V"), ("1813-03", "K")),
    "Kongeriget Westfalen": [("1807-07", "V")],
    "Storhertugdømmet Berg": [("1806-03", "V")],
    "Hertugdømmet Warszawa": [("1807-07", "V"), ("1814-04", "N")],
}


# ---------- cut lines ----------

def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fan(apex, line):
    """The area between a point and a line of points, as triangles: for a region on one side of a bent border."""
    return [[apex, a, b] for a, b in zip(line, line[1:])]


# West of the Rhine from Bingen to the Dutch border (and all of the Palatinate, which the first two points take in).
LEFT_BANK = fan((6.0, 49.2), [(8.9, 48.0), (8.9, 50.06), (7.9, 50.04), (7.72, 50.1), (7.6, 50.2), (7.6, 50.36),
                              (7.45, 50.43), (7.25, 50.55), (7.12, 50.72), (7.0, 50.86), (6.97, 50.94), (6.85, 51.05),
                              (6.77, 51.22), (6.72, 51.35), (6.74, 51.45), (6.62, 51.55), (6.62, 51.66), (6.4, 51.76),
                              (6.2, 51.84), (5.9, 51.9), (5.5, 51.9)])
# North of the line of the French annexation of December 1810: from Wesel along the Lippe to Haltern, across to the
# Ems at Telgte, to the Weser at Rehme and Stolzenau, and on to the Elbe above Lauenburg.
NORTH_1810 = fan((8.0, 56.0), [(4.0, 51.5), (6.62, 51.66), (7.18, 51.74), (7.78, 51.98), (8.8, 52.2), (9.07, 52.52),
                               (9.9, 52.85), (10.5, 53.1), (10.9, 53.25), (11.7, 53.3)])
# Lübeck and Lauenburg, the south-eastern corner of today's Schleswig-Holstein.
LUBECK = [[(10.25, 53.30), (11.3, 53.30), (11.3, 54.02), (10.63, 54.02)]]
# East of the Elbe in today's Saxony-Anhalt.
EAST_OF_ELBE = fan((14.0, 53.0), [(13.2, 51.75), (12.65, 51.87), (12.24, 51.88), (11.74, 52.02), (11.64, 52.13),
                                  (11.72, 52.3), (11.97, 52.54), (12.07, 52.83), (11.75, 53.0), (11.3, 53.1)])
# Swedish Pomerania: north of the Peene and east of the Recknitz and the Trebel, with Rügen.
SWEDISH_POMERANIA = [[(13.85, 54.9), (12.47, 54.9), (12.47, 54.22), (13.03, 53.90), (13.70, 53.85), (13.80, 54.08)]]
# Courland: Latvia south-west of the Daugava.
COURLAND = [box(20.5, 55.5, 23.95, 58.2), [(23.95, 55.5), (26.9, 55.5), (26.9, 55.73), (24.05, 56.93), (23.95, 56.97)]]
# Lower Styria, the north-east of today's Slovenia, stayed Austrian when Carniola became French.
LOWER_STYRIA = [[(14.6, 46.38), (15.6, 45.9), (17.0, 45.9), (17.0, 47.2), (14.6, 47.2)]]
# Galicia south of the Vistula in today's Lesser Poland stayed Austrian in 1809.
SOUTH_OF_VISTULA = [[(19.0, 49.97), (18.5, 48.8), (21.6, 48.8), (21.3, 50.42)]]

# (provinces, zones, region): the part of the provinces inside the zones goes to the region; the cuts are made in
# this order, and what is left of a province goes to the region that lists it.
CUTS = [
    (["Germany/Rheinland-Pfalz", "Germany/Nordrhein-Westfalen"], LEFT_BANK, "rhinland"),
    (["Germany/Nordrhein-Westfalen", "Germany/Niedersachsen"], NORTH_1810, "nordvest"),
    (["Germany/Schleswig-Holstein"], LUBECK, "nordvest"),
    (["Germany/Nordrhein-Westfalen"], [box(8.15, 50.0, 12.0, 53.0)], "pr_vest"),
    (["Germany/Hessen"], [box(7.0, 50.72, 11.0, 52.5)], "kassel"),
    (["Germany/Sachsen-Anhalt"], EAST_OF_ELBE, "brandenburg"),
    (["Germany/Mecklenburg-Vorpommern"], SWEDISH_POMERANIA, "svpommern"),
    (["Germany/Mecklenburg-Vorpommern"], [box(13.25, 53.3, 14.6, 53.87)], "pommern"),
    (["Austria/Kärnten"], [box(12.0, 46.0, 13.98, 47.3)], "illyrien"),
    (["Slovenia/*"], LOWER_STYRIA, "steiermark"),
    (["Poland/Lesser Poland"], SOUTH_OF_VISTULA, "galizien"),
    (["Latvia/*"], COURLAND, "kurland"),
    (["Italy/Livorno"], [box(10.0, 42.68, 10.5, 42.9)], "elba"),
]

# Flevoland was sea (the Zuiderzee) until the 20th century.
DROP = ["Netherlands/Flevoland"]


# ---------- regions ----------

REGIONS = []


def region(rid, da, units, tl, occ=(), label=None, europe=True):
    """europe=False leaves the region out of the page's sums of French-held land and out of its legend."""
    REGIONS.append({"id": rid, "da": da, "units": units, "tl": tl, "occ": list(occ), "label": label, "europe": europe})


FRANCE = [
    ("1799-11", "Frankrig", "Republik. Napoleon Bonaparte tog magten som førstekonsul ved et kup 9. november 1799"),
    ("1804-05", "Frankrig", "Kejserrige fra 18. maj 1804 under Napoleon 1."),
    ("1814-04", "Frankrig", "Kongerige under Ludvig 18., efter at Napoleon abdicerede i april 1814"),
    ("1815-03", "Frankrig", "Napoleon er tilbage ved magten i »De Hundrede Dage«"),
    ("1815-07", "Frankrig", "Kongerige under Ludvig 18., som vendte tilbage efter Waterloo"),
]
ALLIES_IN_FRANCE = "Besat af de allierede hære"
AFTER_WATERLOO = "Besat af de allierede efter Waterloo"

region("frankrig", "Frankrig", ["France/*"], FRANCE, occ=[
    ("1815-07", "1815-10", "K", "Efter Waterloo holdt anslået over en million allierede soldater omkring to tredjedele af Frankrig besat indtil den anden Parisfred 20. november 1815")],
    label=[2.3, 46.6])
region("paris", "Paris og omegn", ["France/@Île-de-France"], FRANCE, occ=[
    ("1814-03", "1814-05", "K", "De allierede rykkede ind i Paris 31. marts 1814"),
    ("1815-07", "1815-11", "K", "Preussiske og britiske tropper rykkede ind i Paris 7. juli 1815")])
region("nordost", "Nordøstfrankrig", ["France/@Grand Est", "France/Aisne", "France/Nord", "France/Pas-de-Calais",
                                      "France/Doubs", "France/Jura", "France/Haute-Saône", "France/Territoire de Belfort",
                                      "France/Côte-d'Or"], FRANCE, occ=[
    ("1814-01", "1814-05", "K", "De allierede gik over Rhinen ved nytår 1814 og rykkede frem mod Paris"),
    ("1815-07", "1815-11", "K", "Besat af de allierede efter Waterloo; en besættelseshær blev i grænseegnene til 1818")])
region("sydvest", "Sydvestfrankrig", ["France/Pyrénées-Atlantiques", "France/Landes", "France/Gers", "France/Hautes-Pyrénées",
                                      "France/Haute-Garonne", "France/Gironde"], FRANCE, occ=[
    ("1814-02", "1814-05", "K", "Wellingtons hær rykkede ind fra Spanien og nåede Bordeaux i marts og Toulouse i april 1814")])
region("savoyen", "Savoyen", ["France/Savoie", "France/Haute-Savoie"], [
    ("1799-11", "Frankrig", "Erobret fra Kongeriget Sardinien og indlemmet i Frankrig i 1792"),
    ("1815-11", "Sardinien", "Givet tilbage til Kongeriget Sardinien ved den anden Parisfred 20. november 1815")])
region("nice", "Nice", ["France/Alpes-Maritimes", "Monaco/*"], [
    ("1799-11", "Frankrig", "Erobret fra Kongeriget Sardinien og indlemmet i Frankrig i 1793"),
    ("1814-05", "Sardinien", "Givet tilbage til Kongeriget Sardinien ved Parisfreden 30. maj 1814")])
region("korsika", "Korsika", ["France/@Corse"], [("1799-11", "Frankrig", "Fransk siden 1768. Napoleon blev født i Ajaccio i 1769")])
region("belgien", "Belgien og Luxembourg", ["Belgium/*", "Luxembourg/*", "Netherlands/Limburg"], [
    ("1799-11", "Frankrig", "De Østrigske Nederlande, indlemmet i Frankrig i 1795"),
    ("1814-06", "Nederlandene", "De allierede gav i 1814 Belgien til Nederlandene; Det Forenede Kongerige Nederlandene blev udråbt i marts 1815")],
    occ=[("1814-02", "1814-05", "K", "Erobret af de allierede i vinteren 1814; Antwerpen holdt ud til maj")])
region("rhinland", "Rhinlandet", ["Germany/Saarland"], [
    ("1799-11", "Frankrig", "Venstre Rhinbred, besat af Frankrig siden 1794 og afstået af det tyske rige ved freden i Lunéville i 1801"),
    ("1814-06", "De allierede", "Under de allieredes forvaltning efter Napoleons fald", "N"),
    ("1815-03", "De allierede", "Under de allieredes forvaltning efter Napoleons fald", "K"),
    ("1815-06", "Preussen", "Wienerkongressen gav det meste til Preussen; Pfalz gik til Bayern og Mainz til Hessen")],
    occ=[("1814-01", "1814-05", "K", "De allierede gik over Rhinen ved nytår 1814; Mainz holdt ud til maj")])
region("holland", "Holland", ["Netherlands/*"], [
    ("1799-11", "Bataviske Republik", "Fransk lydstat siden 1795"),
    ("1806-06", "Kongeriget Holland", "Napoleons bror Louis Bonaparte blev konge 5. juni 1806"),
    ("1810-07", "Frankrig", "Indlemmet i Frankrig 9. juli 1810, fordi Louis ikke håndhævede fastlandsspærringen"),
    ("1813-11", "Nederlandene", "Opstand i november 1813; Vilhelm af Oranien vendte hjem fra England 30. november")])

# Germany
region("nordvest", "Nordvesttyskland", ["Germany/Bremen", "Germany/Hamburg"], [
    ("1799-11", "Nordtyske stater", "Hannovers nordlige lande, hertugdømmet Oldenburg, det preussiske Østfrisland og de frie hansestæder Hamborg, Bremen og Lübeck"),
    ("1810-12", "Frankrig", "Indlemmet i Frankrig i december 1810 for at lukke Nordsøkysten for britiske varer"),
    ("1813-11", "Nordtyske stater", "Befriet efter slaget ved Leipzig; marskal Davout holdt dog Hamborg til maj 1814")],
    occ=[("1803-06", "1805-09", "F", "Franske tropper besatte Hannover i juni 1803, da krigen med Storbritannien brød ud igen"),
         ("1806-11", "1810-11", "F", "Besat af franske tropper fra november 1806")], label=[8.6, 53.0])
region("hannover", "Hannover og Braunschweig", ["Germany/Niedersachsen"], [
    ("1799-11", "Hannover", "Kurfyrstendømme, hvis fyrste var den britiske konge Georg 3."),
    ("1806-02", "Preussen", "Napoleon overlod Hannover til Preussen i februar 1806"),
    ("1806-11", "Hannover", "Under fransk styre efter Preussens nederlag"),
    ("1810-01", "Kongeriget Westfalen", "Lagt til Kongeriget Westfalen i januar 1810; den sydlige del og Braunschweig allerede i 1807"),
    ("1813-11", "Hannover", "Genoprettet efter slaget ved Leipzig; kongerige fra oktober 1814")],
    occ=[("1803-06", "1805-09", "F", "Franske tropper besatte Hannover i juni 1803, da krigen med Storbritannien brød ud igen"),
         ("1806-11", "1809-12", "F", "Besat af franske tropper fra november 1806")], label=[10.0, 52.4])
region("berg", "Berg og Mark", ["Germany/Nordrhein-Westfalen"], [
    ("1799-11", "Berg og Mark", "Hertugdømmet Berg under Bayerns kurfyrste og det preussiske grevskab Mark", "N"),
    ("1806-03", "Storhertugdømmet Berg", "Fransk lydstat under Napoleons svoger Joachim Murat; fra 1808 styret fra Paris"),
    ("1813-11", "Preussen", "Besat af de allierede efter slaget ved Leipzig; preussisk fra 1815")], label=[7.6, 51.3])
region("pr_vest", "Magdeburg, Halberstadt og Minden", ["Germany/Sachsen-Anhalt"], [
    ("1799-11", "Preussen", "Preussens lande vest for Elben"),
    ("1807-07", "Kongeriget Westfalen", "Afstået ved freden i Tilsit til det nye Kongerige Westfalen under Napoleons bror Jérôme"),
    ("1813-10", "Preussen", "Preussisk igen, da Kongeriget Westfalen brød sammen efter slaget ved Leipzig")],
    occ=[("1806-10", "1807-06", "F", "Besat af Frankrig efter Preussens nederlag ved Jena og Auerstedt")], label=[11.3, 52.0])
region("kassel", "Hessen-Kassel", [], [
    ("1799-11", "Hessen-Kassel", "Landgrevskab, fra 1803 kurfyrstendømme"),
    ("1807-07", "Kongeriget Westfalen", "Kassel blev hovedstad i Kongeriget Westfalen under Napoleons bror Jérôme"),
    ("1813-10", "Hessen-Kassel", "Kurfyrsten vendte hjem efter slaget ved Leipzig")],
    occ=[("1806-11", "1807-06", "F", "Besat af Frankrig i november 1806; kurfyrsten flygtede")])
region("hessen", "Hessen-Darmstadt og Nassau", ["Germany/Hessen", "Germany/Rheinland-Pfalz"], [
    ("1799-11", "Hessen-Darmstadt og Nassau", "Hessen-Darmstadt, Nassau og den frie rigsstad Frankfurt"),
    ("1806-07", "Hessen-Darmstadt og Nassau", "Medlemmer af Rhinforbundet under Napoleons beskyttelse"),
    ("1813-11", "Hessen-Darmstadt og Nassau", "Gik over til de allierede efter slaget ved Leipzig")], label=[8.7, 50.2])
region("thuringen", "Thüringen", ["Germany/Thüringen"], [
    ("1799-11", "De thüringske stater", "Sachsen-Weimar og en række andre små hertugdømmer"),
    ("1806-12", "De thüringske stater", "Medlemmer af Rhinforbundet; Erfurt var fransk 1806–1814"),
    ("1813-11", "De thüringske stater", "Gik over til de allierede efter slaget ved Leipzig")],
    occ=[("1806-10", "1806-11", "F", "Besat af Frankrig efter slagene ved Jena og Auerstedt 14. oktober 1806")])
region("sachsen", "Sachsen", ["Germany/Sachsen"], [
    ("1799-11", "Sachsen", "Kurfyrstendømme"),
    ("1806-10", "Sachsen", "Kæmpede på Preussens side ved Jena"),
    ("1806-12", "Sachsen", "Kongerige og medlem af Rhinforbundet fra december 1806"),
    ("1813-10", "De allierede", "Kongen blev taget til fange efter slaget ved Leipzig; landet blev styret af Rusland og siden Preussen", "K"),
    ("1814-04", "De allierede", "Styret af Rusland og fra november 1814 af Preussen, som ønskede hele landet", "N"),
    ("1815-03", "De allierede", "Styret af Rusland og fra november 1814 af Preussen, som ønskede hele landet", "K"),
    ("1815-06", "Sachsen", "Kongen vendte hjem i juni 1815, men måtte afstå over halvdelen af landet til Preussen")],
    occ=[("1813-03", "1813-04", "K", "Russiske og preussiske tropper holdt Dresden fra marts til maj 1813")])
region("bayern", "Bayern", ["Germany/Bayern"], [
    ("1799-11", "Bayern", "Kurfyrstendømme, i krig mod Frankrig på Østrigs side"),
    ("1801-02", "Bayern", "Kurfyrstendømme"),
    ("1805-09", "Bayern", "Allieret med Napoleon fra 1805 og belønnet med kongetitel 1. januar 1806"),
    ("1806-07", "Bayern", "Kongerige og det største medlem af Rhinforbundet"),
    ("1813-10", "Bayern", "Skiftede side ved traktaten i Ried 8. oktober 1813")],
    occ=[("1800-06", "1801-03", "F", "Besat af den franske Rhinhær under general Moreau"),
         ("1805-09", "1805-09", "K", "Østrigske tropper rykkede ind i Bayern i september 1805")])
region("badenwurt", "Baden og Württemberg", ["Germany/Baden-Württemberg"], [
    ("1799-11", "Baden og Württemberg", "Markgrevskabet Baden og hertugdømmet Württemberg"),
    ("1805-10", "Baden og Württemberg", "Allieret med Napoleon fra 1805; Württemberg blev kongerige og Baden storhertugdømme"),
    ("1806-07", "Baden og Württemberg", "Medlemmer af Rhinforbundet"),
    ("1813-11", "Baden og Württemberg", "Gik over til de allierede i november 1813")],
    occ=[("1800-05", "1801-03", "F", "Besat af den franske Rhinhær under general Moreau")])
region("brandenburg", "Brandenburg", ["Germany/Brandenburg", "Germany/Berlin"], [
    ("1799-11", "Preussen", "Kernelandet i Kongeriget Preussen med hovedstaden Berlin")],
    occ=[("1806-10", "1808-11", "F", "Napoleon rykkede ind i Berlin 27. oktober 1806; de franske tropper blev til december 1808")],
    label=[13.3, 52.4])
region("mecklenburg", "Mecklenburg", ["Germany/Mecklenburg-Vorpommern"], [
    ("1799-11", "Mecklenburg", "Hertugdømmerne Mecklenburg-Schwerin og Mecklenburg-Strelitz"),
    ("1808-03", "Mecklenburg", "Medlemmer af Rhinforbundet fra 1808"),
    ("1813-03", "Mecklenburg", "Forlod som de første Rhinforbundet i marts 1813")],
    occ=[("1806-11", "1807-07", "F", "Besat af Frankrig efter Preussens nederlag")], label=[12.0, 53.75])
region("svpommern", "Svensk Pommern", [], [
    ("1799-11", "Sverige", "Stralsund og Rügen havde været svenske siden 1648"),
    ("1815-10", "Preussen", "Lovet til Danmark ved Kielerfreden i 1814 som erstatning for Norge, men byttet med Preussen for Lauenburg i 1815")],
    occ=[("1807-08", "1809-12", "F", "Franske tropper indtog Stralsund i august 1807; givet tilbage til Sverige i januar 1810"),
         ("1812-01", "1813-02", "F", "Besat af Frankrig igen i januar 1812, hvad der drev Sverige over til Napoleons fjender")])
region("pommern", "Pommern", ["Poland/West Pomeranian"], [("1799-11", "Preussen", "Preussisk provins")],
       occ=[("1806-11", "1808-11", "F", "Besat af Frankrig efter Preussens nederlag; fæstningen Stettin havde fransk garnison til 1813")])
region("schlesien", "Schlesien", ["Poland/Lower Silesian", "Poland/Opole", "Poland/Silesian", "Poland/Lubusz"], [
    ("1799-11", "Preussen", "Preussisk provins, erobret fra Østrig i 1740'erne")],
    occ=[("1806-12", "1808-11", "F", "Besat af Frankrig og dets tyske allierede 1806–1808")])
region("vestpreussen", "Vestpreussen", ["Poland/Pomeranian"], [
    ("1799-11", "Preussen", "Preussisk siden Polens delinger"),
    ("1807-07", "Preussen", "Danzig blev efter freden i Tilsit en fristad med fransk garnison, til byen overgav sig i november 1813")],
    occ=[("1807-03", "1808-11", "F", "Danzig overgav sig til franskmændene 24. maj 1807 efter to måneders belejring")])
region("ostpreussen", "Østpreussen", ["Poland/Warmian-Masurian", "Russia/Kaliningrad"], [
    ("1799-11", "Preussen", "Hertil flygtede det preussiske hof i 1806–07")],
    occ=[("1807-06", "1807-07", "F", "Franske tropper indtog Königsberg 16. juni 1807 efter sejren ved Friedland")])

# Poland
WARSAW = "Polsk stat, som Napoleon oprettede ved freden i Tilsit, med Sachsens konge som hertug"
RUSSIANS_IN_WARSAW = "Besat af Rusland fra begyndelsen af 1813"
region("posen", "Storpolen", ["Poland/Greater Poland", "Poland/Kuyavian-Pomeranian"], [
    ("1799-11", "Preussen", "Preussisk siden Polens delinger 1772–1795"),
    ("1807-07", "Hertugdømmet Warszawa", WARSAW),
    ("1815-06", "Preussen", "Storhertugdømmet Posen under Preussen efter Wienerkongressen")],
    occ=[("1806-11", "1807-06", "F", "Franske tropper rykkede ind i november 1806 og blev modtaget som befriere af polakkerne"),
         ("1813-02", "1815-05", "K", RUSSIANS_IN_WARSAW)])
region("masovien", "Masovien", ["Poland/Masovian", "Poland/Łódź"], [
    ("1799-11", "Preussen", "Warszawa var preussisk fra Polens tredje deling i 1795"),
    ("1807-07", "Hertugdømmet Warszawa", WARSAW),
    ("1815-06", "Kongeriget Polen", "»Kongrespolen«: et polsk kongerige med den russiske zar som konge")],
    occ=[("1806-11", "1807-06", "F", "Napoleon rykkede ind i Warszawa i december 1806"),
         ("1809-04", "1809-05", "K", "Østrigske tropper holdt Warszawa fra 23. april til 1. juni 1809, mens den polske hær rykkede ind i Galicien"),
         ("1813-02", "1815-05", "K", RUSSIANS_IN_WARSAW)])
region("bialystok", "Białystok", ["Poland/Podlachian"], [
    ("1799-11", "Preussen", "Preussisk fra Polens tredje deling i 1795"),
    ("1807-07", "Rusland", "Givet til Rusland ved freden i Tilsit")],
    occ=[("1812-07", "1812-11", "F", "Besat af Napoleons Grande Armée under felttoget i Rusland")])
region("vestgalizien", "Vestgalicien", ["Poland/Lublin", "Poland/Świętokrzyskie", "Poland/Lesser Poland"], [
    ("1799-11", "Østrig", "Kraków og Lublin tilfaldt Østrig ved Polens tredje deling i 1795"),
    ("1809-10", "Hertugdømmet Warszawa", "Afstået af Østrig ved freden i Schönbrunn i oktober 1809"),
    ("1815-06", "Kongeriget Polen", "»Kongrespolen« med den russiske zar som konge; Kraków blev en fristad")],
    occ=[("1809-05", "1809-09", "F", "Erobret af polske tropper under fyrst Poniatowski i 1809"),
         ("1813-03", "1815-05", "K", RUSSIANS_IN_WARSAW)], label=[21.6, 50.9])

# The Habsburg lands
HABSBURG = "Habsburgernes arvelande. Kejser Frans tog i 1804 titlen kejser af Østrig"
region("nedreostrig", "Nedre Østrig", ["Austria/Niederösterreich", "Austria/Wien"], [("1799-11", "Østrig", HABSBURG)], occ=[
    ("1805-11", "1805-12", "F", "Franske tropper under marskal Murat rykkede ind i Wien 13. november 1805; Napoleon tog dagen efter ophold på slottet Schönbrunn"),
    ("1809-05", "1809-10", "F", "Napoleon indtog Wien 13. maj 1809 og blev til efter freden i Schönbrunn")])
region("ovreostrig", "Øvre Østrig", ["Austria/Oberösterreich"], [("1799-11", "Østrig", HABSBURG)], occ=[
    ("1800-12", "1801-03", "F", "Besat af general Moreau efter sejren ved Hohenlinden 3. december 1800"),
    ("1805-11", "1805-12", "F", "Besat af Napoleons Grande Armée"),
    ("1809-05", "1809-12", "F", "Besat af Frankrig fra maj 1809 til begyndelsen af 1810")])
region("salzburg", "Salzburg", ["Austria/Salzburg"], [
    ("1799-11", "Salzburg", "Fyrstærkebispedømme; fra 1803 kurfyrstendømme under den fordrevne storhertug af Toscana", "N"),
    ("1806-01", "Østrig", "Givet til Østrig ved freden i Pressburg i december 1805"),
    ("1809-10", "Bayern", "Afstået af Østrig i 1809 og overdraget til Bayern året efter")],
    occ=[("1800-12", "1801-03", "F", "Besat af general Moreau efter sejren ved Hohenlinden"),
         ("1805-11", "1805-12", "F", "Besat af Napoleons Grande Armée"),
         ("1809-05", "1809-09", "F", "Besat af Frankrig og Bayern under krigen i 1809")])
region("tirol", "Tyrol", ["Austria/Tirol", "Austria/Vorarlberg", "Italy/Bozen"], [
    ("1799-11", "Østrig", HABSBURG),
    ("1806-01", "Bayern", "Afstået til Bayern ved freden i Pressburg i december 1805"),
    ("1814-06", "Østrig", "Givet tilbage til Østrig i juni 1814")],
    occ=[("1805-11", "1805-12", "F", "Marskal Ney besatte Innsbruck i november 1805"),
         ("1809-04", "1809-10", "K", "Tyrolerne gjorde oprør mod Bayern og Frankrig under kroværten Andreas Hofer og holdt landet det meste af 1809")],
    label=[11.2, 47.0])
region("steiermark", "Steiermark", ["Austria/Steiermark"], [("1799-11", "Østrig", HABSBURG)], occ=[
    ("1805-11", "1805-12", "F", "Besat af Frankrig under krigen i 1805"),
    ("1809-05", "1809-12", "F", "Besat af Frankrig fra maj 1809; de franske tropper forlod først Graz 4. januar 1810")])
region("kaernten", "Kärnten", ["Austria/Kärnten"], [("1799-11", "Østrig", HABSBURG)], occ=[
    ("1805-11", "1805-12", "F", "Besat af Frankrig under krigen i 1805"),
    ("1809-05", "1809-12", "F", "Besat af Frankrig fra maj 1809 til begyndelsen af 1810")])
region("boehmen", "Bøhmen", ["Czech Republic/*"], [("1799-11", "Østrig", "Kongeriget Bøhmen under Habsburgerne")])
region("maehren", "Mähren", ["Czech Republic/Jihomoravský", "Czech Republic/Olomoucký", "Czech Republic/Zlínský",
                             "Czech Republic/Moravskoslezský", "Czech Republic/Vysočina"], [
    ("1799-11", "Østrig", "Habsburgsk kronland. Her ligger Austerlitz (Slavkov)")],
    occ=[("1805-11", "1805-12", "F", "Napoleon besatte Brünn og slog østrigerne og russerne ved Austerlitz 2. december 1805"),
         ("1809-07", "1809-10", "F", "Det sydlige Mähren var besat efter våbenstilstanden i Znaim 12. juli 1809")])
region("ungarn", "Ungarn", ["Hungary/*", "Slovakia/*", "Austria/Burgenland", "Ukraine/Transcarpathia",
                            "Republic of Serbia/Zapadno-Backi", "Republic of Serbia/Severno-Backi", "Republic of Serbia/Južno-Backi",
                            "Republic of Serbia/Sremski", "Republic of Serbia/Severno-Banatski", "Republic of Serbia/Srednje-Banatski",
                            "Republic of Serbia/Južno-Banatski", "Croatia/*"], [
    ("1799-11", "Østrig", "Kongeriget Ungarn med Kroatien og Slavonien under Habsburgerne")], label=[19.5, 47.1])
region("transsylvanien", "Transsylvanien", ["Romania/" + n for n in (
    "Alba", "Arad", "Bihor", "Bistrita-Nasaud", "Brasov", "Caras-Severin", "Cluj", "Covasna", "Harghita", "Hunedoara",
    "Maramures", "Mures", "Salaj", "Satu Mare", "Sibiu", "Timis")], [
    ("1799-11", "Østrig", "Transsylvanien og Banatet under Habsburgerne")])
region("galizien", "Galicien", ["Poland/Subcarpathian", "Ukraine/L'viv", "Ukraine/Ivano-Frankivs'k", "Ukraine/Chernivtsi",
                                "Romania/Suceava"], [
    ("1799-11", "Østrig", "Østrigsk siden Polens første deling i 1772")],
    occ=[("1809-06", "1809-09", "F", "Besat af polske og russiske tropper under krigen i 1809; Rusland var dengang Napoleons allierede")])
region("tarnopol", "Tarnopol", ["Ukraine/Ternopil'"], [
    ("1799-11", "Østrig", "En del af det østrigske Galicien"),
    ("1809-10", "Rusland", "Afstået til Rusland ved freden i Schönbrunn i 1809"),
    ("1815-06", "Østrig", "Givet tilbage til Østrig af Wienerkongressen")],
    occ=[("1809-06", "1809-09", "F", "Besat af russiske tropper under krigen i 1809; Rusland var dengang Napoleons allierede")])
region("illyrien", "Krain, Istrien og Kroatien", ["Slovenia/*", "Italy/Trieste", "Italy/Gorizia", "Croatia/Istarska",
                                                 "Croatia/Primorsko-Goranska", "Croatia/Licko-Senjska", "Croatia/Karlovacka"], [
    ("1799-11", "Østrig", "Krain, Trieste, Istrien og Kroatien syd for floden Sava"),
    ("1809-10", "Frankrig", "De Illyriske Provinser: afstået af Østrig ved freden i Schönbrunn og lagt under Frankrig med en generalguvernør i Ljubljana"),
    ("1813-10", "Østrig", "Erobret af Østrig i efteråret 1813")],
    occ=[("1805-11", "1805-12", "F", "Besat af Frankrig under krigen i 1805"),
         ("1809-05", "1809-09", "F", "Besat af Frankrig under krigen i 1809")], label=[14.9, 45.6])
region("dalmatien", "Dalmatien", ["Croatia/Zadarska", "Croatia/Šibensko-Kninska", "Croatia/Splitsko-Dalmatinska",
                                  "Croatia/Dubrovacko-Neretvanska", "Montenegro/Kotor", "Montenegro/Tivat",
                                  "Montenegro/Herceg Novi", "Montenegro/Budva"], [
    ("1799-11", "Østrig", "Venedigs gamle kystland, østrigsk fra 1797"),
    ("1806-02", "Kongeriget Italien", "Afstået af Østrig ved freden i Pressburg. Franske tropper besatte også Republikken Dubrovnik i 1806"),
    ("1809-10", "Frankrig", "En del af De Illyriske Provinser, som en fransk generalguvernør styrede fra Ljubljana"),
    ("1813-12", "Østrig", "Erobret af Østrig i vinteren 1813–14")],
    occ=[("1809-07", "1809-10", "K", "Østrigske tropper og lokale oprørere tog i juli 1809 det meste af Dalmatien; kun Zadar og et par fæstninger holdt stand. Franskmændene fik landet tilbage efter freden i Schönbrunn")])

# Italy
NORTH_ITALY = [
    ("1799-11", "Østrig", "Østrigske og russiske tropper havde i 1799 fordrevet franskmændene og opløst Den Cisalpinske Republik"),
    ("1800-06", "Cisalpinske Republik", "Genoprettet af Napoleon efter sejren ved Marengo 14. juni 1800"),
    ("1802-01", "Italienske Republik", "Med Napoleon som præsident"),
    ("1805-03", "Kongeriget Italien", "Napoleon blev kronet til konge af Italien i Milano 26. maj 1805; hans stedsøn Eugène styrede som vicekonge"),
]
region("piemonte", "Piemonte", ["Italy/@Piemonte", "Italy/@Valle d'Aosta"], [
    ("1799-11", "Sardinien", "Østrigske og russiske tropper havde i 1799 fordrevet franskmændene fra Piemonte"),
    ("1800-06", "Frankrig", "Besat af Frankrig efter slaget ved Marengo 14. juni 1800 og indlemmet 11. september 1802"),
    ("1814-05", "Sardinien", "Kongen af Sardinien vendte hjem til Torino i maj 1814")])
region("liguria", "Ligurien", ["Italy/@Liguria"], [
    ("1799-11", "Liguriske Republik", "Fransk lydstat i Genova. Østrigerne belejrede byen i foråret 1800"),
    ("1805-06", "Frankrig", "Indlemmet i Frankrig i juni 1805"),
    ("1814-04", "De allierede", "Britiske tropper indtog Genova i april 1814", "N"),
    ("1815-01", "Sardinien", "Givet til Kongeriget Sardinien af Wienerkongressen")])
region("lombardiet", "Lombardiet", ["Italy/@Lombardia"], NORTH_ITALY + [
    ("1814-04", "Østrig", "Østrigsk igen fra april 1814; Kongeriget Lombardiet-Venetien fra 1815")])
region("emilia", "Emilia og Romagna", ["Italy/@Emilia-Romagna", "San Marino/*"], NORTH_ITALY + [
    ("1814-04", "Østrig", "Besat af Østrig efter Kongeriget Italiens fald"),
    ("1815-06", "Kirkestaten og Modena", "Bologna og Romagna gik tilbage til paven og Modena til en habsburgsk hertug", "N")],
    occ=[("1814-02", "1814-03", "K", "Besat af Østrig og af Murats tropper fra Napoli, som havde skiftet side")])
region("veneto", "Veneto", ["Italy/@Veneto", "Italy/Udine", "Italy/Pordenone"], [
    ("1799-11", "Østrig", "Republikken Venedigs land tilfaldt Østrig ved freden i Campo Formio i 1797"),
    ("1806-01", "Kongeriget Italien", "Afstået af Østrig ved freden i Pressburg i december 1805"),
    ("1814-04", "Østrig", "Østrigsk igen fra april 1814; Kongeriget Lombardiet-Venetien fra 1815")],
    occ=[("1805-11", "1805-12", "F", "Erobret af marskal Masséna i efteråret 1805"),
         ("1809-04", "1809-04", "K", "Østrigske tropper rykkede ind i april 1809, men blev drevet ud igen i maj"),
         ("1813-11", "1814-03", "K", "Østrig rykkede ind i efteråret 1813; Venedig holdt ud til april 1814")])
region("trentino", "Trentino", ["Italy/Trento"], [
    ("1799-11", "Østrig", "Fyrstbispedømmet Trento, østrigsk fra 1803"),
    ("1806-01", "Bayern", "Afstået til Bayern med resten af Tyrol ved freden i Pressburg"),
    ("1810-06", "Kongeriget Italien", "Den sydlige del af Tyrol blev lagt til Kongeriget Italien i 1810"),
    ("1813-11", "Østrig", "Erobret af Østrig i efteråret 1813")])
region("parma", "Parma", ["Italy/Parma", "Italy/Piacenza"], [
    ("1799-11", "Parma", "Hertugdømme under en spansk bourbonerfyrste", "N"),
    ("1802-10", "Frankrig", "Styret af Frankrig fra hertugens død i oktober 1802 og indlemmet i 1808"),
    ("1814-04", "Parma", "Givet til Napoleons hustru, Marie Louise af Østrig", "N")])
region("toscana", "Toscana", ["Italy/@Toscana"], [
    ("1799-11", "Toscana", "Storhertugdømme under en habsburger", "K"),
    ("1801-03", "Kongeriget Etrurien", "Oprettet af Napoleon til bourbonerne fra Parma"),
    ("1807-12", "Frankrig", "Besat i december 1807 og indlemmet i Frankrig i 1808; Napoleons søster Elisa blev storhertuginde"),
    ("1814-02", "Toscana", "Storhertug Ferdinand 3. fik sit land tilbage i 1814", "N")],
    occ=[("1800-10", "1801-02", "F", "Franske tropper besatte Firenze i oktober 1800"),
         ("1814-02", "1814-04", "K", "Besat af Murats tropper fra Napoli, som havde skiftet side; storhertugens udsending overtog landet 1. maj 1814")])
region("elba", "Elba", [], [
    ("1799-11", "Toscana og Napoli", "Øen var delt mellem Toscana, Napoli og fyrsten af Piombino", "N"),
    ("1802-08", "Frankrig", "Indlemmet i Frankrig i 1802"),
    ("1814-05", "Fyrstendømmet Elba", "Napoleons eget lille rige fra 4. maj 1814. Han sejlede herfra mod Frankrig 26. februar 1815", "N"),
    ("1815-06", "Toscana", "Givet til Toscana af Wienerkongressen i juni 1815", "N")])
region("kirkestaten", "Rom og Kirkestaten", ["Italy/@Lazio", "Italy/@Umbria", "Vatican/*"], [
    ("1799-11", "Kirkestaten", "Pavens stat. Pius 7. blev valgt i marts 1800"),
    ("1809-05", "Frankrig", "Indlemmet i Frankrig 17. maj 1809; paven blev ført bort som fange"),
    ("1814-01", "Kirkestaten", "Paven vendte hjem til Rom 24. maj 1814")],
    occ=[("1808-02", "1809-04", "F", "Franske tropper besatte Rom 2. februar 1808"),
         ("1814-01", "1814-04", "K", "Besat af Murats tropper fra Napoli, som havde skiftet side i januar 1814")])
region("marche", "Marche", ["Italy/@Marche"], [
    ("1799-11", "Kirkestaten", "En del af pavens stat"),
    ("1808-04", "Kongeriget Italien", "Taget fra paven og lagt til Kongeriget Italien i april 1808"),
    ("1814-01", "Kongeriget Napoli", "Besat af Murat i 1814"),
    ("1815-05", "Kirkestaten", "Tilbage til paven efter Murats nederlag ved Tolentino 2.–3. maj 1815")],
    occ=[("1805-11", "1808-03", "F", "Franske tropper besatte havnebyen Ancona i efteråret 1805")])
region("napoli", "Napoli", ["Italy/@Abruzzo", "Italy/@Molise", "Italy/@Campania", "Italy/@Apulia", "Italy/@Basilicata",
                            "Italy/@Calabria"], [
    ("1799-11", "Napoli (Bourbon)", "Kong Ferdinand genvandt Napoli fra en kortlivet republik i juni 1799"),
    ("1806-02", "Kongeriget Napoli", "Erobret af Frankrig i februar 1806. Napoleons bror Joseph blev konge, fra 1808 marskal Murat"),
    ("1814-01", "Kongeriget Napoli", "Murat sluttede forbund med Østrig i januar 1814 for at redde sin trone"),
    ("1815-03", "Kongeriget Napoli", "Murat gik i krig mod Østrig, da Napoleon vendte tilbage"),
    ("1815-05", "Napoli (Bourbon)", "Bourbonerne vendte tilbage, da Murat var slået i maj 1815")])
region("sicilien", "Sicilien", ["Italy/@Sicily"], [
    ("1799-11", "Sicilien (Bourbon)", "Bourbonernes andet kongerige"),
    ("1806-02", "Sicilien (Bourbon)", "Kongefamilien flygtede hertil fra Napoli i 1806 og blev beskyttet af den britiske flåde")])
region("sardinien", "Sardinien", ["Italy/@Sardegna"], [
    ("1799-11", "Sardinien", "Kongen af Sardinien styrede herfra, mens Frankrig holdt Piemonte")])
region("malta", "Malta", ["Malta/*"], [
    ("1799-11", "Frankrig", "Napoleon tog øen fra Johanniterordenen i 1798. Den franske garnison i Valletta var belejret af maltesere og briter"),
    ("1800-09", "Storbritannien", "Briterne overtog øen 5. september 1800 og beholdt den trods freden i Amiens")])
region("ioniske", "De Ioniske Øer", ["Greece/Ionioi Nisoi"], [
    ("1799-11", "De Syv Øers Republik", "Erobret fra Frankrig af Rusland og Osmannerriget i 1798–99; republik under deres beskyttelse fra 1800", "N"),
    ("1807-08", "Frankrig", "Overdraget til Frankrig ved freden i Tilsit. Briterne tog de sydlige øer fra 1809; Korfu holdt ud til 1814"),
    ("1814-06", "Storbritannien", "Britisk protektorat fra 1815")])

# Switzerland
region("schweiz", "Schweiz", ["Switzerland/*", "Liechtenstein/*"], [
    ("1799-11", "Helvetiske Republik", "Fransk lydstat, oprettet i 1798"),
    ("1803-03", "Schweiz", "Forbund af kantoner med Napoleon som »mægler«; leverede soldater til Frankrig"),
    ("1813-12", "Schweiz", "De allierede hære marcherede gennem landet i december 1813; evig neutralitet fra 1815")])
region("geneve", "Genève og Jura", ["Switzerland/Genève", "Switzerland/Jura"], [
    ("1799-11", "Frankrig", "Genève og fyrstbispedømmet Basels land var indlemmet i Frankrig"),
    ("1813-12", "Schweiz", "Befriet af østrigske tropper i december 1813; i 1815 blev Genève en schweizisk kanton og Jura en del af kantonen Bern")])
region("valais", "Valais", ["Switzerland/Valais"], [
    ("1799-11", "Helvetiske Republik", "En del af Den Helvetiske Republik"),
    ("1802-08", "Republikken Valais", "Udskilt som egen republik, så Frankrig kunne styre vejen over Simplonpasset"),
    ("1810-11", "Frankrig", "Indlemmet i Frankrig i november 1810"),
    ("1813-12", "Schweiz", "Befriet af østrigske tropper i december 1813; schweizisk kanton fra 1815")])

# Spain and Portugal
SPAIN = [
    ("1799-11", "Spanien", "Allieret med Frankrig siden 1796"),
    ("1808-05", "Spanien", "Opstand mod franskmændene fra 2. maj 1808. Napoleon indsatte sin bror Joseph som konge, men det meste af landet kæmpede videre"),
    ("1814-04", "Spanien", "Kong Ferdinand 7. vendte hjem i foråret 1814"),
]
region("baskerlandet", "Baskerlandet og Navarra", ["Spain/@País Vasco", "Spain/@Foral de Navarra"], SPAIN, occ=[
    ("1808-02", "1813-06", "F", "Franske tropper tog fæstningerne Pamplona og San Sebastián i februar–marts 1808; fordrevet efter slaget ved Vitoria 21. juni 1813")])
region("catalonien", "Catalonien", ["Spain/@Cataluña", "Andorra/*"], SPAIN, occ=[
    ("1808-02", "1814-04", "F", "Franske tropper tog Barcelona i februar 1808. Napoleon erklærede i 1812 Catalonien for en del af Frankrig")])
region("madrid", "Madrid og Ny Kastilien", ["Spain/@Madrid", "Spain/@Castilla-La Mancha"], SPAIN, occ=[
    ("1808-03", "1808-07", "F", "Marskal Murat rykkede ind i Madrid 23. marts 1808"),
    ("1808-12", "1812-07", "F", "Napoleon tog selv Madrid tilbage 4. december 1808"),
    ("1812-11", "1813-05", "F", "Franskmændene vendte tilbage til Madrid i november 1812 og forlod byen for altid i maj 1813")])
region("leon", "Gammel Kastilien og León", ["Spain/@Castilla y León", "Spain/@Cantabria", "Spain/@La Rioja"], SPAIN, occ=[
    ("1808-03", "1808-07", "F", "Franske tropper holdt vejen fra grænsen til Madrid"),
    ("1808-11", "1813-05", "F", "Besat af Frankrig fra Napoleons felttog i november 1808 til Wellingtons fremrykning i 1813")])
region("aragonien", "Aragonien", ["Spain/@Aragón"], SPAIN, occ=[
    ("1809-02", "1813-06", "F", "Zaragoza faldt 20. februar 1809 efter to belejringer; franskmændene blev til juli 1813")])
region("galicien_es", "Galicien (Spanien)", ["Spain/@Galicia"], SPAIN, occ=[
    ("1809-01", "1809-05", "F", "Besat af marskal Soult og marskal Ney i første halvdel af 1809")])
region("asturien", "Asturien", ["Spain/@Asturias"], SPAIN, occ=[
    ("1810-02", "1811-05", "F", "Besat af franske tropper fra begyndelsen af 1810 til juni 1811"),
    ("1811-11", "1811-12", "F", "Franske tropper vendte tilbage i november 1811 og blev til januar 1812")])
region("extremadura", "Extremadura", ["Spain/@Extremadura"], SPAIN, occ=[
    ("1811-03", "1812-03", "F", "Marskal Soult tog fæstningen Badajoz i marts 1811; Wellington stormede den 6. april 1812")])
region("andalusien", "Andalusien", ["Spain/@Andalucía"], SPAIN, occ=[
    ("1810-02", "1812-08", "F", "Erobret af Frankrig i begyndelsen af 1810. Kun Cádiz holdt stand og blev det frie Spaniens hovedstad")])
region("valencia", "Valencia", ["Spain/@Valenciana"], SPAIN, occ=[
    ("1812-01", "1813-06", "F", "Marskal Suchet indtog Valencia 9. januar 1812")])
region("murcia", "Murcia", ["Spain/@Murcia"], SPAIN)
region("balearerne", "Balearerne", ["Spain/@Islas Baleares"], SPAIN)
region("kanarie", "De Kanariske Øer og Ceuta", ["Spain/@Canary Is.", "Spain/@Ceuta", "Spain/@Melilla"], SPAIN)
PORTUGAL = [
    ("1799-11", "Portugal", "Storbritanniens gamle allierede. Spanien og Frankrig angreb i 1801 (»Appelsinkrigen«)"),
    ("1801-10", "Portugal", "Neutralt, men nægtede at lukke sine havne for britiske skibe"),
    ("1807-11", "Portugal", "Kongefamilien flygtede til Brasilien, da franske tropper nåede Lissabon 30. november 1807"),
    ("1808-09", "Portugal", "Base for Wellingtons britisk-portugisiske hær"),
]
region("portugal_n", "Nordportugal", ["Portugal/@Norte"], PORTUGAL, occ=[
    ("1807-12", "1808-05", "F", "Besat af spanske tropper på Frankrigs side, til opstanden brød ud i juni 1808"),
    ("1809-03", "1809-04", "F", "Marskal Soult tog Porto 29. marts 1809; Wellesley drev ham ud 12. maj")])
region("portugal_c", "Midtportugal", ["Portugal/@Centro", "Portugal/Aveiro"], PORTUGAL, occ=[
    ("1807-11", "1808-08", "F", "Besat af general Junots franske hær"),
    ("1810-09", "1811-02", "F", "Marskal Masséna rykkede frem til befæstningerne ved Torres Vedras og måtte vende om i marts 1811")])
region("portugal_s", "Lissabon og Sydportugal", ["Portugal/@Lisbon", "Portugal/@Alentejo", "Portugal/@Algarve"], PORTUGAL, occ=[
    ("1807-11", "1808-08", "F", "General Junot rykkede ind i Lissabon 30. november 1807; franskmændene sejlede hjem efter nederlaget ved Vimeiro i august 1808")])
region("atlantoerne", "Madeira og Azorerne", ["Portugal/Madeira", "Portugal/Azores"], PORTUGAL)

# Britain and the North
region("storbritannien", "Storbritannien og Irland", ["United Kingdom/*", "Ireland/*", "Isle of Man/*", "Guernsey/*",
                                                     "Jersey/*", "Gibraltar/*"], [
    ("1799-11", "Storbritannien", "Frankrigs mest udholdende fjende, med verdens stærkeste flåde"),
    ("1801-01", "Storbritannien", "Det Forenede Kongerige Storbritannien og Irland fra 1. januar 1801")], label=[-1.6, 52.6])
DENMARK = [
    ("1799-11", "Danmark-Norge", "Neutralt og rigt på handel, indtil Storbritannien angreb i 1801 og 1807"),
    ("1807-10", "Danmark-Norge", "Allieret med Napoleon fra 31. oktober 1807, efter at briterne havde bombarderet København og taget flåden"),
    ("1814-01", "Danmark", "Måtte ved Kielerfreden 14. januar 1814 afstå Norge og slutte sig til Napoleons modstandere"),
]
region("sjaelland", "Sjælland og øerne", ["Denmark/Hovedstaden", "Denmark/Sjaælland"], DENMARK, occ=[
    ("1807-08", "1807-09", "K", "Britiske tropper gik i land ved Vedbæk 16. august 1807, bombarderede København og forlod Sjælland 21. oktober med den danske flåde")],
    label=[11.8, 55.5])
region("jylland", "Jylland og Fyn", ["Denmark/*"], DENMARK, label=[9.3, 56.2])
region("holsten", "Slesvig og Holsten", ["Germany/Schleswig-Holstein"], DENMARK, occ=[
    ("1813-12", "1814-11", "K", "Svenske, russiske og tyske tropper under den svenske kronprins rykkede ind i december 1813 (»kosakvinteren«). Slesvig blev rømmet efter Kielerfreden, men en russisk hær blev stående i Holsten til slutningen af 1814")],
    label=[9.7, 54.3])
region("norge", "Norge", ["Norway/*"], [
    ("1799-11", "Danmark-Norge", "I union med Danmark siden 1380"),
    ("1814-01", "Norge", "Afstået til Sveriges konge ved Kielerfreden, men nordmændene erklærede sig selvstændige og vedtog en grundlov 17. maj 1814", "N"),
    ("1814-11", "Sverige", "I union med Sverige fra 4. november 1814, med sin egen grundlov")], label=[9.5, 61.0])
region("island", "Island, Færøerne og Grønland", ["Iceland/*", "Faroe Islands/*", "Greenland/*"], [
    ("1799-11", "Danmark-Norge", "Gamle norske skatlande under den danske konge"),
    ("1814-01", "Danmark", "Blev hos Danmark, da Norge gik tabt ved Kielerfreden")], label=[-18.5, 65.0])
region("sverige", "Sverige", ["Sweden/*"], [
    ("1799-11", "Sverige", "Kongerige under Gustav 4. Adolf"),
    ("1809-03", "Sverige", "Gustav 4. Adolf blev afsat ved et kup i marts 1809 efter tabet af Finland"),
    ("1810-08", "Sverige", "Den franske marskal Bernadotte blev valgt til svensk kronprins i august 1810 og tog navnet Karl Johan")],
    label=[15.5, 60.5])
region("finland", "Finland", ["Finland/*", "Aland/*"], [
    ("1799-11", "Sverige", "En del af Sverige i over 600 år"),
    ("1809-09", "Rusland", "Storfyrstendømme under den russiske zar efter freden i Fredrikshamn 17. september 1809")],
    occ=[("1808-03", "1809-08", "F", "Erobret af Rusland, der dengang var Napoleons allierede, i Den Finske Krig 1808–09")],
    label=[26.0, 62.5])

# Russia
INVADED = "Besat af Napoleons Grande Armée under felttoget i Rusland"
region("rusland", "Rusland", ["Russia/*", "Belarus/Gomel"], [
    ("1799-11", "Rusland", "Zar Paul 1. trak sig i 1799 ud af krigen mod Frankrig"),
    ("1801-03", "Rusland", "Zar Alexander 1. kom til magten i marts 1801"),
    ("1807-07", "Rusland", "Allieret med Napoleon efter freden i Tilsit; forholdet blev stadig dårligere fra 1810"),
    ("1812-06", "Rusland", "Napoleon angreb 24. juni 1812; russiske tropper forfulgte ham helt til Paris")], label=[40.0, 57.5])
region("estland", "Estland og Livland", ["Estonia/*", "Latvia/*"], [("1799-11", "Rusland", "Russiske Østersøprovinser siden 1721")])
region("kurland", "Kurland", [], [("1799-11", "Rusland", "Russisk fra Polens tredje deling i 1795")], occ=[
    ("1812-07", "1812-11", "F", "Besat af Napoleons venstre fløj, mest preussiske tropper, som belejrede Riga")])
region("litauen", "Litauen", ["Lithuania/*", "Belarus/Grodno", "Belarus/Brest"], [
    ("1799-11", "Rusland", "Russisk fra Polens delinger")], occ=[
    ("1812-06", "1812-11", "F", "Napoleon gik over floden Njemen 24. juni 1812 og nåede Vilnius fire dage senere")])
region("hviderusland", "Hviderusland", ["Belarus/*"], [("1799-11", "Rusland", "Russisk fra Polens delinger")], occ=[
    ("1812-07", "1812-10", "F", INVADED)])
region("smolensk", "Smolensk", ["Russia/Smolensk"], [("1799-11", "Rusland", "Den gamle port til Moskva")], occ=[
    ("1812-08", "1812-10", "F", "Napoleon indtog det brændende Smolensk 18. august 1812")])
region("moskva", "Moskva", ["Russia/Moskva", "Russia/Moskovskaya"], [
    ("1799-11", "Rusland", "Ruslands gamle hovedstad; zaren regerede fra Sankt Petersborg")], occ=[
    ("1812-09", "1812-09", "F", "Napoleon rykkede ind i Moskva 14. september 1812. Byen brændte, og han forlod den 19. oktober")])
region("ukraine", "Ukraine", ["Ukraine/*", "Russia/Crimea", "Russia/Sevastopol"], [
    ("1799-11", "Rusland", "Russisk; den vestlige del fra Polens delinger")], label=[32.0, 49.0])
region("bessarabien", "Bessarabien", ["Moldova/*"], [
    ("1799-11", "Osmannerriget", "En del af fyrstendømmet Moldavien under osmannisk overhøjhed; besat af Rusland fra 1806"),
    ("1812-05", "Rusland", "Afstået til Rusland ved freden i Bukarest 28. maj 1812")])

# The Ottoman Empire and beyond
region("donau", "Valakiet og Moldavien", ["Romania/*"], [
    ("1799-11", "Osmannerriget", "Fyrstendømmer under osmannisk overhøjhed"),
    ("1806-12", "Osmannerriget", "Besat af Rusland 1806–1812 under den russisk-tyrkiske krig"),
    ("1812-06", "Osmannerriget", "Fyrstendømmer under osmannisk overhøjhed")])
region("serbien", "Serbien", ["Republic of Serbia/*", "Kosovo/*"], [
    ("1799-11", "Osmannerriget", "Osmannisk provins"),
    ("1804-02", "Osmannerriget", "Serberne gjorde oprør under Karađorđe i 1804 og styrede selv landet, til osmannerne slog oprøret ned i 1813"),
    ("1813-10", "Osmannerriget", "Osmannisk igen; et nyt oprør i 1815 gav serberne selvstyre")])
region("balkan", "Osmannerriget på Balkan", ["Bosnia and Herzegovina/*", "Albania/*", "Macedonia/*", "Greece/*", "Bulgaria/*",
                                            "Montenegro/*", "Romania/Constanta", "Romania/Tulcea"], [
    ("1799-11", "Osmannerriget", "Sultanens europæiske provinser; Montenegro var i praksis selvstændigt")], label=[23.5, 41.8])
region("anatolien", "Lilleasien", ["Turkey/*", "Cyprus/*", "Northern Cyprus/*", "Akrotiri Sovereign Base Area/*",
                                  "Dhekelia Sovereign Base Area/*"], [
    ("1799-11", "Osmannerriget", "Osmannerrigets kerneland med hovedstaden Konstantinopel")], label=[33.0, 39.0])
region("levanten", "Syrien og Mesopotamien", ["Syria/*", "Lebanon/*", "Israel/*", "Gaza Strip/*", "West Bank/*", "Jordan/*", "Iraq/*"], [
    ("1799-11", "Osmannerriget", "Osmanniske provinser. Napoleon måtte i 1799 opgive at erobre Akko")])
region("egypten", "Egypten", ["Egypt/*"], [
    ("1799-11", "Osmannerriget", "Osmannisk provins"),
    ("1805-07", "Osmannerriget", "Styret af Muhammad Ali, som i praksis gjorde landet selvstændigt")],
    occ=[("1799-11", "1801-08", "F", "Besat af den franske hær, som Napoleon førte til Egypten i 1798 og selv forlod i august 1799. Den overgav sig til briterne og osmannerne i 1801")], europe=False)
region("tripoli", "Tripolis", ["Libya/*"], [("1799-11", "Tripolis", "Osmannisk lydstat, kendt for sine kapere", "N")])
region("tunis", "Tunis", ["Tunisia/*"], [("1799-11", "Tunis", "Osmannisk lydstat, kendt for sine kapere", "N")])
region("algier", "Algier", ["Algeria/*"], [("1799-11", "Algier", "Osmannisk lydstat, kendt for sine kapere", "N")])
region("marokko", "Marokko", ["Morocco/*", "Western Sahara/*", "Mauritania/*"], [("1799-11", "Marokko", "Selvstændigt sultanat", "N")])
region("kaukasus", "Kaukasus", ["Georgia/*", "Armenia/*", "Azerbaijan/*", "Russia/Dagestan", "Russia/Chechnya", "Russia/Ingush",
                               "Russia/North Ossetia", "Russia/Kabardin-Balkar", "Russia/Karachay-Cherkess", "Russia/Adygey"], [
    ("1799-11", "Kaukasus", "Bjergfolk og små riger mellem Rusland, Osmannerriget og Persien. Rusland indlemmede Georgien i 1801", "N")])
region("persien", "Persien", ["Iran/*", "Afghanistan/*", "Pakistan/*"], [
    ("1799-11", "Persien", "Persien under Qajar-dynastiet", "N"),
    ("1807-05", "Persien", "Allieret med Napoleon ved traktaten i Finckenstein 4. maj 1807; en fransk militærmission var i Teheran til februar 1809", "A"),
    ("1809-03", "Persien", "Persien under Qajar-dynastiet; sluttede i marts 1809 forbund med Storbritannien", "N")])
region("centralasien", "Centralasien", ["Kazakhstan/*", "Uzbekistan/*", "Turkmenistan/*", "Tajikistan/*", "Baykonur Cosmodrome/*"], [
    ("1799-11", "Centralasien", "Kasakhiske horder og khanaterne Khiva og Bukhara", "N")])
region("arabien", "Arabien", ["Saudi Arabia/*", "Kuwait/*", "Bahrain/*", "Qatar/*", "United Arab Emirates/*", "Oman/*"], [
    ("1799-11", "Arabien", "Arabiske stammer og emirater", "N")])


# ---------- rivers and lakes ----------

# Natural Earth name -> Danish name.
RIVERS = {"Rhine": "Rhinen", "Rhein": "Rhinen", "Danube": "Donau", "Donau": "Donau", "Elbe": "Elben", "Oder": "Oder", "Vistula": "Wisła", "Wisla": "Wisła",
          "Neman": "Njemen", "Nemunas": "Njemen", "Dnieper": "Dnepr", "Dnipro": "Dnepr", "Daugava": "Daugava", "Western Dvina": "Daugava",
          "Berezina": "Berezina", "Po": "Po", "Ebro": "Ebro", "Tagus": "Tajo", "Tajo": "Tajo", "Douro": "Douro", "Duero": "Douro",
          "Seine": "Seinen", "Loire": "Loire", "Rhône": "Rhône", "Garonne": "Garonne", "Main": "Main", "Inn": "Inn",
          "Weser": "Weser", "Volga": "Volga", "Don": "Don", "Dniester": "Dnestr", "Tisza": "Tisza", "Sava": "Sava",
          "Drava": "Drava", "Guadalquivir": "Guadalquivir", "Thames": "Themsen", "Moskva": "Moskva", "Oka": "Oka",
          "Bug": "Bug", "Western Bug": "Bug", "Pripyat": "Pripjat", "Prut": "Prut", "Adige": "Adige", "Tiber": "Tiberen",
          "Guadiana": "Guadiana", "Meuse": "Maas", "Maas": "Maas", "Nile": "Nilen", "Neva": "Neva"}
NO_LAKES = set()
