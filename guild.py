import concurrent.futures
import json
import os
import random
import string
import struct
import sys
import threading
import time
import uuid
import warnings
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore")

LOGIN_HOST = "loginbp.ppmainecoonghj.com"
CLIENTBP_MAIN = "https://clientbp.ppmainecoonghj.com"
CLIENTBP_BD = "https://clientbp.ggpolarbear.com"
CLIENTBP_GLOBAL = "https://clientbp.common.ggbluefox.com"
CLIENTBP_IND = "https://clientbp.freefireind.in"

RELEASE_VERSION = "OB55"
CLIENT_VERSION = "1.134.21"
CLIENT_VERSION_CODE = "2019121269"

HKEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
xK = b"Yg&tc%DEuh6%Zc^8"
xV = b"6oyZDr22E3ychjM%"
MSDK_UA = f"GarenaMSDK/4.0.42(NX809J ;Android 9;en;US;app {CLIENT_VERSION} 2024010012;)"

FIELD22_HEX = (
    "47475245010101008202000048d0c6912766f3f72cedb7201cf7a7098d74888b"
    "9eb4070aec58e1cd29f26559fb3b8d32cc302d17c00fe629c20b94bece7b7586"
    "7df5d2c63ad694fe754b06ca5f200fcc316532ee2d705c69d64e873a976d73f1"
    "bada85dedb1271bfd90f13e6eb1f607b197ea5741550829c40b5b9ab59f305fd"
    "460c462ac2ba9a50561b453053303105b3329e6aef4bf468da4ae276023c26fa"
    "39932d0ec40d874a849550e72f67b2f1e0974f835df6a8b5f3cd886483abd0da"
    "7cbccc6cd4df72aa5b104e63ea2bfeaf7b08d5176d2a9b128b8630468f625392"
    "397e2e43f63969e842f6e2c001c6da1cab2660eacaf8fdbc20520e1316a53840"
    "6c480f3eefae89171f542b6aa5a8da797673764b0b05ac26a31511759cbdad68"
    "26ab621d208e0cf5282a76eb8453f8f768fd8d52dd408d64c0063149605de6af"
    "9b34bdf22202ea8d132cd797bbfb6ac72455000c493b18085957df0144f73b36"
    "b1aec77f8f5ca3c838d1c2b7e065db59df08b0e8b87dc6769a12ed8ed729c5a3"
    "c58468afc6f0c52604a3448b3dbca6a587ccff08bbdcd22e7671699499427421"
    "42f52f837bfe97f49c801cad0b2d3fd22101188bd5e1dafeeabc4259abe0c7f2"
    "b96c5ded89eac5843e7cb95177755b6cf63edd6abaccf03fadcb7084988b2c28"
    "d7f3574da8775f6a2de3a429513837ad8319fefa6eb9bfaa1a1a8b06f9d58778"
    "c953ab1fc38b4569879416e65625d15ce233cbfffb2cbd56aeb16e07e05da7a5"
    "2bff20f1d4e11643a328b28105ab74256507f9fccab3bfd0575b4b6fb0fdbeb4"
    "48c9a1e4e780a4dfdabb2b487cd83f42764816d9a6f3e313349b95ce6fb5ca6d"
    "bb60d2f5c3b5157da94c84e2b7ce0e47e5dcbf4d7c146089b104979a5627e4f7"
    "0a0a8d51a9ce358761119e0eb5ec3d2d7fea4f87227f9dfeaeb3a4ccd2b4cd38"
    "caa754c827d45ff0d00d520db11a49fdb6f0b4010203"
)

KEYSTREAM = [
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
]

_AUTH_UID = "8038010980"
_AUTH_PW = "E0DDF21A8268075E11928F480E5B5E8CA62AA38EDB79284EC8C5844BC79A3C05"
_JWT_ENDPOINT = "http://minister-x-jihad-jwt.freesrv.com/token?key=MNSTR&uid={uid}&password={password}"
_CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session_cache.json")

CLAN_ID_ENDPOINTS_BATCH_1 = [
    "GetClanInfoByID",
    "GetClanDetail",
    "GetClanDetailByID",
    "GetClanDetailById",
    "GetClanBriefInfo",
    "GetClanBriefInfoByID",
    "GetClanBaseInfo",
    "GetGuildInfo",
    "GetGuildInfoByID",
    "GetGuildInfoById",
]

CLAN_ID_ENDPOINTS_BATCH_2 = [
    "GetClanProfile",
    "GetClanProfileByID",
    "GetClanInfoByClanID",
    "GetClanInfoByClanId",
    "GetClanBasicInfo",
    "QueryClanInfo",
    "GetClanSummary",
    "GetClanInfoById",
    "GetClanInfo",
    "GetClanData",
]

CLAN_SEARCH_ENDPOINTS = [
    "SearchClan",
    "SearchClanByName",
    "SearchGuild",
    "QueryClan",
]

CLAN_MEMBER_ENDPOINTS = [
    "GetClanMembers",
    "GetClanMemberList",
    "GetClanMemberInfo",
    "GetGuildMembers",
]

_TLS = threading.local()
_SESSION_LOCK = threading.Lock()
_SESSION_CACHE = {
    "token": "",
    "url": CLIENTBP_MAIN,
    "region": "BD",
    "source": "",
    "clan_ep": "",
    "member_ep": "",
    "ts": 0.0,
    "cooldown_until": 0.0,
}
_LAST_DIAG = {"jwt_ok": False, "source": "", "region": "", "status": 0, "detail": ""}


