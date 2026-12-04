import re
import xml.etree.ElementTree as ET

import numpy as np

# shared stuff for niu_features.ipynb and feature_matrix.ipynb

technical_cols = ['YEAR', 'SERIAL', 'QUARTER', 'STRATA', 'PSU', 'NHISHID', 'INTERVWQTR',
                  'NONIVIEW', 'PHONEPREF', 'OTHERPRESA', 'OTHERPRESC', 'PERNUM', 'NHISPID',
                  'HHX', 'SAMPWEIGHT', 'INTERVWMO', 'ASTATFLG', 'CSTATFLG', 'ASTATQCFLAG',
                  'CSTATQCFLAG', 'INSTATUS', 'RELATIVERESPC', 'FLG65']

# FS* questions are what the food security score is made from -> leak the target
leaky_cols = ['FSRAWSCORE', 'FSSTAT', 'FSATELESS', 'FSBALANC', 'FSHUNGRY', 'FSNOTEAT',
              'FSNOTEATNO', 'FSNOTLAST', 'FSRUNOUT', 'FSSKIP', 'FSSKIPNO', 'FSWEIGHT']

# these have niu-looking codes (0 / 96) that arent in the codebook
undocumented_cols = ['OCC', 'INJSIGMISWRK', 'INJSIGMISSCH', 'INJREPSGMSWK']

# codebook says continuous but they are really categories
treat_as_discrete = ['FAMSIZECAT']  # 1 / 20 / 30

# codes in continuous features that arent real numbers and arent labelled unknown in the codebook
# (unknown codes get set to NaN separately)
week = {93: np.nan, 94: 0.5, 95: 0, 96: 0}  # 93 extreme value, 94 less than once a week, 95 never, 96 unable to do it
units = {995: np.nan, 996: 0}               # 995 extreme value, 996 unable to do it
continuous_recode = {
    'WEIGHT': {996: np.nan},  # exceptionally low/high weight or sex missing
    'HEIGHT': {96: np.nan},   # exceptionally short/tall
    'MOD10FWK': week, 'VIG10FWK': week, 'STRONGFWK': week,
    'MOD10FNO': units, 'VIG10FNO': units, 'STRONGFNO': units,
    'INJSIGNUM': {97: np.nan, 98: np.nan, 99: np.nan},  # unknown, not written in the codebook
}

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



def get_var_types(xml_path):
    # {variable: 'contin' or 'discrete'} from the codebook
    root = ET.parse(xml_path).getroot()
    return {v.get('name'): v.get('intrvl') for v in root.iter('{ddi:codebook:2_5}var')}


def get_continuous(columns, var_types):
    return [f for f in columns if var_types.get(f) == 'contin' and f not in treat_as_discrete]
