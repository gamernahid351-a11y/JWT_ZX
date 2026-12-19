"""MEHEDI JWT API — single-file Flask app for Vercel.
#by:@mehedi2only

GET  /mehedi?uid=<uid>&password=<password>
POST /mehedi   (form or JSON: uid, password)
  -> {"account_id": "...", "token": "..."}
"""
import base64
import gzip
import json
import os
import re
import time
import zlib
from datetime import datetime
from urllib.parse import urlencode

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from flask import Flask, jsonify, request

# ===============================================================
#  OB56 CLIENT VALUES
# ===============================================================
CLIENT_VERSION = "1.135.3"
CLIENT_VERSION_CODE = "2019121489"
RELEASE_VERSION = "OB56"
CLIENT_ID = "100067"
UNITY_VERSION = "2018.4.12f1"
UNITY_USER_AGENT = f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
OAUTH_USER_AGENT = "GarenaMSDK/5.5.2P3(SM-A515F;Android 12;en-US;IND;)"
OB56_PROFILE = {'major_login': {'4': 'free fire',
                 '5': 1,
                 '7': '1.135.3',
                 '8': 'Android OS 9 / API-28 (PQ3A.190605.09022056/3793265)',
                 '9': 'Handheld',
                 '10': 'Verizon',
                 '11': 'WIFI',
                 '12': 1280,
                 '13': 720,
                 '14': '240',
                 '15': 'x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 4',
                 '16': 7971,
                 '17': 'Adreno (TM) 750',
                 '18': 'OpenGL ES 3.1 v1',
                 '19': 'Google|b9473bb2-3480-4ddb-90cf-43227df2a497',
                 '20': '103.158.248.123',
                 '21': 'en',
                 '23': '4',
                 '24': 'Handheld',
                 '25': 'Xiaomi 2210132C',
                 '26': 'ME',
                 '30': 1,
                 '41': 'Verizon',
                 '42': 'WIFI',
                 '57': '7428b253defc164018c604a1ebbfebdf',
                 '60': 51606,
                 '61': 48000,
                 '62': 2519,
                 '63': 726,
                 '64': 24030,
                 '65': 28234,
                 '66': 50282,
                 '67': 51606,
                 '73': 2,
                 '74': '/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/lib/arm64',
                 '76': 1,
                 '77': '2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/base.apk',
                 '78': 3,
                 '79': 2,
                 '81': '64',
                 '83': '2019121489',
                 '85': 3,
                 '86': 'OpenGLES2',
                 '87': 4095,
                 '88': 4,
                 '92': 7210,
                 '93': 'android',
                 '94': 'KqsHT60SZJ2vbUIUIKXlL1vAhOPCowY+c96F3FQ1xVV6FLAULrqvG8rcurMU2tygUYH9ae+rcUYyH9rNoJ/pdHo7KP0=',
                 '95': 21111207,
                 '96': '{"cur_rate":null,"support_etc2":false}',
                 '97': 1,
                 '99': '4',
                 '100': '4',
                 '102': {'base64': 'QlAWEgBdXgBKVw9EXgcWDkpuDwIPXQ99XA98C1NdbQ8CYg=='},
                 '104': 43321,
                 '105': 1,
                 '106': 'https://dl.ak.freefiremobile.com/live/ABHotUpdates/|https://core-ak.freefiremobile.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685',
                 '107': '1.108e74e66cea27d2',
                 '108': {'base64': 'R0dSRQEBAQB6AgAAz/iDOlvuWQblSRxjjm+hFKdE4+XhMerIIxCnaIR/uDWKgXSJwZRWJaE0RWjHVOrTb4jyUxO1dJ7sqqo6gfkda/Lvq1euxh9FkmGTPUasCDXxVpBoRdK/Cja8Lcv67NUvOYRR8CepYBA8VpKSlsJ5u0KKL7h31RpFOFPaba4Ipc9xd/+ZC3itz44T5Ow3up1lc/P8uzPyTEVc3wYv7D/5wvkg2+xAvSfxcD2/JYxqM1z8xqHaDqbY8TmMPDDLcWZP2lFbgepXS9Xp0X4PSJOh/Lya0Dl0dq4pxhgda9qu9ROd2mEg8juhVlTtu/m2Vq2Ikt6+jiyhS+YMWe+OAq+FIcP8e2ynK+aaASSZKmFJzjcgMQU6DekR0Laf2rXrMRHnvKQhTscMdw3OAlSWcw3g4GdOOpV0hyWWGTs5mqSseKd7qRSZu57d1Q1bt2t07ZuzT/3frRRcqoxifgmxuYRccaOLxLhVHXBqi8t5BqHbRqjii5MRDmSq/hnGX8oihxs0ehuxJ07zSqPcpaE1OAOZaZcAI1ZZaEcPAhYn+EBi6NaoalJ/1h6L8OX+anaga/M49DaasOvh8ZaNgUztdQTMx/5q+Gux6zouJD7e3DjXK0G0FMOYUA0xMhR7mRxYnNEJax09d3ws+ugHbwROGBLN/GRa9O6sqlfryGNq5TkMUrcgZ1TtVnS5TN8SSHj1ZoLPwQtMnCaVp0r7Y6R7EGrXZojPk2VU2dyjvPINo8X1KELcdEnDLEMju3SHU+tYOTA8SC47JUcatPdcUHNUpHjx8MbKtgHU5jZTxbx1bdXNaH1HsIJb2gtyj67zap22DNLo4t/gAalPxfd3MRfBPKfZfqNXjvOTPObbj1OUZlrr69TqNLfgCXRFGSVdoY4OjBHNPlQ='}},
 'get_login_data_overrides': {'90': 'Cairo', '91': 'C', '99': '0', '103': 1}}