def _load_disk_cache():
    if not os.path.exists(_CACHE_FILE):
        return
    try:
        with open(_CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and data.get("uid") == _AUTH_UID and data.get("token"):
            if (time.time() - float(data.get("ts", 0))) < 1500:
                _SESSION_CACHE["token"] = data["token"]
                _SESSION_CACHE["url"] = data.get("url") or CLIENTBP_MAIN
                _SESSION_CACHE["region"] = data.get("region") or "BD"
                _SESSION_CACHE["source"] = data.get("source") or "disk_cache"
                _SESSION_CACHE["clan_ep"] = data.get("clan_ep") or ""
                _SESSION_CACHE["member_ep"] = data.get("member_ep") or ""
                _SESSION_CACHE["ts"] = float(data.get("ts", time.time()))
                _LAST_DIAG.update({
                    "jwt_ok": True,
                    "source": _SESSION_CACHE["source"],
                    "region": _SESSION_CACHE["region"],
                    "status": 200,
                    "detail": "loaded_from_cache",
                })
    except Exception:
        pass


def _save_disk_cache():
    try:
        payload = {
            "uid": _AUTH_UID,
            "token": _SESSION_CACHE["token"],
            "url": _SESSION_CACHE["url"],
            "region": _SESSION_CACHE["region"],
            "source": _SESSION_CACHE["source"],
            "clan_ep": _SESSION_CACHE["clan_ep"],
            "member_ep": _SESSION_CACHE["member_ep"],
            "ts": _SESSION_CACHE["ts"],
        }
        with open(_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
    except Exception:
        pass


def _http():
    s = getattr(_TLS, "sess", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        adapter = requests.adapters.HTTPAdapter(pool_connections=24, pool_maxsize=24, max_retries=0)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        _TLS.sess = s
    return s


def _aes_encrypt(data: bytes) -> bytes:
    return AES.new(xK, AES.MODE_CBC, xV).encrypt(pad(data, 16))


def _encode_varint(n: int) -> bytes:
    n = int(n) & 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _proto(fields: dict) -> bytes:
    out = bytearray()
    for f in sorted(fields):
        v = fields[f]
        if v is None:
            continue
        if isinstance(v, bool):
            v = int(v)
        if isinstance(v, int):
            out += _encode_varint((f << 3) | 0) + _encode_varint(v)
        elif isinstance(v, (str, bytes, bytearray)):
            b = v.encode("utf-8") if isinstance(v, str) else bytes(v)
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(b)) + b
        elif isinstance(v, dict):
            nested = _proto(v)
            out += _encode_varint((f << 3) | 2) + _encode_varint(len(nested)) + nested
    return bytes(out)


def _first_varint(data: bytes, want: int):
    off = 0
    while off < len(data):
        key = shift = 0
        while off < len(data):
            b = data[off]
            off += 1
            key |= (b & 0x7F) << shift
            if not (b & 0x80):
                break
            shift += 7
        fn, wt = key >> 3, key & 7
        if wt == 0:
            v = shift = 0
            while off < len(data):
                b = data[off]
                off += 1
                v |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            if fn == want:
                return v
        elif wt == 2:
            ln = shift = 0
            while off < len(data):
                b = data[off]
                off += 1
                ln |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            off += ln
        elif wt == 1:
            off += 8
        elif wt == 5:
            off += 4
        else:
            break
    return None


def _decode_proto_tree(buf: bytes, depth: int = 0):
    if not buf or depth > 14:
        return None, 0
    out = {}
    pos = 0
    n = len(buf)
    while pos < n:
        key = shift = 0
        while pos < n:
            b = buf[pos]
            pos += 1
            key |= (b & 0x7F) << shift
            if not (b & 0x80):
                break
            shift += 7
            if shift > 63:
                return None, 0
        else:
            return None, 0
        if key == 0:
            return None, 0
        fn, wt = key >> 3, key & 7
        if fn == 0:
            return None, 0
        if wt == 0:
            v = shift = 0
            while pos < n:
                b = buf[pos]
                pos += 1
                v |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
                if shift > 63:
                    return None, 0
            else:
                return None, 0
            val = v
        elif wt == 1:
            if pos + 8 > n:
                return None, 0
            val = struct.unpack("<Q", buf[pos : pos + 8])[0]
            pos += 8
        elif wt == 2:
            ln = shift = 0
            while pos < n:
                b = buf[pos]
                pos += 1
                ln |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
                if shift > 63:
                    return None, 0
            else:
                return None, 0
            if pos + ln > n:
                return None, 0
            raw = buf[pos : pos + ln]
            pos += ln
            if not raw:
                val = ""
            else:
                nested, consumed = _decode_proto_tree(raw, depth + 1)
                if nested and consumed == len(raw):
                    val = nested
                else:
                    try:
                        s = raw.decode("utf-8")
                        if sum(1 for ch in s if ch.isprintable() or ch in "\n\r\t") / len(s) >= 0.85:
                            val = s
                        else:
                            val = raw.hex()
                    except Exception:
                        val = raw.hex()
        elif wt == 5:
            if pos + 4 > n:
                return None, 0
            val = struct.unpack("<I", buf[pos : pos + 4])[0]
            pos += 4
        else:
            return None, 0

        if fn in out:
            if not isinstance(out[fn], list):
                out[fn] = [out[fn]]
            out[fn].append(val)
        else:
            out[fn] = val
    return (out, pos) if pos == n else (None, 0)


def parse_proto_response(raw: bytes):
    if not raw:
        return {}
    offsets = [0, 64] + [o for o in range(1, min(128, len(raw))) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        tree, consumed = _decode_proto_tree(raw[off:])
        if tree and consumed == len(raw) - off:
            return tree
    return {}


def _extract_jwt_str(obj):
    if isinstance(obj, str):
        s = obj.strip()
        if s.count(".") == 2 and len(s) > 40:
            return s
        return ""
    if isinstance(obj, dict):
        for k in ("jwt", "jwt_token", "token", "access_token", "data"):
            if k in obj:
                res = _extract_jwt_str(obj[k])
                if res:
                    return res
        for v in obj.values():
            res = _extract_jwt_str(v)
            if res:
                return res
    elif isinstance(obj, list):
        for item in obj:
            res = _extract_jwt_str(item)
            if res:
                return res
    return ""


def _normalize_server_url(raw_val: str, fallback: str) -> str:
    s = str(raw_val or "").strip()
    if not s:
        return fallback
    if "://" not in s:
        if "." in s:
            s = f"https://{s}"
        else:
            return fallback
    if s.endswith(":443"):
        s = s[:-4]
    return s.rstrip("/")


def _build_login_payload(access_token: str, open_id: str, server_time_str: str, region_tag: str = "BD") -> bytes:
    dev_uuid = f"Google|{uuid.uuid4()}"
    P = {
        3: server_time_str,
        4: "free fire",
        5: 1,
        7: CLIENT_VERSION,
        8: "Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)",
        9: "Handheld",
        10: "Grameenphone",
        11: "WIFI",
        12: 1666,
        13: 750,
        14: "352",
        15: "ARM64 FP ASIMD AES | 2400 | 8",
        16: 5563,
        17: "Mali-G57 MC2",
        18: "OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139",
        19: dev_uuid,
        20: f"103.{random.randint(4,15)}.{random.randint(1,254)}.{random.randint(1,254)}",
        21: "en",
        22: open_id,
        23: "4",
        24: "Handheld",
        25: "Xiaomi 2312DRAABI",
        26: region_tag or "BD",
        29: access_token,
        30: 1,
        41: "Grameenphone",
        42: "WIFI",
        57: "7428b253defc164018c604a1ebbfebdf",
        60: 109685,
        61: 58294,
        62: 797,
        63: 18000,
        64: 58818,
        65: 109685,
        66: 58818,
        67: 109685,
        73: 2,
        74: "/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64",
        76: 1,
        77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk",
        78: 3,
        79: 2,
        81: "64",
        83: CLIENT_VERSION_CODE,
        85: 3,
        86: "OpenGLES2",
        87: 4095,
        88: 4,
        90: "Dhaka",
        91: "C",
        92: random.randint(5000, 9000),
        93: "android",
        94: "KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3",
        95: 111207,
        96: '{"cur_rate":[60,90,120],"support_etc2":false}',
        97: 1,
        98: 1,
        99: "4",
        100: "4",
        102: _proto({8: 3602980918476556118}),
        103: 1,
        104: 45174,
        105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.9393e7b8e53e8aeb",
    }
    return _aes_encrypt(_proto(P))


def _auto_major_register(sess, open_id: str, access_token: str, sync_ts: int):
    encoded = "".join(chr(ord(c) ^ KEYSTREAM[i % len(KEYSTREAM)]) for i, c in enumerate(open_id))
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "X-GA-SV": str(sync_ts),
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": LOGIN_HOST,
        "Connection": "Keep-Alive",
    }
    for _ in range(2):
        suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
        nickname = f"JIHADx{suffix}"[:12]
        fields = {
            1: nickname,
            2: access_token,
            3: open_id,
            5: 102000007,
            6: 4,
            7: 1,
            8: 4,
            13: 1,
            14: encoded.encode("latin1"),
            15: "en",
            16: 1,
            20: CLIENT_VERSION,
            21: 1,
            22: bytes.fromhex(FIELD22_HEX),
        }
        try:
            r = sess.post(f"https://{LOGIN_HOST}/MajorRegister", data=_aes_encrypt(_proto(fields)), headers=headers, timeout=(2.5, 4.0))
            if r.status_code == 200:
                aid = _first_varint(r.content, 3)
                if aid:
                    return int(aid)
        except Exception:
            pass
    return 0


def _fetch_jwt_endpoint(uid: str, pw: str):
    sess = _http()
    url = _JWT_ENDPOINT.format(uid=uid, password=pw)
    hdrs = {"User-Agent": "Mozilla/5.0", "Accept": "*/*"}
    try:
        r = sess.get(url, headers=hdrs, timeout=(2.5, 4.0))
        if r.status_code == 200 and r.text:
            try:
                j = r.json()
                tok = _extract_jwt_str(j)
                if tok:
                    reg_h = ""
                    srv_h = ""
                    if isinstance(j, dict):
                        for rk in ("region", "server", "country", "area"):
                            if isinstance(j.get(rk), str) and j[rk].strip():
                                reg_h = j[rk].strip().upper()
                                break
                        for uk in ("url", "server_url", "clientbp", "host"):
                            if isinstance(j.get(uk), str) and j[uk].strip():
                                srv_h = j[uk].strip()
                                break
                    reg_out = reg_h or "BD"
                    def_url = CLIENTBP_IND if reg_out == "IND" else CLIENTBP_MAIN
                    return tok, _normalize_server_url(srv_h, def_url), reg_out
            except Exception:
                pass
            tok = _extract_jwt_str(r.text)
            if tok:
                return tok, CLIENTBP_MAIN, "BD"
    except Exception:
        pass
    return "", CLIENTBP_MAIN, "BD"


def _login_direct(uid: str, pw: str):
    if time.time() < _SESSION_CACHE["cooldown_until"]:
        rem = int(_SESSION_CACHE["cooldown_until"] - time.time())
        _LAST_DIAG.update({"status": 429, "detail": f"rate_limit_cooldown_{rem}s"})
        return "", CLIENTBP_MAIN, "BD"

    sess = _http()
    grant_body = json.dumps(
        {
            "client_id": 100067,
            "client_secret": HKEY,
            "client_type": 2,
            "password": pw,
            "response_type": "token",
            "uid": int(uid),
        },
        separators=(",", ":"),
    )
    try:
        r = sess.post(
            "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant",
            headers={
                "User-Agent": MSDK_UA,
                "Accept": "application/json",
                "Content-Type": "application/json; charset=utf-8",
                "Host": "100067.connect.garena.com",
            },
            data=grant_body,
            timeout=(2.5, 4.0),
        )
    except Exception as e:
        _LAST_DIAG.update({"status": 504, "detail": f"grant_timeout:{repr(e)[:60]}"})
        return "", CLIENTBP_MAIN, "BD"

    if r.status_code == 429 or "1006" in r.text or "too_many_requests" in r.text:
        _SESSION_CACHE["cooldown_until"] = time.time() + 180
        _LAST_DIAG.update({"status": 429, "detail": f"grant:{r.text[:100]}"})
        return "", CLIENTBP_MAIN, "BD"

    j = r.json() if r.status_code == 200 else {}
    d = j.get("data") or {}
    access_token = d.get("access_token")
    open_id = d.get("open_id")
    if not (access_token and open_id):
        _LAST_DIAG.update({"status": r.status_code, "detail": f"grant:{r.text[:80]}"})
        return "", CLIENTBP_MAIN, "BD"

    now = datetime.now(timezone.utc)
    sync_ts = int(now.timestamp())
    sync_str = now.strftime("%Y-%m-%d %H:%M:%S")

    def _run_major(reg_try: str):
        payload = _build_login_payload(access_token, open_id, sync_str, reg_try)
        lr = sess.post(
            f"https://{LOGIN_HOST}/MajorLogin",
            headers={
                "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "Accept": "*/*",
                "Accept-Encoding": "deflate, gzip",
                "X-GA-SV": str(sync_ts),
                "X-GA": "v1 1",
                "ReleaseVersion": RELEASE_VERSION,
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Unity-Version": "2018.4.12f1",
                "Host": LOGIN_HOST,
            },
            data=payload,
            timeout=(2.5, 4.5),
        )
        return lr, payload

    try:
        lr, active_payload = _run_major("BD")
        if lr.status_code != 200:
            lr, active_payload = _run_major("IND")
    except Exception as e:
        _LAST_DIAG.update({"status": 504, "detail": f"login_timeout:{repr(e)[:60]}"})
        return "", CLIENTBP_MAIN, "BD"

    if lr.status_code != 200:
        _LAST_DIAG.update({"status": lr.status_code, "detail": f"login_http:{lr.status_code}"})
        return "", CLIENTBP_MAIN, "BD"

    tree = parse_proto_response(lr.content)
    acc_id = tree.get(1) if isinstance(tree.get(1), int) else 0
    jwt_tok = tree.get(8) if isinstance(tree.get(8), str) else ""
    if not jwt_tok:
        for _, v in tree.items():
            if isinstance(v, str) and v.strip().startswith("eyJ") and v.strip().count(".") == 2:
                jwt_tok = v.strip()
                break

    if acc_id == 0:
        new_aid = _auto_major_register(sess, open_id, access_token, sync_ts)
        if new_aid:
            try:
                lr2, active_payload = _run_major("BD")
                if lr2.status_code == 200:
                    tree = parse_proto_response(lr2.content)
                    jwt_tok = tree.get(8) if isinstance(tree.get(8), str) else jwt_tok
            except Exception:
                pass

    reg_auto = "BD"
    for rk in (2, 13, 14):
        rv = tree.get(rk)
        if isinstance(rv, str) and 2 <= len(rv.strip()) <= 5 and rv.strip().isalpha():
            reg_auto = rv.strip().upper()
            break

    srv_url = CLIENTBP_IND if reg_auto == "IND" else CLIENTBP_MAIN
    for uk in (10, 11, 12, 15):
        uv = tree.get(uk)
        if isinstance(uv, str) and ("client" in uv or "freefire" in uv or "gg" in uv or "ppmain" in uv):
            srv_url = _normalize_server_url(uv, srv_url)
            break

    if jwt_tok:
        gld_url = f"{srv_url}/GetLoginData"
        gld_host = gld_url.split("://", 1)[-1].split("/", 1)[0]
        try:
            gr = sess.post(
                gld_url,
                headers={
                    "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                    "Accept": "*/*",
                    "Accept-Encoding": "deflate, gzip",
                    "X-GA-SV": str(sync_ts),
                    "Authorization": f"Bearer {jwt_tok}",
                    "X-GA": "v1 1",
                    "ReleaseVersion": RELEASE_VERSION,
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-Unity-Version": "2018.4.12f1",
                    "Host": gld_host,
                },
                data=active_payload,
                timeout=(2.5, 4.0),
            )
            if gr.status_code == 200 and gr.content:
                gtree = parse_proto_response(gr.content)
                for _, gv in gtree.items():
                    if isinstance(gv, str) and gv.strip().startswith("eyJ") and gv.strip().count(".") == 2:
                        jwt_tok = gv.strip()
                        break
        except Exception:
            pass

    return jwt_tok, srv_url, reg_auto


def _get_session(force_refresh: bool = False):
    with _SESSION_LOCK:
        now_t = time.time()
        if not force_refresh and _SESSION_CACHE["token"] and (now_t - _SESSION_CACHE["ts"]) < 1500:
            return _SESSION_CACHE["token"], _SESSION_CACHE["url"], _SESSION_CACHE["region"]

        if force_refresh and _SESSION_CACHE["token"] and (now_t - _SESSION_CACHE["ts"]) < 45:
            return _SESSION_CACHE["token"], _SESSION_CACHE["url"], _SESSION_CACHE["region"]

        order = ((_fetch_jwt_endpoint, "jwt_endpoint"), (_login_direct, "direct_login"))
        if now_t >= _SESSION_CACHE["cooldown_until"] and not force_refresh:
            order = ((_login_direct, "direct_login"), (_fetch_jwt_endpoint, "jwt_endpoint"))

        for fn, name in order:
            tok, srv, reg = fn(_AUTH_UID, _AUTH_PW)
            if tok:
                _LAST_DIAG.update({"jwt_ok": True, "source": name, "region": reg, "status": 200, "detail": "ok"})
                _SESSION_CACHE["token"] = tok
                _SESSION_CACHE["url"] = srv
                _SESSION_CACHE["region"] = reg
                _SESSION_CACHE["source"] = name
                _SESSION_CACHE["ts"] = time.time()
                _save_disk_cache()
                return tok, srv, reg

        if _SESSION_CACHE["token"]:
            return _SESSION_CACHE["token"], _SESSION_CACHE["url"], _SESSION_CACHE["region"]

    return "", CLIENTBP_MAIN, "BD"


def _candidate_urls(primary_url: str):
    urls = []
    for u in (primary_url, CLIENTBP_MAIN, CLIENTBP_BD, CLIENTBP_GLOBAL, CLIENTBP_IND):
        clean_u = str(u or "").strip().rstrip("/")
        if clean_u and clean_u not in urls:
            urls.append(clean_u)
    return urls


def _single_clientbp_call(try_url: str, endpoint: str, enc_body: bytes, jwt_tok: str):
    url = f"{try_url}/{endpoint.lstrip('/')}"
    host = url.split("://", 1)[-1].split("/", 1)[0]
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())),
        "Authorization": f"Bearer {jwt_tok}",
        "X-GA": "v1 1",
        "ReleaseVersion": RELEASE_VERSION,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
    }
    try:
        r = _http().post(url, headers=headers, data=enc_body, timeout=(2.5, 4.0))
        if r.status_code == 200 and r.content:
            parsed = parse_proto_response(r.content)
            if parsed:
                return try_url, endpoint, 200, parsed
            return try_url, endpoint, 200, f"unparsed_len:{len(r.content)}"
        return try_url, endpoint, r.status_code, None
    except Exception as e:
        return try_url, endpoint, 504, repr(e)[:50]


