import json
import urllib.request
import os

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsLineSymbol,
    QgsSingleSymbolRenderer,
    QgsMarkerSymbol,
    QgsRasterLayer,
    QgsField,
    QgsRasterMarkerSymbolLayer,
    QgsVectorLayerSimpleLabeling,
    QgsPalLayerSettings,
    QgsTextFormat,
    Qgis
)
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QFont, QColor

project = QgsProject.instance()

# Koordinaten der Orte
# Format: (Breitengrad, Längengrad)
# Esri Satellitenkarte / OpenStreetMap als Hintergrund
sat_url = "type=xyz&url=https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
osm_url = "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png"

icon_ordner = "C:/Users/rapha/Documents/Kenia_Karte/Icons"

# Layername, Typ, Icon-Datei
punkt_ebenen_def = [
    ("Kenia - Wildcamp",    "wildcamp",    "zelt.png"),
    ("Kenia - Hotels",      "hotel",       "hotel.svg"),
    ("Kenia - Lodges",      "lodge",       "Lodge.svg"),
    ("Kenia - Grand Hotels","grand_hotel", "Grand_hotel.svg"),
    ("Kenia - Stops",       "exkursions_stop", "stop.png"),
]

sat_view = True

if sat_view:
    osm = QgsRasterLayer(sat_url, "Esri Satellit - Kenia", "wms")
else:
    osm = QgsRasterLayer(osm_url, "OpenStreetMap - Kenia", "wms")

if osm.isValid():
    QgsProject.instance().addMapLayer(osm)
    print("Hintergrundkarte wurde erfolgreich geladen.")
else:
    print("Fehler beim Laden der Hintergrundkarte.")

punkte = [
    (-1.2803161291507223, 36.81276597718425),  # Nairobi    0
    (-1.183443237269892, 36.92534126637042),   # Universität    1
    (-0.48323181928779296, 37.12436815355466), # Karatina   2
    (-0.0011004724262070153, 37.069932948607594), # Nanyuki     3
    (0.6652758792392817, 37.65069534295917),   # Wildcamp Archers Post  4
    (0.5672541040347829, 37.53545544441977),   # Camp Samburu   5
    (1.690159997645772, 37.70607191965553),    # Camp am Inselberg  6
    (1.8444995963681916, 37.34522416282557),   # Fahrt nach Tuum    7
    (1.8659015711476987, 37.24618611983912),   # Fahrt nach Tuum    8
    (2.0321617860044827, 36.92330689303194),   # Fahrt nach Tuum    9
    (1.900862143176201, 36.85109458634088),    # Fahrt nach Tuum    10
    (2.100014731105658, 36.76702856396951),    # Fahrt nach Tuum    11
    (2.1447405478625243, 36.7749015120955),    # Camp in Tuum   12
    (2.140316252776234, 36.82655437961975),    # Wildcamp bei Mount Ng'iro  13
    (2.1447405478625243, 36.7749015120955),    # Camp in Tuum   14
    (2.4890931284787854, 36.793801273112834),    # Turkana-Windstation   15
    (2.7562439124980194, 36.7212639385994),    # Palmshae Camp Loiyangalani  16
    (3.319866027547905, 37.072376794738545),     # North Horr    17
    (3.4706960154344473, 36.7116327531116),     # Wildcamp Kamele    18
    (3.43179, 36.61473),         # 19
    (3.656690108060813, 36.31487420916831),     # Gate Sibiloi   20
    (3.679036, 36.293222),                       # Wegpunkt 21
    (3.701187739784498, 36.25079531379674),     # Ranger Posten 22
    (3.679036, 36.293222),                       # Wegpunkt 23
    (3.93074, 36.22616),                         # Wegpunkt  24
    (3.9173906297464893, 36.20680158609853),     # Camp bei Kobi Fora    25
    (3.93074, 36.22616),                         # Wegpunkt  26
    (3.690039, 36.309492),                       #   27
    (3.688162668075431, 36.33629818668123),     # Petrified Forest   28
    (3.690039, 36.309492),                       #  29
    (3.12586, 36.81142),     # 30
    (3.1490, 36.8587),       # 31
    (3.17881, 36.90289),     # 32
    (3.17544, 36.93658),     # 33
    (3.3125377697506857, 37.07723432108689),    # Wildcamp bei North Horr 34
    (3.266417, 37.133934),  # 35
    (3.205248, 37.344250),  # 36
    (2.9586, 37.3739),      # 37
    (2.91935, 37.57131),    # 38
    (2.923574094832799, 37.63466574131178),     # 39
    (2.3279721374317464, 37.98651370932302),    # 40 Masarbit Hotel
    (1.5961584951264394, 37.80389078404604),    # 41 Laisamis
    (1.3818154317753402, 37.725449664141664),   # 42 letztes Wildcampen
    (-0.11302877532539925, 37.04322554524487),  # 43 Bantu Camp
    (-0.4081610436967304, 36.93759013252511),   # 44 Café
    (-0.15530576870289262, 37.01234144707271),  # Naro Moru Lodge 45
    (-1.2803161291507223, 36.81276597718425),  # Nairobi    46
]

