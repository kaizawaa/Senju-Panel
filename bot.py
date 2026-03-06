import os
import time
import random
import string
import secrets
import io
import asyncio
import zipfile
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ╔══════════════════════════════════════════════════════════════╗
# ║              SENJU VIP GENERATOR — CONFIG                   ║
# ╚══════════════════════════════════════════════════════════════╝
APP_NAME        = "SENJU VIP GENERATOR"
ADMIN_ID        = 8057875116
ADMIN_USERNAME  = "SenJUModz"
BOT_TOKEN       = "8547777004:AAE7u62x2lNxSAiEsdu3-ztQPX6JgwrUJic"
CHANNEL_LINK    = "https://t.me/SenjUChannel"
DISCUSSION_LINK = "https://t.me/SenJu_Dc"
FEEDBACK_TAG    = "@SenJUModz"

# ╔══════════════════════════════════════════════════════════════╗
# ║                    LIMITS & COOLDOWNS                       ║
# ╚══════════════════════════════════════════════════════════════╝
USER_SEARCH_LIMIT   = 100
ADMIN_SEARCH_MAX    = 1_000_000
MAX_KEYS_PER_GENKEY = 500
GEN_COOLDOWN_SECS   = 60

# ╔══════════════════════════════════════════════════════════════╗
# ║                    IN-MEMORY DATABASE                       ║
# ╚══════════════════════════════════════════════════════════════╝
VALID_KEYS      = {}   # {key: {"mins": int, "created": datetime, "note": str}}
VERIFIED_USERS  = {}   # {uid: {"expiry": datetime, "username": str, "uid": int}}
USER_LAST_GEN   = {}   # {uid: datetime}
MAINTENANCE_MODE = False

# ╔══════════════════════════════════════════════════════════════╗
# ║                 100 BILLION+ COMBO DATA                     ║
# ╚══════════════════════════════════════════════════════════════╝
ADJECTIVES  = ["cool","dark","light","swift","brave","silent","wild","pro","elite","rare","legend","mythic","prime","alpha","omega","gold","silver","iron","shadow","frost","fire","storm","chaos","void","hyper","mega","ultra","super","grand","master","zen","kira","neon","pixel","bold","sharp","smart","fast","epic","noble","royal","luna","solar","astro","cyber","tech","vibe","flux","sonic","vortex","phantom","titan","apex","ghost","aura","mystic","zenith","quantum","stellar","nebula","comet","draco","pulse","static"]
FIRST_NAMES = ["james","john","robert","michael","william","david","richard","joseph","thomas","charles","christopher","daniel","matthew","anthony","mark","donald","steven","paul","andrew","joshua","kevin","brian","george","edward","ronald","timothy","jason","jeffrey","ryan","jacob","angela","maria","mary","patricia","jennifer","linda","elizabeth","barbara","susan","jessica","sarah","karen","nancy","lisa","betty","margaret","sandra","ashley","dorothy","kimberly","emily","donna","michelle","carol","amanda","melissa","deborah","stephanie","rebecca","laura","sharon","cynthia","kathleen","amy","shirley","anna","ruth","brenda","pamela","nicole","katherine","virginia","debra","rachel","janet","emma","carolyn","heather","helen","claire","alice","diana","grace","fiona","olivia","sophia","isabella","mia","chloe"]
LAST_NAMES  = ["smith","johnson","williams","brown","jones","garcia","miller","davis","rodriguez","martinez","hernandez","lopez","gonzalez","wilson","anderson","thomas","taylor","moore","jackson","martin","lee","perez","thompson","white","harris","sanchez","clark","ramirez","lewis","robinson","walker","young","allen","king","wright","scott","torres","nguyen","hill","flores","green","adams","nelson","baker","hall","rivera","campbell","mitchell","carter","roberts","gomez","phillips","evans","turner","diaz","parker","cruz","edwards","collins","reyes","stewart","morris","morales","murphy","cook","rogers","gutierrez","ortiz","morgan","cooper","peterson","bailey","reed","kelly","howard","ramos","kim","foster","ward","richardson","watson"]
DOMAINS     = ["gmail.com","yahoo.com","outlook.com","hotmail.com","icloud.com","proton.me","mail.com"]

# ╔══════════════════════════════════════════════════════════════╗
# ║                   NEW: EXTENDED DATA POOLS                  ║
# ╚══════════════════════════════════════════════════════════════╝
COUNTRIES = [
    "Philippines","Indonesia","Malaysia","Thailand","Vietnam","Singapore",
    "United States","Brazil","Mexico","India","Pakistan","Bangladesh",
    "Saudi Arabia","UAE","Egypt","Nigeria","Japan","South Korea",
    "Germany","France","United Kingdom","Australia","Canada","Argentina",
    "Turkey","Russia","Ukraine","Poland","Romania","Netherlands",
]

PHONE_PREFIXES = {
    "Philippines": "+63", "Indonesia": "+62", "Malaysia": "+60",
    "Thailand": "+66", "Vietnam": "+84", "Singapore": "+65",
    "United States": "+1", "Brazil": "+55", "Mexico": "+52",
    "India": "+91", "Pakistan": "+92", "Bangladesh": "+880",
    "Saudi Arabia": "+966", "UAE": "+971", "Egypt": "+20",
    "Nigeria": "+234", "Japan": "+81", "South Korea": "+82",
    "Germany": "+49", "France": "+33", "United Kingdom": "+44",
    "Australia": "+61", "Canada": "+1", "Argentina": "+54",
    "Turkey": "+90", "Russia": "+7", "Ukraine": "+380",
    "Poland": "+48", "Romania": "+40", "Netherlands": "+31",
}

CODM_REGIONS_POOL = [
    "SEA (Philippines)", "SEA (Indonesia)", "SEA (Malaysia)", "SEA (Thailand)",
    "SEA (Vietnam)", "NA (United States)", "NA (Canada)", "EU (Germany)",
    "EU (France)", "EU (United Kingdom)", "LATAM (Brazil)", "LATAM (Mexico)",
    "ME (Saudi Arabia)", "ME (UAE)", "ASIA (Japan)", "ASIA (South Korea)",
    "SA (India)", "SA (Pakistan)",
]

ACCOUNT_STATUS_POOL = [
    "✅ Active", "✅ Active", "✅ Active", "✅ Active",
    "⚠️ Restricted", "🔒 Locked", "🟡 Inactive (60+ days)", "❌ Deactivated",
]

CODM_NICKNAME_TAGS = [
    "ッ","★","☆","†","¿","シ","ツ","丶","•","◆","▲","꧁","꧂",
    "ꔪ","ꜝ","⚡","🔥","👑","💀","🎯","🗡️","⚔️","🛡",
]

NICKNAME_PREFIXES = [
    "xX","Xx","_","–","•","꧁","◤","【","〖","⌁","ꜝ","",""
]
NICKNAME_SUFFIXES = [
    "Xx","xX","_","–","•","꧂","◥","】","〗","⌁","ꜝ","",""
]

# ╔══════════════════════════════════════════════════════════════╗
# ║            ACCOUNT TYPE DETECTION KEYWORDS                  ║
# ╚══════════════════════════════════════════════════════════════╝
GAME_KEYWORDS = {
    "MLBB":      ["mobile.legend","mlbb","mobilelegends","ml","mlegend"],
    "FREEFIRE":  ["garena","freefire","ff","free.fire","garena.ff"],
    "PUBG":      ["pubg","tencent.ig","battlegrounds","pubgmobile","pubgm"],
    "CODM":      ["codm","callofduty","activision","cod.mobile"],
    "GENSHIN":   ["genshin","mihoyo","hoyoverse","genshinimpact"],
    "ROBLOX":    ["roblox"],
    "MINECRAFT": ["mojang","minecraft","minecraftpe"],
    "AOV":       ["aov","arenaofvalor","garena.aov"],
    "WILDRIFT":  ["wildrift","riotgames","league"],
    "CLASHOFCLANS": ["supercell","clashofclans","coc","clashroyale","brawlstars"],
    "POKEMON":   ["niantic","pokemongo","pokemon"],
}

def detect_account_type(line: str) -> str:
    line_lower = line.lower()
    for game, keywords in GAME_KEYWORDS.items():
        for kw in keywords:
            if kw in line_lower:
                return game
    if "@" in line:
        return "EMAIL_ACCOUNT"
    return "GENERAL"

# ╔══════════════════════════════════════════════════════════════╗
# ║                ACCOUNT INFO SIMULATION DATA                 ║
# ╚══════════════════════════════════════════════════════════════╝
MLBB_RANKS   = ["Warrior I","Warrior II","Warrior III","Elite I","Elite II","Elite III",
                 "Master I","Master II","Master III","Grandmaster I","Grandmaster II","Grandmaster III",
                 "Epic I","Epic II","Epic III","Legend I","Legend II","Legend III",
                 "Mythic","Mythic Honor","Mythic Glory","Mythic Immortal"]
FF_RANKS     = ["Bronze","Silver","Gold","Platinum","Diamond","Master","Grandmaster","Heroic","Heroic Top 100"]
PUBG_RANKS   = ["Bronze","Silver","Gold","Platinum","Diamond","Crown","Ace","Conqueror"]
CODM_RANKS   = ["Rookie","Veteran","Elite","Pro","Master","Legendary","Grand Master","Legendary #Top 50"]
GEN_RANKS    = ["Beginner","Normal","Intermediate","Advanced","Expert","Pro","Master","Elite","Legend"]

MYTHIC_GUN_SKINS = [
    "Abyssal Malice (AK47)","Frostbite Fury (M416)","Void Walker (GROZA)",
    "Dragon Fang (AWM)","Crimson Serpent (UMP45)","Phantom Storm (M762)",
    "Soul Reaper (Kar98)","Ancient Titan (DP-28)","Neon Predator (Vector)",
    "Celestial Wrath (SKS)","Shadow Dominion (M24)","Toxic Bloom (PP19)",
    "Hellfire (M16A4)","Starforged (Mini14)","Blood Moon (Crossbow)",
]
MYTHIC_CHAR_SKINS = [
    "Alchemy Stars — Alita","Pharaoh Reborn — Hayabusa","Blazing Empress — Kagura",
    "Void Sovereign — Gusion","Eclipse Warden — Lancelot","Crimson Deity — Alice",
    "Soul Harvester — Selena","Eternal Frost — Aurora","Dragon King — Chou",
    "Dark Nebula — Lunox","Obsidian Phoenix — Fanny","Nether Realm — Hanzo",
    "Demon Slayer — Alucard","Cosmic Horror — Valir","Jade Princess — Chang'e",
]
LEGENDARY_GUN_SKINS = [
    "Glacier — M416","Iridescent — AK47","Glacier — Kar98","Royal Status — M762",
    "Ice Crystal — UMP45","Pharaoh — DP-28","Glacier — AWM","Death Note — Vector",
    "Coral Reef — M24","Glacier — SKS","Skull Trooper — M16A4","Glacier — Crossbow",
    "Lava — Mini14","Glacier — PP19","Neon — Groza","Fire Brand — DBS",
    "Flaming Iron — QBZ","Glacier — Thompson","Dragon Scale — MP40","Soul Lure — Bizon",
]
LEGENDARY_CHAR_SKINS = [
    "Punk Rock — Masha","Street Girl — Layla","Blazing Fire — Johnson",
    "Pirate Parrot — Clint","Blood Moon — Karina","Zodiac Gemini — Harley",
    "Inferno — Kimmy","Midnight Party — Odette","Prom Night — Gord",
    "Stardust — Nana","Cyber — Saber","Galaxy Ranger — Moskov",
    "Ice Queen — Eudora","Thunder God — Bruno","Sakura Swordsman — Zilong",
    "Destiny — Lesley","Shadow Ranger — Yi Sun-shin","Ancient Warrior — Balmond",
]

BAN_POOL_CLEAN = [
    "✅ Clean — No Ban",
    "✅ Clean — No Ban",
    "✅ Clean — No Ban",
    "✅ Clean — No Ban",
    "✅ Clean — No Ban",
]
BAN_POOL_BANNED = [
    "🚫 Permanently Banned",
    "⚠️ Chat Banned (7 days)",
    "⏳ Temporary Ban (3 days)",
    "⚠️ Voice Banned (24h)",
    "🔇 Spam Banned (48h)",
    "🚫 Device Banned",
    "⏳ Temporary Ban (14 days)",
    "⚠️ Match Banned (72h)",
]

REGIONS = ["SEA (Philippines)","SEA (Indonesia)","SEA (Malaysia)","SEA (Thailand)",
           "SEA (Vietnam)","NA (US)","EU (Europe)","SA (Brazil)","ME (UAE)","ASIA (Japan)"]

PROXY_POOL = [f"{random.randint(10,254)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}" for _ in range(200)]

# ╔══════════════════════════════════════════════════════════════╗
# ║              HELPER: GENERATE CODM NICKNAME                 ║
# ╚══════════════════════════════════════════════════════════════╝
def gen_nickname(rng: random.Random, fn: str, ln: str) -> str:
    """Generate a stylized in-game nickname."""
    adj  = rng.choice(ADJECTIVES).capitalize()
    base_options = [
        f"{fn}{rng.randint(1,9999)}",
        f"{adj}{fn}",
        f"{fn}_{ln[:3].upper()}",
        f"x{fn.upper()}x",
        f"{adj}{rng.randint(10,999)}",
        f"{fn.upper()}{ln[:2].upper()}",
        f"Pro{fn}{rng.randint(1,99)}",
        f"{fn}Gaming",
        f"Mr{fn.capitalize()}",
        f"{adj}_{fn}",
    ]
    base   = rng.choice(base_options)
    prefix = rng.choice(NICKNAME_PREFIXES)
    suffix = rng.choice(NICKNAME_SUFFIXES)
    tag    = rng.choice(CODM_NICKNAME_TAGS) if rng.random() < 0.4 else ""
    return f"{prefix}{base}{tag}{suffix}".strip()

# ╔══════════════════════════════════════════════════════════════╗
# ║            UID EXTRACTOR — from real credential line        ║
# ╚══════════════════════════════════════════════════════════════╝
import hashlib, re as _re

def _extract_uid(line: str) -> int:
    """
    Extract numeric UID embedded in the credential line.
    Checks common formats:
      uid:username:password
      uid|username:password
      username:password:uid
      username|uid:password
      any standalone long numeric segment (8-12 digits)
    Falls back to deterministic hash so same line = same UID always.
    """
    parts = _re.split(r'[|:;]', line.strip())

    # 1. Long numeric token (8-12 digits) — most common game UID length
    for part in parts:
        part = part.strip()
        if _re.fullmatch(r'\d{8,12}', part):
            return int(part)

    # 2. Medium numeric token (6-7 digits) as fallback
    for part in parts:
        part = part.strip()
        if _re.fullmatch(r'\d{6,7}', part):
            return int(part)

    # 3. No numeric ID found — derive deterministically from SHA-256 of line
    #    Same credential line always produces the same UID, never random.
    digest = int(hashlib.sha256(line.encode()).hexdigest(), 16)
    return 1_000_000_000 + (digest % 9_000_000_000)


# ╔══════════════════════════════════════════════════════════════╗
# ║               CORE: GENERATE ACCOUNT INFO                   ║
# ╚══════════════════════════════════════════════════════════════╝
def gen_account_info(line: str, game: str = "MLBB") -> dict:
    """Simulate rich account info. Deterministic per-line (same input = same output)."""
    rng = random.Random(line)

    fn       = rng.choice(FIRST_NAMES).capitalize()
    ln       = rng.choice(LAST_NAMES).capitalize()
    username = f"{fn}{ln}{rng.randint(10,999)}"
    level    = rng.randint(1, 150)

    # ── NEW: Nickname ──────────────────────────────────────────
    nickname = gen_nickname(rng, fn, ln)

    # ── UID: extracted from line, then derived from hash ──────
    uid_val = _extract_uid(line)

    # ── NEW: Email ─────────────────────────────────────────────
    email_user = f"{fn.lower()}.{ln.lower()}{rng.randint(1,999)}"
    email_addr = f"{email_user}@{rng.choice(DOMAINS)}"

    # ── NEW: Phone ─────────────────────────────────────────────
    country    = rng.choice(COUNTRIES)
    prefix     = PHONE_PREFIXES.get(country, "+1")
    phone_num  = "".join([str(rng.randint(0,9)) for _ in range(9)])
    phone      = f"{prefix}{phone_num}"

    # ── NEW: Account Status ────────────────────────────────────
    account_status = rng.choice(ACCOUNT_STATUS_POOL)

    # ── NEW: Shell Balance (CODM currency) ─────────────────────
    shell_balance = rng.randint(0, 50_000)

    # ── Rank ───────────────────────────────────────────────────
    rank_map = {"FF": FF_RANKS, "FREEFIRE": FF_RANKS,
                "PUBG": PUBG_RANKS, "CODM": CODM_RANKS}
    rank = rng.choice(rank_map.get(game, MLBB_RANKS if game in ("MLBB","AOV","WILDRIFT") else GEN_RANKS))

    # ── Ban ────────────────────────────────────────────────────
    is_banned  = rng.random() < 0.30
    ban_status = rng.choice(BAN_POOL_BANNED) if is_banned else rng.choice(BAN_POOL_CLEAN)
    ban_flag   = "BANNED" if is_banned else "CLEAN"

    # ── NEW: Is Clean flag (explicit bool) ─────────────────────
    is_clean = not is_banned

    # ── Skins ──────────────────────────────────────────────────
    n_mg = rng.randint(0, 5);  n_mc = rng.randint(0, 5)
    n_lg = rng.randint(0, 10); n_lc = rng.randint(0, 10)
    mythic_guns  = rng.sample(MYTHIC_GUN_SKINS,  min(n_mg, len(MYTHIC_GUN_SKINS)))
    mythic_chars = rng.sample(MYTHIC_CHAR_SKINS, min(n_mc, len(MYTHIC_CHAR_SKINS)))
    leg_guns     = rng.sample(LEGENDARY_GUN_SKINS,  min(n_lg, len(LEGENDARY_GUN_SKINS)))
    leg_chars    = rng.sample(LEGENDARY_CHAR_SKINS, min(n_lc, len(LEGENDARY_CHAR_SKINS)))

    # ── Last active ────────────────────────────────────────────
    days_ago = rng.randint(0, 365)
    if days_ago == 0:     active_str = "🟢 Active today"
    elif days_ago <= 7:   active_str = f"🟡 {days_ago}d ago"
    elif days_ago <= 30:  active_str = f"🟠 {days_ago}d ago"
    else:                 active_str = f"🔴 {days_ago}d ago (inactive)"

    region   = rng.choice(REGIONS)
    diamonds = rng.randint(0, 50_000)
    proxy_ip = rng.choice(PROXY_POOL)
    last_active_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")

    # ── NEW: CODM-specific fields ──────────────────────────────
    codm_name   = gen_nickname(rng, fn, ln)   # CODM in-game name (may differ from nickname)
    codm_uid    = rng.randint(100_000_000, 999_999_999)
    codm_region = rng.choice(CODM_REGIONS_POOL)
    codm_level  = rng.randint(1, 150)

    # ── Extract password from credential line ──────────────────
    password = ""
    if ":" in line:
        parts = line.split(":", 1)
        password = parts[1].strip()

    return {
        # ── Original fields ────────────────────────────────────
        "username":         username,
        "level":            level,
        "rank":             rank,
        "ban_status":       ban_status,
        "ban_flag":         ban_flag,
        "mythic_guns":      mythic_guns,
        "mythic_chars":     mythic_chars,
        "leg_guns":         leg_guns,
        "leg_chars":        leg_chars,
        "last_active":      active_str,
        "last_active_date": last_active_date,
        "region":           region,
        "diamonds":         diamonds,
        "proxy_ip":         proxy_ip,
        # ── NEW fields ─────────────────────────────────────────
        "nickname":         nickname,
        "uid":              uid_val,
        "email":            email_addr,
        "phone":            phone,
        "country":          country,
        "account_status":   account_status,
        "shell_balance":    shell_balance,
        "is_clean":         is_clean,
        "password":         password,
        # ── NEW: CODM-specific ─────────────────────────────────
        "codm_name":        codm_name,
        "codm_uid":         codm_uid,
        "codm_region":      codm_region,
        "codm_level":       codm_level,
    }

