"""Step 2. Map deposited terms to ontology terms.

Species, sample source and disease are searched live in OLS4. A term is accepted only when the
deposited text equals the label or an exact synonym of one term; otherwise the text is kept unmapped.
Technical fields use a fixed vocabulary (CHMO and PSI-MS).
"""
import re
import unicodedata
from functools import lru_cache

from .vocabulary import ANALYZER, IONIZATION, POLARITY, SEPARATION, TECHNIQUE
from .web import get_json

OLS = "https://www.ebi.ac.uk/ols4/api"
ONTOLOGIES = {  # in order of preference
    "species": ["NCBITAXON"],
    "sample_source": ["UBERON", "BTO", "CL", "CLO", "ENVO", "FOODON", "PO", "OBI", "EFO", "NCIT"],
    "disease": ["MONDO", "DOID", "EFO", "NCIT"],
    "descriptors": ["MONDO", "DOID"],  # free study keywords: disease ontologies only
}
NOT_A_TERM = {"", "-", "other", "unknown", "unspecified", "none", "null", "na", "n/a", "not applicable",
              "blank", "qc", "quality control", "pooled qc", "standard", "reference standard", "reference standards", "solvent",
              "mixture", "matrix", "synthetic", "pooled sample", "exometabolome", "control", "healthy"}


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", str(text)).casefold().replace("’", "'").split())


def namespace(iri):
    if "Thesaurus.owl#" in iri:
        return "NCIT"
    return iri.rsplit("/", 1)[-1].split("_", 1)[0].upper()


def _exact_synonyms(ontology, iri):
    payload = get_json(f"{OLS}/ontologies/{ontology}/terms", iri=iri)
    for term in payload.get("_embedded", {}).get("terms", []):
        if term.get("iri") == iri:
            return {norm(s.get("name", "")) for s in term.get("obo_synonym") or []
                    if s.get("scope") in ("EXACT", "hasExactSynonym")}
    return set()


@lru_cache(maxsize=None)
def search(node, text):
    """Best exact OLS4 match as {iri, label, ontology, match}, or None. Ties are not resolved."""
    allowed = ONTOLOGIES[node]
    if norm(text) in NOT_A_TERM:
        return None
    if node in ("disease", "descriptors") and len(re.sub(r"[^a-zA-Z]", "", text)) <= 4:
        return None  # short acronyms are ambiguous
    docs = get_json(f"{OLS}/search", q=text, ontology=",".join(o.lower() for o in allowed), rows=30,
                    queryFields="label,synonym", exact="true")["response"]["docs"]
    found = []
    for doc in docs:
        prefix = namespace(doc["iri"])
        if prefix not in allowed or doc.get("is_obsolete"):
            continue
        by_label = norm(doc.get("label", "")) == norm(text)
        if not by_label:
            if node == "species":
                if norm(text) not in {norm(s) for s in doc.get("synonym", [])}:
                    continue
            elif norm(text) not in _exact_synonyms(doc["ontology_name"], doc["iri"]):
                continue
        found.append((not by_label, allowed.index(prefix), doc["iri"], doc["label"], prefix))
    if not found:
        return None
    best = min(found)
    if len({f[2] for f in found if f[:2] == best[:2]}) > 1:
        return None
    return {"iri": best[2], "label": best[3], "ontology": best[4],
            "match": "exact_synonym" if best[0] else "exact_label"}


def biological(node, deposited):
    """Deposited values may list several terms ("Blood; Urine"): use the whole value, then its parts."""
    results = []
    for value in deposited:
        whole = search(node, value)
        parts = [value] if whole else [p.strip() for p in re.split(r"[;|,]|\s+and\s+", value) if p.strip()]
        for part in parts:
            hit = search(node, part)
            if not hit and node == "sample_source" and re.search(r"[\s-]cells$", part, re.I):
                hit = search(node, re.sub(r"[\s-]cells$", " cell", part, flags=re.I))
            results.append({"deposited": part, **(hit or {"iri": None, "label": None, "ontology": None,
                                                          "match": "unmapped"})})
    return results


# ---------------------------------------------------------------- technical fields
def _first(vocabulary, text):
    for pattern, label, iri in vocabulary:
        if re.search(pattern, text):
            return {"label": label, "iri": iri}
    return None


def technical(assay):
    """Technique, separation, polarity, ionization and mass analyzer of one assay."""
    low = {k: " ".join(str(v).lower().replace("_", " ").split()) for k, v in assay.items()}
    text = " ".join(v for k, v in low.items() if k != "id")
    if low["type"] == "nmr" or low["nmr"]:
        return {"analytical_technique": [TECHNIQUE["NMR"]]}

    separation = (_first(SEPARATION, low["separation"]) or _first(SEPARATION, low["summary"])
                  or _first(SEPARATION, low["system"]))
    ionization = [m for m in (_first(IONIZATION, p) for p in low["ionization"].split(" | ")) if m]
    analyzer = _first(ANALYZER, low["analyzer"]) or _first(ANALYZER, low["instrument"])
    polarity = [m for m in (_first(POLARITY, p) for p in re.split(r" \| |[,/;]", low["polarity"])) if m]

    result = {"analytical_technique": [TECHNIQUE[_technique(text, separation, ionization)]]}
    for name, value in (("separation_method", [separation]), ("ion_polarity", polarity),
                        ("ionization_source", ionization), ("mass_analyzer_type", [analyzer])):
        value = [v for v in value if v]
        if value:
            result[name] = list({v["iri"]: v for v in value}.values())
    return result


def _technique(text, separation, ionization):
    for name, pattern in (
        ("MS-Imaging", r"\bimaging\b"),
        ("GCxGC-MS", r"gc ?x ?gc"),
        ("LC-FLD", r"fluorescen|\blc[- ]?fl[dr]\b"),
        ("LC-DAD", r"\blc[- ]?dad\b"),
        ("GC-FID", r"flame.?ion|\bfid\b"),
        ("PSI-MS", r"paper\s*spray|\bpsi\b"),
        ("DESI-MS", r"\bdesi\b|desorption electrospray"),
        ("MALDI-MS", r"\bmaldi\b|matrix.assisted laser"),
        ("APCI-MS", r"\bapci\b|atmospheric pressure chemical"),
        ("ICP-MS", r"\bicp\b|inductively coupled plasma"),
    ):
        if re.search(pattern, text):
            return name
    label = separation["label"] if separation else ""
    electron = any(i["label"] == "electron ionization" for i in ionization)
    if label == "gas chromatography" or electron:
        return "GC-MS"
    if label == "capillary electrophoresis":
        return "CE-MS"
    if label == "supercritical-fluid chromatography":
        return "SFC-MS"
    if label == "flow-injection analysis":
        return "FIA-MS"
    if label == "infusion" or re.search(r"direct\s*(infusion|injection)|\bdi[- ]?ms\b", text):
        return "DI-MS"
    return "LC-MS" if "chromatography" in label else "MS"