offroad_abschnitte = {17, 18, 21, 22, 24, 25, 27, 28, 30, 31, 32, 35, 36, 37, 38}
straßen_abschnitte = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 15, 16, 19, 20, 23, 26,
                      29, 33, 34, 39, 40, 41, 42, 43, 44, 45}
wander_abschnitte = {12}

# Kategorien der einzelnen Wegpunkte
# Jeder Punkt gehört jetzt direkt zu genau einem Layer
punkt_typen = {
    0: "hotel",        # Nairobi
    1: "hotel",        # Universität
    40: "grand_hotel", # Masarbit Hotel
    45: "lodge",       # Naro Moru Lodge

    4: "wildcamp",
    5: "wildcamp",
    6: "wildcamp",
    12: "wildcamp",
    13: "wildcamp",
    16: "wildcamp",
    18: "wildcamp",
    25: "wildcamp",
    28: "wildcamp",
    34: "wildcamp",
    42: "wildcamp",
    43: "wildcamp"
}

# Alte Ergebnisse entfernen
for name in [
    "Kenia - Straßenroute",
    "Kenia - Offroad",
    "Kenia - Wandern",
    "Kenia - Wildcamp",
    "Kenia - Hotels",
    "Kenia - Lodges",
    "Kenia - Grand Hotels",
    "Kenia - Stops",
    "Äquator"
]:
    for layer in project.mapLayersByName(name):
        project.removeMapLayer(layer.id())

# ==========================================
# Punkt-Layer: ein eigener Layer pro Kategorie
# ==========================================

punkt_ebenen = {}   # typ -> layer

for name, typ, datei in punkt_ebenen_def:
    layer = QgsVectorLayer("Point?crs=EPSG:4326", name, "memory")
    layer.dataProvider().addAttributes([
        QgsField("typ", QVariant.String),
        QgsField("beschreibung", QVariant.String),
        QgsField("bild1", QVariant.String),
        QgsField("bild2", QVariant.String),
        QgsField("bild3", QVariant.String),
        QgsField("bild4", QVariant.String)
    ])
    layer.updateFields()
    punkt_ebenen[typ] = layer

# Punkte in die passenden Layer schreiben
for i, (lat, lon) in enumerate(punkte):
    typ = punkt_typen.get(i, None)
    if typ is None or typ not in punkt_ebenen:
        continue   # reine Wegpunkte ohne Icon überspringen

    layer = punkt_ebenen[typ]
    f = QgsFeature(layer.fields())
    f.setGeometry(
        QgsGeometry.fromPointXY(QgsPointXY(lon, lat))
    )
    f.setAttribute("typ", typ)
    layer.dataProvider().addFeature(f)

for layer in punkt_ebenen.values():
    layer.updateExtents()

# ==========================================
# Linien-Ebenen erstellen
# ==========================================

strassen = QgsVectorLayer(
    "LineString?crs=EPSG:4326",
    "Kenia - Straßenroute",
    "memory"
)

offroad = QgsVectorLayer(
    "LineString?crs=EPSG:4326",
    "Kenia - Offroad",
    "memory"
)

wandern = QgsVectorLayer(
    "LineString?crs=EPSG:4326",
    "Kenia - Wandern",
    "memory"
)

# ==========================================
# Jeden Abschnitt einzeln bearbeiten
# ==========================================
for i in range(len(punkte) - 1):
    lat1, lon1 = punkte[i]
    lat2, lon2 = punkte[i + 1]

    # Offroad-Abschnitt: direkte Verbindung
    if i in offroad_abschnitte:
        geom = QgsGeometry.fromPolylineXY([
            QgsPointXY(lon1, lat1),
            QgsPointXY(lon2, lat2)
        ])

        f = QgsFeature()
        f.setGeometry(geom)
        offroad.dataProvider().addFeature(f)

        print(f"Abschnitt {i + 1}: direkte Offroad-Linie")

    if i in wander_abschnitte:
        geom = QgsGeometry.fromPolylineXY([
            QgsPointXY(lon1, lat1),
            QgsPointXY(lon2, lat2)
        ])

        f = QgsFeature()
        f.setGeometry(geom)
        wandern.dataProvider().addFeature(f)

        print(f"Abschnitt {i + 1}: Wanderstrecke")

    if i in straßen_abschnitte:
        # OSRM erwartet Längengrad, Breitengrad
        url = (
            "https://router.project-osrm.org/route/v1/driving/"
            f"{lon1},{lat1};{lon2},{lat2}"
            "?overview=full&geometries=geojson"
        )

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "QGIS-Kenia-Route/1.0"}
            )

            with urllib.request.urlopen(req, timeout=60) as response:
                data = json.loads(response.read().decode("utf-8"))

            if data.get("code") != "Ok":
                raise Exception(data.get("message", "Keine Route"))

            coords = data["routes"][0]["geometry"]["coordinates"]

            geom = QgsGeometry.fromPolylineXY([
                QgsPointXY(lon, lat)
                for lon, lat in coords
            ])

            f = QgsFeature()
            f.setGeometry(geom)
            strassen.dataProvider().addFeature(f)

            print(f"Abschnitt {i + 1}: Straßenroute berechnet")

        except Exception as e:
            # Bei einem Fehler bleibt der Abschnitt sichtbar.
            # Diese direkte Linie ist KEINE berechnete Straßenroute.
            geom = QgsGeometry.fromPolylineXY([
                QgsPointXY(lon1, lat1),
                QgsPointXY(lon2, lat2)
            ])

            f = QgsFeature()
            f.setGeometry(geom)
            offroad.dataProvider().addFeature(f)

            print(
                f"Abschnitt {i + 1}: keine Straßenroute "
                f"gefunden; direkte Linie eingezeichnet. {e}"
            )

