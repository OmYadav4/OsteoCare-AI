"""Server-side validation. The browser checks too, but only this code is trusted."""
import math
import re
import unicodedata
from datetime import datetime, timezone

from .errors import ApiError

SEX = ('Female', 'Male', 'Other')
KNEE = ('', 'Left', 'Right', 'Both', 'Not sure')
DURATION = ('', 'Less than 1 month', '1 to 6 months', '6 to 12 months', '1 to 5 years', 'More than 5 years')
SYMPTOMS = ('Knee pain', 'Morning stiffness', 'Swelling', 'Clicking or grinding', 'Knee gives way',
            'Pain on stairs', 'Pain standing up from a chair',
            'Pain during walking or activity', 'Morning stiffness over 30 minutes')
HISTORY = ('Previous knee injury', 'Previous knee surgery', 'Family history of arthritis', 'Diabetes',
           'Physically demanding work')
SOURCES = ('simulated', 'esp32')
LEVELS = ('low', 'mod', 'high')
FEATURE_BOUNDS = {            # key: (min, max, required)
    'rom': (0, 360, True), 'peak': (0, 360, True), 'cadence': (0, 400, True),
    'symmetry': (0, 1000, True), 'strideCV': (0, 1000, False), 'duration': (0, 86400, True),
}
PHONE_CHARS = re.compile(r'^[\d\s+()\-]+$')
LEGACY_ID = re.compile(r'^OC-(\d{1,6})$')


def _number(v):
    """float(v) for real numbers or numeric strings; ValueError for anything else (bool, NaN, inf, None...)."""
    if isinstance(v, bool):
        raise ValueError
    if isinstance(v, (int, float)):
        x = float(v)
    elif isinstance(v, str) and '_' not in v:
        x = float(v.strip())
    else:
        raise ValueError
    if not math.isfinite(x):
        raise ValueError
    return x


def _blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def _text(v, maxlen):
    return v.strip() if isinstance(v, str) and len(v.strip()) <= maxlen else None


def _choices(v, allowed):
    """List of allowed strings (duplicates removed, order kept) or None if invalid."""
    if v is None:
        return []
    if not isinstance(v, list):
        return None
    out = []
    for x in v:
        if not isinstance(x, str) or x not in allowed:
            return None
        if x not in out:
            out.append(x)
    return out


def _fail(errors):
    raise ApiError(422, 'Some fields are not valid.', errors)


def iso_utc(v):
    """Normalise an ISO-8601 string to UTC 'YYYY-MM-DDTHH:MM:SS.mmmZ'. Raises ValueError if not a date."""
    if not isinstance(v, str):
        raise ValueError
    s = v.strip()
    if s.endswith(('Z', 'z')):
        s = s[:-1] + '+00:00'
    dt = datetime.fromisoformat(s)
    dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    return dt.strftime('%Y-%m-%dT%H:%M:%S.') + f'{dt.microsecond // 1000:03d}Z'


def now_iso():
    return iso_utc(datetime.now(timezone.utc).isoformat())


# ---------------------------------------------------------------- patients
def clean_patient(data, *, require_consent=True, with_consent=True, lenient=False):
    """Returns the fields to store. lenient=True (legacy import) drops bad optional fields instead of failing."""
    if not isinstance(data, dict):
        raise ApiError(400, 'Expected a JSON object.')
    e, out = {}, {}

    name = data.get('name')
    n = ' '.join(name.split()) if isinstance(name, str) else ''
    if len(n) < 2 or len(n) > 80 or any(unicodedata.category(c) == 'Cc' for c in n):
        e['name'] = 'Name must be 2 to 80 characters.'
    out['name'] = n

    try:
        a = _number(data.get('age'))
        if a != int(a) or not 1 <= a <= 120:
            raise ValueError
        out['age'] = int(a)
    except ValueError:
        e['age'] = 'Age must be a whole number from 1 to 120.'

    sex = data.get('sex')
    if sex in SEX:
        out['sex'] = sex
    elif lenient:
        out['sex'] = 'Other'
    else:
        e['sex'] = 'Choose Female, Male or Other.'

    def optional(key, label, lo, hi, store_key, as_int=False):
        v = data.get(key)
        if _blank(v):
            out[store_key] = None
            return
        try:
            x = _number(v)
            if not lo <= x <= hi or (as_int and x != int(x)):
                raise ValueError
            out[store_key] = int(x) if as_int else x
        except ValueError:
            if lenient:
                out[store_key] = None
            else:
                e[key] = f'{label} must be between {lo} and {hi}' + (' (whole number).' if as_int else '.')

    optional('h', 'Height (cm)', 50, 260, 'height')
    optional('w', 'Weight (kg)', 10, 300, 'weight')
    optional('pain', 'Pain', 0, 10, 'pain', as_int=True)

    phone = data.get('phone')
    if _blank(phone):
        out['phone'] = ''
    else:
        p = phone.strip() if isinstance(phone, str) else ''
        digits = re.sub(r'\D', '', p)
        if p and len(p) <= 20 and PHONE_CHARS.match(p) and 7 <= len(digits) <= 15:
            out['phone'] = p
        elif lenient:
            out['phone'] = ''
        else:
            e['phone'] = 'Enter a valid phone number (7 to 15 digits) or leave it empty.'

    for key, allowed, label in (('knee', KNEE, 'Affected knee'), ('duration', DURATION, 'Duration')):
        v = data.get(key)
        v = '' if v is None else v
        if v in allowed:
            out[key] = v
        elif lenient:
            out[key] = ''
        else:
            e[key] = f'{label} is not a valid option.'

    for key, allowed in (('symptoms', SYMPTOMS), ('history', HISTORY)):
        v = data.get(key)
        if lenient and isinstance(v, list):
            v = [x for x in v if x in allowed]
        c = _choices(v, allowed)
        if c is None:
            e[key] = f'{key.capitalize()} contains an unknown option.'
        out[key] = c if c is not None else []

    notes = data.get('notes')
    notes = '' if notes is None else notes
    if lenient and isinstance(notes, str):
        notes = notes.strip()[:300]
    t = _text(notes, 300)
    if t is None:
        e['notes'] = 'Notes must be text of at most 300 characters.'
    out['notes'] = t or ''

    if with_consent:
        if data.get('consent') is True:
            out['consent'] = True
        elif require_consent:
            e['consent'] = 'Consent is required to register a patient.'
        else:
            out['consent'] = False

    if e:
        _fail(e)
    return out


