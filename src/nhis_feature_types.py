# Feature types for the IPUMS NHIS 2024 variables, based on the value codes in
# the SDA codebook (sda.nhis.ipums.org/sdaweb/docs/ih2024).
# Before you use any of these, set the special codes to NaN: 0 = NIU on most
# variables, plus 7/8/9 (or 97/98/99, 996-999) for refused / not ascertained / don't know.

continuous = [
    'AGE', 'HEIGHT', 'WEIGHT',
    'MOD10FNO', 'VIG10FNO', 'STRONGFNO',      # number of units (pair with the *FTP period)
    'MOD10FWK', 'VIG10FWK', 'STRONGFWK',      # times per week; 93-99 are special codes
    'HRSLEEP',                                # hours 1-24; 97-99 are missing codes
    'INJSIGNUM', 'CANCERNO',                  # counts
]

ordinal = [
    # top-coded / binned counts
    'NUMADULTS', 'FAMKIDNO', 'WRKADLTNO', 'ERYRNO',
    # socioeconomic / place
    'URBRRL', 'EDUC', 'POVERTY', 'HOUYRSLIV',
    # health status and care
    'HEALTH', 'BMICAT', 'DVINT', 'WORMEDBILL',
    # smell / taste
    'SMELLDIFF', 'TASTEDIFF', 'SMELLPAST', 'TASTECHG', 'TASTEID',
    # physical activity and walkability
    'PA18AER', 'WLKNEARHMF', 'WLKLSBDWTHF',
    # sleep and fatigue
    'SLEEPRESTFRQ', 'SLEEPFALLFRQ', 'SLEEPSTAYFRQ', 'TIREFREQ3MO',
    # functioning / disability
    'DSOCIALP', 'LAMTWRK', 'LAWASHDRESDIF', 'LAMEMCONDIF', 'LACOMDIFEGO',
    'LAWALKCLIMDIF', 'WALKDIF1BL1', 'LARA2LITRDIF', 'LAHANDDIF', 'DISERRANDP',
    'HRPROBAMT', 'VDIFAMOUNT',
    # mental health and wellbeing
    'AEFFORT', 'AHOPELESS', 'ANERVOUS', 'ARESTLESS', 'ASAD', 'AWORTHLESS',
    'WORFREQ', 'DEPFREQ', 'EMOSUPPORT', 'SATISFIED',
]

categorical = [
    # household / demographics
    'REGION', 'MLTFAMFLAG', 'OVER65FLG', 'TELEPHONE', 'SEX', 'SEXORIEN',
    'MARSTCUR', 'MARSTLEG', 'ISPARENT', 'HISPETH', 'HISPRACE', 'HISPYN',
    'CITIZEN', 'INTERVLANG', 'LANGHOMEOT', 'ARMFEV', 'SCHOOLNOW', 'EMPSTAT',
    'GOTINT', 'GOTWAGE', 'GOTSTAMPFAM', 'OWNERSHIP', 'HOUSCOSTS1Y',
    # care access and insurance
    'WORKVOLMED', 'HOSPNGHT', 'USUALPL', 'DELAYCOST', 'DELAYTRANS',
    'YBARCARE', 'YBARMEDS', 'YBARMENTAL', 'HIPROBPAYR', 'HINOTCOVE',
    'SDENTALE', 'SSDRUGS', 'SSVISION', 'PREMEDYR', 'DENPDRYM', 'MDEXUPADV',
    'VACFLU12M', 'SHOTPNUEV', 'SHOTHEPAEV',
    # conditions (ever told / past 12 months)
    'ANGIPECEV', 'ARTHGLUPEV', 'ASTHMAEV', 'CANCEREV', 'CHEARTDIEV',
    'CHRFATIGEV', 'CHOLHIGHEV', 'FLUCOLDM', 'CROHNSEV', 'ULCOLEV',
    'DEMENTIAEV', 'DEPRESSEV', 'DIABETICEV', 'FALLERGYR', 'HEARTATTEV',
    'HEPATEV', 'HYPERTENEV', 'KIDNEYWKYR', 'LIVERCHRON', 'CURRESPALG',
    'SALLERGYR', 'SMELLODOR', 'STROKEV', 'TASTEUNWANT', 'COPDEV', 'PSOREV',
    'DIAPRE', 'INJANY', 'INJREPANY', 'TBICONHEADYR', 'IMSPMED12M', 'IMSPCHC',
    # substance use
    'ALCDRINKEV', 'ALCSTAT1', 'SMOKESTATUS2', 'ECIGSTATUS', 'CIGAREV',
    # activity time period units and guideline combos
    'MOD10FTP', 'VIG10FTP', 'STRONGFTP', 'PA18AERSTR',
    # walkability yes/no
    'WLKTRAIL', 'WLKSTORE', 'WLKBUSSTOP', 'WLKOTHPL', 'WLKRLXPL', 'WLKANIMAL',
    # other
    'TRAVLDC95', 'DISABWGSS', 'LAWALKCLIMPERQ', 'USESIGNLANG', 'HRAUSES',
    'GLASSLENS', 'PDISTRESSK6', 'ANXIETYEV', 'WORRX', 'DEPRX', 'SAWMENT',
    'VOLWORKYR', 'CIVMTG', 'CIVVOTE', 'PCACS', 'VIRAPP12M', 'CVDSHT', 'CVDEVER',
]

# Ordinals whose codes are NOT in natural order; remap before using them as numbers.
ordinal_recode = {
    'SMELLPAST': {2: 0, 3: 1, 1: 2},   # Worse < No change < Better
    'TASTECHG':  {2: 0, 3: 1, 1: 2},
    'TASTEID':   {2: 0, 3: 1, 1: 2},
    'DVINT':     {200: 0, 302: 1, 304: 2, 309: 3, 401: 4, 402: 5, 100: 6},  # "Never" is code 100 but belongs last
}

feature_type = {**{v: 'continuous' for v in continuous},
                **{v: 'ordinal' for v in ordinal},
                **{v: 'categorical' for v in categorical}}