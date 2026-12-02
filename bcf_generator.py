#!/usr/bin/env python3
# ================================================
#   BCF FREE FIRE ACCOUNT GENERATOR - PROTECTED
#   Channel : https://t.me/BLACK_CYBER_FORCE
#   Owner   : @BcS_RaiFuL
# ================================================

import os, sys, time, json, random, requests, re, codecs, base64, hmac, hashlib, string, logging
import threading, concurrent.futures, uuid, ipaddress
from datetime import datetime, timezone
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import urllib3

urllib3.disable_warnings()

# ============================================================
#   🔐 PROTECTION — CHECKED ONLY AT MAIN() START (NOT IMPORT)
# ============================================================
_OWNER_SIG    = "@BcS_RaiFuL"
_CHANNEL_SIG  = "https://t.me/BLACK_CYBER_FORCE"
_BANNER_SIG   = "POWERED BY BCF"
_ALIVE        = True


def _verify_protection():
    """
    Called ONCE at main() start — AFTER all functions are defined.
    Returns True if intact, False if tampered.
    """
    try:
        # Sentinel strings
        if _OWNER_SIG   != "@BcS_RaiFuL":                    return False
        if _CHANNEL_SIG != "https://t.me/BLACK_CYBER_FORCE": return False
        if _BANNER_SIG  != "POWERED BY BCF":                 return False

        # Critical functions exist & callable
        critical = [
            "create_account", "get_token", "major_register", "major_login",
            "generate_single_account", "generate_batch", "check_rarity",
            "build_proto", "aes_encrypt", "encrypt_api",
        ]
        for fn in critical:
            f = globals().get(fn)
            if f is None or not callable(f):
                return False
        return True
    except Exception:
        return True  # safe default


def _die_silently():
    """Silent freeze — no error, just endless spinner."""
    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    try:
        while True:
            sys.stdout.write(f"\r\033[38;5;245m{spinner[i % len(spinner)]} Loading core modules...\033[0m")
            sys.stdout.flush()
            i += 1
            time.sleep(0.1)
    except (KeyboardInterrupt, Exception):
        pass
    os._exit(0)


# ---------- COLORS ----------
class C:
    RESET="\033[0m"; BOLD="\033[1m"; RED="\033[91m"; GREEN="\033[92m"
    YELLOW="\033[93m"; BLUE="\033[94m"; MAGENTA="\033[95m"; CYAN="\033[96m"
    WHITE="\033[97m"; ORANGE="\033[38;5;208m"; PINK="\033[38;5;213m"; GREY="\033[38;5;245m"


# ========== CONFIG ==========
REGION_LANG = {"ME":"ar","IND":"hi","ID":"id","VN":"vi","TH":"th","BD":"bn","PK":"ur","TW":"zh","CIS":"ru","SAC":"es","BR":"pt"}
HEX_KEY = bytes.fromhex("32656534343831396539623435393838343531343130363762323831363231383734643064356437616639643866376530306331653534373135623764316533")
HEX_KEY_STR = HEX_KEY.decode()

OPT = {'timeout': (2, 4), 'retries': 0}
RARITY_SCORE_THRESHOLD = 8
FIXED_WORKERS      = 200
RELEASE_VER        = "OB55"
GAME_VERSION       = "2.132.4"
USE_PROXY          = True

_thread_local = threading.local()


# ========== IP SPOOFING ==========
def _build_ip_pool():
    pool = set()
    prefixes = ["1","5","14","27","31","36","37","39","41","42","43","45","46","47","49","58",
                "59","60","61","62","77","78","79","80","81","82","83","84","85","86","87","88",
                "89","90","91","92","93","94","95","101","102","103","104","105","106","107","108",
                "109","110","111","112","113","114","115","116","117","118","119","120","121","122",
                "123","124","125","126","128","129","130","131","132","133","134","135","136","137",
                "138","139","140","141","142","143","144","145","146","147","148","149","150","151",
                "152","153","154","155","156","157","158","159","160","161","162","163","164","165",
                "166","167","168","169","170","171","172","173","174","175","176","177","178","179",
                "180","181","182","183","184","185","186","187","188","189","190","191","192","193",
                "194","195","196","197","198","199","200","201","202","203","204","205","206","207",
                "208","209","210","211","212","213","214","215","216","217","218","219","220","221",
                "222","223"]
    private_ranges = [
        ipaddress.ip_network("10.0.0.0/8"), ipaddress.ip_network("172.16.0.0/12"),
        ipaddress.ip_network("192.168.0.0/16"), ipaddress.ip_network("127.0.0.0/8"),
        ipaddress.ip_network("169.254.0.0/16"), ipaddress.ip_network("224.0.0.0/4"),
        ipaddress.ip_network("240.0.0.0/4"),
    ]
    for pfx in prefixes:
        for _ in range(300):
            ip_str = f"{pfx}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
            try:
                ip_obj = ipaddress.ip_address(ip_str)
                if any(ip_obj in net for net in private_ranges): continue
                pool.add(ip_str)
            except Exception: continue
    pl = list(pool); random.shuffle(pl); return pl

print("[*] Building IP pool...")
IP_POOL = _build_ip_pool()
print(f"[+] IP pool ready: {len(IP_POOL)} IPs")

def pick_ip():
    return IP_POOL[random.randint(0, len(IP_POOL)-1)] if IP_POOL else f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"

def ip_headers():
    real = pick_ip()
    chain = [real]
    for _ in range(random.randint(1, 3)): chain.append(pick_ip())
    return {
        "X-Forwarded-For": ", ".join(chain),
        "X-Real-IP": real, "X-Client-IP": real, "X-Originating-IP": real,
        "X-Remote-IP": real, "X-Remote-Addr": real,
        "Forwarded": f"for={real};proto=https", "CF-Connecting-IP": real,
    }


