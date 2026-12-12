"""Step 1. Read the deposited metadata of one study from its public repository.

Both readers return the same structure:
  species, sample_source, disease : deposited terms (list of str)
  assays                          : one dict of deposited text per analysis / assay
  metabolites                     : deposited metabolite names (list of str)
"""
import csv
import io
import re
from urllib.parse import quote

from .web import get_json, get_text

MW = "https://www.metabolomicsworkbench.org/rest/study/study_id"
ML = "https://ftp.ebi.ac.uk/pub/databases/metabolights/studies/public"


def unique(values):
    return list(dict.fromkeys(v for v in (str(x or "").strip() for x in values) if v))


# ---------------------------------------------------------------- Metabolomics Workbench
def _records(payload):
    """The REST service returns one record as a dict and several as {"1": {...}, "2": {...}}."""
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if not payload:
        return []
    nested = [v for v in payload.values() if isinstance(v, dict)]
    return nested or [payload]


def workbench(study_id):
    def records(endpoint):
        return _records(get_json(f"{MW}/{study_id}/{endpoint}"))

    summary = records("summary")
    if not summary:
        raise ValueError(f"{study_id} was not found in Metabolomics Workbench")
    assays = []
    for row in records("analysis"):
        row = {k.replace(" ", "_"): v or "" for k, v in row.items()}
        assays.append({
            "id": row.get("analysis_id", ""),
            "type": row.get("analysis_type", ""),
            "summary": row.get("analysis_summary", ""),
            "separation": row.get("chromatography_type", ""),
            "column": row.get("column_name", ""),
            "system": row.get("chromatography_system", ""),
            "polarity": row.get("ion_mode", ""),
            "ionization": row.get("ms_type", ""),
            "analyzer": row.get("ms_instrument_type", ""),
            "instrument": row.get("ms_instrument_name", ""),
            "nmr": " ".join(str(row.get(k, "")) for k in ("nmr_instrument_type", "nmr_experiment_type")).strip(),
        })
    return {
        "study_id": study_id,
        "title": summary[0].get("study_title", ""),
        "species": unique(r.get("Latin name") for r in records("species")),
        "sample_source": unique(r.get("Sample source") for r in records("source")),
        "disease": unique(r.get("Disease") for r in records("disease")),
        "assays": assays,
        "metabolites": unique(r.get("metabolite_name") for r in records("metabolites")),
    }


# ---------------------------------------------------------------- MetaboLights (ISA-Tab)
def _table(text):
    rows = list(csv.reader(io.StringIO(text), delimiter="\t"))
    return (rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]) if rows else ([], [])


def _column(header, rows, pattern):
    """Distinct values of every column whose name matches the pattern."""
    hits = [i for i, name in enumerate(header) if re.fullmatch(pattern, name.strip(), re.I)]
    return unique(r[i] for i in hits for r in rows if i < len(r))


def metabolights(study_id):
    def file(name):
        return get_text(f"{ML}/{study_id}/{quote(name)}")

    investigation = {}
    for row in csv.reader(io.StringIO(file("i_Investigation.txt")), delimiter="\t"):
        if row:
            investigation.setdefault(row[0].strip(), unique(row[1:]))

    header, rows = _table(file(investigation["Study File Name"][0]))
    study = {
        "study_id": study_id,
        "title": " ".join(investigation.get("Study Title", [])),
        "species": _column(header, rows, r"Characteristics\[Organism\]"),
        "sample_source": _column(header, rows, r"Characteristics\[Organism part\]"),
        "disease": _column(header, rows, r"(Characteristics|Factor Value)\[[^\]]*(disease|diagnosis)[^\]]*\]"),
        "descriptors": investigation.get("Study Design Type", []),
        "assays": [],
        "metabolites": [],
    }
    result_files = []
    for name in investigation.get("Study Assay File Name", []):
        header, rows = _table(file(name))

        def values(pattern):
            return " | ".join(_column(header, rows, pattern))

        study["assays"].append({
            "id": name,
            "type": "NMR" if re.search(r"nmr", name, re.I) else "MS",
            "summary": re.sub(r"[_]+", " ", name.split(study_id, 1)[-1]),
            "separation": values(r"Parameter Value\[Column type\]"),
            "column": values(r"Parameter Value\[Column model\]"),
            "system": values(r"Parameter Value\[Chromatography Instrument\]"),
            "polarity": values(r"Parameter Value\[Scan polarity\]"),
            "ionization": values(r"Parameter Value\[Ion source\]"),
            "analyzer": values(r"Parameter Value\[Mass analyzer\]"),
            "instrument": values(r"Parameter Value\[Instrument\]"),
            "nmr": values(r"Parameter Value\[Pulse sequence name\]"),
        })
        result_files += _column(header, rows, r"Metabolite Assignment File")
    for name in unique(result_files):
        header, rows = _table(file(name))
        study["metabolites"] += _column(header, rows, r"metabolite_identification")
    study["metabolites"] = unique(study["metabolites"])
    return study


def extract(study_id):
    if re.fullmatch(r"ST\d{6}", study_id):
        return workbench(study_id)
    if re.fullmatch(r"MTBLS\d+", study_id):
        return metabolights(study_id)
    raise ValueError(f"Not a Metabolomics Workbench or MetaboLights study ID: {study_id}")
