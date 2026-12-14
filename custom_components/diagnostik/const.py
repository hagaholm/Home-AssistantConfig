"""Konstanter för diagnostik."""

DOMAIN = "diagnostik"

ETIKETT_KRITISK = "kritisk"
ETIKETT_IGNORERA = "diagnostik_ignorera"
ETIKETT_MEDVETET_AV = "medvetet_av"
ETIKETT_SASONG = "sasong"
ETIKETT_NATVERKSNOD = "natverksnod"

OMRADEN = (
    "belysning",
    "klimat",
    "ventilation",
    "kameror",
    "natverk",
    "givare",
    "automationer",
    "system",
)

STORAGE_KEY = "diagnostik.liggare"
STORAGE_VERSION = 1

SIGNAL_UPPDATERAD = "diagnostik_uppdaterad"

INTERVALL_SEKUNDER = 300
DEBOUNCE_SEKUNDER = 15
