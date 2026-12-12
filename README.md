# omicsinharmony

Code for the harmonization steps behind [HARMONY](https://omicsinharmony.in): it reads the metadata of a public
metabolomics study, maps the deposited terms to ontologies, and standardizes metabolite names with RefMet.

Everything runs against public web services. The repository contains code only; study metadata, ontology terms and
RefMet records are requested when you run it. No account or API key is needed.

## Run

Python 3.10 or later.

```bash
pip install -r requirements.txt
python harmonize.py ST001906              # a Metabolomics Workbench study
python harmonize.py MTBLS1866             # a MetaboLights study
python harmonize.py ST001906 MTBLS1866    # several studies
```

The result is printed as JSON.

## Steps

| Step | File | What it does | Service |
|---|---|---|---|
| 1. Extract | `harmony/extract.py` | Reads species, sample source, disease, the technical fields of each assay, and the metabolite names | Metabolomics Workbench REST API; MetaboLights public ISA-Tab files |
| 2. Map | `harmony/ontology.py`, `harmony/vocabulary.py` | Maps the deposited terms to ontology terms | EBI Ontology Lookup Service (OLS4) |
| 3. Standardize names | `harmony/refmet.py` | Finds the RefMet name, ID and chemical classes of each metabolite name | RefMet name service |

### Mapping rules

- **Species, sample source, disease.** A term is accepted only if the deposited text equals the label or an exact
  synonym of one ontology term. Labels are preferred over synonyms, then ontologies in the order below. If two terms
  fit equally well, or none fits, the deposited text is kept and reported as `unmapped`.
- **Analytical technique, separation method, ion polarity, ionization source, mass analyzer.** These use a fixed
  vocabulary of CHMO, PSI-MS and TransformON terms, listed in `harmony/vocabulary.py`.
- **Metabolites.** Feature codes such as `123.0456_7.89` or `Unknown 12` are not sent to RefMet. Names without a RefMet
  entry are kept with `refmet_id: null`.

| Field | Ontologies, in order of preference |
|---|---|
| Species | NCBITaxon |
| Sample source | UBERON, BTO, CL, CLO, ENVO, FOODON, PO, OBI, EFO, NCIT |
| Disease | MONDO, DOID, EFO, NCIT (study keywords: MONDO and DOID only) |

## Scope

This code covers the automated steps. The records shown in HARMONY were also reviewed and corrected by curators, so a
term that is `unmapped` here, or mapped to an equivalent term in another ontology, can differ from the HARMONY record.
Those curated decisions are not part of this repository. Results can also change as the public services are updated.