def _probe_endpoints_parallel(base_url: str, endpoints: list, fields: dict, jwt_tok: str, deadline: float):
    if not endpoints or time.monotonic() >= deadline:
        return None, "", 504, {}
    enc_body = _aes_encrypt(_proto(fields))
    statuses = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(10, len(endpoints))) as ex:
        futs = [ex.submit(_single_clientbp_call, base_url, ep, enc_body, jwt_tok) for ep in endpoints]
        for fut in concurrent.futures.as_completed(futs, timeout=max(0.5, deadline - time.monotonic())):
            try:
                _, ep_name, code, res = fut.result()
                statuses[ep_name] = code
                if code == 200 and isinstance(res, dict) and res:
                    return res, ep_name, 200, statuses
            except Exception:
                pass
    last_code = next((c for c in statuses.values() if c not in (404, 504)), 404)
    return None, "", last_code, statuses


def _post_ep(endpoint: str, fields: dict, deadline: float, override_jwt: str = ""):
    if time.monotonic() >= deadline:
        return None, 504, "BD"

    enc_body = _aes_encrypt(_proto(fields))
    for attempt in range(2):
        if time.monotonic() >= deadline:
            break
        if override_jwt:
            jwt_tok, base_url, reg = override_jwt, CLIENTBP_MAIN, "BD"
        else:
            jwt_tok, base_url, reg = _get_session(force_refresh=(attempt == 1))
        if not jwt_tok:
            return None, _LAST_DIAG.get("status", 401), reg

        u_ok, _, code, res = _single_clientbp_call(base_url, endpoint, enc_body, jwt_tok)
        _LAST_DIAG["status"] = code
        _LAST_DIAG["detail"] = f"ep:{endpoint} url:{u_ok} code:{code}"
        if code == 200 and isinstance(res, dict):
            return res, 200, reg

        if code in (401, 403):
            if attempt == 0 and not override_jwt:
                continue
            return None, code, reg
        break

    return None, _LAST_DIAG.get("status", 404), "BD"