# ==========================================
# Darstellung
# ==========================================

strassen.setRenderer(QgsSingleSymbolRenderer(
    QgsLineSymbol.createSimple({
        "line_color": "230,30,30,255",
        "line_width": "1.2"
    })
))

offroad.setRenderer(QgsSingleSymbolRenderer(
    QgsLineSymbol.createSimple({
        "line_color": "230,30,30,255",
        "line_width": "1.2",
    })
))

# Wanderstrecken: blau und gestrichelt
wandern.setRenderer(QgsSingleSymbolRenderer(
    QgsLineSymbol.createSimple({
        "line_color": "40,110,210,220",
        "line_width": "0.9",
        "line_style": "dash"
    })
))

# ==========================================
# Symbole pro Layer
# ==========================================

def symbol_falls_vorhanden(datei, breite=8, hoehe=8):
    """Erzeugt ein Bild-Symbol oder ein Ersatzsymbol, wenn die Datei fehlt."""
    pfad = os.path.join(icon_ordner, datei)

    if os.path.exists(pfad):
        symbol = QgsMarkerSymbol()
        raster_symbol = QgsRasterMarkerSymbolLayer(pfad, breite, hoehe)
        raster_symbol.setAngle(0)
        symbol.changeSymbolLayer(0, raster_symbol)
        return symbol

    print("Bild nicht gefunden:", pfad)
    return QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": "255,190,0,255",
        "outline_color": "40,40,40,255",
        "size": "3"
    })

# Jeder Punkt-Layer bekommt sein eigenes Icon
for name, typ, datei in punkt_ebenen_def:
    punkt_ebenen[typ].setRenderer(
        QgsSingleSymbolRenderer(symbol_falls_vorhanden(datei))
    )

# ==========================================
# Äquator als rote Linie einzeichnen
# ==========================================

aequator = QgsVectorLayer(
    "LineString?crs=EPSG:4326",
    "Äquator",
    "memory"
)

provider = aequator.dataProvider()

feature = QgsFeature()

# Linie bei 0° Breite durch Kenia
punkte_aequator = [
    QgsPointXY(33.5, 0),
    QgsPointXY(42.0, 0)
]

feature.setGeometry(
    QgsGeometry.fromPolylineXY(punkte_aequator)
)

provider.addFeature(feature)
aequator.updateExtents()

# Rote Liniengestaltung
aequator.renderer().setSymbol(QgsLineSymbol.createSimple({
    "line_color": "190,65,65,170",
    "line_width": "0.45",
    "line_style": "solid"
}))

# Beschriftung
label_settings = QgsPalLayerSettings()
label_settings.fieldName = "'Äquator'"
label_settings.isExpression = True

text_format = QgsTextFormat()
text_format.setFont(QFont("Arial", 9))
text_format.setSize(9)
text_format.setColor(QColor(160, 55, 55))

label_settings.setFormat(text_format)

# Beschriftung leicht oberhalb der Linie
label_settings.placement = Qgis.LabelPlacement.Line

aequator.setLabeling(QgsVectorLayerSimpleLabeling(label_settings))
aequator.setLabelsEnabled(True)

# ==========================================
# Layer zum Projekt hinzufügen
# ==========================================

QgsProject.instance().addMapLayer(aequator)

project.addMapLayer(strassen)
project.addMapLayer(offroad)
project.addMapLayer(wandern)

for layer in punkt_ebenen.values():
    project.addMapLayer(layer)

# Auf die Route zoomen
iface.mapCanvas().setExtent(strassen.extent())
iface.mapCanvas().refresh()

print("Fertig: separate Layer für Hotels, Lodges und Grand Hotels.")