# -------------------------------------------------------------- screenings
def clean_screening(data, *, with_date=False):
    if not isinstance(data, dict):
        raise ApiError(400, 'Expected a JSON object.')
    e, out = {}, {}
    if data.get('source') in SOURCES:
        out['source'] = data['source']
    else:
        e['source'] = 'Source must be "simulated" or "esp32".'
    if data.get('level') in LEVELS:
        out['level'] = data['level']
    else:
        e['level'] = 'Level must be low, mod or high.'
    label = _text(data.get('label'), 60)
    if not label:
        e['label'] = 'Label is required (up to 60 characters).'
    out['label'] = label or ''
    rec = data.get('rec', '')
    rec = _text(rec, 600) if rec is not None else ''
    if rec is None:
        e['rec'] = 'Recommendation must be text of at most 600 characters.'
    out['rec'] = rec or ''

    flags = data.get('flags', [])
    if (isinstance(flags, list) and len(flags) <= 10
            and all(isinstance(x, str) and 0 < len(x.strip()) <= 120 for x in flags)):
        out['flags'] = [x.strip() for x in flags]
    else:
        e['flags'] = 'Flags must be a list of up to 10 short texts.'

    f = data.get('f')
    feats = {}
    if not isinstance(f, dict):
        e['f'] = 'Measurements are required.'
    else:
        bad = [k for k in f if k not in FEATURE_BOUNDS]
        if bad:
            e['f'] = 'Unknown measurement: ' + ', '.join(sorted(map(str, bad)))
        for k, (lo, hi, required) in FEATURE_BOUNDS.items():
            v = f.get(k)
            if v is None and not required:
                feats[k] = None
                continue
            try:
                x = _number(v) if v is not None else None
                if x is None or not lo <= x <= hi:
                    raise ValueError
                feats[k] = x
            except ValueError:
                e.setdefault('f', f'Measurement "{k}" must be a number from {lo} to {hi}.')
    out['features'] = feats

    if with_date:
        try:
            out['date'] = iso_utc(data.get('date'))
        except (ValueError, TypeError):
            e['date'] = 'Date is not valid.'
    if e:
        _fail(e)
    return out


# ------------------------------------------------------------ live packets
def clean_packet(obj):
    """A sensor packet as the monitor page expects it, or None. Bad packets are dropped, never repaired."""
    if not isinstance(obj, dict):
        return None
    try:
        angle = _number(obj.get('angle'))
        acc, gyro, fsr = obj.get('acc'), obj.get('gyro'), obj.get('fsr')
        if not (isinstance(acc, list) and len(acc) == 3 and isinstance(gyro, list) and len(gyro) == 3
                and isinstance(fsr, list) and len(fsr) >= 6):
            return None
        acc = [_number(x) for x in acc]
        gyro = [_number(x) for x in gyro]
        fsr = [_number(x) for x in fsr[:6]]
    except ValueError:
        return None
    if not -30 <= angle <= 200 or any(abs(x) > 32 for x in acc) or any(abs(x) > 4000 for x in gyro) \
            or any(not 0 <= x <= 100 for x in fsr):
        return None
    return {'angle': angle, 'acc': acc, 'gyro': gyro, 'fsr': fsr}
