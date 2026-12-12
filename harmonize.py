"""Harmonize one or more public studies, for example:

    python harmonize.py ST001906 MTBLS1866
"""
import argparse
import json

from harmony.extract import extract
from harmony.ontology import biological, technical
from harmony.refmet import standardize


def harmonize(study_id):
    study = extract(study_id)
    disease = biological("disease", study["disease"])
    disease += [d for d in biological("descriptors", study.get("descriptors", [])) if d["iri"]]
    return {
        "study_id": study_id,
        "title": study["title"],
        "species": biological("species", study["species"]),
        "sample_source": biological("sample_source", study["sample_source"]),
        "disease": disease,
        "assays": [{"deposited": a, **technical(a)} for a in study["assays"]],
        "metabolites": standardize(study["metabolites"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("study_id", nargs="+", help="ST000000 (Metabolomics Workbench) or MTBLS0 (MetaboLights)")
    for sid in parser.parse_args().study_id:
        print(json.dumps(harmonize(sid), indent=2, ensure_ascii=False))