def _fmt_ts(ts_val):
    if isinstance(ts_val, int) and 1500000000 <= ts_val <= 2200000000:
        return datetime.fromtimestamp(ts_val, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return ""


def _walk_scalars(obj, prefix="", out=None):
    if out is None:
        out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            _walk_scalars(v, key, out)
    elif isinstance(obj, list):
        if len(obj) <= 40 and all(isinstance(x, (int, float, str, bool)) for x in obj):
            out[prefix] = obj
        else:
            for i, item in enumerate(obj[:30]):
                _walk_scalars(item, f"{prefix}[{i}]", out)
    else:
        if obj is not None and obj != "":
            out[prefix] = obj
    return out


_ROLE_NAMES = {
    1: "Leader",
    2: "Officer",
    3: "Elder",
    4: "Member",
}

_APPROVAL_NAMES = {
    0: "Auto Join",
    1: "Auto Join",
    2: "Approval Required",
    3: "Closed",
}


def _parse_member_entry(entry: dict, captain_uid: int = 0) -> dict:
    if not isinstance(entry, dict):
        return {}
    basic = entry.get(1) if isinstance(entry.get(1), dict) else entry
    uid = basic.get(1) if isinstance(basic.get(1), int) else 0
    acc_type = basic.get(2) if isinstance(basic.get(2), int) else 0
    nickname = basic.get(3).strip() if isinstance(basic.get(3), str) else ""
    region = basic.get(5).strip() if isinstance(basic.get(5), str) else ""
    level = basic.get(6) if isinstance(basic.get(6), int) else 0
    exp = basic.get(7) if isinstance(basic.get(7), int) else 0
    br_rank = basic.get(14) if isinstance(basic.get(14), int) else 0
    br_points = basic.get(15) if isinstance(basic.get(15), int) else 0
    season_id = basic.get(20) if isinstance(basic.get(20), int) else 0
    liked = basic.get(21) if isinstance(basic.get(21), int) else 0
    last_login_ts = basic.get(24) if isinstance(basic.get(24), int) else 0
    cs_rank = basic.get(30) if isinstance(basic.get(30), int) else 0
    cs_points = basic.get(31) if isinstance(basic.get(31), int) else 0

    role_code = entry.get(4) if isinstance(entry.get(4), int) else 0
    join_ts = entry.get(5) if isinstance(entry.get(5), int) else 0
    weekly_act = entry.get(10) if isinstance(entry.get(10), int) else 0
    total_act = entry.get(11) if isinstance(entry.get(11), int) else 0
    contribution = entry.get(13) if isinstance(entry.get(13), int) else 0

    if captain_uid and uid == captain_uid:
        role_name = "Leader"
    else:
        role_name = _ROLE_NAMES.get(role_code, "Member")

    return {
        "uid": uid,
        "nickname": nickname or (f"Player_{str(uid)[:6]}" if uid else "Unknown"),
        "role": role_name,
        "role_code": role_code,
        "region": region,
        "account_type": acc_type,
        "level": level,
        "exp": exp,
        "liked": liked,
        "br_rank": br_rank,
        "br_rank_points": br_points,
        "cs_rank": cs_rank,
        "cs_rank_points": cs_points,
        "season_id": season_id,
        "join_time": _fmt_ts(join_ts),
        "last_login_at": _fmt_ts(last_login_ts),
        "weekly_activity": weekly_act,
        "total_activity": total_act,
        "contribution": contribution,
    }


def _parse_activity_log(item: dict) -> dict:
    if not isinstance(item, dict):
        return {}
    uid = item.get(1) if isinstance(item.get(1), int) else 0
    points = item.get(2) if isinstance(item.get(2), int) else 0
    log_type = item.get(3) if isinstance(item.get(3), int) else 0
    ts = item.get(4) if isinstance(item.get(4), int) else 0
    return {
        "uid": uid,
        "points": points,
        "type": log_type,
        "timestamp": _fmt_ts(ts) or ts,
    }


def _fetch_player_profile(uid: int, deadline: float, override_jwt: str = "") -> dict:
    if not uid or time.monotonic() >= deadline:
        return {}
    ptree, _, _ = _post_ep("GetPlayerPersonalShow", {1: int(uid), 2: 1}, deadline, override_jwt)
    if not isinstance(ptree, dict):
        return {}
    b = ptree.get(1) if isinstance(ptree.get(1), dict) else ptree
    rank_blk = ptree.get(3) if isinstance(ptree.get(3), dict) else {}
    out = {
        "uid": int(uid),
        "nickname": b.get(3).strip() if isinstance(b.get(3), str) else "",
        "region": b.get(5).strip() if isinstance(b.get(5), str) else "",
        "level": b.get(6) if isinstance(b.get(6), int) else 0,
        "exp": b.get(7) if isinstance(b.get(7), int) else 0,
        "liked": b.get(21) if isinstance(b.get(21), int) else 0,
        "br_rank": b.get(14) if isinstance(b.get(14), int) else 0,
        "br_rank_points": b.get(15) if isinstance(b.get(15), int) else 0,
        "cs_rank": b.get(30) if isinstance(b.get(30), int) else 0,
        "cs_rank_points": b.get(31) if isinstance(b.get(31), int) else 0,
    }
    if not out["nickname"]:
        for v in b.values():
            if isinstance(v, str) and 1 <= len(v.strip()) <= 24 and "\n" not in v:
                out["nickname"] = v.strip()
                break
    for v in rank_blk.values():
        if isinstance(v, int) and 0 < v < 100000:
            if not out["br_rank_points"]:
                out["br_rank_points"] = v
            elif not out["cs_rank_points"]:
                out["cs_rank_points"] = v
    return out


def fetch_full_guild_info(guild_query: str, override_jwt: str = ""):
    q = str(guild_query).strip()
    if not q:
        return None

    deadline = time.monotonic() + 14.0
    if override_jwt:
        jwt_tok, base_url, reg_detected = override_jwt, CLIENTBP_MAIN, "BD"
    else:
        jwt_tok, base_url, reg_detected = _get_session(force_refresh=False)

    if not jwt_tok:
        return None

    tree = None
    search_matches = []

    if not q.isdigit():
        stree, sep_hit, scode, _ = _probe_endpoints_parallel(base_url, CLAN_SEARCH_ENDPOINTS, {1: q}, jwt_tok, deadline)
        if stree:
            raw_items = stree.get(1)
            items_list = raw_items if isinstance(raw_items, list) else ([raw_items] if isinstance(raw_items, dict) else [])
            for item in items_list:
                if isinstance(item, dict) and isinstance(item.get(1), int):
                    search_matches.append({
                        "clan_id": item.get(1),
                        "clan_name": item.get(2, ""),
                        "clan_level": item.get(5) or item.get(4) or 0,
                        "member_num": item.get(7) or item.get(6) or 0,
                        "capacity": item.get(6) or item.get(5) or 0,
                    })
            if search_matches:
                q = str(search_matches[0]["clan_id"])
            else:
                tree = stree

    if q.isdigit() and time.monotonic() < deadline:
        gid_num = int(q)
        req_fields = {1: gid_num, 2: 1}
        cached_ep = _SESSION_CACHE.get("clan_ep", "")
        if cached_ep:
            t, code, _ = _post_ep(cached_ep, req_fields, deadline, override_jwt)
            if t:
                tree = dict(t)

        if not tree and time.monotonic() < deadline:
            t1, hit_ep, code1, st1 = _probe_endpoints_parallel(base_url, CLAN_ID_ENDPOINTS_BATCH_1, req_fields, jwt_tok, deadline)
            if t1:
                tree = dict(t1)
                with _SESSION_LOCK:
                    _SESSION_CACHE["clan_ep"] = hit_ep
                    _save_disk_cache()
            elif code1 in (401, 403) and not override_jwt:
                jwt_tok, base_url, reg_detected = _get_session(force_refresh=True)
                if jwt_tok:
                    t1, hit_ep, code1, st1 = _probe_endpoints_parallel(base_url, CLAN_ID_ENDPOINTS_BATCH_1, req_fields, jwt_tok, deadline)
                    if t1:
                        tree = dict(t1)
                        with _SESSION_LOCK:
                            _SESSION_CACHE["clan_ep"] = hit_ep
                            _save_disk_cache()

        if not tree and time.monotonic() < deadline:
            t2, hit_ep2, code2, st2 = _probe_endpoints_parallel(base_url, CLAN_ID_ENDPOINTS_BATCH_2, req_fields, jwt_tok, deadline)
            if t2:
                tree = dict(t2)
                with _SESSION_LOCK:
                    _SESSION_CACHE["clan_ep"] = hit_ep2
                    _save_disk_cache()
            else:
                _, p_code, _ = _post_ep("GetPlayerPersonalShow", {1: int(_AUTH_UID), 2: 1}, deadline, override_jwt)
                _LAST_DIAG["status"] = code2
                _LAST_DIAG["detail"] = f"clan_404_all | player_ep_status:{p_code} | url:{base_url}"

        if tree and 2 not in tree and time.monotonic() < deadline:
            cached_mep = _SESSION_CACHE.get("member_ep", "")
            if cached_mep:
                mt, _, _ = _post_ep(cached_mep, req_fields, deadline, override_jwt)
                if mt and 2 in mt:
                    tree[2] = mt[2]
            if 2 not in tree and time.monotonic() < deadline:
                mt, hit_mep, _, _ = _probe_endpoints_parallel(base_url, CLAN_MEMBER_ENDPOINTS, req_fields, jwt_tok, deadline)
                if mt:
                    if 2 in mt:
                        tree[2] = mt[2]
                    elif 1 in mt:
                        tree[2] = mt[1]
                    with _SESSION_LOCK:
                        _SESSION_CACHE["member_ep"] = hit_mep
                        _save_disk_cache()

    if not tree:
        return None

    info = tree.get(1) if isinstance(tree.get(1), dict) else tree

    clan_id = info.get(1) if isinstance(info.get(1), int) else (int(q) if q.isdigit() else 0)
    clan_name = info.get(2).strip() if isinstance(info.get(2), str) else ""
    captain_uid = info.get(4) if isinstance(info.get(4), int) else (info.get(3) if isinstance(info.get(3), int) else 0)
    clan_level = info.get(5) if isinstance(info.get(5), int) else 0
    capacity = info.get(6) if isinstance(info.get(6), int) else 0
    member_num = info.get(7) if isinstance(info.get(7), int) else 0
    approval_code = info.get(9) if isinstance(info.get(9), int) else 0
    description = info.get(11).strip() if isinstance(info.get(11), str) else ""
    slogan = info.get(12).strip() if isinstance(info.get(12), str) else ""
    region = info.get(13).strip() if isinstance(info.get(13), str) else ""
    badge = info.get(20) if isinstance(info.get(20), int) else 0
    total_activity = info.get(36) if isinstance(info.get(36), int) else 0
    weekly_activity = info.get(37) if isinstance(info.get(37), int) else 0
    honor_points = info.get(39) if isinstance(info.get(39), int) else 0
    last_active_ts = info.get(40) if isinstance(info.get(40), int) else 0
    create_at_ts = info.get(44) if isinstance(info.get(44), int) else 0
    next_reward_ts = tree.get(4) if isinstance(tree.get(4), int) else 0

    raw_members = tree.get(2)
    if isinstance(raw_members, dict):
        member_entries = [raw_members]
    elif isinstance(raw_members, list):
        member_entries = [x for x in raw_members if isinstance(x, dict)]
    else:
        member_entries = []

    members = []
    seen_uids = set()
    leader_info = None
    officers = []

    for entry in member_entries:
        parsed_m = _parse_member_entry(entry, captain_uid)
        muid = parsed_m.get("uid", 0)
        if muid and muid in seen_uids:
            continue
        if muid:
            seen_uids.add(muid)
        members.append(parsed_m)
        if parsed_m.get("role") == "Leader" and leader_info is None:
            leader_info = parsed_m
        elif parsed_m.get("role") == "Officer":
            officers.append(parsed_m)

    if leader_info is None and captain_uid:
        lp = _fetch_player_profile(captain_uid, deadline, override_jwt)
        leader_info = {
            "uid": captain_uid,
            "nickname": lp.get("nickname") or f"Player_{str(captain_uid)[:6]}",
            "role": "Leader",
            "role_code": 1,
            "region": lp.get("region") or region or reg_detected,
            "level": lp.get("level", 0),
            "exp": lp.get("exp", 0),
            "liked": lp.get("liked", 0),
            "br_rank": lp.get("br_rank", 0),
            "br_rank_points": lp.get("br_rank_points", 0),
            "cs_rank": lp.get("cs_rank", 0),
            "cs_rank_points": lp.get("cs_rank_points", 0),
        }

    raw_logs = tree.get(3)
    if isinstance(raw_logs, dict):
        log_entries = [raw_logs]
    elif isinstance(raw_logs, list):
        log_entries = [x for x in raw_logs if isinstance(x, dict)]
    else:
        log_entries = []
    activity_logs = [_parse_activity_log(lg) for lg in log_entries]

    final_members_count = member_num or len(members)
    available_slots = max(0, capacity - final_members_count) if capacity else 0

    result = {
        "clan_id": clan_id,
        "clan_name": clan_name,
        "captain_uid": captain_uid,
        "clan_level": clan_level,
        "member_num": final_members_count,
        "capacity": capacity,
        "available_slots": available_slots,
        "region": region or reg_detected or "BD",
        "approval_method": _APPROVAL_NAMES.get(approval_code, f"Code {approval_code}"),
        "approval_code": approval_code,
        "badge": badge,
        "slogan": slogan,
        "description": description,
        "honor_points": honor_points,
        "total_activity": total_activity,
        "weekly_activity": weekly_activity,
        "create_at": _fmt_ts(create_at_ts) or create_at_ts,
        "last_active": _fmt_ts(last_active_ts) or last_active_ts,
        "next_reward_at": _fmt_ts(next_reward_ts) or next_reward_ts,
        "leader": leader_info,
        "officers": officers,
        "members": members,
        "activity_logs": activity_logs,
        "raw_fields": _walk_scalars(tree),
    }
    if search_matches:
        result["search_matches"] = search_matches[:10]
    return result


class FastGuildHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class GuildHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        pass

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def do_GET(self):
        t0 = time.monotonic()
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        qs = parse_qs(parsed.query)

        if path == "/":
            self._send_json(200, {
                "ok": True,
                "route": "/guild?info=<guild_id_or_name>",
                "session_ready": bool(_SESSION_CACHE.get("token")),
                "region": _SESSION_CACHE.get("region") or "BD",
                "cached_clan_ep": _SESSION_CACHE.get("clan_ep") or "",
            })
            return

        if path == "/guild":
            q = (qs.get("info", qs.get("id", qs.get("name", [""])))[0] or "").strip()
            custom_jwt = (qs.get("jwt", [""])[0] or "").strip()
            if not q:
                self._send_json(400, {"ok": False, "error": "Missing ?info=<guild_id_or_name>"})
                return
            res = fetch_full_guild_info(q, override_jwt=custom_jwt)
            ms = int((time.monotonic() - t0) * 1000)
            if res:
                self._send_json(200, {"ok": True, "elapsed_ms": ms, "guild": res})
            else:
                self._send_json(404, {"ok": False, "elapsed_ms": ms, "guild": None, "diag": dict(_LAST_DIAG)})
            return

        self._send_json(404, {"ok": False, "error": "Use /guild?info=<guild_id_or_name>"})


def main():
    _load_disk_cache()
    port = int(os.environ.get("PORT", "5000"))
    host = os.environ.get("HOST", "0.0.0.0")
    if not _SESSION_CACHE["token"]:
        threading.Thread(target=_get_session, daemon=True).start()
    srv = FastGuildHTTPServer((host, port), GuildHandler)
    print(f"Server running on http://127.0.0.1:{port}/guild?info=<ID_OR_NAME>", flush=True)
    try:
        srv.serve_forever(poll_interval=0.25)
    finally:
        srv.server_close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