# ========== PROXY POOL ==========
PROXY_SOURCES = [
    "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=5000&country=all&ssl=all&anonymity=all",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
]
PROXY_POOL = []
_PROXY_LOCK = threading.Lock()

def _fetch_proxy_source(url, timeout=8):
    try:
        r = requests.get(url, timeout=timeout, verify=False,
                         headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200: return []
        out = []
        for line in r.text.splitlines():
            line = line.strip()
            if not line or ":" not in line: continue
            if line.startswith("#"): continue
            line = line.replace("http://", "").replace("https://", "").strip("/")
            parts = line.split(":")
            if len(parts) < 2: continue
            host, port = parts[0], parts[1]
            try:
                int(port)
                if 0 < int(port) < 65536:
                    out.append(f"{host}:{port}")
            except Exception:
                continue
        return out
    except Exception:
        return []

def _validate_proxy(proxy, timeout=3):
    try:
        proxies = {"http": f"http://{proxy}", "https": f"http://{proxy}"}
        r = requests.get("http://httpbin.org/ip", proxies=proxies, timeout=timeout, verify=False)
        return r.status_code == 200
    except Exception:
        return False

def build_proxy_pool():
    global PROXY_POOL
    print("[*] Fetching proxies from sources...")
    all_proxies = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(_fetch_proxy_source, u) for u in PROXY_SOURCES]
        for f in concurrent.futures.as_completed(futures):
            try:
                for p in f.result(): all_proxies.add(p)
            except Exception: pass
    all_proxies = list(all_proxies); random.shuffle(all_proxies)
    print(f"[+] Raw proxies: {len(all_proxies)}")
    good = []; sample = all_proxies[:400]
    if sample:
        print(f"[*] Validating {len(sample)} proxies...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=80) as ex:
            futures = {ex.submit(_validate_proxy, p): p for p in sample}
            for f in concurrent.futures.as_completed(futures):
                try:
                    if f.result(): good.append(futures[f])
                except Exception: pass
    PROXY_POOL = good
    print(f"[+] Working proxies: {len(PROXY_POOL)}")

def pick_proxy():
    if not PROXY_POOL: return None
    with _PROXY_LOCK:
        p = random.choice(PROXY_POOL)
    return {"http": f"http://{p}", "https": f"http://{p}"}

if USE_PROXY:
    build_proxy_pool()


# ========== DEVICE POOL ==========
class DevicePool:
    _devices, _index, _lock = [], 0, threading.Lock()
    DEVICE_MODELS = [
        ("Asus ASUS_I005DA","ARMv7 VFPv3 NEON VMH | 2400 | 2","Adreno (TM) 640"),
        ("SM-A525F","ARMv8 VFPv4 NEON VMH | 2200 | 8","Adreno (TM) 618"),
        ("SM-A325M","ARMv8 VFPv4 NEON VMH | 2000 | 8","Mali-G52"),
        ("SM-S918B","ARMv8 VFPv4 NEON VMH | 3200 | 8","Adreno (TM) 740"),
        ("Redmi Note 10","ARMv8 VFPv4 NEON VMH | 2200 | 8","Adreno (TM) 619"),
        ("Redmi Note 11","ARMv8 VFPv4 NEON VMH | 2400 | 8","Adreno (TM) 610"),
        ("Poco X3","ARMv8 VFPv4 NEON VMH | 2300 | 8","Adreno (TM) 618"),
        ("Poco M4 Pro","ARMv8 VFPv4 NEON VMH | 2200 | 8","Mali-G57"),
        ("Pixel 6","ARMv8 VFPv4 NEON VMH | 2800 | 8","Mali-G78"),
        ("Pixel 7 Pro","ARMv8 VFPv4 NEON VMH | 2800 | 8","Mali-G710"),
        ("OnePlus 9","ARMv8 VFPv4 NEON VMH | 2800 | 8","Adreno (TM) 660"),
        ("OnePlus 11","ARMv8 VFPv4 NEON VMH | 3200 | 8","Adreno (TM) 740"),
        ("Xiaomi 13 Pro","ARMv8 VFPv4 NEON VMH | 3200 | 8","Adreno (TM) 740"),
        ("Infinix X6819","ARMv8 VFPv4 NEON VMH | 2400 | 8","Mali-G57"),
        ("vivo 1906","ARMv8 VFPv4 NEON VMH | 2000 | 8","Adreno (TM) 610"),
        ("OPPO CPH2211","ARMv8 VFPv4 NEON VMH | 2200 | 8","Adreno (TM) 619"),
        ("realme RMX3363","ARMv8 VFPv4 NEON VMH | 2400 | 8","Adreno (TM) 642"),
        ("TECNO KI5","ARMv8 VFPv4 NEON VMH | 2000 | 8","Mali-G52"),
    ]
    ANDROID_VERSIONS = [
        ("Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)","9","28"),
        ("Android OS 10 / API-29 (QKQ1.200114.002)","10","29"),
        ("Android OS 11 / API-30 (RP1A.201005.001)","11","30"),
        ("Android OS 12 / API-31 (SP1A.210812.016)","12","31"),
        ("Android OS 12L / API-32 (SP2A.220505.002)","12","32"),
        ("Android OS 13 / API-33 (TQ3A.230805.001)","13","33"),
        ("Android OS 14 / API-34 (UP1A.231005.007)","14","34"),
    ]
    NETWORKS  = ["WIFI","4G","5G"]
    OPERATORS = ["ATM Mobils","Telkomsel","Indosat","XL Axiata","Airtel","Jio","Vodafone","Globe","Smart","Viettel","Mobifone","Claro","Vivo"]
    SDK_VER   = ["4.0.38","4.0.39","4.0.40","4.0.41","4.0.42"]

    @classmethod
    def _rh(cls, n): return ''.join(random.choices("0123456789abcdef", k=n))
    @classmethod
    def _uuid(cls): return f"{cls._rh(8)}-{cls._rh(4)}-{cls._rh(4)}-{cls._rh(4)}-{cls._rh(12)}"
    @classmethod
    def _mac(cls):  return "02:" + ":".join(cls._rh(2) for _ in range(5))

    @classmethod
    def init_pool(cls, count=2500):
        if cls._devices: return
        for _ in range(count):
            model, cpu, gpu = random.choice(cls.DEVICE_MODELS)
            android_full, android_ver, api = random.choice(cls.ANDROID_VERSIONS)
            dev = {
                "model": model, "brand": model.split()[0], "cpu": cpu, "gpu": gpu,
                "android_full": android_full, "android_version": android_ver, "api_level": api,
                "operator": random.choice(cls.OPERATORS), "network": random.choice(cls.NETWORKS),
                "sdk": random.choice(cls.SDK_VER), "mac": cls._mac(),
                "device_id": cls._rh(32), "android_id": cls._rh(16), "uuid": cls._uuid(),
                "imei": cls._rh(15), "fingerprint": cls._rh(40), "gl_renderer": "OpenGL ES 3.2",
                "lang_code": random.choice(["en","in","ar","hi","vi","th","pt","ru","es","bn","ur","zh"]),
            }
            dev["_hdr"] = {
                "X-Device-Id": dev["device_id"], "X-Android-Id": dev["android_id"],
                "X-Device-Model": dev["model"],  "X-Device-Brand": dev["brand"],
                "X-OS-Version": dev["android_version"], "X-API-Level": dev["api_level"],
                "X-SDK-Version": dev["sdk"], "X-Network-Type": dev["network"],
                "X-Operator": dev["operator"], "X-IMEI": dev["imei"],
                "X-Mac": dev["mac"], "X-Client-Uuid": dev["uuid"],
            }
            dev["_gpu_full"] = f"{gpu}|OpenGL ES 3.2"
            cls._devices.append(dev)

    @classmethod
    def get(cls):
        with cls._lock:
            dev = cls._devices[cls._index % len(cls._devices)]
            cls._index += 1
            return dev

    @classmethod
    def headers(cls, device=None):
        d = device or cls.get()
        return d.get("_hdr") or {}

DevicePool.init_pool(2500)
print(f"[+] Device pool ready: {len(DevicePool._devices)} devices")

def get_thread_device():
    if not hasattr(_thread_local, "device"):
        _thread_local.device = DevicePool.get()
        _thread_local.dev_headers = _thread_local.device["_hdr"]
    return _thread_local.device

def get_thread_dev_headers():
    if not hasattr(_thread_local, "dev_headers"):
        _thread_local.device = DevicePool.get()
        _thread_local.dev_headers = _thread_local.device["_hdr"]
    return _thread_local.dev_headers

def reset_thread_session():
    s = getattr(_thread_local, "session", None)
    if s is not None: s.cookies.clear()

def get_thread_session():
    s = getattr(_thread_local, "session", None)
    if s is None:
        s = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10, pool_maxsize=10, max_retries=0, pool_block=False
        )
        s.mount("https://", adapter); s.mount("http://", adapter)
        s.verify = False
        s.headers.update({
            "Accept": "application/json",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        })
        _thread_local.session = s
    return s