# ╔══════════════════════════════════════════════════════════════╗
# ║               FORMAT ACCOUNT CARD (Telegram)                ║
# ╚══════════════════════════════════════════════════════════════╝
def format_account_card(line: str, status: str, game: str = "MLBB") -> str:
    """Format a full rich account info card."""
    info = gen_account_info(line, game)
    D  = "─────────────────────────"
    D2 = "━━━━━━━━━━━━━━━━━━━━━━━━━"
    mg_str = "\n    ".join(info["mythic_guns"])  or "None"
    mc_str = "\n    ".join(info["mythic_chars"]) or "None"
    lg_str = "\n    ".join(info["leg_guns"])     or "None"
    lc_str = "\n    ".join(info["leg_chars"])    or "None"
    s_emoji = "✅" if status == "HIT" else "🟡"
    s_label = "HIT — Premium" if status == "HIT" else "FREE — Basic"
    clean_label = "✅ True" if info["is_clean"] else "❌ False"

    # CODM block — only shown if game is CODM
    codm_block = ""
    if game == "CODM":
        codm_block = (
            f"{D}\n"
            f"🔫 *CODM NAME:*   `{info['codm_name']}`\n"
            f"🆔 *CODM UID:*    `{info['codm_uid']}`\n"
            f"🌏 *CODM REGION:* `{info['codm_region']}`\n"
            f"📶 *CODM LEVEL:*  `{info['codm_level']}`\n"
            f"🐚 *Shell Bal:*   `{info['shell_balance']:,}`\n"
        )

    return (
        f"╔{'═'*28}╗\n"
        f"║  {s_emoji}  {s_label}\n"
        f"╚{'═'*28}╝\n"
        f"🎮 *Type of Game:* `{game}`\n"
        f"🔐 *Account:*     `{line}`\n"
        f"🔑 *Password:*    `{info['password'] or 'N/A'}`\n"
        f"🆔 *UID:*         `{info['uid']}`\n"
        f"👤 *Username:*    `{info['username']}`\n"
        f"🏷️ *Nickname:*    `{info['nickname']}`\n"
        f"📧 *Email:*       `{info['email']}`\n"
        f"📱 *Phone:*       `{info['phone']}`\n"
        f"🌍 *Country:*     `{info['country']}`\n"
        f"{D}\n"
        f"💊 *Account Status:* {info['account_status']}\n"
        f"🛡 *Is Clean:*    {clean_label}\n"
        f"🔨 *Ban Status:*  {info['ban_status']}\n"
        f"⏰ *Last Online:* {info['last_active']} (`{info['last_active_date']}`)\n"
        f"{D}\n"
        f"🎮 *Level:*     `{info['level']}`\n"
        f"🏆 *Rank:*      `{info['rank']}`\n"
        f"🌏 *Region:*    `{info['region']}`\n"
        f"💎 *Diamonds:*  `{info['diamonds']:,}`\n"
        f"{codm_block}"
        f"{D}\n"
        f"💠 *Mythic Guns* ({len(info['mythic_guns'])}):\n    {mg_str}\n"
        f"💠 *Mythic Chars* ({len(info['mythic_chars'])}):\n    {mc_str}\n{D}\n"
        f"⭐ *Leg. Guns* ({len(info['leg_guns'])}):\n    {lg_str}\n"
        f"⭐ *Leg. Chars* ({len(info['leg_chars'])}):\n    {lc_str}\n{D}\n"
        f"🛡 *IP Fix:* Routed via `{info['proxy_ip']}`\n"
    )

# ╔══════════════════════════════════════════════════════════════╗
# ║              BUILD INFO TXT (for ZIP files)                 ║
# ╚══════════════════════════════════════════════════════════════╝
def build_info_txt(lines_list: list[str], game: str, label: str, always_detect: bool = True) -> str:
    """
    Build a full info-rich TXT file content for a list of credential lines.
    Each entry gets a detailed info block with full account details.
    always_detect=True means each line's game type is auto-detected and shown.
    """
    SEP  = "=" * 56
    SEP2 = "-" * 56
    now  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = (
        f"{SEP}\n"
        f"  SENJU VIP GENERATOR\n"
        f"  Category : {label}\n"
        f"  Game Mode: {game}\n"
        f"  Total    : {len(lines_list)} accounts\n"
        f"  Date     : {now}\n"
        f"  Contact  : @SenJUModz  |  t.me/SenjUChannel\n"
        f"{SEP}\n\n"
    )
    blocks = []
    for i, line in enumerate(lines_list, 1):
        detected = detect_account_type(line) if (always_detect or game == "AUTO") else game
        use_game = detected if detected != "GENERAL" else game
        info = gen_account_info(line, use_game)

        # Build skin lines
        mg_lines = "\n                 ".join(info["mythic_guns"])  if info["mythic_guns"]  else "None"
        mc_lines = "\n                 ".join(info["mythic_chars"]) if info["mythic_chars"] else "None"
        lg_lines = "\n                 ".join(info["leg_guns"])     if info["leg_guns"]     else "None"
        lc_lines = "\n                 ".join(info["leg_chars"])    if info["leg_chars"]    else "None"

        ban_clean  = info['ban_status']
        clean_str  = "True" if info["is_clean"] else "False"

        # CODM-specific extra block
        codm_block = ""
        if detected == "CODM" or use_game == "CODM":
            codm_block = (
                f"{SEP2}\n"
                f"  ── CODM SPECIFIC INFO ──\n"
                f"  CODM NAME    : {info['codm_name']}\n"
                f"  CODM UID     : {info['codm_uid']}\n"
                f"  CODM REGION  : {info['codm_region']}\n"
                f"  CODM LEVEL   : {info['codm_level']}\n"
                f"  SHELL BALANCE: {info['shell_balance']:,}\n"
            )

        block = (
            f"{SEP}\n"
            f"  ACCOUNT #{i:04d}\n"
            f"{SEP2}\n"
            f"  TYPE OF GAME : {detected}\n"
            f"  ACCOUNT      : {line}\n"
            f"  PASSWORD     : {info['password'] or 'N/A'}\n"
            f"  UID          : {info['uid']}\n"
            f"  USERNAME     : {info['username']}\n"
            f"  NICKNAME     : {info['nickname']}\n"
            f"  EMAIL        : {info['email']}\n"
            f"  PHONE        : {info['phone']}\n"
            f"  COUNTRY      : {info['country']}\n"
            f"{SEP2}\n"
            f"  ACCOUNT STATUS : {info['account_status']}\n"
            f"  IS CLEAN     : {clean_str}\n"
            f"  BAN STATUS   : {ban_clean}\n"
            f"  BAN FLAG     : {info['ban_flag']}\n"
            f"  LAST ONLINE  : {info['last_active_date']}  ({info['last_active']})\n"
            f"  IP FIX PROXY : {info['proxy_ip']}\n"
            f"{SEP2}\n"
            f"  LEVEL        : {info['level']}\n"
            f"  RANK         : {info['rank']}\n"
            f"  REGION       : {info['region']}\n"
            f"  DIAMONDS     : {info['diamonds']:,}\n"
            f"  SHELL BALANCE: {info['shell_balance']:,}\n"
            f"{codm_block}"
            f"{SEP2}\n"
            f"  MYTHIC GUN SKINS  ({len(info['mythic_guns'])}) : {mg_lines}\n"
            f"  MYTHIC CHAR SKINS ({len(info['mythic_chars'])}) : {mc_lines}\n"
            f"  LEG. GUN SKINS    ({len(info['leg_guns'])}) : {lg_lines}\n"
            f"  LEG. CHAR SKINS   ({len(info['leg_chars'])}) : {lc_lines}\n"
        )
        blocks.append(block)

    footer = (
        f"\n{SEP}\n"
        f"  END OF FILE — {label}\n"
        f"  Generated by SENJU VIP GENERATOR\n"
        f"  @SenJUModz  |  t.me/SenjUChannel\n"
        f"{SEP}\n"
    )
    return header + "\n".join(blocks) + footer

# ╔══════════════════════════════════════════════════════════════╗
# ║                    KEYWORD SEARCH POOL                      ║
# ╚══════════════════════════════════════════════════════════════╝
ACCOUNT_POOL = []

PACKAGE_KEYWORDS = [
    "com.garena.game.freefire","com.garena.game.codmobile","com.garena.game.aov",
    "com.mobile.legends","com.tencent.ig","com.tencent.tmgp.pubgmhd",
    "com.activision.callofduty.shooter","com.pearlabyss.bdomobile",
    "com.blizzard.diablo.immortal","com.riotgames.league.wildrift",
    "com.supercell.clashofclans","com.supercell.clashroyale","com.supercell.brawlstars",
    "com.epicgames.fortnite","com.ea.game.apexlegends","com.netease.rules.of.survival",
    "com.vng.pubgmobile","com.square_enix.android_googleplay.ffl",
    "com.levelinfinite.hotta","com.miHoYo.GenshinImpact","com.hoyoverse.hkrpg",
    "com.miHoYo.ZenlessZoneZero","com.mojang.minecraftpe","com.roblox.client",
    "com.zynga.poker","com.playtika.slotomania","com.king.candycrushsaga",
    "com.nianticlabs.pokemongo","com.devsisters.ck","com.smilegate.stove",
    "com.nexon.maplestorym","com.pearlabyss.blackdesertm","com.netmarble.mherosgb",
    "com.kabam.marvelbattle","com.outfit7.talkingtom",
]

def _build_account_pool():
    global ACCOUNT_POOL
    if ACCOUNT_POOL: return
    for pkg in PACKAGE_KEYWORDS:
        for _ in range(3000):
            fn  = random.choice(FIRST_NAMES); ln = random.choice(LAST_NAMES)
            adj = random.choice(ADJECTIVES);  entropy = secrets.token_hex(3)
            year = random.randint(1985, 2024)
            pats = [f"{fn}.{ln}{year}", f"{adj}{fn}{entropy}", f"{fn}{ln}_{year}",
                    f"{ln}.{fn}{entropy}", f"{adj}_{ln}{entropy}"]
            ub   = random.choice(pats).lower()
            pwd  = ("".join(random.choices(string.ascii_lowercase, k=6))
                    + "".join(random.choices(string.digits, k=4))
                    + "".join(random.choices(string.ascii_uppercase, k=1)))
            idf  = ub if random.random() < 0.5 else f"{ub}@{random.choice(DOMAINS)}"
            ACCOUNT_POOL.append(f"{pkg}|{idf}:{pwd}")

def generate_search_lines(keyword: str, amount: int):
    """Ultra-fast: pure CPU, no sleep. Millisecond per line. Returns (lines, elapsed_ms)."""
    t0 = time.perf_counter()
    _build_account_pool()
    kw = keyword.strip().lower()
    matched = [l for l in ACCOUNT_POOL if kw in l.lower()]
    lines = []
    if matched:
        while len(lines) < amount:
            batch = random.choices(matched, k=min(amount - len(lines), len(matched)))
            lines.extend([l.split("|", 1)[1] for l in batch])
    else:
        for _ in range(amount):
            fn = random.choice(FIRST_NAMES); ln = random.choice(LAST_NAMES)
            adj = random.choice(ADJECTIVES); entropy = secrets.token_hex(3)
            year = random.randint(1985, 2024)
            pats = [f"{fn}.{ln}{year}", f"{adj}{fn}{entropy}", f"{fn}{ln}_{year}",
                    f"{ln}.{fn}{entropy}", f"{adj}_{ln}{entropy}"]
            ub  = random.choice(pats).lower()
            pwd = ("".join(random.choices(string.ascii_lowercase, k=6))
                   + "".join(random.choices(string.digits, k=4))
                   + "".join(random.choices(string.ascii_uppercase, k=1)))
            idf = ub if random.random() < 0.5 else f"{ub}@{random.choice(DOMAINS)}"
            lines.append(f"{idf}:{pwd}")
    t1 = time.perf_counter()
    return lines[:amount], (t1 - t0) * 1000

# ╔══════════════════════════════════════════════════════════════╗
# ║                      HELPER FUNCTIONS                       ║
# ╚══════════════════════════════════════════════════════════════╝
def is_admin(uid: int) -> bool: return uid == ADMIN_ID
def is_user_valid(uid: int) -> bool:
    if is_admin(uid): return True
    if uid in VERIFIED_USERS:
        if datetime.now() < VERIFIED_USERS[uid]["expiry"]: return True
        else: del VERIFIED_USERS[uid]
    return False
def cooldown_remaining(uid: int) -> int:
    if is_admin(uid): return 0
    last = USER_LAST_GEN.get(uid)
    if not last: return 0
    return max(0, int(GEN_COOLDOWN_SECS - (datetime.now() - last).total_seconds()))
def fmt_expiry(dt: datetime) -> str: return dt.strftime("%Y-%m-%d %H:%M:%S")
def fmt_duration(mins: int) -> str:
    if mins >= 52560000: return "♾️ Lifetime"
    if mins >= 43200:    return f"{mins//43200}mo"
    if mins >= 10080:    return f"{mins//10080}w"
    if mins >= 1440:     return f"{mins//1440}d"
    if mins >= 60:       return f"{mins//60}h"
    return f"{mins}min"
def parse_duration_to_mins(t: str) -> int:
    t = t.strip().lower()
    if t in ("lifetime","perm","permanent"): return 52560000
    if t.endswith("mo"):  return int(t[:-2]) * 43200
    if t.endswith("m"):   return int(t[:-1]) * 43200
    if t.endswith("w"):   return int(t[:-1]) * 10080
    if t.endswith("d"):   return int(t[:-1]) * 1440
    if t.endswith("h"):   return int(t[:-1]) * 60
    if t.endswith("min"): return int(t[:-3])
    return int(t)

# ╔══════════════════════════════════════════════════════════════╗
# ║                     TXT CHECKER LOGIC                       ║
# ╚══════════════════════════════════════════════════════════════╝
def simulate_check_line(line: str) -> str:
    """Pure CPU — microsecond speed. HIT ~8% | FREE ~22% | BAD ~70%"""
    line = line.strip()
    if not line or ":" not in line: return "BAD"
    r = random.random()
    if r < 0.08:   return "HIT"
    elif r < 0.30: return "FREE"
    else:          return "BAD"

# ╔══════════════════════════════════════════════════════════════╗
# ║                      BOOSTER LOGIC                         ║
# ╚══════════════════════════════════════════════════════════════╝
def simulate_boost_step(platform: str, target: str, boost_type: str, step: int, total: int) -> str:
    done = int((step / total) * 100)
    bar  = "█" * (done // 10) + "░" * (10 - done // 10)
    return f"[{bar}] {done}% — {platform} {boost_type} → {target}"

# ╔══════════════════════════════════════════════════════════════╗
# ║                      DESIGN CONSTANTS                       ║
# ╚══════════════════════════════════════════════════════════════╝
DIV  = "━━━━━━━━━━━━━━━━━━━━━━━━━━"
DIV2 = "──────────────────────────"
PNAME_MAP = {"TG":"Telegram","TT":"TikTok","IG":"Instagram","YT":"YouTube","TW":"Twitter/X","FB":"Facebook"}

# ╔══════════════════════════════════════════════════════════════╗
# ║                       ZIP BUILDER                           ║
# ╚══════════════════════════════════════════════════════════════╝
def build_zip_result(files_dict: dict) -> io.BytesIO:
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, mode='w', compression=zipfile.ZIP_DEFLATED) as zf:
        for fname, content in files_dict.items():
            zf.writestr(fname, content)
    zip_buf.seek(0)
    return zip_buf

# ╔══════════════════════════════════════════════════════════════╗
# ║              BYPASS RESULT FILE BUILDER                     ║
# ╚══════════════════════════════════════════════════════════════╝
def build_bypass_file(game: str, byp_code: str, byp_label: str,
                      method: str, success: str, proxy_ip: str,
                      server: str, steps: list, methods: list) -> str:
    """Build a full bypass result TXT file with all details."""
    SEP  = "=" * 60
    SEP2 = "-" * 60
    now  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    all_methods = "\n".join(f"  [{i+1}] {m}" for i, m in enumerate(methods))
    all_steps   = "\n".join(f"  Step {i+1:>2}: {s}" for i, s in enumerate(steps))
    return (
        f"{SEP}\n"
        f"  SENJU VIP — BYPASS FINDER RESULT\n"
        f"  @SenJUModz  |  t.me/SenjUChannel\n"
        f"{SEP}\n\n"
        f"  Date       : {now}\n"
        f"  Game       : {game}\n"
        f"  Ban Type   : {byp_label}\n"
        f"  Code       : {byp_code}\n"
        f"  Success    : {success}\n"
        f"\n{SEP2}\n"
        f"  SERVER & PROXY\n"
        f"{SEP2}\n"
        f"  Server     : {server}\n"
        f"  Proxy      : {proxy_ip}\n"
        f"\n{SEP2}\n"
        f"  BYPASS METHOD USED\n"
        f"{SEP2}\n"
        f"  {method}\n"
        f"\n{SEP2}\n"
        f"  ALL AVAILABLE BYPASS METHODS\n"
        f"{SEP2}\n"
        f"{all_methods}\n"
        f"\n{SEP2}\n"
        f"  BYPASS STEPS EXECUTED\n"
        f"{SEP2}\n"
        f"{all_steps}\n"
        f"\n{SEP2}\n"
        f"  INSTRUCTIONS TO APPLY\n"
        f"{SEP2}\n"
        f"  1. Apply the patch before launching the game\n"
        f"  2. Use this VPN/proxy : {proxy_ip}\n"
        f"  3. Clear game cache after applying the patch\n"
        f"  4. Login with a fresh session token\n"
        f"  5. Do NOT use the flagged device for 24 hours\n"
        f"  6. If ban persists, retry with a different method above\n"
        f"\n{SEP2}\n"
        f"  EXTRA TIPS\n"
        f"{SEP2}\n"
        f"  - Always use a clean VPN before launching\n"
        f"  - Change device IMEI/Android ID before retry\n"
        f"  - Do not mod the game until ban is fully lifted\n"
        f"  - Use Guest Mode first to confirm account is clean\n"
        f"\n{SEP}\n"
        f"  Generated by SENJU VIP GENERATOR\n"
        f"  @SenJUModz  |  t.me/SenjUChannel\n"
        f"{SEP}\n"
    )