RESPONSE_PREFIX_SIZE = 64
REQUEST_TIMEOUT = 12
OAUTH_URL = "https://ffmconnect.live.gop.garenanow.com/oauth/guest/token/grant"
OAUTH_FALLBACK_URLS = ("https://100067.connect.garena.com/oauth/guest/token/grant",)
MAJOR_LOGIN_URL = "https://loginbp.ppmainecoonghj.com/MajorLogin"
MAJOR_LOGIN_FALLBACK_URLS = ("https://loginbp.ggblueshark.com/MajorLogin",)
PROTO_KEY = b'4>!?DMF*4U+:T$.4'
PROTO_IV = b'tru1*eN!tIC.b}j~'
CLIENT_SECRET = os.getenv(
    "CLIENT_SECRET",
    "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
)
REGION = os.getenv("REGION") or None   # None = use the captured profile value
LANG = os.getenv("LANG_CODE") or None

_JWT_RE = re.compile(rb'eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+')


# ===============================================================
#  GUEST OAUTH
# ===============================================================
def oauth_headers(user_agent):
    return {"User-Agent": user_agent, "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip", "Content-Type": "application/x-www-form-urlencoded"}


def read_oauth_credentials(auth):
    inner = auth.get("data", auth) if isinstance(auth, dict) else {}
    if not isinstance(inner, dict) or not inner.get("open_id") or not inner.get("access_token"):
        return None
    return str(inner["open_id"]), inner["access_token"]


