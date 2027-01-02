import re
from urllib.parse import urlparse

MAX_ITEMS = 500
MAX_LEN = 2000
ACC = re.compile(r'([0-9]{10})-?([0-9]{2})-?([0-9]{6})')
DIGITS = re.compile(r'[0-9]{1,10}')
BASE = 'https://www.sec.gov/Archives/edgar/data'


def _norm_cik(value):
    s = str(value).strip()
    if not DIGITS.fullmatch(s) or int(s) == 0:
        return None
    return str(int(s))


def _parse(item):
    """Return (cik, match, error)."""
    s = item.strip()
    if not s:
        return None, None, 'Empty string'
    if len(s) > MAX_LEN:
        return None, None, 'Item is too long'
    cik = None
    if s.lower().startswith(('http://', 'https://')):
        try:
            u = urlparse(s)
            host = (u.hostname or '').lower()
        except ValueError:
            return None, None, 'Unparseable URL'
        if host not in ('sec.gov', 'www.sec.gov'):
            return None, None, 'URL host must be sec.gov'
        parts = [p for p in u.path.split('/') if p]
        if len(parts) < 5 or [p.lower() for p in parts[:3]] != ['archives', 'edgar', 'data']:
            return None, None, 'URL path must look like /Archives/edgar/data/<CIK>/<accession>/...'
        cik = _norm_cik(parts[3])
        if cik is None:
            return None, None, 'CIK in URL is not valid'
        seg = re.sub(r'(-index\.html?|\.txt)$', '', parts[4], flags=re.I)
        m = ACC.fullmatch(seg)
    else:
        m = ACC.fullmatch(s)
    if not m:
        return cik, None, 'Not an 18-digit accession number (expected NNNNNNNNNN-YY-NNNNNN)'
    return cik, m, None


def _empty(item, message):
    return {
        'input': item, 'status': 'invalid_input', 'accessionNumber': None,
        'filerIdPrefix': None, 'year': None, 'sequence': None, 'cik': None,
        'cikPadded': None, 'folderUrl': None, 'indexUrl': None,
        'submissionsApiUrl': None, 'companyFactsUrl': None, 'message': message,
    }


def run(data: dict) -> list[dict]:
    items = data.get('items')
    if not isinstance(items, list) or not items:
        raise ValueError('"items" must be a non-empty list of strings')
    if len(items) > MAX_ITEMS:
        raise ValueError(f'"items" may contain at most {MAX_ITEMS} entries')
    for it in items:
        if not isinstance(it, str):
            raise ValueError('every entry in "items" must be a string')
    default_cik = None
    raw = data.get('cik')
    if raw not in (None, ''):
        if isinstance(raw, bool) or not isinstance(raw, (str, int)):
            raise ValueError('"cik" must be a string of 1 to 10 digits')
        default_cik = _norm_cik(raw)
        if default_cik is None:
            raise ValueError('"cik" must be 1 to 10 digits and not zero')
    rows = []
    for item in items:
        url_cik, m, err = _parse(item)
        if err:
            rows.append(_empty(item, err))
            continue
        prefix, yy, seq = m.group(1), m.group(2), m.group(3)
        acc = f'{prefix}-{yy}-{seq}'
        flat = prefix + yy + seq
        yy_i = int(yy)
        year = 1900 + yy_i if yy_i >= 93 else 2000 + yy_i
        cik = url_cik or default_cik
        row = {
            'input': item, 'status': 'ok', 'accessionNumber': acc,
            'filerIdPrefix': prefix, 'year': year, 'sequence': int(seq),
            'cik': cik, 'cikPadded': None, 'folderUrl': None, 'indexUrl': None,
            'submissionsApiUrl': None, 'companyFactsUrl': None,
            'message': 'Parsed. Provide a CIK to get links.' if cik is None else 'Parsed.',
        }
        if cik is not None:
            padded = cik.zfill(10)
            row['cikPadded'] = padded
            row['folderUrl'] = f'{BASE}/{cik}/{flat}/'
            row['indexUrl'] = f'{BASE}/{cik}/{flat}/{acc}-index.htm'
            row['submissionsApiUrl'] = f'https://data.sec.gov/submissions/CIK{padded}.json'
            row['companyFactsUrl'] = f'https://data.sec.gov/api/xbrl/companyfacts/CIK{padded}.json'
        rows.append(row)
    return rows