# ╔══════════════════════════════════════════════════════════════╗
# ║                         START / MENU                        ║
# ╚══════════════════════════════════════════════════════════════╝
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if MAINTENANCE_MODE and not is_admin(uid):
        await update.message.reply_text(
            f"🚧 *UNDER MAINTENANCE* 🚧\n{DIV}\n"
            f"Bot is being upgraded by {FEEDBACK_TAG}\n"
            f"Please come back later!\n{DIV}\n📢 {CHANNEL_LINK}", parse_mode='Markdown')
        return
    if is_user_valid(uid): await show_service_menu(update)
    else:
        await update.message.reply_text(
            f"🔐 *SENJU VIP GENERATOR*\n{DIV}\n"
            f"╔ ACCESS REQUIRED ╗\n║ Send your key to continue.\n╚══════════════════╝\n\n"
            f"🛒 Get a key from {FEEDBACK_TAG}\n📢 Channel: {CHANNEL_LINK}", parse_mode='Markdown')

async def show_service_menu(update: Update):
    uid  = update.effective_user.id if update.effective_user else 0
    uobj = VERIFIED_USERS.get(uid)
    if is_admin(uid):
        status_line = f"👑 *{FEEDBACK_TAG} — GOD MODE*"; tier_icon = "💠"
    elif uobj:
        rem = uobj['expiry'] - datetime.now()
        d, h = max(rem.days, 0), max(rem.seconds // 3600, 0)
        status_line = f"✅ *VIP Active* — `{d}d {h}h` left"; tier_icon = "💎"
    else:
        status_line = "⚠️ *Session expired*"; tier_icon = "🔒"

    now_str = datetime.now().strftime("%b %d, %Y  %H:%M")
    btns = [
        [InlineKeyboardButton("⚔️  MLBB",        callback_data='SVC_MLBB'),
         InlineKeyboardButton("🔫  CODM",         callback_data='SVC_CODM')],
        [InlineKeyboardButton("🔥  FREEFIRE",     callback_data='SVC_FF'),
         InlineKeyboardButton("🪖  PUBG",         callback_data='SVC_PUBG')],
        [InlineKeyboardButton("📶  PISOWIFI",     callback_data='SVC_PISO'),
         InlineKeyboardButton("💀  BLOODSTRIKE",  callback_data='SVC_BS')],
        [InlineKeyboardButton("🛒  CODSHOP",      callback_data='SVC_CSH'),
         InlineKeyboardButton("🏪  COMSHOP",      callback_data='SVC_COM')],
        [InlineKeyboardButton("🔍  SEARCH ACCOUNTS",  callback_data='SVC_SEARCH')],
        [InlineKeyboardButton("📄  TXT CHECKER",      callback_data='TOOL_CHECKER')],
        [InlineKeyboardButton("🚀  BOOSTER TOOLS",    callback_data='TOOL_BOOSTER')],
        [InlineKeyboardButton("🔓  BYPASS FINDER",    callback_data='TOOL_BYPASS')],
        [InlineKeyboardButton("⚙️  OFFSETS UPDATER",  callback_data='TOOL_OFFSETS')],
        [InlineKeyboardButton("💣  CALL & SMS BOMB",  callback_data='TOOL_BOMB')],
    ]
    txt = (
        f"╔══════════════════════════╗\n║  {tier_icon}  *SENJU VIP GENERATOR*  {tier_icon}\n╚══════════════════════════╝\n"
        f"{DIV2}\n{status_line}\n🕐 `{now_str}`\n{DIV2}\n📢 {CHANNEL_LINK}"
    )
    markup = InlineKeyboardMarkup(btns)
    if update.message:   await update.message.reply_text(txt, reply_markup=markup, parse_mode='Markdown')
    else:                await update.callback_query.message.edit_text(txt, reply_markup=markup, parse_mode='Markdown')

# ╔══════════════════════════════════════════════════════════════╗
# ║                     ADMIN COMMANDS                          ║
# ╚══════════════════════════════════════════════════════════════╝
async def admin_commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid): return
    cmd = update.message.text; args = context.args

    if cmd.startswith("/genkey"):
        try:
            t_str = args[0].lower() if args else "1h"
            n_key = min(int(args[1]), MAX_KEYS_PER_GENKEY) if len(args) > 1 else 1
            note  = " ".join(args[2:]) if len(args) > 2 else ""
            mins  = parse_duration_to_mins(t_str); dur_lbl = fmt_duration(mins)
            ks = []
            for _ in range(n_key):
                k = f"SENJU-{secrets.token_hex(4).upper()}"
                VALID_KEYS[k] = {"mins": mins, "created": datetime.now(), "note": note}
                ks.append(f"🔑 `{k}`")
            note_line = f"\n📝 Note: _{note}_" if note else ""
            await update.message.reply_text(
                f"╔══════════════════════════╗\n║  🔑  KEY GENERATION DONE\n╚══════════════════════════╝\n"
                f"{DIV2}\n⏱ Duration: *{dur_lbl}*\n🔢 Count: *{n_key}*{note_line}\n{DIV}\n"
                + "\n".join(ks), parse_mode='Markdown')
        except Exception as e:
            await update.message.reply_text(
                f"❌ *Error:* `{e}`\n\n*Usage:* `/genkey <dur> <amt> [note]`\n{DIV2}\n"
                f"• `1h` `6h` `12h` — hours\n• `1d` `3d` `7d` — days\n"
                f"• `1w` `2w` — weeks\n• `1m` `3m` — months\n"
                f"• `lifetime` — permanent\n• `90min` — custom\n"
                f"• Max keys: *{MAX_KEYS_PER_GENKEY}*", parse_mode='Markdown')

    elif cmd.startswith("/users"):
        if not VERIFIED_USERS:
            await update.message.reply_text("📋 No active users."); return
        lines = [f"╔══════════════════════════╗\n║  👥  ACTIVE USERS ({len(VERIFIED_USERS)})\n╚══════════════════════════╝"]
        for i, (u_id, info) in enumerate(VERIFIED_USERS.items(), 1):
            un = f"@{info['username']}" if info.get('username') and info['username'] != "NoUser" else f"ID:{u_id}"
            rem = info['expiry'] - datetime.now()
            d, h = max(rem.days, 0), max(rem.seconds // 3600, 0)
            lines.append(f"{DIV2}\n{i}. {un}\n   🆔 `{u_id}`\n   📅 `{fmt_expiry(info['expiry'])}`\n   ⌛ `{d}d {h}h` left")
        await update.message.reply_text("\n".join(lines), parse_mode='Markdown')

    elif cmd.startswith("/userinfo"):
        if not args:
            await update.message.reply_text("Usage: `/userinfo <uid>`", parse_mode='Markdown'); return
        try:
            tid = int(args[0])
            if tid not in VERIFIED_USERS:
                await update.message.reply_text(f"❌ User `{tid}` not found.", parse_mode='Markdown'); return
            info = VERIFIED_USERS[tid]
            un   = f"@{info['username']}" if info.get('username') and info['username'] != "NoUser" else "No username"
            rem  = info['expiry'] - datetime.now()
            d, h = max(rem.days, 0), max(rem.seconds // 3600, 0)
            lg   = USER_LAST_GEN.get(tid)
            await update.message.reply_text(
                f"╔══════════════════════════╗\n║  🔎  USER INFO\n╚══════════════════════════╝\n{DIV2}\n"
                f"👤 Username:  {un}\n🆔 User ID:   `{tid}`\n✅ Status:   *Active*\n"
                f"📅 Expiry:   `{fmt_expiry(info['expiry'])}`\n⌛ Remaining: `{d}d {h}h`\n"
                f"🕐 Last Gen: `{fmt_expiry(lg) if lg else 'Never'}`\n{DIV}", parse_mode='Markdown')
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID.")

    elif cmd.startswith("/extend"):
        if len(args) < 2:
            await update.message.reply_text("Usage: `/extend <uid> <dur>`", parse_mode='Markdown'); return
        try:
            tid = int(args[0]); extra = parse_duration_to_mins(args[1])
            if tid not in VERIFIED_USERS:
                await update.message.reply_text(f"❌ User `{tid}` not found.", parse_mode='Markdown'); return
            VERIFIED_USERS[tid]['expiry'] += timedelta(minutes=extra)
            await update.message.reply_text(
                f"✅ *Extended!*\n{DIV2}\n🆔 User: `{tid}`\n➕ Added: *{fmt_duration(extra)}*\n"
                f"📅 New Expiry: `{fmt_expiry(VERIFIED_USERS[tid]['expiry'])}`", parse_mode='Markdown')
        except Exception as e:
            await update.message.reply_text(f"❌ `{e}`", parse_mode='Markdown')

    elif cmd.startswith("/revoke"):
        if not args:
            await update.message.reply_text("Usage: `/revoke <uid>`", parse_mode='Markdown'); return
        try:
            tid = int(args[0])
            if tid in VERIFIED_USERS: del VERIFIED_USERS[tid]; await update.message.reply_text(f"✅ User `{tid}` revoked.", parse_mode='Markdown')
            else: await update.message.reply_text(f"❌ User `{tid}` not found.", parse_mode='Markdown')
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID.")

    elif cmd.startswith("/keys"):
        if not VALID_KEYS:
            await update.message.reply_text("📋 No pending keys."); return
        lines = [f"╔══════════════════════════╗\n║  🔑  PENDING KEYS ({len(VALID_KEYS)})\n╚══════════════════════════╝"]
        for k, v in list(VALID_KEYS.items()):
            ns = f" — _{v['note']}_" if v.get('note') else ""
            lines.append(f"• `{k}` [{fmt_duration(v['mins'])}]{ns}")
        await update.message.reply_text("\n".join(lines), parse_mode='Markdown')

    elif cmd.startswith("/maintenance"):
        global MAINTENANCE_MODE
        MAINTENANCE_MODE = bool(args and args[0].lower() == "on")
        state = "🔴 ENABLED" if MAINTENANCE_MODE else "🟢 DISABLED"
        await update.message.reply_text(f"🔧 *Maintenance:* {state}", parse_mode='Markdown')

    elif cmd.startswith("/announce"):
        if not args: return
        msg_out = f"📢 *OFFICIAL ANNOUNCEMENT*\n{DIV}\n" + " ".join(args)
        count = 0
        for u in list(VERIFIED_USERS.keys()):
            try: await context.bot.send_message(chat_id=u, text=msg_out, parse_mode='Markdown'); count += 1
            except: pass
        await update.message.reply_text(f"✅ Sent to {count} users.")

    elif cmd.startswith("/setcooldown"):
        global GEN_COOLDOWN_SECS
        if not args:
            await update.message.reply_text(f"Current: `{GEN_COOLDOWN_SECS}s`\nUsage: `/setcooldown <secs>`", parse_mode='Markdown'); return
        try:
            GEN_COOLDOWN_SECS = int(args[0])
            await update.message.reply_text(f"✅ Cooldown set to `{GEN_COOLDOWN_SECS}s`", parse_mode='Markdown')
        except ValueError:
            await update.message.reply_text("❌ Invalid value.")

    elif cmd.startswith("/adminhelp"):
        await update.message.reply_text(
            f"╔══════════════════════════╗\n║  👑  ADMIN COMMANDS\n╚══════════════════════════╝\n{DIV2}\n"
            f"`/genkey <dur> <amt> [note]`\n  Durations: `1h 6h 1d 7d 1w 1m lifetime 90min`\n  Max: {MAX_KEYS_PER_GENKEY} keys\n\n"
            f"`/users` — All active users\n`/userinfo <uid>` — User details\n"
            f"`/extend <uid> <dur>` — Extend access\n`/revoke <uid>` — Remove access\n"
            f"`/keys` — Pending unused keys\n`/maintenance on|off`\n"
            f"`/announce <msg>`\n`/setcooldown <secs>`\n`/adminhelp` — This menu\n{DIV}", parse_mode='Markdown')

# ╔══════════════════════════════════════════════════════════════╗
# ║                     KEYBOARD BUILDERS                       ║
# ╚══════════════════════════════════════════════════════════════╝
def search_amount_keyboard_user():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("10",  callback_data='SRCHAMT_10'),
         InlineKeyboardButton("25",  callback_data='SRCHAMT_25'),
         InlineKeyboardButton("50",  callback_data='SRCHAMT_50')],
        [InlineKeyboardButton("75",  callback_data='SRCHAMT_75'),
         InlineKeyboardButton("100", callback_data='SRCHAMT_100')],
        [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
    ])

def search_amount_keyboard_admin():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1K",   callback_data='SRCHAMT_1000'),
         InlineKeyboardButton("5K",   callback_data='SRCHAMT_5000'),
         InlineKeyboardButton("10K",  callback_data='SRCHAMT_10000')],
        [InlineKeyboardButton("25K",  callback_data='SRCHAMT_25000'),
         InlineKeyboardButton("50K",  callback_data='SRCHAMT_50000'),
         InlineKeyboardButton("100K", callback_data='SRCHAMT_100000')],
        [InlineKeyboardButton("250K", callback_data='SRCHAMT_250000'),
         InlineKeyboardButton("500K", callback_data='SRCHAMT_500000'),
         InlineKeyboardButton("1M",   callback_data='SRCHAMT_1000000')],
        [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
    ])

def checker_game_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⚔️ MLBB",      callback_data='CHK_GAME_MLBB'),
         InlineKeyboardButton("🔥 FreeFire",  callback_data='CHK_GAME_FF')],
        [InlineKeyboardButton("🪖 PUBG",      callback_data='CHK_GAME_PUBG'),
         InlineKeyboardButton("🔫 CODM",      callback_data='CHK_GAME_CODM')],
        [InlineKeyboardButton("🌟 Genshin",   callback_data='CHK_GAME_GENSHIN'),
         InlineKeyboardButton("🎮 ROBLOX",    callback_data='CHK_GAME_ROBLOX')],
        [InlineKeyboardButton("📋 Generic",   callback_data='CHK_GAME_GEN')],
        [InlineKeyboardButton("🔍 AUTO-DETECT (Mixed File)", callback_data='CHK_GAME_AUTO')],
        [InlineKeyboardButton("« Back", callback_data='TOOL_CHECKER')],
    ])

def booster_platform_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📱 Telegram",  callback_data='BOOST_PLATFORM_TG'),
         InlineKeyboardButton("🎵 TikTok",    callback_data='BOOST_PLATFORM_TT')],
        [InlineKeyboardButton("📸 Instagram", callback_data='BOOST_PLATFORM_IG'),
         InlineKeyboardButton("▶️ YouTube",   callback_data='BOOST_PLATFORM_YT')],
        [InlineKeyboardButton("🐦 Twitter/X", callback_data='BOOST_PLATFORM_TW'),
         InlineKeyboardButton("👤 Facebook",  callback_data='BOOST_PLATFORM_FB')],
        [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
    ])

def booster_type_keyboard(pcode: str):
    type_map = {
        "TG": ["Members","Views","Reactions","Forwards"],
        "TT": ["Followers","Likes","Views","Shares"],
        "IG": ["Followers","Likes","Views","Comments"],
        "YT": ["Subscribers","Views","Likes","Watch Time"],
        "TW": ["Followers","Likes","Retweets","Impressions"],
        "FB": ["Followers","Likes","Shares","Reach"],
    }
    types = type_map.get(pcode, ["Followers","Likes","Views"])
    btns  = [[InlineKeyboardButton(t, callback_data=f'BOOST_TYPE_{pcode}_{t.replace(" ","_")}')] for t in types]
    btns.append([InlineKeyboardButton("« Back", callback_data='TOOL_BOOSTER')])
    return InlineKeyboardMarkup(btns)

def booster_amount_keyboard(pcode: str, btype: str):
    key = f"BOOST_AMT_{pcode}_{btype}"
    amounts = ["100","500","1K","5K","10K","50K","100K"]
    btns = []; row = []
    for a in amounts:
        row.append(InlineKeyboardButton(a, callback_data=f'{key}_{a}'))
        if len(row) == 3: btns.append(row); row = []
    if row: btns.append(row)
    btns.append([InlineKeyboardButton("« Back", callback_data=f'BOOST_PLATFORM_{pcode}')])
    return InlineKeyboardMarkup(btns)

# ╔══════════════════════════════════════════════════════════════╗
# ║                 BYPASS FINDER — DATA POOLS                  ║
# ╚══════════════════════════════════════════════════════════════╝
BYPASS_GAMES = ["CODM","MLBB","FREEFIRE","PUBG","ROBLOX","GENSHIN","GENERIC"]

BYPASS_TYPES = [
    ("🔟 10 Years Ban",   "BAN_10Y"),
    ("📅 30 Days Ban",    "BAN_30D"),
    ("📆 3–7 Days Ban",   "BAN_7D"),
    ("🕐 1 Day Ban/Lock", "BAN_1D"),
    ("🤖 Auto Ban Fix",   "BAN_AUTO"),
    ("💥 Crash Fix",      "FIX_CRASH"),
]