def generate_access_token(session, uid, password):
    attempts = [(OAUTH_URL, urlencode([
        ("uid", uid), ("password", password), ("response_type", "token"),
        ("client_type", "2"), ("client_secret", CLIENT_SECRET), ("client_id", CLIENT_ID),
    ]), oauth_headers(UNITY_USER_AGENT))]
    attempts += [(url, {
        "uid": str(uid), "password": password, "response_type": "token",
        "client_type": "2", "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
    }, oauth_headers(OAUTH_USER_AGENT)) for url in OAUTH_FALLBACK_URLS]
    failures = []
    for url, body, headers in attempts:
        try:
            r = session.post(url, data=body, headers=headers, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            auth = r.json()
        except (requests.RequestException, ValueError) as exc:
            failures.append(f"{url}: {exc}")
            continue
        creds = read_oauth_credentials(auth)
        if creds:
            return creds
        failures.append(f"{url}: no access_token/open_id (wrong uid/password?)")
    raise ValueError("Guest auth failed (" + "; ".join(failures) + ")")


# ===============================================================
#  MAJOR LOGIN REQUEST (raw protobuf, no generated modules needed)
# ===============================================================
def _varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append((value & 0x7f) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def _encode_fields(fields):
    packet = bytearray()
    for number, value in fields.items():
        if isinstance(value, (bool, int)):
            packet += _varint((number << 3) | 0) + _varint(int(value))
        else:
            enc = value.encode("utf-8") if isinstance(value, str) else value
            packet += _varint((number << 3) | 2) + _varint(len(enc)) + enc
    return bytes(packet)


def build_major_login_request(open_id, access_token):
    fields = {}
    for number, value in OB56_PROFILE["major_login"].items():
        if isinstance(value, dict):
            value = base64.b64decode(value["base64"], validate=True)
        fields[int(number)] = value
    fields.update({3: datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   22: open_id, 29: access_token})
    if REGION:
        fields[26] = REGION
    if LANG:
        fields[21] = LANG
    return _encode_fields(dict(sorted(fields.items())))


def encrypt_login_request(payload):
    return AES.new(PROTO_KEY, AES.MODE_CBC, PROTO_IV).encrypt(pad(payload, AES.block_size))


def login_headers():
    return {
        "User-Agent": UNITY_USER_AGENT, "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())), "Authorization": "Bearer", "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION, "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": UNITY_VERSION,
    }


# ===============================================================
#  RESPONSE PARSING
# ===============================================================
def decompress_body(data):
    for fn in (gzip.decompress, zlib.decompress,
               lambda v: zlib.decompress(v, -zlib.MAX_WBITS)):
        try:
            return fn(data)
        except (OSError, EOFError, zlib.error):
            pass
    return data


def _claims(token):
    payload = token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    return claims if isinstance(claims, dict) else {}


def _read_len_field(buf, pos):
    """Parse a protobuf varint length at pos -> (length, next_pos) or None."""
    length = 0
    for shift in range(0, 35, 7):
        if pos >= len(buf):
            return None
        b = buf[pos]
        pos += 1
        length |= (b & 0x7f) << shift
        if b < 0x80:
            return length, pos
    return None


def parse_login_response(data):
    """Find the JWT (protobuf field 8) in plain, prefixed, gzip or AES bodies."""
    data = decompress_body(data)
    candidates = [data]
    if data and len(data) % AES.block_size == 0:
        try:
            candidates.append(decompress_body(unpad(
                AES.new(PROTO_KEY, AES.MODE_CBC, PROTO_IV).decrypt(data), AES.block_size)))
        except ValueError:
            pass
    for cand in candidates:
        # 1) exact field-8 (tag 0x42) length-delimited string
        for pos, tag in enumerate(cand):
            if tag != 0x42:
                continue
            got = _read_len_field(cand, pos + 1)
            if not got:
                continue
            length, start = got
            raw = cand[start:start + length]
            if length > 0 and len(raw) == length and _JWT_RE.fullmatch(raw):
                try:
                    token = raw.decode("ascii")
                    c = _claims(token)
                except (ValueError, UnicodeError):
                    continue
                return {"token": token, "account_id": c.get("account_id")}
        # 2) last resort: any JWT-looking blob
        m = _JWT_RE.search(cand)
        if m:
            try:
                token = m.group(0).decode("ascii")
                return {"token": token, "account_id": _claims(token).get("account_id")}
            except (ValueError, UnicodeError):
                pass
    raise ValueError("MajorLogin did not return a JWT token")


def major_login(session, open_id, access_token):
    body = encrypt_login_request(build_major_login_request(open_id, access_token))
    failures = []
    for url in (MAJOR_LOGIN_URL,) + MAJOR_LOGIN_FALLBACK_URLS:
        try:
            r = session.post(url, data=body, headers=login_headers(), timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            return parse_login_response(r.content)
        except (requests.RequestException, ValueError) as exc:
            failures.append(f"{url}: {exc}")
    raise ValueError("MajorLogin failed (" + "; ".join(failures) + ")")


def get_jwt(uid, password):
    with requests.Session() as session:
        open_id, access_token = generate_access_token(session, uid, password)
        res = major_login(session, open_id, access_token)
    account_id = res.get("account_id")
    return {"account_id": str(account_id) if account_id is not None else None,
            "token": res["token"]}


# ===============================================================
#  FLASK APP
# ===============================================================
app = Flask(__name__)
app.json.sort_keys = False


@app.after_request
def _cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.get("/")
def home():
    return jsonify({
        "status": "online",
        "api": "MEHEDI JWT API",
        "usage": "/mehedi?uid={uid}&password={password}",
        "returns": ["account_id", "token"],
        "owner": "@mehedi2only",
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/mehedi", methods=["GET", "POST"])
def mehedi():
    body = request.get_json(silent=True) if request.is_json else None
    src = body if isinstance(body, dict) else request.values
    uid = str(src.get("uid") or "").strip()
    password = str(src.get("password") or "").strip()
    if not uid or not password:
        return jsonify({"error": "uid and password are required"}), 400
    try:
        return jsonify(get_jwt(uid, password))
    except (requests.RequestException, ValueError) as exc:
        return jsonify({"error": str(exc).replace(password, "***")}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
