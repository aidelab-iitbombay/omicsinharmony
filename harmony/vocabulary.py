"""Fixed vocabulary for technical fields: (pattern, ontology label, ontology IRI); the first match is used."""
OBO = "http://purl.obolibrary.org/obo/"
TFO = "http://opendata.inrae.fr/PO2/Ontology/TransformON/"


def _t(label, iri):
    return {"label": label, "iri": iri}


TECHNIQUE = {
    "NMR": _t("nuclear magnetic resonance spectroscopy", OBO + "CHMO_0000591"),
    "LC-MS": _t("liquid chromatography-mass spectrometry", OBO + "CHMO_0000524"),
    "GC-MS": _t("gas chromatography-mass spectrometry", OBO + "CHMO_0000497"),
    "GCxGC-MS": _t("2D-GC-MS", TFO + "c_ZS6Stfx2"),
    "CE-MS": _t("capillary electrophoresis-mass spectrometry", OBO + "CHMO_0000702"),
    "SFC-MS": _t("supercritical-fluid chromatography", OBO + "CHMO_0001003"),
    "FIA-MS": _t("flow-injection analysis", OBO + "CHMO_0002891"),
    "DI-MS": _t("direct injection mass spectrometry", TFO + "c_bfzxXDMU"),
    "MS-Imaging": _t("imaging mass spectrometry", OBO + "CHMO_0000053"),
    "MALDI-MS": _t("matrix-assisted laser desorption-ionisation mass spectrometry", OBO + "CHMO_0000519"),
    "DESI-MS": _t("desorption electrospray ionisation mass spectrometry", OBO + "CHMO_0000484"),
    "APCI-MS": _t("atmospheric pressure chemical ionisation mass spectrometry", OBO + "CHMO_0000473"),
    "ICP-MS": _t("inductively coupled plasma mass spectrometry", OBO + "CHMO_0000538"),
    "PSI-MS": _t("paper spray ionization", OBO + "MS_1003235"),
    "LC-FLD": _t("liquid chromatography-fluorescence detection", OBO + "CHMO_0001742"),
    "LC-DAD": _t("liquid chromatography-photodiode array detection", OBO + "CHMO_0001738"),
    "GC-FID": _t("gas chromatography-flame ionisation detection", OBO + "CHMO_0001736"),
    "MS": _t("mass spectrometry", OBO + "CHMO_0000470"),
}
SEPARATION = [
    (r"hilic|hydrophilic", "hydrophilic interaction chromatography", OBO + "CHMO_0002262"),
    (r"revers(ed|e)[- ]?phase|\brp\b|\bc18\b|\bc8\b", "reversed-phase liquid chromatography", OBO + "CHMO_0001050"),
    (r"normal[- ]?phase", "normal-phase liquid chromatography", OBO + "CHMO_0001051"),
    (r"ion[- ]?pair", "ion-pair chromatography", OBO + "CHMO_0002280"),
    (r"ion[- ]?exchange", "ion-exchange chromatography", OBO + "CHMO_0001014"),
    (r"ion chromatograph|^ic$", "ion chromatography", OBO + "CHMO_0002874"),
    (r"supercritical|\bsfc\b", "supercritical-fluid chromatography", OBO + "CHMO_0001003"),
    (r"capillary electrophor|\bce\b", "capillary electrophoresis", OBO + "CHMO_0001024"),
    (r"flow[- ]?(injection|induction)|\bfia\b", "flow-injection analysis", OBO + "CHMO_0002891"),
    (r"direct[- ]?(infusion|injection)|\bdi\b", "infusion", OBO + "MS_1000060"),
    (r"\bgc\b|gas chromat|gcxgc", "gas chromatography", OBO + "CHMO_0001002"),
    (r"\blc\b|u?h?plc|liquid chromat", "liquid chromatography", OBO + "CHMO_0001004"),
]
POLARITY = [
    (r"alternating", "alternating polarity acquisition", OBO + "MS_1002833"),
    (r"pos", "positive polarity acquisition", OBO + "MS_1000077"),
    (r"neg", "negative polarity acquisition", OBO + "MS_1000076"),
]
IONIZATION = [
    (r"nano.?(electrospray|esi)", "nanoelectrospray", OBO + "MS_1000398"),
    (r"\bsesi\b|secondary electrospray", "secondary electrospray ionization", OBO + "MS_1003775"),
    (r"\bdesi\b|desorption electrospray", "desorption electrospray ionization", OBO + "MS_1002011"),
    (r"h?esi\b|electrospray", "electrospray ionization", OBO + "MS_1000073"),
    (r"maldi|matrix.assisted", "matrix-assisted laser desorption ionization", OBO + "MS_1000075"),
    (r"apci|pressure chemical", "atmospheric pressure chemical ionization", OBO + "MS_1000070"),
    (r"^ei\b|electron (ioni|impact)", "electron ionization", OBO + "MS_1000389"),
    (r"^ci$|chemical ioni", "chemical ionization", OBO + "MS_1000071"),
    (r"\bpsi\b|paper\s*spray", "paper spray ionization", OBO + "MS_1003235"),
    (r"\bicp\b|inductively coupled", "inductively coupled plasma", OBO + "MS_1000059"),
    (r"^api$", "atmospheric pressure ionization", OBO + "MS_1000240"),
]
ANALYZER = [
    (r"q.?trap|linear ion trap.*quadrupole|quadrupole.*linear ion trap", "triple quadrupole linear ion trap instrument", OBO + "MS_1003765"),
    (r"orbitrap|q.?exactive|exploris|astral", "orbitrap", OBO + "MS_1000484"),
    (r"it.?tof|ion trap.*time", "ion trap time-of-flight instrument", OBO + "MS_1003764"),
    (r"q.?.?tof|triple ?tof|quadrupole.*time|tims", "quadrupole time-of-flight instrument", OBO + "MS_1003763"),
    (r"triple.?quad|qqq|tandem quad", "triple quadrupole instrument", OBO + "MS_1003762"),
    (r"ft.?icr|cyclotron|ftms", "fourier transform ion cyclotron resonance", OBO + "MS_1000079"),
    (r"tof|time.of.flight", "time-of-flight", OBO + "MS_1000084"),
    (r"linear ion trap", "linear ion trap", OBO + "MS_1000291"),
    (r"ion trap", "ion trap", OBO + "MS_1000264"),
    (r"sector", "magnetic sector", OBO + "MS_1000080"),
    (r"^quadrupole$", "quadrupole", OBO + "MS_1000081"),
    (r"single quad|quadrupole", "quadrupole instrument", OBO + "MS_1003950"),
]