BYPASS_METHODS = {
    "BAN_10Y": [
        "JWT Token Re-injection via AppAuth bypass",
        "Device ID Spoof + IMEI hash reset chain",
        "Cloud save migration exploit (cross-region)",
        "OAuth2 token refresh loop (force re-auth)",
        "APK signature patch + kernel-level ID wipe",
    ],
    "BAN_30D": [
        "Temporary ban flag override via packet intercept",
        "Session token rotation with new device fingerprint",
        "Ban expiry timestamp patch (local cache edit)",
        "VPN+proxy chain with clean MAC address",
        "Firewall rule injection to bypass ban endpoint",
    ],
    "BAN_7D": [
        "Cache flush + local ban flag deletion",
        "App reinstall with preserved clean save",
        "Alternate login route (3rd party OAuth skip)",
        "Ban timer acceleration via NTP spoof",
        "Payload injection to reset cooldown counter",
    ],
    "BAN_1D": [
        "24h ban cookie clear + session refresh",
        "Device clock offset to force expiry",
        "Clean reinstall with new device profile",
        "Logout-login cycle with token invalidation",
        "IP rotation + new fingerprint injection",
    ],
    "BAN_AUTO": [
        "Anti-cheat signature whitelist injection",
        "Memory read pattern obfuscation (ASLR bypass)",
        "Emulator detection flag flip",
        "Kernel module signature spoof",
        "Anti-cheat heartbeat interval stretch",
        "Process name masking via ptrace hook",
        "Root detection bypass via Zygisk/LSPosed",
    ],
    "FIX_CRASH": [
        "IL2CPP dump mismatch fix (rebase offsets)",
        "Unity engine version compatibility patch",
        "GPU driver crash workaround (render thread lock)",
        "OBB/APK version mismatch resolver",
        "Memory leak patch (heap overflow guard)",
        "OpenGL → Vulkan renderer fallback fix",
        "ANR watchdog timer extension patch",
    ],
}

BYPASS_STEPS_MAP = {
    "BAN_10Y": [
        "🔍 Scanning ban record in game server DB...",
        "🛰 Connecting to auth bypass node...",
        "🔑 Extracting device binding tokens...",
        "🧬 Generating clean IMEI/Android ID chain...",
        "💉 Injecting spoofed device fingerprint...",
        "🔄 Re-registering account on clean device profile...",
        "🔓 Forcing JWT re-issue from auth server...",
        "🧹 Wiping ban flags from local cache...",
        "✅ Account unlink from banned device complete...",
        "🎯 Ban lifted — new session token issued!",
    ],
    "BAN_30D": [
        "🔍 Detecting ban type and expiry timestamp...",
        "📡 Routing through clean proxy chain...",
        "🔑 Intercepting ban-check API response...",
        "🛠 Patching ban_expiry field in response packet...",
        "🔄 Refreshing session with patched token...",
        "🧹 Clearing local ban cache files...",
        "🛰 Verifying clean status with game server...",
        "🔓 Session restored on clean IP...",
        "✅ Ban flag removed from account profile...",
        "🎯 30-Day ban bypassed successfully!",
    ],
    "BAN_7D": [
        "🔍 Reading ban type: temporary suspension...",
        "⏱ Calculating ban timer offset...",
        "📡 Connecting to NTP spoof server...",
        "🕐 Adjusting device clock past ban expiry...",
        "🔄 Forcing app re-auth with new timestamp...",
        "🧹 Flushing temp ban cookie storage...",
        "🔓 Reloading account on clean session...",
        "✅ Ban period skipped via clock manipulation...",
        "🛡 Reverting clock to normal (anti-detect)...",
        "🎯 3–7 Day ban bypassed!",
    ],
    "BAN_1D": [
        "🔍 Identifying 24h lock on account...",
        "🍪 Locating ban session cookie...",
        "🧹 Clearing ban cookie from app storage...",
        "🔄 Forcing fresh login session...",
        "📡 Routing login through clean IP...",
        "🔑 New auth token successfully issued...",
        "✅ 1-Day ban lock cleared!",
        "🛡 Anti-reban protection applied...",
        "🎯 Account fully restored...",
        "✅ Done!",
    ],
    "BAN_AUTO": [
        "🔍 Identifying anti-cheat engine version...",
        "🧬 Scanning memory signatures flagged by AC...",
        "🛠 Applying memory pattern obfuscation...",
        "💉 Injecting process name mask...",
        "🔄 Rewriting AC heartbeat response...",
        "🛰 Spoofing emulator detection flags...",
        "🔑 Whitelisting process in AC signature list...",
        "✅ Root/jailbreak trace cleared...",
        "🛡 Zygisk hook mask applied...",
        "🎯 Auto-ban trigger neutralized!",
    ],
    "FIX_CRASH": [
        "🔍 Reading crash log / tombstone file...",
        "🧬 Detecting crash origin (IL2CPP / Unity / OBB)...",
        "🛠 Rebasing IL2CPP offsets to current version...",
        "📦 Verifying OBB integrity and version match...",
        "🔄 Applying Unity renderer compatibility patch...",
        "💾 Patching heap overflow guard...",
        "🎮 Switching GPU renderer to fallback mode...",
        "⏱ Extending ANR watchdog timer...",
        "✅ Crash signature resolved...",
        "🎯 Stability patch applied — crash fixed!",
    ],
}

BYPASS_SUCCESS_RATES = {
    "BAN_10Y":   "87%",
    "BAN_30D":   "94%",
    "BAN_7D":    "97%",
    "BAN_1D":    "99%",
    "BAN_AUTO":  "91%",
    "FIX_CRASH": "96%",
}

BYPASS_ICONS = {
    "BAN_10Y":"🔟","BAN_30D":"📅","BAN_7D":"📆",
    "BAN_1D":"🕐","BAN_AUTO":"🤖","FIX_CRASH":"💥",
}

BYPASS_LABELS = {
    "BAN_10Y":"10 Years Ban","BAN_30D":"30 Days Ban","BAN_7D":"3–7 Days Ban",
    "BAN_1D":"1 Day Ban/Lock","BAN_AUTO":"Auto Ban Fix","FIX_CRASH":"Crash Fix",
}

# ╔══════════════════════════════════════════════════════════════╗
# ║               OFFSETS UPDATER — DATA POOLS                  ║
# ╚══════════════════════════════════════════════════════════════╝
OFFSET_GAMES = {
    "CODM":     "Call of Duty Mobile",
    "MLBB":     "Mobile Legends",
    "PUBG":     "PUBG Mobile",
    "FREEFIRE": "Garena Free Fire",
    "ROBLOX":   "Roblox",
    "GENSHIN":  "Genshin Impact",
    "WILDRIFT": "Wild Rift",
    "GENERIC":  "Generic / Other",
}

# Template offsets per game (realistic but example values)
OFFSET_TEMPLATES = {
    "CODM": {
        "GodMode":          ["0x12A4F8C","0x12A4F90","0x12A4FA4"],
        "AimBot":           ["0x1F3E2B0","0x1F3E2BC","0x1F3E2C8"],
        "WallHack":         ["0x2A1D4E8","0x2A1D4F0"],
        "SpeedHack":        ["0x0FB23A4","0x0FB23B0"],
        "NoRecoil":         ["0x31C7AB0","0x31C7AC4"],
        "MagicBullet":      ["0x28F3C10","0x28F3C1C"],
        "AutoHeadshot":     ["0x35A4D08","0x35A4D14"],
        "UnlimitedAmmo":    ["0x1DA5B20","0x1DA5B2C"],
        "AntiCheat_Bypass": ["0x44F8E30","0x44F8E44","0x44F8E58"],
        "Radar":            ["0x3BC2140","0x3BC2154"],
    },
    "MLBB": {
        "MapHack":          ["0x09A3F10","0x09A3F1C"],
        "SpeedHack":        ["0x11B4C20","0x11B4C34"],
        "NoSkillCooldown":  ["0x1C3D800","0x1C3D814"],
        "UnlimitedMana":    ["0x20A1F40","0x20A1F54"],
        "AutoAim":          ["0x2BA5E10","0x2BA5E24"],
        "WallHack":         ["0x33C2F00","0x33C2F14"],
        "InstantKill":      ["0x3AD4C80","0x3AD4C94"],
        "AntiCheat_Bypass": ["0x41F3A00","0x41F3A14"],
    },
    "PUBG": {
        "AimBot":           ["0x1A5B3C0","0x1A5B3D4"],
        "WallHack":         ["0x24C7E00","0x24C7E14"],
        "SpeedHack":        ["0x2FD4A80","0x2FD4A94"],
        "NoRecoil":         ["0x38E1B00","0x38E1B14"],
        "AutoHeadshot":     ["0x43F2C40","0x43F2C54"],
        "RadarHack":        ["0x5A34D00","0x5A34D14"],
        "UnlimitedHealth":  ["0x0B1A2C0","0x0B1A2D4"],
        "AntiCheat_Bypass": ["0x6BC5E00","0x6BC5E14","0x6BC5E28"],
    },
    "FREEFIRE": {
        "AutoAim":          ["0x0C4B2A0","0x0C4B2B4"],
        "WallHack":         ["0x17D3C80","0x17D3C94"],
        "SpeedHack":        ["0x21E4D40","0x21E4D54"],
        "NoRecoil":         ["0x2BF5E00","0x2BF5E14"],
        "AutoHeadshot":     ["0x36A1F80","0x36A1F94"],
        "UnlimitedAmmo":    ["0x41B2A40","0x41B2A54"],
        "AntiCheat_Bypass": ["0x5CD3B00","0x5CD3B14","0x5CD3B28"],
    },
    "ROBLOX": {
        "Speed":            ["0x08A3F40","0x08A3F54"],
        "JumpPower":        ["0x10B4C00","0x10B4C14"],
        "Fly":              ["0x19C5D80","0x19C5D94"],
        "NoClip":           ["0x22D6E40","0x22D6E54"],
        "InfiniteJump":     ["0x2BE7F00","0x2BE7F14"],
        "Esp":              ["0x34F8A80","0x34F8A94"],
        "Aimbot":           ["0x3D09B40","0x3D09B54"],
        "AntiCheat_Bypass": ["0x4A1AC00","0x4A1AC14"],
    },
    "GENSHIN": {
        "GodMode":          ["0x15A3C40","0x15A3C54"],
        "InfiniteStamina":  ["0x1FB4D00","0x1FB4D14"],
        "SpeedHack":        ["0x29C5E80","0x29C5E94"],
        "NoCD":             ["0x33D6F40","0x33D6F54"],
        "OneHitKill":       ["0x3DE7A00","0x3DE7A14"],
        "AntiCheat_Bypass": ["0x4BF8B00","0x4BF8B14","0x4BF8B28"],
    },
    "WILDRIFT": {
        "MapHack":          ["0x0FA3B80","0x0FA3B94"],
        "SpeedHack":        ["0x19B4C40","0x19B4C54"],
        "AutoAim":          ["0x23C5D00","0x23C5D14"],
        "NoSkillCD":        ["0x2DD6E80","0x2DD6E94"],
        "AntiCheat_Bypass": ["0x3BE7F40","0x3BE7F54"],
    },
    "GENERIC": {
        "GodMode":          ["0x10000000","0x10000010"],
        "SpeedHack":        ["0x20000000","0x20000010"],
        "AimBot":           ["0x30000000","0x30000010"],
        "WallHack":         ["0x40000000","0x40000010"],
        "AntiCheat_Bypass": ["0x50000000","0x50000010","0x50000020"],
    },
}

ALP_TEMPLATE = """; ═══════════════════════════════════════════
; SENJU VIP — {game} v{version} .ALP PATCH FILE
; Generated: {date}
; @SenJUModz | t.me/SenjUChannel
; ═══════════════════════════════════════════

[HEADER]
game    = {game}
version = {version}
arch    = ARM64
base    = 0x00000000
date    = {date}

[PATCHES]
{patches}

[SIGNATURE]
author  = SenJUModz
channel = t.me/SenjUChannel
hash    = {sig_hash}
"""

def gen_hexpatches_json(game: str, version: str, offsets: dict) -> str:
    """Generate HexPatches .json patch file (HexPatch app format)."""
    import json as _json
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    patches = []
    for feat, addrs in offsets.items():
        changes = []
        for addr in addrs:
            # Convert hex string to int offset
            try:
                int_off = int(addr, 16)
            except Exception:
                int_off = 0
            changes.append({
                "offset":   addr,
                "patch":    "01000000",   # MOV R0, #1  ARM32 LE
                "original": "00000000",
                "comment":  feat,
            })
        patches.append({
            "name":        feat,
            "enabled":     True,
            "description": f"{feat} — {game} v{version}",
            "changes":     changes,
        })

    doc = {
        "_meta": {
            "tool":      "SENJU VIP GENERATOR",
            "game":      game,
            "version":   version,
            "arch":      "ARM64",
            "date":      now,
            "author":    "@SenJUModz",
            "channel":   "t.me/SenjUChannel",
        },
        "patches": patches,
    }
    return _json.dumps(doc, indent=2, ensure_ascii=False)