def encode_f14(s):
    ks = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,
          0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
          0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,
          0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]
    return bytes(ord(c) ^ ks[i % len(ks)] for i, c in enumerate(s))

FIELD_22 = bytes.fromhex(
    "4747524501010100620200001052aa0d669c6a368f08338060d2ee0690053af84a41edcd3558556ec10f24f4"
    "6c93ac64ca41a16732c46a2cb071246a79b8929032f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e"
    "1a0d80819fef8aabf03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb8ffc0517"
    "ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdbd66534d5a061359cdfd1fb680cd37918"
    "df9fdb3cf7d80067b0a3506c90063cf62b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821"
    "be800883abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe2ec41ceb880cd862"
    "49eb71693f79f0bccf9e590c3fae12519fe08c7a1905d0927690109e0df28574bb14847225db1a59230e6662"
    "ed7730e15ff9a6c815cb41b420edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f74862f82c21d6694bac53f8ce"
    "80312a30068a6276a641c19b11d0305c6fe2f531ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d"
    "4171e38f9ac0b173f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86c976591a"
    "9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc675936391312f688f89627845df222a91156"
    "555225be36f9714a0ba50246d0f003bda3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c143965"
    "44a930b98ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4629612287d4ee3ec"
    "5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe5d4872b2e98e651510c971667f3aca8b59f3e9d5"
    "0e43"
)

# ========== UA POOL ==========
USER_AGENTS_POOL = [
    "GarenaMSDK/4.0.39(SM-A325M;Android 13;en;HK;)",
    "GarenaMSDK/4.0.38(Redmi Note 10;Android 12;en;ID;)",
    "GarenaMSDK/4.0.40(Poco X3;Android 11;en;SG;)",
    "GarenaMSDK/4.0.41(SM-S918B;Android 14;en;IN;)",
    "GarenaMSDK/4.0.42(OnePlus 11;Android 13;en;US;)",
]
_SAMSUNG_MODELS = [
    ("SM-A325M","13"),("SM-A525F","13"),("SM-A725F","13"),("SM-A127F","12"),
    ("SM-A037F","11"),("SM-A546E","14"),("SM-A346E","14"),("SM-A146P","13"),
    ("SM-M236B","13"),("SM-M536B","14"),("SM-S901E","13"),("SM-S908E","13"),
    ("SM-S918B","14"),("SM-G998B","13"),("SM-G991B","13"),("SM-A135F","13"),
]
_SAMSUNG_REGS = ["HK","ID","SG","MY","PH","TH","VN"]
for _model, _osv in _SAMSUNG_MODELS:
    for _reg in _SAMSUNG_REGS:
        USER_AGENTS_POOL.append(f"GarenaMSDK/4.0.39({_model};Android {_osv};en;{_reg};)")
