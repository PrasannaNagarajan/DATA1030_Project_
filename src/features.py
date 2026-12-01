import re
import xml.etree.ElementTree as ET

import pandas as pd

from target import make_binary_target, TARGET

# see niu_features.ipynb (section 6) for how we got here

technical_cols = ['YEAR', 'SERIAL', 'QUARTER', 'STRATA', 'PSU', 'NHISHID', 'INTERVWQTR',
                  'NONIVIEW', 'PHONEPREF', 'OTHERPRESA', 'OTHERPRESC', 'PERNUM', 'NHISPID',
                  'HHX', 'SAMPWEIGHT', 'INTERVWMO', 'ASTATFLG', 'CSTATFLG', 'ASTATQCFLAG',
                  'CSTATQCFLAG', 'INSTATUS', 'RELATIVERESPC', 'FLG65']

# FS* questions are what the food security score is made from -> leak the target
leaky_cols = ['FSRAWSCORE', 'FSSTAT', 'FSATELESS', 'FSBALANC', 'FSHUNGRY', 'FSNOTEAT',
              'FSNOTEATNO', 'FSNOTLAST', 'FSRUNOUT', 'FSSKIP', 'FSSKIPNO', 'FSWEIGHT']

# these have niu-looking codes (0 / 96) that arent in the codebook
undocumented_cols = ['OCC', 'INJSIGMISWRK', 'INJSIGMISSCH', 'INJREPSGMSWK']

UNKNOWN_CUTOFF = 1  # max % unknown codes allowed per feature

ns = {'ddi': 'ddi:codebook:2_5'}
unknown_words = r'unknown|refused|not ascertained|don.t know|not calculable'


def get_codes(xml_path):
    # returns {variable: [codes]} for niu codes and unknown codes
    root = ET.parse(xml_path).getroot()
    niu_codes = {}
    unknown_codes = {}

    for var in root.iter('{ddi:codebook:2_5}var'):
        name = var.get('name')
        niu = []
        unknown = []

        # categorical vars have them as categories
        for cat in var.findall('ddi:catgry', ns):
            label = cat.find('ddi:labl', ns).text
            if label is None:
                continue
            value = float(cat.find('ddi:catValu', ns).text)
            if label.strip() == 'NIU' or 'not in universe' in label.lower():
                niu.append(value)
            elif re.search(unknown_words, label, re.IGNORECASE):
                unknown.append(value)

        # numeric vars have them written in the coding instructions instead
        instr = var.find('ddi:codInstr', ns)
        if instr is not None and instr.text is not None:
            text = instr.text
            niu += [float(c) for c in re.findall(r'(\d+(?:\.\d+)?)\s*[:=]\s*(?:NIU|Not in universe)', text, re.IGNORECASE)]
            niu += [float(c) for c in re.findall(r'NIU\) are coded as (\d+)', text)]
            unknown += [float(c) for c in re.findall(r'(\d+(?:\.\d+)?)\s*[:=]\s*[^\n]*?(?:' + unknown_words + ')', text, re.IGNORECASE)]

        if niu:
            niu_codes[name] = niu
        if unknown:
            unknown_codes[name] = unknown

    return niu_codes, unknown_codes


def select_features(adults, niu_codes, unknown_codes, cutoff = UNKNOWN_CUTOFF):
    drop = technical_cols + leaky_cols + undocumented_cols + ['FSSTATDET']
    feats = [f for f in adults.columns if f not in drop]

    # constant among adults (mostly child only questions)
    feats = [f for f in feats if adults[f].nunique() > 1]

    # no niu at all
    feats = [f for f in feats if adults[f].isin(niu_codes.get(f, [])).sum() == 0]

    # unknowns under the cutoff
    feats = [f for f in feats if adults[f].isin(unknown_codes.get(f, [])).mean() * 100 <= cutoff]
    return feats


def build_feature_matrix(data_path = '../data/nhis_data.parquet',
                         xml_path = '../data/nhis_00006.xml',
                         cutoff = UNKNOWN_CUTOFF):
    df = pd.read_parquet(data_path)
    niu_codes, unknown_codes = get_codes(xml_path)

    adults = df[df['AGE'] >= 18]
    feats = select_features(adults, niu_codes, unknown_codes, cutoff)

    # drop rows that have an unknown in any of the features we kept
    bad = pd.Series(False, index = adults.index)
    for f in feats:
        bad = bad | adults[f].isin(unknown_codes.get(f, []))
    adults = adults[~bad]

    data = make_binary_target(adults[feats + ['FSSTATDET']])

    X = data[feats]
    y = data[TARGET]
    return X, y, feats