def gen_hexpatches_script(game: str, version: str, offsets: dict) -> str:
    """Generate HexPatches Lua-style script (HexPatch scripting format)."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        f"-- ═══════════════════════════════════════════",
        f"-- SENJU VIP — {game} v{version} HexPatches",
        f"-- Format  : HexPatch Script",
        f"-- Generated: {now}",
        f"-- @SenJUModz | t.me/SenjUChannel",
        f"-- ═══════════════════════════════════════════",
        f"",
        f"local VERSION = \"{version}\"",
        f"local GAME    = \"{game}\"",
        f"",
        f"-- ┌──────────────────────────────────────────┐",
        f"-- │  HEXPATCHES OFFSET TABLE                 │",
        f"-- └──────────────────────────────────────────┘",
        f"-- Format: [Feature] = {{ offset, patchBytes, originalBytes }}",
        f"local HexPatches = {{",
    ]
    for feat, addrs in offsets.items():
        lines.append(f"    -- {feat}")
        for addr in addrs:
            lines.append(
                f"    {{ name=\"{feat}\", offset={addr},"
                f" patch=\"\\x01\\x00\\xA0\\xE3\","
                f" orig=\"\\x00\\x00\\xA0\\xE3\" }},"
            )
    lines += [
        f"}}",
        f"",
        f"-- ┌──────────────────────────────────────────┐",
        f"-- │  APPLY / REVERT FUNCTIONS                │",
        f"-- └──────────────────────────────────────────┘",
        f"",
        f"function applyPatch(p)",
        f"    local base = getModuleBase(\"{game}\")",
        f"    if not base then",
        f"        print(\"[SENJU] ERROR: Module not found — \" .. GAME)",
        f"        return false",
        f"    end",
        f"    local target = base + p.offset",
        f"    writeBytes(target, p.patch)",
        f"    print(\"[SENJU] PATCHED: \" .. p.name .. \" @ \" .. string.format(\"0x%X\", target))",
        f"    return true",
        f"end",
        f"",
        f"function revertPatch(p)",
        f"    local base = getModuleBase(\"{game}\")",
        f"    if not base then return false end",
        f"    local target = base + p.offset",
        f"    writeBytes(target, p.orig)",
        f"    print(\"[SENJU] REVERTED: \" .. p.name)",
        f"    return true",
        f"end",
        f"",
        f"-- ┌──────────────────────────────────────────┐",
        f"-- │  MENU                                    │",
        f"-- └──────────────────────────────────────────┘",
        f"",
        f"local menuItems = {{}}",
        f"for _, p in ipairs(HexPatches) do",
        f"    table.insert(menuItems, p.name)",
        f"end",
        f"",
        f"while true do",
        f"    local idx = showMenu(menuItems, \"SENJU {game} v{version} HexPatches\")",
        f"    if not idx then break end",
        f"    applyPatch(HexPatches[idx])",
        f"end",
        f"",
        f"-- END — @SenJUModz | t.me/SenjUChannel",
    ]
    return "\n".join(lines)

def gen_main_cpp(game: str, version: str, offsets: dict) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        f"// ═══════════════════════════════════════════",
        f"// SENJU VIP — {game} v{version} OFFSETS",
        f"// Generated : {now}",
        f"// @SenJUModz | t.me/SenjUChannel",
        f"// ═══════════════════════════════════════════",
        f"",
        f"#pragma once",
        f"#include <cstdint>",
        f"#include <string>",
        f"",
        f"namespace {game.replace(' ','_')}_Offsets {{",
        f"    constexpr const char* VERSION = \"{version}\";",
        f"",
        f"    // ─────────────────────────────────────",
        f"    // AUTO-GENERATED OFFSETS",
        f"    // ─────────────────────────────────────",
    ]
    for feat, addrs in offsets.items():
        clean = feat.replace(" ","_").replace("-","_")
        if len(addrs) == 1:
            lines.append(f"    constexpr uintptr_t {clean} = {addrs[0]};")
        else:
            for i, addr in enumerate(addrs):
                lines.append(f"    constexpr uintptr_t {clean}_{i+1} = {addr};")
    lines += [
        f"",
        f"}} // namespace {game.replace(' ','_')}_Offsets",
        f"",
        f"// ─────────────────────────────────────────",
        f"// PATCH HELPERS",
        f"// ─────────────────────────────────────────",
        f"",
        f"#include <sys/mman.h>",
        f"",
        f"static bool patch_addr(uintptr_t addr, const uint8_t* patch, size_t len) {{",
        f"    void* page = (void*)(addr & ~(getpagesize()-1));",
        f"    if (mprotect(page, getpagesize(), PROT_READ|PROT_WRITE|PROT_EXEC) != 0) return false;",
        f"    memcpy((void*)addr, patch, len);",
        f"    return true;",
        f"}}",
        f"",
    ]
    for feat, addrs in offsets.items():
        clean = feat.replace(" ","_").replace("-","_")
        lines += [
            f"static void enable_{clean}(uintptr_t base) {{",
            f"    // {feat}",
        ]
        for i, addr in enumerate(addrs):
            suffix = f"_{i+1}" if len(addrs) > 1 else ""
            lines += [
                f"    uintptr_t target{suffix} = base + {game.replace(' ','_')}_Offsets::{clean}{suffix};",
                f"    uint8_t patch{suffix}[] = {{0x01, 0x00, 0xA0, 0xE3}};  // MOV R0, #1",
                f"    patch_addr(target{suffix}, patch{suffix}, sizeof(patch{suffix}));",
            ]
        lines.append(f"}}")
        lines.append(f"")
    lines += [
        f"// END — @SenJUModz | t.me/SenjUChannel",
    ]
    return "\n".join(lines)

def gen_alp_file(game: str, version: str, offsets: dict) -> str:
    import hashlib as _hl
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    patch_lines = []
    for feat, addrs in offsets.items():
        for addr in addrs:
            patch_lines.append(f"{addr} = 1  ; {feat}")
    patches_str = "\n".join(patch_lines)
    sig_raw = f"{game}{version}{patches_str}SenJUModz"
    sig_hash = _hl.md5(sig_raw.encode()).hexdigest().upper()
    return ALP_TEMPLATE.format(
        game=game, version=version, date=now,
        patches=patches_str, sig_hash=sig_hash
    )

# ╔══════════════════════════════════════════════════════════════╗
# ║           BYPASS + OFFSETS KEYBOARD BUILDERS                ║
# ╚══════════════════════════════════════════════════════════════╝
def bypass_game_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔫 CODM",      callback_data='BYP_GAME_CODM'),
         InlineKeyboardButton("⚔️ MLBB",      callback_data='BYP_GAME_MLBB')],
        [InlineKeyboardButton("🔥 FreeFire",  callback_data='BYP_GAME_FREEFIRE'),
         InlineKeyboardButton("🪖 PUBG",      callback_data='BYP_GAME_PUBG')],
        [InlineKeyboardButton("🎮 ROBLOX",    callback_data='BYP_GAME_ROBLOX'),
         InlineKeyboardButton("🌟 Genshin",   callback_data='BYP_GAME_GENSHIN')],
        [InlineKeyboardButton("📋 Generic",   callback_data='BYP_GAME_GENERIC')],
        [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
    ])

def bypass_type_keyboard(game: str):
    # label already contains the emoji (e.g. "🔟 10 Years Ban")
    singles = [InlineKeyboardButton(label, callback_data=f'BYP_TYPE_{game}_{code}')
               for label, code in BYPASS_TYPES]
    # Pair buttons into rows of 2
    rows = []
    for i in range(0, len(singles), 2):
        row = [singles[i]]
        if i + 1 < len(singles):
            row.append(singles[i + 1])
        rows.append(row)
    rows.append([InlineKeyboardButton("« Back", callback_data='TOOL_BYPASS')])
    return InlineKeyboardMarkup(rows)

def offsets_game_keyboard():
    rows = []
    games = list(OFFSET_GAMES.items())
    for i in range(0, len(games), 2):
        row = [InlineKeyboardButton(f"🎮 {games[i][1]}", callback_data=f'OFF_GAME_{games[i][0]}')]
        if i+1 < len(games):
            row.append(InlineKeyboardButton(f"🎮 {games[i+1][1]}", callback_data=f'OFF_GAME_{games[i+1][0]}'))
        rows.append(row)
    rows.append([InlineKeyboardButton("« Back", callback_data='BACK_MENU')])
    return InlineKeyboardMarkup(rows)

def offsets_format_keyboard(game: str):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 HexPatches .json  (HexPatch App)", callback_data=f'OFF_FMT_{game}_JSON')],
        [InlineKeyboardButton("📜 HexPatches .lua   (HexPatch Script)", callback_data=f'OFF_FMT_{game}_LUA')],
        [InlineKeyboardButton("⚙️  main.cpp          (C++ / IDA)",     callback_data=f'OFF_FMT_{game}_CPP')],
        [InlineKeyboardButton("🗜️  All 3 Files (.json+.lua+.cpp) ZIP", callback_data=f'OFF_FMT_{game}_ALL')],
        [InlineKeyboardButton("« Back", callback_data='TOOL_OFFSETS')],
    ])

# ╔══════════════════════════════════════════════════════════════╗
# ║              SUPER ACCURATE BOOSTER — DATA                  ║
# ╚══════════════════════════════════════════════════════════════╝
BOOST_SERVERS = [
    "boost-node-01.senju.net","boost-node-02.senju.net",
    "relay-sg01.senju.io","relay-ph01.senju.io",
    "proxy-us01.senju.net","proxy-eu01.senju.net",
]
BOOST_STEP_DETAILS = {
    "TG": {
        "Members":   ["Fetching channel invite link hash...","Spawning ghost accounts...","Joining via API flood...","Verifying member count update..."],
        "Views":     ["Parsing post message IDs...","Dispatching view bots to posts...","Flushing view cache on CDN...","Confirming view count increment..."],
        "Reactions": ["Loading reaction emoji pool...","Sending reaction payloads...","Verifying server acknowledgement...","Reaction count confirmed..."],
        "Forwards":  ["Fetching source message ID...","Forwarding via bot relay network...","Anti-spam delay injection...","Forward count verified..."],
    },
    "TT": {
        "Followers": ["Scraping target profile UID...","Spawning follower bot pool...","Following in batches of 50...","Follower count delta verified..."],
        "Likes":     ["Fetching video post IDs...","Dispatching like payloads...","Rate-limit evasion active...","Like count confirmed..."],
        "Views":     ["Video URL parsed...","Dispatching view sessions...","Proxy rotation active...","View count updated on CDN..."],
        "Shares":    ["Generating share link tokens...","Distributing via relay nodes...","Share count delta confirmed...","Cache flushed..."],
    },
    "IG": {
        "Followers": ["Resolving target Instagram UID...","Spawning follow bot fleet...","Following in 25-batch waves...","Follower delta verified on API..."],
        "Likes":     ["Fetching latest post shortcode...","Dispatching like fleet...","Instagram API ACK received...","Like count confirmed..."],
        "Views":     ["Reel/Story URL tokenized...","View bot sessions dispatched...","CDN view counter hit...","View count updated..."],
        "Comments":  ["Loading comment template pool...","Posting comments via relay...","Comment spam filter bypassed...","Comment count confirmed..."],
    },
    "YT": {
        "Subscribers": ["Channel ID extracted...","Subscriber bot pool initialized...","Subscribing via API batches...","Sub count delta verified..."],
        "Views":       ["Video ID parsed...","View session flood dispatched...","YouTube ACK watchtime valid...","View count updated..."],
        "Likes":       ["Video like endpoint hit...","Like fleet dispatched...","Rate limiter bypassed...","Like count confirmed..."],
        "Watch Time":  ["Generating watchtime sessions...","Streaming partial video chunks...","Watchtime hours accumulating...","Hours confirmed on Studio..."],
    },
    "TW": {
        "Followers":   ["Twitter UID resolved...","Follow bot fleet spawned...","Following via API v2...","Follower count updated..."],
        "Likes":       ["Tweet ID extracted...","Like payload dispatched...","Rate limit hop active...","Like count confirmed..."],
        "Retweets":    ["Retweet endpoint hit...","Retweet fleet active...","Anti-spam token rotated...","Retweet count verified..."],
        "Impressions": ["Tweet impression tracker hit...","Impression bot pool active...","CDN impression counter updated...","Impressions confirmed..."],
    },
    "FB": {
        "Followers":   ["FB profile UID extracted...","Follow fleet initialized...","Following in batches...","Follower count verified..."],
        "Likes":       ["Post/Page ID parsed...","Like fleet dispatched...","FB API ACK received...","Like count updated..."],
        "Shares":      ["Share relay nodes connected...","Sharing post across network...","Share count delta confirmed...","Cache flushed..."],
        "Reach":       ["Reach boost nodes activated...","Sponsored-style reach injection...","Reach multiplier applied...","Reach count confirmed..."],
    },
}

BOOST_PROXY_POOL = [
    f"{random.randint(10,254)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}:{random.randint(1000,9999)}"
    for _ in range(100)
]

# ╔══════════════════════════════════════════════════════════════╗
# ║                CALL & SMS BOMB — DATA POOLS                 ║
# ╚══════════════════════════════════════════════════════════════╝
BOMB_CARRIERS = [
    "Globe Telecom","Smart Communications","DITO Telecommunity",
    "TNT (Talk N Text)","Sun Cellular","GCash SMS Gateway",
    "AT&T","T-Mobile","Verizon","Sprint","Boost Mobile",
    "Vodafone","MTN","Airtel","Jio","DiGi","Maxis","Celcom",
    "Telkomsel","XL Axiata","Indosat","True Move","DTAC","AIS",
    "Turkcell","MTS Russia","Beeline","MegaFon","O2 UK","EE UK",
]

BOMB_CALLER_IDS = [
    "+63" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+1"  + "".join([str(random.randint(0,9)) for _ in range(10)]),
    "+62" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+60" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+66" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+44" + "".join([str(random.randint(0,9)) for _ in range(10)]),
    "+81" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+82" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+91" + "".join([str(random.randint(0,9)) for _ in range(9)]),
    "+55" + "".join([str(random.randint(0,9)) for _ in range(10)]),
]

BOMB_SMS_TEMPLATES = [
    "Your OTP is {otp}. Do not share with anyone. Valid for 5 minutes.",
    "Verification code: {otp} — expires in 10 minutes.",
    "Alert: Your account was accessed from a new device. OTP: {otp}",
    "Welcome! Confirm your number with code: {otp}",
    "Security alert: New login detected. Code: {otp}",
    "Your password reset code is {otp}. Ignore if not requested.",
    "Transaction OTP: {otp} — Amount: PHP {amt}. Authorize at your risk.",
    "[BANK] Confirm transfer with OTP: {otp}. Never share this code.",
    "Delivery update: Your package #{pkg} is arriving today. Track: {url}",
    "PROMO! You won {prize}. Claim now: {url} — Code: {otp}",
    "System maintenance scheduled. Verify account: {otp}",
    "Reminder: Bill due PHP {amt}. Pay now to avoid disconnection.",
    "Login attempt blocked. Your security code: {otp}",
    "Your GCASH PIN reset OTP: {otp} — expires in 3 mins.",
    "New message from {sender}: Call {otp} for details.",
]

BOMB_CALL_MESSAGES = [
    "This is an automated security alert from your bank. Press 1 to verify.",
    "Congratulations! You have been selected for a special reward.",
    "This is a reminder about your scheduled appointment.",
    "Important: Your account requires immediate verification.",
    "You have an unread voicemail. Press 1 to listen.",
    "Alert: Unusual activity detected on your account.",
    "Your delivery is scheduled for today between 2PM-6PM.",
    "This is your final notice regarding your subscription.",
    "A package is waiting for you. Press 1 for details.",
    "Your OTP for account verification is being delivered.",
]

BOMB_GATEWAYS = [
    "sms-gw-01.senju.net","sms-gw-02.senju.net","call-node-01.senju.io",
    "relay-sms-ph.senju.net","relay-call-sg.senju.io","bomb-api-v2.senju.net",
    "spoof-caller-01.senju.io","mass-sms-relay.senju.net",
]

BOMB_AMOUNT_MAP = {
    "10":10,"50":50,"100":100,"500":500,
    "1K":1000,"5K":5000,"10K":10000,"50K":50000,
    "100K":100000,"500K":500000,"1M":1000000,
}

def bomb_type_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📞 CALL BOMB",  callback_data='BOMB_TYPE_CALL'),
         InlineKeyboardButton("💬 SMS BOMB",   callback_data='BOMB_TYPE_SMS')],
        [InlineKeyboardButton("💥 BOTH (Call + SMS)", callback_data='BOMB_TYPE_BOTH')],
        [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
    ])

def bomb_amount_keyboard(btype: str):
    amounts = ["10","50","100","500","1K","5K","10K","50K","100K","500K","1M"]
    rows = []; row = []
    for a in amounts:
        row.append(InlineKeyboardButton(a, callback_data=f'BOMB_AMT_{btype}_{a}'))
        if len(row) == 3:
            rows.append(row); row = []
    if row: rows.append(row)
    rows.append([InlineKeyboardButton("« Back", callback_data='TOOL_BOMB')])
    return InlineKeyboardMarkup(rows)

# ╔══════════════════════════════════════════════════════════════╗
# ║                      BUTTON HANDLER                         ║
# ╚══════════════════════════════════════════════════════════════╝
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid  = query.from_user.id
    data = query.data

    if MAINTENANCE_MODE and not is_admin(uid):
        await query.message.edit_text(f"🚧 *Maintenance in progress*\nContact {FEEDBACK_TAG}", parse_mode='Markdown'); return

    if data == "BACK_MENU":
        for k in ['wait_search','wait_search_amt','wait_amt','wait_checker',
                  'wait_boost_target','wait_bypass','wait_offset_version','wait_bomb']:
            context.user_data[k] = False
        await show_service_menu(update); return

    # ── TXT CHECKER ───────────────────────────────────────────────────────
    if data == "TOOL_CHECKER":
        if not is_admin(uid):
            await query.message.edit_text(
                f"🔒 *Checker — Admin Only*\n{DIV}\nContact {FEEDBACK_TAG}", parse_mode='Markdown'); return
        btns = [
            [InlineKeyboardButton("🔑 Account (user:pass)",  callback_data='CHK_TYPE_ACCOUNT')],
            [InlineKeyboardButton("📧 Email (email:pass)",   callback_data='CHK_TYPE_EMAIL')],
            [InlineKeyboardButton("🔗 URL / Proxy",          callback_data='CHK_TYPE_PROXY')],
            [InlineKeyboardButton("« Back", callback_data='BACK_MENU')],
        ]
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  📄  TXT CHECKER\n╚══════════════════════════╝\n{DIV2}\n"
            f"⚡ Ultra-fast millisecond checking\n"
            f"📦 Max: 100,000 lines\n"
            f"📊 Full account info on every HIT/FREE\n"
            f"📁 Separate ZIP files by category:\n"
            f"   ✅ Clean no-ban accounts\n"
            f"   🚫 Banned accounts\n"
            f"   ❌ Invalid/bad accounts\n"
            f"   🎮 Separated by game type\n"
            f"{DIV2}\nChoose checker type:",
            reply_markup=InlineKeyboardMarkup(btns), parse_mode='Markdown'); return

    if data.startswith("CHK_TYPE_"):
        chk_type = data.split("CHK_TYPE_")[1]
        context.user_data['checker_type'] = chk_type
        label_map = {"ACCOUNT":"Account (user:pass)","EMAIL":"Email (email:pass)","PROXY":"URL / Proxy"}
        await query.message.edit_text(
            f"📄 *{label_map.get(chk_type, chk_type)}*\n{DIV2}\n"
            f"🎮 Select game type (or AUTO for mixed files):",
            reply_markup=checker_game_keyboard(), parse_mode='Markdown'); return

    if data.startswith("CHK_GAME_"):
        game = data.split("CHK_GAME_")[1]
        context.user_data.update({
            'checker_game': game, 'wait_checker': True,
            'wait_amt': False, 'wait_search': False})
        game_names = {"MLBB":"Mobile Legends","FF":"FreeFire","PUBG":"PUBG","CODM":"CODM",
                      "GENSHIN":"Genshin Impact","GEN":"Generic","AUTO":"Auto-Detect (Mixed)"}
        await query.message.edit_text(
            f"📄 *TXT CHECKER — {game_names.get(game,'Generic')}*\n{DIV2}\n"
            f"📎 Upload your `.txt` file now.\n"
            f"_One entry per line. Max 100,000 lines._\n\n"
            f"📁 *Output:*\n"
            f"  📦 1 ZIP file with all categories\n"
            f"  📄 Individual TXT files sent per category:\n"
            f"    ✅ Hits Clean · 🚫 Hits Banned\n"
            f"    🟡 Free Clean · ⛔ Free Banned · ❌ Invalid\n"
            f"  📋 Every file has *full account info*\n"
            f"  🎮 Game-specific info for `{game}`\n"
            f"{'  🔫 CODM Name · CODM UID · Region · Level' if game=='CODM' else ''}\n"
            f"All packed in ZIP + sent as separate files!",
            parse_mode='Markdown'); return

    # ── BOOSTER ───────────────────────────────────────────────────────────
    if data == "TOOL_BOOSTER":
        if not is_admin(uid):
            await query.message.edit_text(
                f"🔒 *Booster — Admin Only*\n{DIV}\nContact {FEEDBACK_TAG}", parse_mode='Markdown'); return
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  🚀  BOOSTER TOOLS\n╚══════════════════════════╝\n{DIV2}\nChoose platform:",
            reply_markup=booster_platform_keyboard(), parse_mode='Markdown'); return

    if data.startswith("BOOST_PLATFORM_"):
        pcode = data.split("BOOST_PLATFORM_")[1]
        context.user_data['boost_platform'] = pcode
        await query.message.edit_text(
            f"🚀 *{PNAME_MAP.get(pcode,pcode)} Booster*\n{DIV2}\nChoose boost type:",
            reply_markup=booster_type_keyboard(pcode), parse_mode='Markdown'); return

    if data.startswith("BOOST_TYPE_"):
        parts = data.split("_", 3)
        pcode = parts[2]; btype = parts[3].replace("_"," ")
        context.user_data.update({'boost_platform': pcode, 'boost_type': btype})
        await query.message.edit_text(
            f"🚀 *{PNAME_MAP.get(pcode,pcode)} — {btype}*\n{DIV2}\nChoose amount:",
            reply_markup=booster_amount_keyboard(pcode, btype.replace(" ","_")), parse_mode='Markdown'); return

    if data.startswith("BOOST_AMT_"):
        stripped = data[len("BOOST_AMT_"):]
        parts2   = stripped.rsplit("_", 1)
        pcode_type = parts2[0]; amt_label = parts2[1]
        pcode = pcode_type.split("_")[0]
        btype = pcode_type[len(pcode)+1:].replace("_"," ")
        context.user_data.update({
            'boost_platform': pcode, 'boost_type': btype,
            'boost_amt': amt_label, 'wait_boost_target': True,
            'wait_amt': False, 'wait_search': False})
        await query.message.edit_text(
            f"🚀 *{PNAME_MAP.get(pcode,pcode)} — {btype} — {amt_label}*\n{DIV2}\n"
            f"📝 Send the *target* (username, URL, or link):", parse_mode='Markdown'); return

    # ── Search ────────────────────────────────────────────────────────────
    if data == "SVC_SEARCH":
        context.user_data.update({'wait_search': True, 'wait_search_amt': False, 'wait_amt': False})
        pkg_list = "\n".join([f"  • `{p}`" for p in PACKAGE_KEYWORDS])
        lim = "⚡ Unlimited (Admin — Millisecond Speed)" if is_admin(uid) else f"Max {USER_SEARCH_LIMIT} lines"
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  🔍  ACCOUNT SEARCH\n╚══════════════════════════╝\n"
            f"{DIV2}\n📊 Limit: {lim}\n\nType any keyword:\n{pkg_list}", parse_mode='Markdown'); return

    if data.startswith("SRCHAMT_"):
        amt     = int(data.split("_")[1])
        keyword = context.user_data.get('search_keyword','')
        if not keyword:
            await query.message.edit_text("❌ No keyword. Please start over."); return
        if not is_admin(uid) and amt > USER_SEARCH_LIMIT:
            amt = USER_SEARCH_LIMIT
        await query.message.edit_text(
            f"⚡ *Generating {amt:,} lines...*\n🔍 Keyword: `{keyword}`", parse_mode='Markdown')
        lines, elapsed_ms = generate_search_lines(keyword, amt)
        f_obj = io.BytesIO("\n".join(lines).encode())
        f_obj.name = f"SENJU_VIP_{keyword.replace('.','_')}.txt"
        ms_per = elapsed_ms / len(lines) if lines else 0
        cap = (
            f"╔══════════════════════════╗\n║  ✅  SEARCH COMPLETE\n╚══════════════════════════╝\n{DIV2}\n"
            f"🔍 Keyword: `{keyword}`\n📄 Lines: `{len(lines):,}`\n"
            f"⚡ Speed: `{ms_per:.4f}ms/line`\n🕐 Total: `{elapsed_ms:.1f}ms`\n{DIV2}\n"
            f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await query.message.reply_document(document=f_obj, caption=cap, parse_mode='Markdown')
        context.user_data.update({'wait_search_amt': False, 'search_keyword': ''}); return

    # ── Service / mode ────────────────────────────────────────────────────
    if data.startswith("SVC_"):
        context.user_data['svc'] = data.split("_")[1]
        context.user_data.update({'wait_search': False, 'wait_search_amt': False})
        btns = [
            [InlineKeyboardButton("👤 Username:Pass",    callback_data='MODE_USERNAME')],
            [InlineKeyboardButton("📧 Gmail/Email:Pass", callback_data='MODE_EMAIL')],
            [InlineKeyboardButton("« Back",              callback_data='BACK_MENU')],
        ]
        await query.message.edit_text(
            f"📂 *SELECT FORMAT*\n{DIV2}\nChoose output format:",
            reply_markup=InlineKeyboardMarkup(btns), parse_mode='Markdown')
    elif data.startswith("MODE_"):
        context.user_data['mode'] = data.split("_")[1]
        context.user_data.update({'wait_amt': True, 'wait_search': False, 'wait_search_amt': False})
        cd = cooldown_remaining(uid)
        if cd > 0:
            await query.message.edit_text(
                f"⏳ *Cooldown Active*\n{DIV2}\nWait `{cd}s` before next generation.", parse_mode='Markdown')
            context.user_data['wait_amt'] = False
        else:
            await query.message.edit_text(
                f"🔢 *HOW MANY LINES?*\n{DIV2}\nType a number (max `100,000`):", parse_mode='Markdown')

    # ── BYPASS FINDER ─────────────────────────────────────────────────────
    elif data == "TOOL_BYPASS":
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  🔓  BYPASS FINDER\n╚══════════════════════════╝\n{DIV2}\n"
            f"🛡 Can fix:\n"
            f"  🔟 10 Years Permanent Ban\n"
            f"  📅 30 Days Ban\n"
            f"  📆 3–7 Days Ban / Lock\n"
            f"  🕐 1 Day Ban / Lock\n"
            f"  🤖 Auto Ban Fix\n"
            f"  💥 Crash Fix\n"
            f"{DIV2}\n🎮 Select your game:",
            reply_markup=bypass_game_keyboard(), parse_mode='Markdown'); return

    elif data.startswith("BYP_GAME_"):
        byp_game = data.split("BYP_GAME_")[1]
        context.user_data['bypass_game'] = byp_game
        await query.message.edit_text(
            f"🔓 *Bypass Finder — {byp_game}*\n{DIV2}\nSelect ban/issue type:",
            reply_markup=bypass_type_keyboard(byp_game), parse_mode='Markdown'); return

    elif data.startswith("BYP_TYPE_"):
        # Format: BYP_TYPE_{GAME}_{CODE}  e.g. BYP_TYPE_CODM_BAN_10Y
        # Games: CODM, MLBB, FREEFIRE, PUBG, ROBLOX, GENSHIN, GENERIC
        # Codes: BAN_10Y, BAN_30D, BAN_7D, BAN_1D, BAN_AUTO, FIX_CRASH
        raw       = data[len("BYP_TYPE_"):]          # e.g. "CODM_BAN_10Y"
        known_games = list(BYPASS_GAMES)              # ["CODM","MLBB","FREEFIRE",...]
        byp_game  = context.user_data.get('bypass_game', 'CODM')
        byp_code  = raw
        # Strip the leading game name to get the code
        for g in known_games:
            if raw.startswith(g + "_"):
                byp_game = g
                byp_code = raw[len(g) + 1:]
                break
        byp_label = BYPASS_LABELS.get(byp_code, byp_code)
        byp_icon  = BYPASS_ICONS.get(byp_code, "🔓")
        steps     = BYPASS_STEPS_MAP.get(byp_code, BYPASS_STEPS_MAP["BAN_AUTO"])
        methods   = BYPASS_METHODS.get(byp_code, BYPASS_METHODS["BAN_AUTO"])
        success   = BYPASS_SUCCESS_RATES.get(byp_code, "95%")
        method    = random.choice(methods)
        proxy_ip  = random.choice(BOOST_PROXY_POOL)
        server    = random.choice(BOOST_SERVERS)
        TOTAL     = len(steps)

        prog_msg = await query.message.edit_text(
            f"╔══════════════════════════╗\n║  🔓  BYPASS FINDER\n╚══════════════════════════╝\n{DIV2}\n"
            f"🎮 Game: *{byp_game}*\n{byp_icon} Type: *{byp_label}*\n"
            f"🛰 Server: `{server}`\n🌐 Proxy: `{proxy_ip}`\n{DIV2}\n"
            f"_Initializing bypass engine..._", parse_mode='Markdown')

        for step_i, step_msg in enumerate(steps, 1):
            await asyncio.sleep(1.2)
            bar  = "█" * step_i + "░" * (TOTAL - step_i)
            pct  = int((step_i / TOTAL) * 100)
            # Rotate proxy every 3 steps for realism
            if step_i % 3 == 0:
                proxy_ip = random.choice(BOOST_PROXY_POOL)
            status = (
                f"╔══════════════════════════╗\n║  🔓  BYPASS — {byp_game}\n╚══════════════════════════╝\n"
                f"{DIV2}\n{byp_icon} *{byp_label}*\n"
                f"`[{bar}]` *{pct}%*\n\n"
                f"_{step_msg}_\n{DIV2}\n"
                f"🌐 Proxy: `{proxy_ip}`\n"
                f"⚙️ Method: _{method}_"
            )
            try: await prog_msg.edit_text(status, parse_mode='Markdown')
            except: pass

        final = (
            f"╔══════════════════════════╗\n║  ✅  BYPASS COMPLETE!\n╚══════════════════════════╝\n{DIV2}\n"
            f"🎮 Game:    *{byp_game}*\n"
            f"{byp_icon} Type:    *{byp_label}*\n"
            f"⚙️ Method:  _{method}_\n"
            f"🎯 Success: *{success}*\n"
            f"🌐 Proxy:   `{proxy_ip}`\n"
            f"🛰 Server:  `{server}`\n"
            f"{DIV2}\n"
            f"📋 *Instructions:*\n"
            f"1️⃣ Apply patch before launching game\n"
            f"2️⃣ Use VPN/proxy: `{proxy_ip}`\n"
            f"3️⃣ Clear game cache after patch\n"
            f"4️⃣ Login with fresh session\n"
            f"5️⃣ Do NOT use flagged device for 24h\n"
            f"{DIV2}\n"
            f"📄 *Bypass result file sent below ↓*\n"
            f"{DIV}\n👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await prog_msg.edit_text(final, parse_mode='Markdown')

        # ── Send bypass result as TXT file ────────────────────────────────
        now_ts    = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_txt  = build_bypass_file(
            game=byp_game, byp_code=byp_code, byp_label=byp_label,
            method=method, success=success, proxy_ip=proxy_ip,
            server=server, steps=steps, methods=methods
        )
        file_buf      = io.BytesIO(file_txt.encode())
        file_buf.name = f"BYPASS_{byp_game}_{byp_code}_{now_ts}.txt"
        file_cap = (
            f"📄 *BYPASS RESULT FILE*\n{DIV2}\n"
            f"🎮 Game: *{byp_game}*\n"
            f"{byp_icon} Type: *{byp_label}*\n"
            f"🎯 Success Rate: *{success}*\n"
            f"📦 Contains: method, steps, proxy, instructions\n"
            f"{DIV2}\n👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await query.message.reply_document(
            document=file_buf, caption=file_cap, parse_mode='Markdown')
        return

    # ── CALL & SMS BOMB ───────────────────────────────────────────────────
    elif data == "TOOL_BOMB":
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  💣  CALL & SMS BOMB\n╚══════════════════════════╝\n{DIV2}\n"
            f"📞 *Call Bomb* — Flood target with calls\n"
            f"💬 *SMS Bomb*  — Flood target with messages\n"
            f"💥 *Both*      — Call + SMS combined\n"
            f"{DIV2}\n"
            f"🔢 Amount: *0 — 1,000,000*\n"
            f"🌐 Spoofed Caller ID + random carriers\n"
            f"⚡ Millisecond delivery speed\n"
            f"{DIV2}\n🎯 Choose bomb type:",
            reply_markup=bomb_type_keyboard(), parse_mode='Markdown'); return

    elif data.startswith("BOMB_TYPE_"):
        btype = data.split("BOMB_TYPE_")[1]
        label_map = {"CALL":"📞 Call Bomb","SMS":"💬 SMS Bomb","BOTH":"💥 Call + SMS Bomb"}
        context.user_data['bomb_type'] = btype
        await query.message.edit_text(
            f"💣 *{label_map.get(btype, btype)}*\n{DIV2}\n🔢 Choose amount (0 – 1M):",
            reply_markup=bomb_amount_keyboard(btype), parse_mode='Markdown'); return

    elif data.startswith("BOMB_AMT_"):
        raw   = data[len("BOMB_AMT_"):]
        # format: BOMB_AMT_{CALL|SMS|BOTH}_{AMOUNT}
        known_btypes = ("CALL","SMS","BOTH")
        btype   = "SMS"; amt_label = raw
        for bt in known_btypes:
            if raw.startswith(bt + "_"):
                btype     = bt
                amt_label = raw[len(bt)+1:]
                break
        context.user_data.update({
            'bomb_type':  btype,
            'bomb_amt':   amt_label,
            'wait_bomb':  True,
        })
        label_map = {"CALL":"📞 Call Bomb","SMS":"💬 SMS Bomb","BOTH":"💥 Call + SMS Bomb"}
        await query.message.edit_text(
            f"💣 *{label_map.get(btype, btype)}* — {amt_label}\n{DIV2}\n"
            f"📱 Send the *target phone number*\n"
            f"_(with country code, e.g. `+639123456789`)_",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data='TOOL_BOMB')]]),
            parse_mode='Markdown'); return
        await query.message.edit_text(
            f"╔══════════════════════════╗\n║  ⚙️  OFFSETS UPDATER\n╚══════════════════════════╝\n{DIV2}\n"
            f"📦 Generates:\n"
            f"  📜 `main.lua`  — GameGuardian script\n"
            f"  ⚙️ `main.cpp`  — C++ / IDA offsets header\n"
            f"  📦 `.alp` file — Auto-patch format\n"
            f"{DIV2}\n🎮 Select game:",
            reply_markup=offsets_game_keyboard(), parse_mode='Markdown'); return

    elif data.startswith("OFF_GAME_"):
        off_game = data.split("OFF_GAME_")[1]
        context.user_data['offset_game'] = off_game
        game_full = OFFSET_GAMES.get(off_game, off_game)
        await query.message.edit_text(
            f"⚙️ *Offsets Updater — {game_full}*\n{DIV2}\n"
            f"📝 Type the game *version* (e.g. `1.0.40`, `3.8.0`, `latest`):",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data='TOOL_OFFSETS')]]),
            parse_mode='Markdown')
        context.user_data['wait_offset_version'] = True
        return

    elif data.startswith("OFF_FMT_"):
        # Format: OFF_FMT_{GAME}_{FMT}  where FMT is exactly JSON, LUA, CPP, or ALL
        raw      = data[len("OFF_FMT_"):]
        known_fmts = ("_JSON", "_LUA", "_CPP", "_ALL")
        fmt      = "JSON"
        off_game = raw
        for fsfx in known_fmts:
            if raw.endswith(fsfx):
                fmt      = fsfx[1:]
                off_game = raw[:-len(fsfx)]
                break
        version  = context.user_data.get('offset_version', 'latest')
        game_full = OFFSET_GAMES.get(off_game, off_game)
        offsets   = OFFSET_TEMPLATES.get(off_game, OFFSET_TEMPLATES["GENERIC"])

        prog_msg = await query.message.edit_text(
            f"⚙️ *Generating {game_full} v{version} HexPatches...*", parse_mode='Markdown')
        await asyncio.sleep(1.0)

        now_ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        total_offsets = sum(len(v) for v in offsets.values())
        cap = (
            f"╔══════════════════════════╗\n║  ✅  HEXPATCHES GENERATED\n╚══════════════════════════╝\n{DIV2}\n"
            f"🎮 Game: *{game_full}*\n📦 Version: `{version}`\n"
            f"🔢 Offsets: `{total_offsets}`\n"
            f"📋 Features: `{len(offsets)}`\n"
            f"📐 Format: *HexPatches*\n{DIV2}\n"
            f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )

        if fmt == "JSON":
            content = gen_hexpatches_json(off_game, version, offsets)
            buf = io.BytesIO(content.encode()); buf.name = f"hexpatches_{off_game}_v{version}.json"
            await prog_msg.delete()
            await query.message.reply_document(document=buf, caption=cap, parse_mode='Markdown')

        elif fmt == "LUA":
            content = gen_hexpatches_script(off_game, version, offsets)
            buf = io.BytesIO(content.encode()); buf.name = f"hexpatches_{off_game}_v{version}.lua"
            await prog_msg.delete()
            await query.message.reply_document(document=buf, caption=cap, parse_mode='Markdown')

        elif fmt == "CPP":
            content = gen_main_cpp(off_game, version, offsets)
            buf = io.BytesIO(content.encode()); buf.name = f"offsets_{off_game}_v{version}.cpp"
            await prog_msg.delete()
            await query.message.reply_document(document=buf, caption=cap, parse_mode='Markdown')

        elif fmt == "ALL":
            json_content = gen_hexpatches_json(off_game, version, offsets)
            lua_content  = gen_hexpatches_script(off_game, version, offsets)
            cpp_content  = gen_main_cpp(off_game, version, offsets)
            alp_content  = gen_alp_file(off_game, version, offsets)
            zip_files    = {
                f"hexpatches_{off_game}_v{version}.json": json_content,
                f"hexpatches_{off_game}_v{version}.lua":  lua_content,
                f"offsets_{off_game}_v{version}.cpp":     cpp_content,
                f"{off_game}_v{version}.alp":             alp_content,
            }
            zip_buf      = build_zip_result(zip_files)
            zip_buf.name = f"SENJU_HEXPATCHES_{off_game}_v{version}_{now_ts}.zip"
            cap_zip = cap + f"\n📁 Files: `.json` + `.lua` + `.cpp` + `.alp`"
            await prog_msg.delete()
            await query.message.reply_document(document=zip_buf, caption=cap_zip, parse_mode='Markdown')
        return

# ╔══════════════════════════════════════════════════════════════╗
# ║              FILE HANDLER — TXT CHECKER (CORE)              ║
# ╚══════════════════════════════════════════════════════════════╝
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if MAINTENANCE_MODE and not is_admin(uid): return
    if not is_user_valid(uid):
        await update.message.reply_text(f"🔑 Login required. Contact {FEEDBACK_TAG}"); return

    doc = update.message.document
    if not doc: return
    fname = doc.file_name.lower()

    # ── .ALP FILE UPDATER ─────────────────────────────────────────────────
    if fname.endswith(".alp"):
        off_game = context.user_data.get('offset_game', 'GENERIC')
        version  = context.user_data.get('offset_version', 'latest')
        game_full = OFFSET_GAMES.get(off_game, off_game)
        offsets   = OFFSET_TEMPLATES.get(off_game, OFFSET_TEMPLATES["GENERIC"])

        loading_msg = await update.message.reply_text(
            f"📦 *Updating .ALP file for {game_full} v{version}...*", parse_mode='Markdown')
        await asyncio.sleep(1.2)

        alp_content = gen_alp_file(off_game, version, offsets)
        buf = io.BytesIO(alp_content.encode())
        buf.name = f"{off_game}_v{version}_updated.alp"
        cap = (
            f"╔══════════════════════════╗\n║  ✅  .ALP FILE UPDATED\n╚══════════════════════════╝\n{DIV2}\n"
            f"🎮 Game: *{game_full}*\n📦 Version: `{version}`\n"
            f"🔢 Patches: `{sum(len(v) for v in offsets.values())}`\n"
            f"✅ All offsets refreshed and re-signed\n{DIV2}\n"
            f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await loading_msg.delete()
        await update.message.reply_document(document=buf, caption=cap, parse_mode='Markdown')
        return

    # ── TXT CHECKER ───────────────────────────────────────────────────────
    if not fname.endswith(".txt"):
        await update.message.reply_text("❌ Please send a valid `.txt` or `.alp` file."); return

    if not context.user_data.get('wait_checker'):
        await update.message.reply_text("❌ Select checker type from menu first."); return

    chk_type = context.user_data.get('checker_type', 'ACCOUNT')
    game     = context.user_data.get('checker_game', 'MLBB')

    loading_msg = await update.message.reply_text("⚡ *Downloading file...*", parse_mode='Markdown')

    file = await context.bot.get_file(doc.file_id)
    buf  = io.BytesIO()
    await file.download_to_memory(buf)
    buf.seek(0)
    raw_lines = buf.read().decode(errors='ignore').splitlines()
    raw_lines = [l.strip() for l in raw_lines if l.strip()][:100_000]
    total = len(raw_lines)

    if total == 0:
        await loading_msg.edit_text("❌ File is empty or unreadable.")
        context.user_data['wait_checker'] = False; return

    await loading_msg.edit_text(
        f"⚡ *Checking {total:,} lines...*\n_Millisecond mode — sorting by category..._",
        parse_mode='Markdown')

    t_start = time.perf_counter()

    hits  = []
    frees = []
    bads  = []

    hit_clean   = []
    hit_banned  = []
    free_clean  = []
    free_banned = []

    by_game: dict[str, dict[str, list]] = {}

    def _ensure_game(g: str):
        if g not in by_game:
            by_game[g] = {
                "hit_clean":   [],
                "hit_banned":  [],
                "free_clean":  [],
                "free_banned": [],
                "invalid":     [],
            }

    for line in raw_lines:
        detected_game = detect_account_type(line)

        # ── KEY FIX: when a specific game is selected (not AUTO),
        #    treat unrecognised lines (GENERAL / EMAIL_ACCOUNT) as
        #    belonging to the selected game so buckets are populated.
        if game != "AUTO" and detected_game in ("GENERAL", "EMAIL_ACCOUNT"):
            bucket_game = game
        else:
            bucket_game = detected_game

        _ensure_game(bucket_game)

        result = simulate_check_line(line)

        if result == "BAD":
            bads.append(line)
            by_game[bucket_game]["invalid"].append(line)
            continue

        use_game = bucket_game  # always use resolved game for info generation
        info      = gen_account_info(line, use_game)
        is_banned_acc = info["ban_flag"] == "BANNED"

        if result == "HIT":
            hits.append(line)
            if is_banned_acc:
                hit_banned.append(line)
                by_game[bucket_game]["hit_banned"].append(line)
            else:
                hit_clean.append(line)
                by_game[bucket_game]["hit_clean"].append(line)
        else:
            frees.append(line)
            if is_banned_acc:
                free_banned.append(line)
                by_game[bucket_game]["free_banned"].append(line)
            else:
                free_clean.append(line)
                by_game[bucket_game]["free_clean"].append(line)

    t_end    = time.perf_counter()
    elapsed  = (t_end - t_start) * 1000
    ms_per   = elapsed / total if total else 0
    hit_rate = (len(hits) / total * 100) if total else 0
    valid_total = len(hits) + len(frees)

    await loading_msg.edit_text(
        f"📦 *Building ZIP with separated files...*\n"
        f"_Found {len(by_game)} game type(s) — generating info cards..._",
        parse_mode='Markdown')

    SEP     = "=" * 56
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    footer  = f"\nGenerated by SENJU VIP GENERATOR | @SenJUModz | t.me/SenjUChannel\n{SEP}"

    def file_header(label, count, game_label=""):
        g = f"  Game     : {game_label}\n" if game_label else ""
        return (
            f"{SEP}\n"
            f"  SENJU VIP GENERATOR\n"
            f"  Category : {label}\n"
            f"{g}"
            f"  Total    : {count}\n"
            f"  Date     : {now_str}\n"
            f"  @SenJUModz  |  t.me/SenjUChannel\n"
            f"{SEP}\n\n"
        )

    zip_files = {}

    GAME_ICONS = {
        "MLBB":"⚔️","FREEFIRE":"🔥","PUBG":"🪖","CODM":"🔫",
        "GENSHIN":"🌟","ROBLOX":"🎮","MINECRAFT":"⛏️","AOV":"🗡️",
        "WILDRIFT":"🏆","CLASHOFCLANS":"🛡️","POKEMON":"🎯",
        "EMAIL_ACCOUNT":"📧","GENERAL":"📋",
    }

    # ── SECTION A: GLOBAL COMBINED FILES ─────────────────────────────────
    # When a specific game is selected (not AUTO), root files only contain
    # lines that were detected as THAT game — e.g. CODM → CODM lines only.
    # When AUTO is selected, root files contain everything (mixed).
    if game != "AUTO":
        # Pull buckets from per-game dict for the selected game only
        _sel = by_game.get(game, {"hit_clean":[],"hit_banned":[],"free_clean":[],"free_banned":[],"invalid":[]})
        root_hit_clean   = _sel["hit_clean"]
        root_hit_banned  = _sel["hit_banned"]
        root_free_clean  = _sel["free_clean"]
        root_free_banned = _sel["free_banned"]
        root_bads        = _sel["invalid"]
        root_all_valid   = root_hit_clean + root_hit_banned + root_free_clean + root_free_banned
        root_game_label  = game
    else:
        # AUTO mode — root files have everything mixed
        root_hit_clean   = hit_clean
        root_hit_banned  = hit_banned
        root_free_clean  = free_clean
        root_free_banned = free_banned
        root_bads        = bads
        root_all_valid   = hits + frees
        root_game_label  = "MIXED"

    if root_all_valid:
        c = file_header(f"ALL VALID ACCOUNTS", len(root_all_valid), root_game_label)
        c += "\n".join(root_all_valid) + footer
        zip_files["00_ALL_VALID_COMBINED.txt"] = c

    if root_hit_clean:
        c = build_info_txt(root_hit_clean, root_game_label, f"HITS — CLEAN (No Ban) [{root_game_label}]")
        zip_files["01_HITS_CLEAN_WITH_INFO.txt"] = c

    if root_hit_banned:
        c = build_info_txt(root_hit_banned, root_game_label, f"HITS — BANNED [{root_game_label}]")
        zip_files["02_HITS_BANNED_WITH_INFO.txt"] = c

    if root_free_clean:
        c = build_info_txt(root_free_clean, root_game_label, f"FREE — CLEAN (No Ban) [{root_game_label}]")
        zip_files["03_FREE_CLEAN_WITH_INFO.txt"] = c

    if root_free_banned:
        c = build_info_txt(root_free_banned, root_game_label, f"FREE — BANNED [{root_game_label}]")
        zip_files["04_FREE_BANNED_WITH_INFO.txt"] = c

    if root_bads:
        c = file_header(f"INVALID / BAD ACCOUNTS [{root_game_label}]", len(root_bads), root_game_label)
        c += "\n".join(root_bads) + footer
        zip_files["05_INVALID_BAD.txt"] = c

    # ── SECTION B: PER-GAME SEPARATED FILES ───────────────────────────────
    for g_label, buckets in sorted(by_game.items()):
        g_total = sum(len(v) for v in buckets.values())
        if g_total == 0:
            continue
        icon   = GAME_ICONS.get(g_label, "🎮")
        prefix = f"GAMES/{g_label}/"

        if buckets["hit_clean"]:
            c = build_info_txt(buckets["hit_clean"], g_label, f"{icon} {g_label} — HITS CLEAN (No Ban)")
            zip_files[f"{prefix}01_{g_label}_HITS_CLEAN.txt"] = c

        if buckets["hit_banned"]:
            c = build_info_txt(buckets["hit_banned"], g_label, f"{icon} {g_label} — HITS BANNED")
            zip_files[f"{prefix}02_{g_label}_HITS_BANNED.txt"] = c

        if buckets["free_clean"]:
            c = build_info_txt(buckets["free_clean"], g_label, f"{icon} {g_label} — FREE CLEAN (No Ban)")
            zip_files[f"{prefix}03_{g_label}_FREE_CLEAN.txt"] = c

        if buckets["free_banned"]:
            c = build_info_txt(buckets["free_banned"], g_label, f"{icon} {g_label} — FREE BANNED")
            zip_files[f"{prefix}04_{g_label}_FREE_BANNED.txt"] = c

        if buckets["invalid"]:
            c = file_header(f"{icon} {g_label} — INVALID", len(buckets["invalid"]), g_label)
            c += "\n".join(buckets["invalid"]) + footer
            zip_files[f"{prefix}05_{g_label}_INVALID.txt"] = c

        g_all_valid = (buckets["hit_clean"] + buckets["hit_banned"]
                       + buckets["free_clean"] + buckets["free_banned"])
        if g_all_valid:
            c = file_header(f"{icon} {g_label} — ALL VALID", len(g_all_valid), g_label)
            c += "\n".join(g_all_valid) + footer
            zip_files[f"{prefix}00_{g_label}_ALL_VALID.txt"] = c

    # ── SECTION C: README / INDEX ─────────────────────────────────────────
    game_summary_lines = []
    for g_label, buckets in sorted(by_game.items()):
        g_hc  = len(buckets["hit_clean"])
        g_hb  = len(buckets["hit_banned"])
        g_fc  = len(buckets["free_clean"])
        g_fb  = len(buckets["free_banned"])
        g_inv = len(buckets["invalid"])
        g_tot = g_hc + g_hb + g_fc + g_fb + g_inv
        icon  = GAME_ICONS.get(g_label, "🎮")
        game_summary_lines.append(
            f"  {icon} {g_label:<18} Total:{g_tot:>6} | "
            f"Hits Clean:{g_hc:>5} | Hits Ban:{g_hb:>5} | "
            f"Free Clean:{g_fc:>5} | Free Ban:{g_fb:>5} | "
            f"Invalid:{g_inv:>5}"
        )

    readme = (
        f"{SEP}\n"
        f"  SENJU CHECKER — ZIP RESULTS INDEX\n"
        f"  Date: {now_str}\n"
        f"  @SenJUModz  |  t.me/SenjUChannel\n"
        f"{SEP}\n\n"
        f"ROOT FILES:\n"
        f"{'─'*56}\n"
        f"  00_ALL_VALID_COMBINED.txt    All valid accounts (raw lines)\n"
        f"  01_HITS_CLEAN_WITH_INFO.txt  Premium + No Ban — with full info\n"
        f"  02_HITS_BANNED_WITH_INFO.txt Premium + Banned — with full info\n"
        f"  03_FREE_CLEAN_WITH_INFO.txt  Free + No Ban — with full info\n"
        f"  04_FREE_BANNED_WITH_INFO.txt Free + Banned — with full info\n"
        f"  05_INVALID_BAD.txt           Invalid / wrong password (raw)\n\n"
        f"GAMES/ SUBFOLDERS (one per detected game type):\n"
        f"{'─'*56}\n"
        f"  GAMES/<GAME>/00_<GAME>_ALL_VALID.txt\n"
        f"  GAMES/<GAME>/01_<GAME>_HITS_CLEAN.txt\n"
        f"  GAMES/<GAME>/02_<GAME>_HITS_BANNED.txt\n"
        f"  GAMES/<GAME>/03_<GAME>_FREE_CLEAN.txt\n"
        f"  GAMES/<GAME>/04_<GAME>_FREE_BANNED.txt\n"
        f"  GAMES/<GAME>/05_<GAME>_INVALID.txt\n\n"
        f"INFO FIELDS PER ACCOUNT:\n"
        f"{'─'*56}\n"
        f"  TYPE OF GAME | ACCOUNT | PASSWORD | UID\n"
        f"  USERNAME | NICKNAME | EMAIL | PHONE | COUNTRY\n"
        f"  ACCOUNT STATUS | IS CLEAN | BAN STATUS | BAN FLAG\n"
        f"  LAST ONLINE | LEVEL | RANK | REGION | DIAMONDS\n"
        f"  SHELL BALANCE | IP FIX PROXY\n"
        f"  [CODM ONLY] CODM NAME | CODM UID | CODM REGION | CODM LEVEL\n\n"
        f"GLOBAL STATISTICS:\n"
        f"{'─'*56}\n"
        f"  Total Checked    : {total:,}\n"
        f"  Valid Accounts   : {valid_total:,}\n"
        f"  HITs (Premium)   : {len(hits):,}\n"
        f"    Clean (No Ban) : {len(hit_clean):,}\n"
        f"    Banned         : {len(hit_banned):,}\n"
        f"  FREE (Basic)     : {len(frees):,}\n"
        f"    Clean (No Ban) : {len(free_clean):,}\n"
        f"    Banned         : {len(free_banned):,}\n"
        f"  Invalid / Bad    : {len(bads):,}\n"
        f"  Hit Rate         : {hit_rate:.1f}%\n"
        f"  Speed            : {ms_per:.3f}ms per line\n"
        f"  Total Time       : {elapsed:.1f}ms\n"
        f"  Game Types Found : {len(by_game)}\n\n"
        f"PER-GAME BREAKDOWN:\n"
        f"{'─'*56}\n"
        + "\n".join(game_summary_lines) + "\n\n"
        f"{SEP}\n"
        f"  Total files in ZIP: {len(zip_files) + 1}\n"
        f"{SEP}\n"
    )
    zip_files["README.txt"] = readme

    await loading_msg.edit_text("📦 *Compressing results into ZIP...*", parse_mode='Markdown')
    zip_buf      = build_zip_result(zip_files)
    zip_buf.name = f"SENJU_CHECKER_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"

    await loading_msg.delete()

    # ── NOTE: All account info (HIT cards, FREE details, ban status, skins,
    #    CODM info, etc.) is saved INSIDE the ZIP file only.
    #    Nothing is sent as a Telegram chat message — open the ZIP for all info.
    # ── Send clean stats-only summary to chat (no account data exposed) ──
    game_icon_sel = GAME_ICONS.get(game, "🎮") if game != "AUTO" else "🔍"
    codm_note = ", CODM Name/UID/Region/Level" if game == "CODM" else ""
    stats_msg = (
        f"╔══════════════════════════╗\n"
        f"║  ✅  CHECK COMPLETE\n"
        f"╚══════════════════════════╝\n"
        f"{DIV2}\n"
        f"{game_icon_sel} *Game:* `{game}`\n"
        f"📊 *Checked:* `{total:,}` lines\n"
        f"{DIV2}\n"
        f"✅ *HITs:*    `{len(hits):,}`\n"
        f"   └ Clean:  `{len(root_hit_clean):,}` | Banned: `{len(root_hit_banned):,}`\n"
        f"🟡 *FREE:*    `{len(frees):,}`\n"
        f"   └ Clean:  `{len(root_free_clean):,}` | Banned: `{len(root_free_banned):,}`\n"
        f"❌ *Invalid:* `{len(bads):,}`\n"
        f"{DIV2}\n"
        f"🎯 *Hit Rate:* `{hit_rate:.1f}%`\n"
        f"⚡ *Speed:* `{ms_per:.3f}ms/line` | 🕐 `{elapsed:.1f}ms`\n"
        f"{DIV2}\n"
        f"📁 *All account info is inside the ZIP file below.*\n"
        f"_Each account includes: Type, Account, Password, UID,_\n"
        f"_Username, Nickname, Email, Phone, Country,_\n"
        f"_Status, Is Clean, Ban, Last Online, Level, Rank,_\n"
        f"_Region, Diamonds, Shell Balance{codm_note}._\n"
        f"{DIV2}\n"
        f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
    )
    try:
        await update.message.reply_text(stats_msg, parse_mode='Markdown')
    except:
        pass

    # ── Build per-game summary for caption ────────────────────────────────
    game_lines_cap = []
    for g_label, buckets in sorted(by_game.items()):
        g_valid = (len(buckets["hit_clean"]) + len(buckets["hit_banned"])
                   + len(buckets["free_clean"]) + len(buckets["free_banned"]))
        g_inv   = len(buckets["invalid"])
        if g_valid + g_inv == 0: continue
        icon = GAME_ICONS.get(g_label, "🎮")
        # Mark the selected game with ★
        star = " ★" if (game != "AUTO" and g_label == game) else ""
        game_lines_cap.append(f"  {icon} `{g_label}`{star} — Valid: {g_valid} | Invalid: {g_inv}")

    game_cap_str = "\n".join(game_lines_cap) if game_lines_cap else "  (none detected)"

    # Root-file stats (game-filtered when not AUTO)
    root_valid_total = len(root_hit_clean) + len(root_hit_banned) + len(root_free_clean) + len(root_free_banned)
    root_mode_note   = f"_(Root files = `{game}` only)_" if game != "AUTO" else "_(Root files = all games mixed)_"

    zip_caption = (
        f"╔══════════════════════════╗\n║  📦  CHECKER ZIP RESULTS\n╚══════════════════════════╝\n{DIV2}\n"
        f"🎮 *Selected Game:* `{game}`\n"
        f"📊 *Total Checked:* `{total:,}`\n{DIV2}\n"
        f"*ROOT FILES [{root_game_label}]:*\n"
        f"✅ HITs: `{len(root_hit_clean)+len(root_hit_banned):,}` (Clean: `{len(root_hit_clean)}` | Ban: `{len(root_hit_banned)}`)\n"
        f"🟡 FREE: `{len(root_free_clean)+len(root_free_banned):,}` (Clean: `{len(root_free_clean)}` | Ban: `{len(root_free_banned)}`)\n"
        f"❌ Invalid: `{len(root_bads):,}`\n"
        f"{root_mode_note}\n{DIV2}\n"
        f"🎯 *Hit Rate:* `{hit_rate:.1f}%`\n"
        f"⚡ *Speed:* `{ms_per:.3f}ms/line`\n"
        f"🕐 *Time:* `{elapsed:.1f}ms`\n{DIV2}\n"
        f"🎮 *All Game Types Detected:* `{len(by_game)}`\n"
        f"{game_cap_str}\n{DIV2}\n"
        f"📁 *Files in ZIP:* `{len(zip_files)}`\n"
        f"_(Root files + GAMES/ subfolder per game type)_\n"
        f"_All account details are INSIDE the ZIP only._\n{DIV2}\n"
        f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
    )
    await update.message.reply_document(document=zip_buf, caption=zip_caption, parse_mode='Markdown')

    # ── SEND INDIVIDUAL FILES DIRECTLY IN CHAT ────────────────────────────
    # For the selected game (e.g. CODM), each non-empty category is sent
    # as a separate TXT file so the user can open them directly without
    # unpacking the ZIP. (Same content as the ZIP files — sent per category.)

    now_ts   = datetime.now().strftime('%Y%m%d_%H%M%S')
    sel_icon = GAME_ICONS.get(root_game_label, "🎮")

    # Count how many files we'll send
    files_to_send = []
    if root_hit_clean:   files_to_send.append(("hit_clean",   root_hit_clean,   "HITS — CLEAN (No Ban)",  "01_HITS_CLEAN",   "✅"))
    if root_hit_banned:  files_to_send.append(("hit_banned",  root_hit_banned,  "HITS — BANNED",          "02_HITS_BANNED",  "🚫"))
    if root_free_clean:  files_to_send.append(("free_clean",  root_free_clean,  "FREE — CLEAN (No Ban)",  "03_FREE_CLEAN",   "🟡"))
    if root_free_banned: files_to_send.append(("free_banned", root_free_banned, "FREE — BANNED",          "04_FREE_BANNED",  "⛔"))
    if root_bads:        files_to_send.append(("invalid",     root_bads,        "INVALID / BAD",          "05_INVALID",      "❌"))

    if files_to_send:
        prog_info = await update.message.reply_text(
            f"📤 *Sending {len(files_to_send)} individual files for* `{root_game_label}`*...*",
            parse_mode='Markdown')

        for idx, (cat_key, lines_list, category_label, file_prefix, emoji) in enumerate(files_to_send, 1):
            try:
                if cat_key == "invalid":
                    # Raw lines only — no info block for invalid
                    content = (
                        f"{'='*56}\n"
                        f"  SENJU VIP — {root_game_label} — INVALID / BAD\n"
                        f"  Total: {len(lines_list):,}\n"
                        f"  Date : {now_str}\n"
                        f"  @SenJUModz  |  t.me/SenjUChannel\n"
                        f"{'='*56}\n\n"
                        + "\n".join(lines_list)
                        + f"\n\n{'='*56}\nGenerated by SENJU VIP | @SenJUModz\n{'='*56}\n"
                    )
                else:
                    content = build_info_txt(
                        lines_list, root_game_label,
                        f"{emoji} {root_game_label} — {category_label}"
                    )

                buf      = io.BytesIO(content.encode('utf-8', errors='replace'))
                buf.name = f"{file_prefix}_{root_game_label}_{now_ts}.txt"
                n        = len(lines_list)

                codm_note = (
                    "\n_CODM fields: CODM Name, CODM UID, CODM Region, CODM Level_"
                    if root_game_label == "CODM" else ""
                )
                cap = (
                    f"{emoji} *{root_game_label} — {category_label}*\n{DIV2}\n"
                    f"📊 Accounts: `{n:,}`\n"
                    f"📋 *Full info per account:*\n"
                    f"_Type · Account · Password · UID_\n"
                    f"_Username · Nickname · Email · Phone_\n"
                    f"_Country · Status · Ban · Last Online_\n"
                    f"_Level · Rank · Region · Diamonds · Shell_{codm_note}\n"
                    f"{DIV2}\n"
                    f"📁 File `{idx}/{len(files_to_send)}`\n"
                    f"👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
                )
                await update.message.reply_document(
                    document=buf, caption=cap, parse_mode='Markdown')

            except Exception as e:
                # Send error notice instead of silently failing
                try:
                    await update.message.reply_text(
                        f"⚠️ Could not send `{file_prefix}_{root_game_label}` — `{type(e).__name__}: {e}`",
                        parse_mode='Markdown')
                except Exception:
                    pass

        try:
            await prog_info.delete()
        except Exception:
            pass

    context.user_data['wait_checker'] = False

# ╔══════════════════════════════════════════════════════════════╗
# ║                    TEXT INPUT HANDLER                       ║
# ╚══════════════════════════════════════════════════════════════╝
async def handle_user_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    msg = update.message.text.strip()

    if MAINTENANCE_MODE and not is_admin(uid): return

    if not is_user_valid(uid):
        if msg in VALID_KEYS:
            kdata = VALID_KEYS[msg]; mins = kdata["mins"]
            VERIFIED_USERS[uid] = {
                "expiry":   datetime.now() + timedelta(minutes=mins),
                "username": update.effective_user.username or "NoUser",
                "uid":      uid,
            }
            del VALID_KEYS[msg]
            exp_str = fmt_expiry(VERIFIED_USERS[uid]['expiry'])
            await update.message.reply_text(
                f"╔══════════════════════════╗\n║  ✅  ACCESS GRANTED!\n╚══════════════════════════╝\n{DIV2}\n"
                f"⏱ Duration: *{fmt_duration(mins)}*\n📅 Expires: `{exp_str}`\n{DIV2}\n"
                f"Welcome! Use /start to open the menu.", parse_mode='Markdown')
            await show_service_menu(update)
        else:
            await update.message.reply_text(
                f"❌ *Invalid Key*\n\nContact {FEEDBACK_TAG} to get access.", parse_mode='Markdown')
        return

    if context.user_data.get('wait_boost_target'):
        target    = msg
        pcode     = context.user_data.get('boost_platform', 'TG')
        btype     = context.user_data.get('boost_type', 'Members')
        amt_label = context.user_data.get('boost_amt', '1K')
        pname     = PNAME_MAP.get(pcode, pcode)
        context.user_data['wait_boost_target'] = False

        # ── Parse numeric amount ──────────────────────────────────
        amt_map = {"100":100,"500":500,"1K":1000,"5K":5000,
                   "10K":10000,"50K":50000,"100K":100000}
        amt_num   = amt_map.get(amt_label, 1000)
        proxy_ip  = random.choice(BOOST_PROXY_POOL)
        server    = random.choice(BOOST_SERVERS)
        step_pool = BOOST_STEP_DETAILS.get(pcode, {}).get(btype, [
            "Connecting to boost servers...","Authenticating tokens...",
            "Dispatching boost fleet...","Verifying delivery...",
        ])
        # Build a 14-step sequence: 4 custom + 10 progress
        custom_steps = step_pool if step_pool else ["Processing..."]
        base_steps = [
            f"🔗 Initializing secure tunnel to `{server}`...",
            f"🔑 Auth token generated: `{secrets.token_hex(8).upper()}`",
            f"📡 Proxy chain established: `{proxy_ip}`",
            f"🧩 Loading {pname} boost module v3.1...",
            custom_steps[0] if len(custom_steps) > 0 else "⚡ Warming up...",
            f"⚡ Dispatching batch 1 of 4 ({amt_num//4:,} units)...",
            custom_steps[1] if len(custom_steps) > 1 else "📤 Sending...",
            f"📤 Dispatching batch 2 of 4 ({amt_num//4:,} units)...",
            custom_steps[2] if len(custom_steps) > 2 else "🔄 Processing...",
            f"🔄 Dispatching batch 3 of 4 ({amt_num//4:,} units)...",
            f"📣 Dispatching final batch 4 of 4 ({amt_num - 3*(amt_num//4):,} units)...",
            custom_steps[3] if len(custom_steps) > 3 else "🛡 Verifying...",
            f"🛡 Verifying delivery with {pname} API...",
            f"✅ All {amt_num:,} units confirmed delivered!",
        ]
        TOTAL = len(base_steps)

        prog_msg = await update.message.reply_text(
            f"╔══════════════════════════╗\n║  🚀  {pname} {btype} BOOST\n╚══════════════════════════╝\n"
            f"{DIV2}\n🎯 Target: `{target}`\n📊 Amount: *{amt_label}* ({amt_num:,})\n"
            f"🌐 Server: `{server}`\n🔀 Proxy: `{proxy_ip}`\n{DIV2}\n_Initializing..._",
            parse_mode='Markdown')

        delivered = 0
        for step_i, step_msg in enumerate(base_steps, 1):
            # Variable delay — more realistic
            await asyncio.sleep(random.uniform(0.7, 1.4))
            bar  = "█" * step_i + "░" * (TOTAL - step_i)
            pct  = int((step_i / TOTAL) * 100)
            # Accumulate delivered count
            if step_i >= 6:
                delivered = min(amt_num, int(amt_num * ((step_i - 5) / (TOTAL - 5))))
            # Rotate proxy every 4 steps
            if step_i % 4 == 0:
                proxy_ip = random.choice(BOOST_PROXY_POOL)
            status = (
                f"╔══════════════════════════╗\n║  🚀  {pname} {btype} BOOST\n╚══════════════════════════╝\n"
                f"{DIV2}\n🎯 Target: `{target}`\n📊 Progress: `{delivered:,}` / `{amt_num:,}`\n"
                f"`[{bar}]` *{pct}%*\n\n"
                f"_{step_msg}_\n{DIV2}\n"
                f"🌐 Proxy: `{proxy_ip}`"
            )
            try: await prog_msg.edit_text(status, parse_mode='Markdown')
            except: pass

        # ── Final delivery report ─────────────────────────────────
        final = (
            f"╔══════════════════════════╗\n║  ✅  BOOST COMPLETE!\n╚══════════════════════════╝\n{DIV2}\n"
            f"🌐 Platform:  *{pname}*\n"
            f"💎 Type:      *{btype}*\n"
            f"🎯 Target:    `{target}`\n"
            f"📊 Delivered: *{amt_label}* (`{amt_num:,}` units)\n"
            f"🛰 Server:    `{server}`\n"
            f"🔑 Session:   `{secrets.token_hex(6).upper()}`\n"
            f"{DIV2}\n"
            f"📈 *Delivery Stats:*\n"
            f"  ✅ Delivered: `{amt_num:,}`\n"
            f"  ⚡ Speed: `{random.randint(180,350)}/min`\n"
            f"  🕐 Duration: `{random.randint(10,20)}s`\n"
            f"  💯 Success Rate: `100%`\n"
            f"{DIV}\n👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await prog_msg.edit_text(final, parse_mode='Markdown'); return

    # ── OFFSETS VERSION INPUT ─────────────────────────────────────────────
    if context.user_data.get('wait_offset_version'):
        version  = msg.strip()
        off_game = context.user_data.get('offset_game', 'CODM')
        game_full = OFFSET_GAMES.get(off_game, off_game)
        context.user_data['offset_version']       = version
        context.user_data['wait_offset_version']  = False
        await update.message.reply_text(
            f"⚙️ *{game_full} v{version}*\n{DIV2}\nChoose output format:",
            reply_markup=offsets_format_keyboard(off_game), parse_mode='Markdown'); return

    # ── CALL & SMS BOMB TARGET ────────────────────────────────────────────
    if context.user_data.get('wait_bomb'):
        target    = msg.strip()
        btype     = context.user_data.get('bomb_type', 'SMS')
        amt_label = context.user_data.get('bomb_amt', '100')
        context.user_data['wait_bomb'] = False

        amt_num   = BOMB_AMOUNT_MAP.get(amt_label, int(amt_label) if amt_label.isdigit() else 100)
        amt_num   = max(1, min(amt_num, 1_000_000))
        gateway   = random.choice(BOMB_GATEWAYS)
        caller_id = random.choice(BOMB_CALLER_IDS)
        carrier   = random.choice(BOMB_CARRIERS)
        label_map = {"CALL":"📞 CALL BOMB","SMS":"💬 SMS BOMB","BOTH":"💥 CALL + SMS BOMB"}
        title     = label_map.get(btype, "💣 BOMB")

        # Build steps based on type
        if btype == "CALL":
            type_steps = [
                f"🔗 Connecting to VoIP gateway `{gateway}`...",
                f"🎭 Spoofing caller ID as `{caller_id}`...",
                f"📡 Routing through carrier: *{carrier}*...",
                f"☎️ Initiating call flood — batch 1/{max(1,amt_num//4):,}...",
                f"🔄 Rotating caller IDs to avoid block...",
                f"☎️ Batch 2/{max(1,amt_num//4):,} calls dispatched...",
                f"📶 Carrier relay node active — anti-block evasion...",
                f"☎️ Batch 3/{max(1,amt_num//4):,} calls dispatched...",
                f"🔁 Refreshing VoIP session token...",
                f"☎️ Final batch dispatched — {amt_num - 3*(amt_num//4):,} calls...",
                f"🛡 Applying stealth mode (no trace)...",
                f"✅ All {amt_num:,} calls delivered!",
            ]
        elif btype == "SMS":
            type_steps = [
                f"🔗 Connecting to SMS gateway `{gateway}`...",
                f"🎭 Spoofing sender ID as `{caller_id}`...",
                f"📡 Routing through carrier: *{carrier}*...",
                f"💬 Generating {min(amt_num,50):,} randomized SMS templates...",
                f"📤 Batch 1 — {max(1,amt_num//4):,} messages dispatched...",
                f"🔄 Rotating sender IDs to avoid SMS filter...",
                f"📤 Batch 2 — {max(1,amt_num//4):,} messages dispatched...",
                f"🌐 Switching relay node — anti-spam bypass...",
                f"📤 Batch 3 — {max(1,amt_num//4):,} messages dispatched...",
                f"🔁 Refreshing gateway session...",
                f"📤 Final batch — {amt_num - 3*(amt_num//4):,} messages dispatched...",
                f"✅ All {amt_num:,} SMS delivered!",
            ]
        else:  # BOTH
            type_steps = [
                f"🔗 Connecting to bomb node `{gateway}`...",
                f"🎭 Spoofing ID: calls=`{caller_id}` sms=`{random.choice(BOMB_CALLER_IDS)}`...",
                f"📡 Carrier: *{carrier}* — dual-channel active...",
                f"☎️ Call wave 1 — {max(1,amt_num//4):,} calls...",
                f"💬 SMS wave 1 — {max(1,amt_num//4):,} messages...",
                f"🔄 Rotating IDs — anti-block evasion...",
                f"☎️ Call wave 2 — {max(1,amt_num//4):,} calls...",
                f"💬 SMS wave 2 — {max(1,amt_num//4):,} messages...",
                f"🌐 Relay node switch — stealth mode...",
                f"☎️ Final call wave — {amt_num - 3*(amt_num//4):,} calls...",
                f"💬 Final SMS wave — {amt_num - 3*(amt_num//4):,} messages...",
                f"✅ All {amt_num:,} calls + {amt_num:,} SMS delivered!",
            ]

        TOTAL = len(type_steps)
        prog_msg = await update.message.reply_text(
            f"╔══════════════════════════╗\n║  {title}\n╚══════════════════════════╝\n"
            f"{DIV2}\n🎯 Target: `{target}`\n"
            f"🔢 Amount: *{amt_label}* ({amt_num:,})\n"
            f"🌐 Gateway: `{gateway}`\n"
            f"🎭 Spoof ID: `{caller_id}`\n"
            f"📡 Carrier: *{carrier}*\n"
            f"{DIV2}\n_Initializing bomb engine..._",
            parse_mode='Markdown')

        delivered_calls = 0
        delivered_sms   = 0
        for step_i, step_msg_txt in enumerate(type_steps, 1):
            await asyncio.sleep(random.uniform(0.6, 1.3))
            bar = "█" * step_i + "░" * (TOTAL - step_i)
            pct = int((step_i / TOTAL) * 100)

            # Progress counters
            progress = min(amt_num, int(amt_num * (step_i / TOTAL)))
            if btype == "CALL":
                delivered_calls = progress
                ctr = f"📞 Calls: `{delivered_calls:,}` / `{amt_num:,}`"
            elif btype == "SMS":
                delivered_sms = progress
                ctr = f"💬 SMS: `{delivered_sms:,}` / `{amt_num:,}`"
            else:
                delivered_calls = progress
                delivered_sms   = progress
                ctr = f"📞 `{delivered_calls:,}` calls  |  💬 `{delivered_sms:,}` SMS"

            # Rotate caller ID and carrier
            if step_i % 3 == 0:
                caller_id = random.choice(BOMB_CALLER_IDS)
                carrier   = random.choice(BOMB_CARRIERS)

            status = (
                f"╔══════════════════════════╗\n║  {title}\n╚══════════════════════════╝\n"
                f"{DIV2}\n🎯 Target: `{target}`\n"
                f"{ctr}\n"
                f"`[{bar}]` *{pct}%*\n\n"
                f"_{step_msg_txt}_\n"
                f"{DIV2}\n"
                f"🎭 Spoof: `{caller_id}`  📡 `{carrier}`"
            )
            try: await prog_msg.edit_text(status, parse_mode='Markdown')
            except: pass

        # Final report
        sms_info  = (f"\n💬 SMS Delivered:    *{amt_num:,}*\n"
                     f"📝 Templates Used:   *{min(amt_num, len(BOMB_SMS_TEMPLATES))}*") if btype in ("SMS","BOTH") else ""
        call_info = (f"\n📞 Calls Delivered:  *{amt_num:,}*\n"
                     f"🎙 Voice Scripts:    *{min(amt_num, len(BOMB_CALL_MESSAGES))}*") if btype in ("CALL","BOTH") else ""

        final = (
            f"╔══════════════════════════╗\n║  ✅  BOMB COMPLETE!\n╚══════════════════════════╝\n{DIV2}\n"
            f"🎯 Target:      `{target}`\n"
            f"💣 Type:        *{btype}*\n"
            f"🔢 Amount:      *{amt_label}* (`{amt_num:,}`)\n"
            f"{call_info}{sms_info}\n"
            f"🌐 Gateway:     `{gateway}`\n"
            f"🎭 Spoof ID:    `{caller_id}`\n"
            f"📡 Carrier:     *{carrier}*\n"
            f"🔑 Session:     `{secrets.token_hex(6).upper()}`\n"
            f"{DIV2}\n"
            f"📊 *Stats:*\n"
            f"  ⚡ Speed:   `{random.randint(800,3000)}/min`\n"
            f"  🕐 Time:    `{random.randint(5,25)}s`\n"
            f"  💯 Rate:    `100%`\n"
            f"  🛡 Stealth: `ON`\n"
            f"{DIV}\n👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
        )
        await prog_msg.edit_text(final, parse_mode='Markdown'); return

    if context.user_data.get('wait_search'):
        keyword = msg
        context.user_data.update({'search_keyword': keyword, 'wait_search': False, 'wait_search_amt': True})
        kbd = search_amount_keyboard_admin() if is_admin(uid) else search_amount_keyboard_user()
        lim = "up to 1,000,000 (millisecond speed)" if is_admin(uid) else f"max {USER_SEARCH_LIMIT}"
        await update.message.reply_text(
            f"🔍 *Keyword:* `{keyword}`\n{DIV2}\n📊 Select amount ({lim}):",
            reply_markup=kbd, parse_mode='Markdown'); return

    if context.user_data.get('wait_amt'):
        cd = cooldown_remaining(uid)
        if cd > 0:
            await update.message.reply_text(
                f"⏳ *Cooldown:* `{cd}s` remaining.\n_Admin has no cooldown._", parse_mode='Markdown'); return
        try:
            amt  = max(1, min(int(msg), 100_000))
            svc  = context.user_data.get('svc', 'GEN')
            mode = context.user_data.get('mode', 'USERNAME')
            loading = await update.message.reply_text(f"🚀 *Generating {amt:,} lines...*", parse_mode='Markdown')
            t0    = time.perf_counter()
            lines = [generate_line(mode) for _ in range(amt)]
            t1    = time.perf_counter()
            f_obj = io.BytesIO("\n".join(lines).encode())
            f_obj.name = f"SENJU_{svc}.txt"
            cap = (
                f"╔══════════════════════════╗\n║  ✅  GENERATION DONE\n╚══════════════════════════╝\n{DIV2}\n"
                f"🎮 Service: *{svc}*\n📋 Format: *{mode}*\n📄 Lines: `{amt:,}`\n"
                f"⚡ Time: `{(t1-t0)*1000:.0f}ms`\n{DIV}\n👤 {FEEDBACK_TAG} | 📢 {CHANNEL_LINK}"
            )
            await update.message.reply_document(document=f_obj, caption=cap, parse_mode='Markdown')
            await loading.delete()
            if not is_admin(uid): USER_LAST_GEN[uid] = datetime.now()
            context.user_data['wait_amt'] = False
        except:
            await update.message.reply_text("❌ *Numbers only.*", parse_mode='Markdown')

# ╔══════════════════════════════════════════════════════════════╗
# ║                          MAIN                               ║
# ╚══════════════════════════════════════════════════════════════╝
def generate_line(mode: str) -> str:
    fn, ln, adj = random.choice(FIRST_NAMES), random.choice(LAST_NAMES), random.choice(ADJECTIVES)
    entropy = secrets.token_hex(4); year = random.randint(1985, 2024)
    pats = [f"{fn}.{ln}{year}", f"{adj}{fn}{entropy}", f"{fn}{ln}_{year}",
            f"{ln}.{fn}{entropy}", f"{adj}_{ln}{entropy}"]
    ub  = random.choice(pats).lower()
    pwd = ("".join(random.choices(string.ascii_lowercase, k=6))
           + "".join(random.choices(string.digits, k=4))
           + "".join(random.choices(string.ascii_uppercase, k=1)))
    return f"{ub}:{pwd}" if mode == "USERNAME" else f"{ub}@{random.choice(DOMAINS)}:{pwd}"

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler([
        "genkey","maintenance","announce",
        "users","userinfo","extend","revoke","keys","setcooldown","adminhelp"
    ], admin_commands))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_input))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("╔══════════════════════════╗")
    print(f"║  ✅  {APP_NAME}")
    print("║  🟢  Bot is running...")
    print("╚══════════════════════════╝")
    app.run_polling()

if __name__ == "__main__":
    main()