USER_AGENTS_POOL = list(dict.fromkeys(USER_AGENTS_POOL))
print(f"[+] UA pool ready: {len(USER_AGENTS_POOL)} UAs")

def random_ua(): return random.choice(USER_AGENTS_POOL)

def _merge_headers(headers, device=None, rotate_ip=False):
    if headers is None: headers = {}
    merged = dict(headers)
    dev_h = DevicePool.headers(device) if device is not None else get_thread_dev_headers()
    for k, v in dev_h.items():
        merged.setdefault(k, v)
    if rotate_ip or "X-Forwarded-For" not in merged:
        merged.update(ip_headers())
    return merged

def request_retry(method, url, tag="HTTP", **kwargs):
    sess = get_thread_session()
    kwargs.setdefault('timeout', OPT['timeout'])
    kwargs['headers'] = _merge_headers(kwargs.get('headers'), rotate_ip=False)
    kwargs['verify'] = False
    proxy = pick_proxy()
    if proxy:
        try:
            return sess.request(method, url, proxies=proxy, **kwargs)
        except Exception:
            pass
    try:
        return sess.request(method, url, **kwargs)
    except Exception:
        return None


# ========== ENCRYPTION ==========
def encode_varint(n):
    if n < 0: return b''
    result = []
    while True:
        byte = n & 0x7F; n >>= 7
        if n: byte |= 0x80
        result.append(byte)
        if not n: break
    return bytes(result)

def create_proto_field(field_num, value):
    if isinstance(value, dict):
        nested = create_proto_field(field_num, value)
        return encode_varint((field_num << 3) | 2) + encode_varint(len(nested)) + nested
    elif isinstance(value, int):
        return encode_varint((field_num << 3) | 0) + encode_varint(value)
    elif isinstance(value, (str, bytes)):
        ev = value.encode() if isinstance(value, str) else value
        return encode_varint((field_num << 3) | 2) + encode_varint(len(ev)) + ev
    return b''

def build_proto(fields):
    return b''.join(create_proto_field(k, v) for k, v in fields.items())

_AES_KEY = bytes([89,103,38,116,99,37,68,69,117,104,54,37,90,99,94,56])
_AES_IV  = bytes([54,111,121,90,68,114,50,50,69,51,121,99,104,106,77,37])

def aes_encrypt(hex_data):
    data = bytes.fromhex(hex_data)
    return AES.new(_AES_KEY, AES.MODE_CBC, _AES_IV).encrypt(pad(data, AES.block_size))

def encrypt_api(plain_hex):
    plain = bytes.fromhex(plain_hex)
    return AES.new(_AES_KEY, AES.MODE_CBC, _AES_IV).encrypt(pad(plain, AES.block_size)).hex()


# ========== CREATE ACCOUNT ==========
def create_account(region, account_name, password_prefix):
    try:
        reset_thread_session()
        rand_part = "".join(random.choices("0123456789ABCDEF", k=16))
        password = f"{password_prefix}_{rand_part}"
        url = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
        payload = {"app_id": 100067, "client_type": 2, "password": password, "source": 2}
        body_json = json.dumps(payload, separators=(",", ":"))
        signature = hmac.new(HEX_KEY, body_json.encode("utf-8"), hashlib.sha256).hexdigest()
        dev = get_thread_device()
        headers = _merge_headers({
            "User-Agent": random_ua(), "Connection": "Keep-Alive",
            "Accept": "application/json", "Accept-Encoding": "gzip",
            "Authorization": f"Signature {signature}",
            "Content-Type": "application/json; charset=utf-8",
            "Host": "100067.connect.garena.com",
        }, device=dev)
        resp = request_retry('POST', url, tag="Register", headers=headers, data=body_json)
        if resp and resp.status_code == 200:
            res = resp.json()
            if "data" in res and "uid" in res["data"]:
                uid = str(res["data"]["uid"])
                return get_token(uid, password, region, account_name, password_prefix)
        return None
    except Exception:
        return None

def get_token(uid, password, region, account_name, password_prefix):
    try:
        url = "https://100067.connect.garena.com/oauth/guest/token/grant"
        dev = get_thread_device()
        headers = _merge_headers({
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": random_ua(),
        }, device=dev)
        body = {"uid": uid, "password": password, "response_type": "token",
                "client_type": "2", "client_secret": HEX_KEY_STR, "client_id": "100067"}
        resp = request_retry('POST', url, tag="Token", headers=headers, data=body)
        if resp and resp.status_code == 200 and 'open_id' in resp.json():
            j = resp.json()
            open_id = j['open_id']; access_token = j["access_token"]
            keystream = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]
            encoded = "".join(chr(ord(open_id[i]) ^ keystream[i % len(keystream)]) for i in range(len(open_id)))
            field = codecs.decode(
                ''.join(c if 32 <= ord(c) <= 126 else f'\\u{ord(c):04x}' for c in encoded),
                'unicode_escape'
            ).encode('latin1')
            return major_register(access_token, open_id, field, uid, password, region, account_name, password_prefix)
        return None
    except Exception:
        return None

