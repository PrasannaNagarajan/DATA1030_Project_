import re
import xml.etree.ElementTree as ET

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

