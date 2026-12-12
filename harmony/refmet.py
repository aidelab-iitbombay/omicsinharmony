"""Step 3. Standardize deposited metabolite names with the public RefMet name service."""
import csv
import io
import re

from .web import request

REFMET = "https://www.metabolomicsworkbench.org/databases/refmet/name_to_refmet_new_minID.php"
FIELDS = {"refmet_id": "RefMet_ID", "refmet_name": "Standardized name", "formula": "Formula",
          "super_class": "Super class", "main_class": "Main class", "sub_class": "Sub class",
          "inchi_key": "INCHI_KEY"}
# Feature codes (m/z, retention time, numbers, "met_neg_1", "Unknown 12") are not compound names.
FEATURE = re.compile(r"[\d.\s_@/:;|-]+|\d+\.\d+[_@/]\d+.*|"
                     r"(m/?z|rt|x|met|feature|feat|unknown|unk|peak|compound|metabolite|bin|ft|id)"
                     r"([\s_.:#@/-]|neg|pos|min|m/z|rt|\d)+", re.I)


def is_feature_code(name):
    return bool(FEATURE.fullmatch(name.strip()))


def standardize(names, batch=1000):
    """One record per deposited name; names without a RefMet entry keep refmet_id = None."""
    clean = {n: " ".join(n.split()) for n in names}
    query = sorted({c for c in clean.values() if not is_feature_code(c)})
    answers = {}
    for start in range(0, len(query), batch):
        text = request("POST", REFMET, data={"metabolite_name": "\n".join(query[start:start + batch])}).content.decode("utf-8", "replace")
        for row in csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE):
            answers[row["Input name"]] = row
    results = []
    for name in names:
        row = answers.get(clean[name], {})
        matched = re.fullmatch(r"RM\d+", (row.get("RefMet_ID") or "").strip())
        results.append({"deposited": name, **{k: ((row.get(c) or "").strip() or None) if matched else None
                                              for k, c in FIELDS.items()}})
    return results