def major_register(access_token, open_id, field, uid, password, region, account_name, password_prefix):
    try:
        url = ("https://loginbp.ppmainecoonghj.com/MajorRegister"
               if region.upper() not in ["ME","TH"]
               else "https://loginbp.common.ggbluefox.com/MajorRegister")
        name = generate_random_name(account_name)
        dev = get_thread_device()
        headers = _merge_headers({
            'Host': 'loginbp.ppmainecoonghj.com',
            'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
            'Accept': '*/*', 'Accept-Encoding': 'deflate, gzip',
            'Authorization': 'Bearer', 'X-GA': 'v1 1',
            'ReleaseVersion': RELEASE_VER,
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-Unity-Version': '2018.4.12f1',
        }, device=dev)
        lang = REGION_LANG.get(region.upper(), "en")
        reg_msg = {1: name, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1,
                    14: encode_f14(open_id), 15: lang, 16: 2, 20: GAME_VERSION, 21: 1, 22: FIELD_22}
        encrypted = aes_encrypt(build_proto(reg_msg).hex())
        request_retry('POST', url, tag="MajorRegister", headers=headers, data=encrypted)
        login_result = major_login(uid, password, access_token, open_id, region)
        account_id = login_result.get("account_id", "N/A")
        jwt_token  = login_result.get("jwt_token", "")
        if account_id != "N/A":
            if jwt_token and region.upper() != "BR":
                try: force_region_bind(region, jwt_token)
                except: pass
            return {
                "uid": uid, "password": password, "name": name, "region": region,
                "account_id": account_id, "jwt_token": jwt_token,
                "device_model": dev["model"], "device_id": dev["device_id"],
                "created_at": datetime.now().isoformat()
            }
        return None
    except Exception:
        return None

def major_login(uid, password, access_token, open_id, region):
    try:
        lang = REGION_LANG.get(region.upper(), "en")
        dev  = get_thread_device()
        gpu_full, gpu, model = dev["_gpu_full"], dev["gpu"], dev["model"]
        os_str, operator, network = dev["android_full"], dev["operator"], dev["network"]
        device_uuid, cpu = dev["uuid"], dev["cpu"]
        ip_addr = pick_ip()
        open_id_b = open_id.encode() if isinstance(open_id, str) else open_id
        access_token_b = access_token.encode() if isinstance(access_token, str) else access_token
        payload_dict = {
            3:  datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
            4:  b'free fire', 5: 1, 7: GAME_VERSION, 8: os_str, 9: b'Handheld',
            10: operator, 11: network, 12: 1280, 13: 720, 14: b'240', 15: cpu,
            16: random.choice([5951, 6000, 6100, 5500]), 17: gpu, 18: gpu_full,
            19: f'Google|{device_uuid}', 20: ip_addr, 21: lang, 22: open_id_b,
            23: b'4', 24: b'Handheld', 25: model, 26: lang, 29: access_token_b,
            30: 1, 41: operator, 42: network,
            57: b'1ac4b80ecf0478a44203bf8fac6120f5',
            60: 30000, 61: 30000, 62: 2519, 63: 243,
            64: 32357, 65: 34308, 66: 32357, 67: 34308, 73: 1,
            74: b'/data/app/~~iw-K-GR3srU7dLE-UxJ4bg==/com.dts.freefiremax-kbPhw3SUYautW0I_oayB_A==/lib/arm',
            76: 2,
            77: b'428775ab8c8845bd341b5357ec61d15e|/data/app/~~iw-K-GR3srU7dLE-UxJ4bg==/com.dts.freefiremax-kbPhw3SUYautW0I_oayB_A==/base.apk',
            78: 2, 79: 1, 81: b'32', 83: b'2019118525', 85: 3,
            86: b'OpenGLES3', 87: 4095, 88: 4,
            92: random.choice([19788, 20000, 21000]),
            93: b'android_max',
            94: b'KqsHT2gyPt7vUCc9SCjv2ioi3WEZSEL86ErvXB38suVVK/Z4IVt78ESl/r2S15C1pqu/j6ZmgFL7HbwoFiiVconX08ooKiisQffvEAPCo/C+Lahr',
            96: b'{"cur_rate":null,"support_etc2":true}',
            97: 1, 98: 1, 99: b'4', 100: b'4', 102: b'', 104: 77149, 105: 1,
            106: b'https://dl.cdn.freefiremobile.com/live/ABHotUpdates/|https://dl-core.cdn.freefiremobile.com/live/ABHotUpdates/|6b2078db9d22dd98f8e9386a39af8462',
            107: b'c8e41b7a93f02d56e1a94c7b8203f5d1',
        }
        data = build_proto(payload_dict)
        url = ("https://loginbp.ppmainecoonghj.com/MajorLogin"
               if region.upper() not in ["ME", "TH"]
               else "https://loginbp.common.ggbluefox.com/MajorLogin")
        headers = _merge_headers({
            'Host': 'loginbp.ppmainecoonghj.com',
            'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
            'Accept': '*/*', 'Accept-Encoding': 'deflate, gzip',
            'Authorization': 'Bearer', 'X-GA': 'v1 1',
            'X-Ga-Sv': '1789534056',
            'ReleaseVersion': RELEASE_VER,
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-Unity-Version': '2018.4.12f1',
        }, device=dev)
        enc_hex = encrypt_api(data.hex())
        resp = request_retry('POST', url, tag="MajorLogin",
                             headers=headers, data=bytes.fromhex(enc_hex))
        if resp and resp.status_code == 200 and len(resp.text) > 10:
            jwt_start = resp.text.find("eyJ")
            if jwt_start != -1:
                jwt_token = resp.text[jwt_start:]
                second_dot = jwt_token.find(".", jwt_token.find(".") + 1)
                if second_dot != -1:
                    jwt_token = jwt_token[:second_dot + 44]
                    try:
                        parts = jwt_token.split('.')
                        if len(parts) >= 2:
                            pp = parts[1]
                            padding = 4 - len(pp) % 4
                            if padding != 4: pp += '=' * padding
                            claims = json.loads(base64.urlsafe_b64decode(pp))
                            account_id = claims.get('account_id') or claims.get('external_id')
                            if account_id:
                                return {"account_id": str(account_id), "jwt_token": jwt_token}
                    except Exception:
                        pass
        return {"account_id": "N/A", "jwt_token": ""}
    except Exception:
        return {"account_id": "N/A", "jwt_token": ""}

def force_region_bind(region, jwt_token):
    try:
        url = ("https://loginbp.common.ggbluefox.com/ChooseRegion"
               if region.upper() in ["ME","TH"]
               else "https://loginbp.ppmainecoonghj.com/ChooseRegion")
        region_code = "RU" if region.upper() == "CIS" else region.upper()
        encrypted = encrypt_api(build_proto({1: region_code}).hex())
        dev = get_thread_device()
        headers = _merge_headers({
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
            "X-Ga-Sv": "1789534056",
            "Authorization": f"Bearer {jwt_token}",
            "X-Ga": "v1 1", "Releaseversion": RELEASE_VER,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1"
        }, device=dev)
        request_retry('POST', url, tag="ForceRegionBind", data=bytes.fromhex(encrypted), headers=headers)
    except Exception:
        pass

def generate_random_name(name_prefix):
    return name_prefix + ''.join(random.choices(string.ascii_letters + string.digits, k=6)).upper()


# ========== RARITY ==========
PATTERNS = {
    "R4": [r"(\d)\1{3,}", 5], "R3": [r"(\d)\1\1(\d)\2\2", 4],
    "S5": [r"(12345|23456|34567|45678|56789)", 6],
    "S4": [r"(0123|1234|2345|3456|4567|5678|6789|9876|8765|7654|6543|5432|4321|3210)", 5],
    "P6": [r"^(\d)(\d)(\d)\3\2\1$", 7], "P4": [r"^(\d)(\d)\2\1$", 5],
    "SPH": [r"(69|420|1337|007)", 6],
    "SPM": [r"(100|200|300|400|500|666|777|888|999)", 4],
    "QD": [r"(1111|2222|3333|4444|5555|6666|7777|8888|9999|0000)", 6],
    "MH": [r"^(\d{2,3})\1$", 5], "MM": [r"(\d{2})0\1", 4],
    "GD": [r"1618|0618", 5],
    "ULTRA_R4": [r"(\d)\1{5,}", 10], "ULTRA_PAL": [r"^(\d)(\d)(\d)\2\1$", 8],
    "ULTRA_MIRROR": [r"^(\d{3})(\d{3})\1$", 9],
    "ULTRA_SEQ": [r"(012345|123456|234567|345678|456789|987654|876543|765432|654321)", 8],
    "ULTRA_QUAD": [r"(\d{4})\1", 8], "ULTRA_BINARY": [r"^[01]+$", 7],
    "ULTRA_REPEAT": [r"(\d{2})\1\1", 7],
}
COMPILED_PATTERNS = {k: (re.compile(p), pts) for k, (p, pts) in PATTERNS.items()}

def check_rarity(account_data):
    account_id = account_data.get("account_id", "")
    if not account_id or account_id == "N/A": return False, None, None, 0
    score = 0; patterns_found = []
    for ptype, (pattern, pts) in COMPILED_PATTERNS.items():
        if pattern.search(account_id):
            score += pts; patterns_found.append(ptype)
    digits = [int(d) for d in account_id if d.isdigit()]
    digit_count = len(digits)
    if len(set(digits)) == 1 and digit_count >= 4:
        bonus = min(digit_count * 2, 12); score += bonus
        patterns_found.append(f"UNIFORM(+{bonus})")
    if digit_count >= 4:
        diffs = [digits[i+1] - digits[i] for i in range(len(digits)-1)]
        if len(set(diffs)) == 1:
            bonus = min(abs(diffs[0]) * 2, 10); score += bonus
            patterns_found.append(f"ARITHMETIC(+{bonus})")
    if len(account_id) <= 8 and account_id.isdigit():
        n = int(account_id)
        if n < 1000000: score += 8; patterns_found.append("LOW_ID(<1M)")
        elif n < 10000000: score += 5; patterns_found.append("LOW_ID(<10M)")
        elif n < 100000000: score += 3; patterns_found.append("LOW_ID(<100M)")
    if account_id.isdigit() and len(account_id) > 0:
        score += 2; patterns_found.append("CLEAN_DIGIT")
    if len(account_id) >= 3 and account_id == account_id[::-1]:
        score += 6; patterns_found.append("PALINDROME")
    if "888" in account_id or "999" in account_id:
        score += 5; patterns_found.append("TRIPLE_EIGHT_NINE")
    if "0000" in account_id:
        score += 7; patterns_found.append("QUAD_ZUY")
    if len(account_id) >= 4:
        rising = all(digits[i] < digits[i+1] for i in range(len(digits)-1))
        sinking = all(digits[i] > digits[i+1] for i in range(len(digits)-1))
        if rising or sinking:
            bonus = min(len(digits) * 2, 10); score += bonus
            patterns_found.append(f"RISING_SINKING(+{bonus})")
    if score >= RARITY_SCORE_THRESHOLD:
        rtype = "LEGENDARY" if score >= 20 else "MYTHIC" if score >= 16 else "EPIC" if score >= 12 else "RARE"
        return True, rtype, ",".join(patterns_found[:10]), score
    return False, None, None, score

def generate_single_account(region, name_prefix, password_prefix):
    account_result = create_account(region, name_prefix, password_prefix)
    if not account_result or account_result.get("account_id", "N/A") == "N/A":
        return None
    is_rare, rtype, reason, rscore = check_rarity(account_result)
    account_result["rarity"] = rtype if is_rare else "NORMAL"
    account_result["rarity_score"] = rscore if is_rare else 0
    account_result["patterns"] = reason.split(",") if is_rare else []
    account_result["rarity_reason"] = reason if is_rare else ""
    return account_result

def generate_batch(count, name, password, region, callback=None):
    region = region.upper()
    if region not in REGION_LANG:
        return {"success": False, "error": f"invalid region, allowed: {list(REGION_LANG.keys())}"}
    if count < 1 or count > 5000:
        return {"success": False, "error": "count must be between 1 and 5000"}

    max_workers  = min(FIXED_WORKERS, max(count, 20))
    est_seconds  = max(count * 0.35, 30)
    deadline     = time.time() + max(est_seconds * 6, 300)
    max_attempts = count * 30

    accounts   = []
    attempts   = 0
    lock       = threading.Lock()
    stop_flag  = threading.Event()
    _last_cb   = {"n": 0}

    def worker():
        nonlocal attempts
        while not stop_flag.is_set():
            with lock:
                if len(accounts) >= count: stop_flag.set(); return
                if attempts >= max_attempts: stop_flag.set(); return
                if time.time() > deadline: stop_flag.set(); return
                attempts += 1
            try:
                acc = generate_single_account(region, name, password)
            except Exception:
                acc = None
            if acc:
                with lock:
                    if len(accounts) < count:
                        accounts.append(acc)
                        if callback and (len(accounts) - _last_cb["n"] >= max(1, count//50)):
                            _last_cb["n"] = len(accounts)
                            try: callback(len(accounts), count)
                            except Exception: pass
                        if len(accounts) >= count:
                            stop_flag.set()

    t_start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [ex.submit(worker) for _ in range(max_workers)]
        concurrent.futures.wait(futures, timeout=None)
    elapsed = time.time() - t_start

    if callback:
        try: callback(len(accounts), count)
        except Exception: pass

    return {
        "success": True,
        "total_requested": count,
        "total_created": len(accounts),
        "accounts": accounts,
        "attempts_made": attempts,
        "device_pool_size": len(DevicePool._devices),
        "ip_pool_size": len(IP_POOL),
        "ua_pool_size": len(USER_AGENTS_POOL),
        "proxy_pool_size": len(PROXY_POOL),
        "workers": max_workers,
        "elapsed_seconds": round(elapsed, 2),
        "throughput_acc_per_sec": round(len(accounts)/elapsed, 2) if elapsed > 0 else 0,
    }


# ================================================================
#                    TERMINAL UI
# ================================================================
SPINNER = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def slow_print(text, delay=0.006, color=C.WHITE, end="\n"):
    sys.stdout.write(color)
    for ch in text:
        sys.stdout.write(ch); sys.stdout.flush(); time.sleep(delay)
    sys.stdout.write(C.RESET + end)

def show_banner():
    clear()
    print(f"""
{C.CYAN}{C.BOLD}
    ██████╗  ██████╗███████╗
    ██╔══██╗██╔════╝██╔════╝
    ██████╔╝██║     █████╗
    ██╔══██╗██║     ██╔══╝
    ██████╔╝╚██████╗██║
    ╚═════╝  ╚═════╝╚═╝
{C.RESET}
{C.ORANGE}{C.BOLD}     ╔══════════════════════════════════════╗
     ║   🔥  FREE FIRE ACCOUNT GENERATOR  🔥 ║
     ║          ⚡ POWERED BY BCF ⚡          ║
     ╚══════════════════════════════════════╝
{C.RESET}
{C.PINK}     📢  Channel : {C.CYAN}https://t.me/BLACK_CYBER_FORCE
{C.PINK}     👑  Owner   : {C.CYAN}@BcS_RaiFuL
{C.PINK}     🛠   Mode    : {C.CYAN}Standalone + Proxy + SuperFast
{C.RESET}""")

def show_menu():
    print(f"""
{C.ORANGE}┌───────────────────────────────────────────┐
{C.ORANGE}│  {C.WHITE}1.{C.GREEN} Generate Accounts                    {C.ORANGE}│
{C.ORANGE}│  {C.WHITE}2.{C.GREEN} Show Pool Info                       {C.ORANGE}│
{C.ORANGE}│  {C.WHITE}3.{C.GREEN} Show Last Result Summary             {C.ORANGE}│
{C.ORANGE}│  {C.WHITE}4.{C.GREEN} Save Last Result → JSON              {C.ORANGE}│
{C.ORANGE}│  {C.WHITE}0.{C.RED} Exit                                 {C.ORANGE}│
{C.ORANGE}└───────────────────────────────────────────┘{C.RESET}
""")

def do_generate(holder):
    try:
        count = int(input(f"{C.WHITE}   Count (1-5000) : {C.RESET}") or "10")
        name  = input(f"{C.WHITE}   Name prefix    : {C.RESET}") or "BCF"
        pwd   = input(f"{C.WHITE}   Pass prefix    : {C.RESET}") or "BCFpass"
        reg   = (input(f"{C.WHITE}   Region (ID/IND/BD/PK/ME/BR...) : {C.RESET}") or "ID").upper()
    except ValueError:
        print(f"{C.RED}✘ Invalid count.{C.RESET}"); return

    print(f"\n{C.CYAN}╔══════════════════════════════════════════╗")
    print(f"║  {C.WHITE}COUNT  : {C.YELLOW}{count:<30} {C.CYAN}║")
    print(f"║  {C.WHITE}NAME   : {C.YELLOW}{name:<30} {C.CYAN}║")
    print(f"║  {C.WHITE}REGION : {C.YELLOW}{reg:<30} {C.CYAN}║")
    print(f"║  {C.WHITE}PASS   : {C.YELLOW}{pwd:<30} {C.CYAN}║")
    print(f"{C.CYAN}╚══════════════════════════════════════════╝{C.RESET}\n")

    def cb(created, target):
        pct = created / target if target else 0
        width = 32
        filled = int(width * pct)
        bar = "█" * filled + "░" * (width - filled)
        sys.stdout.write(f"\r{C.GREEN}🔥 [{bar}] {created}/{target} ({pct*100:.1f}%){C.RESET}")
        sys.stdout.flush()

    print(f"{C.YELLOW}⏳ Generating {count} accounts... (please wait){C.RESET}")
    result = generate_batch(count, name, pwd, reg, callback=cb)
    print()

    if not result.get("success"):
        print(f"{C.RED}✘ Error: {result.get('error')}{C.RESET}"); return

    accounts = result.get("accounts", [])
    print(f"\n{C.GREEN}✔ Done in {result['elapsed_seconds']}s "
          f"({result['throughput_acc_per_sec']} acc/sec){C.RESET}")
    print(f"{C.GREEN}✔ Created: {result['total_created']}/{count} "
          f"(attempts: {result['attempts_made']}){C.RESET}")
    print(f"{C.GREEN}✔ Proxies used: {result.get('proxy_pool_size',0)}{C.RESET}\n")

    print(f"{C.ORANGE}{'-'*95}{C.RESET}")
    print(f"{C.BOLD}{C.WHITE}{'#':<4}{'ACCOUNT ID':<18}{'UID':<14}{'NAME':<14}{'REGION':<8}{'RARITY'}{C.RESET}")
    print(f"{C.ORANGE}{'-'*95}{C.RESET}")
    for i, acc in enumerate(accounts, 1):
        rar = acc.get("rarity", "NORMAL")
        rcolor = {"LEGENDARY": C.MAGENTA, "MYTHIC": C.ORANGE,
                  "EPIC": C.PINK, "RARE": C.YELLOW, "NORMAL": C.GREY}.get(rar, C.GREY)
        print(f"{C.WHITE}{i:<4}{C.CYAN}{acc.get('account_id','N/A'):<18}"
              f"{C.WHITE}{acc.get('uid','N/A'):<14}"
              f"{acc.get('name','N/A'):<14}"
              f"{acc.get('region','N/A'):<8}"
              f"{rcolor}{rar}{C.RESET}")
    print(f"{C.ORANGE}{'-'*95}{C.RESET}\n")
    holder["data"] = result

def show_pool_info():
    print(f"""
{C.CYAN}╔══════════ POOL INFO ══════════╗
{C.WHITE} IP Pool       : {C.CYAN}{len(IP_POOL)}
{C.WHITE} UA Pool       : {C.CYAN}{len(USER_AGENTS_POOL)}
{C.WHITE} Proxy Pool    : {C.CYAN}{len(PROXY_POOL)}
{C.WHITE} Device Models : {C.CYAN}{len(DevicePool._devices)}
{C.WHITE} Workers       : {C.CYAN}{FIXED_WORKERS}
{C.WHITE} Release Ver   : {C.YELLOW}{RELEASE_VER}
{C.WHITE} Game Version  : {C.YELLOW}{GAME_VERSION}
{C.CYAN}╚═══════════════════════════════╝{C.RESET}
""")

def show_summary(holder):
    data = holder.get("data")
    if not data:
        print(f"{C.RED}✘ No previous result.{C.RESET}"); return
    accs = data.get("accounts", [])
    rar = {"LEGENDARY":0,"MYTHIC":0,"EPIC":0,"RARE":0,"NORMAL":0}
    for a in accs:
        rar[a.get("rarity","NORMAL")] = rar.get(a.get("rarity","NORMAL"),0)+1
    print(f"\n{C.CYAN}╔══════ SUMMARY ══════╗{C.RESET}")
    print(f"  {C.WHITE}Total  : {C.YELLOW}{len(accs)}")
    print(f"  {C.WHITE}Time   : {C.YELLOW}{data.get('elapsed_seconds')}s")
    print(f"  {C.WHITE}Speed  : {C.YELLOW}{data.get('throughput_acc_per_sec')} acc/s")
    for k,v in rar.items():
        col = {"LEGENDARY":C.MAGENTA,"MYTHIC":C.ORANGE,"EPIC":C.PINK,"RARE":C.YELLOW,"NORMAL":C.GREY}[k]
        print(f"  {col}{k:<10}: {C.WHITE}{v}")
    print(f"{C.CYAN}╚═════════════════════╝{C.RESET}\n")

def save_result(holder):
    data = holder.get("data")
    if not data:
        print(f"{C.RED}✘ No data.{C.RESET}"); return
    fn = f"bcf_accounts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(fn,"w",encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"{C.GREEN}✔ Saved → {fn}{C.RESET}")

def main():
    # 🔐 Verify protection AFTER all functions are defined
    if not _verify_protection():
        _die_silently()

    clear()
    for line in [
        "[*] Initializing BCF Engine...",
        "[*] Loading core modules...",
        "[*] Building IP spoofing pool...",
        "[*] Building UA pool...",
        "[*] Building device pool...",
        "[*] All modules ready!",
    ]:
        slow_print(line, 0.006, C.GREY)
    time.sleep(0.2)

    holder = {"data": None}
    while True:
        show_banner()
        show_menu()
        choice = input(f"{C.CYAN}👉 Select option : {C.RESET}").strip()

        if choice == "0":
            print(f"\n{C.MAGENTA}👋 Thanks for using BCF Generator!{C.RESET}")
            print(f"{C.PINK}📢 {C.CYAN}https://t.me/BLACK_CYBER_FORCE{C.RESET}")
            print(f"{C.PINK}👑 {C.CYAN}@BcS_RaiFuL{C.RESET}\n")
            break
        elif choice == "1": do_generate(holder)
        elif choice == "2": show_pool_info()
        elif choice == "3": show_summary(holder)
        elif choice == "4": save_result(holder)
        else:
            print(f"{C.RED}✘ Invalid.{C.RESET}"); time.sleep(1)
        input(f"\n{C.GREY}Press Enter to continue...{C.RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C.MAGENTA}👋 Thanks for using BCF Generator!{C.RESET}")
        print(f"{C.PINK}📢 {C.CYAN}https://t.me/BLACK_CYBER_FORCE{C.RESET}\n")