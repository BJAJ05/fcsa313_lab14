#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)          # 2 жилээс илүү шинэчлэгдээгүй: updated_at < 2024-09-01

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}

# Кирилл үсэгтэй адилхан харагддаг латин үсэг (homoglyph) → кирилл. Зөвхөн орлуулагч утга
# таних ба нэр харьцуулахад хэрэглэнэ ("байхгvй" → "байхгүй", "Эpдэнэ" → "Эрдэнэ").
HOMOGLYPHS = str.maketrans("AaBCcEeHKMOoPpTXxYyv", "АаВСсЕеНКМОоРрТХхУуү")
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

STAFF_ID = re.compile(r"S\d{5}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_SEPARATORS = re.compile(r"[;,\s]+")
PHONE = re.compile(r"\d{4}")
ROOM = re.compile(r"\d{3}[а-яёөү]?")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
CYRILLIC = "А-ЯЁӨҮа-яёөү"
NAME = re.compile(rf"[{CYRILLIC}]+(-[{CYRILLIC}]+)*")
NAME_CHAR = re.compile(rf"[{CYRILLIC}-]")


def is_placeholder(value):
    """Толины "Дутуу утгын тухай тохиролцоо": хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'
    (латин үсгээр буруу бичсэн хувилбарыг оруулаад) бол утгагүй, орлуулагч утга."""
    norm = " ".join((value or "").translate(HOMOGLYPHS).split()).lower()
    return norm in PLACEHOLDERS


def person_key(r):
    """U2-т хүнийг харьцуулах түлхүүр: зай, латин homoglyph-ийн алдааг хүний ялгаа гэж тооцохгүй."""
    return tuple(" ".join(r[c].translate(HOMOGLYPHS).split()) for c in ("lastname", "firstname"))


def parse_date(value):
    """'YYYY-MM-DD' хэлбэртэй, бодит огноо бол date, эс бөгөөс None."""
    if not ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """Жишээ болгож U1-ийг бичиж өгсөн. U2-ийг (staff_id зөрчил) ТА нэм."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    # U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил
    holder = {}
    for n, r in rows:
        sid = r["staff_id"]
        if is_placeholder(sid):
            continue
        if sid not in holder:
            holder[sid] = (n, person_key(r))
        elif holder[sid][1] != person_key(r):
            first_n, (last, first) = holder[sid]
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон (мөр {first_n}: {last} {first})"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        # C1: заавал талбар хоосон эсвэл орлуулагч утгатай
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 заавал талбар {col} утгагүй ({r[col]!r})"))
        # C2: заавал биш талбарт орлуулагч утга. Жинхэнэ хоосон ('') бол зөв: утга байхгүй гэсэн үг.
        for col in OPTIONAL:
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col}-д орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат, муж. Толины дагуу зөвхөн утга БАЙГАА үед шалгана (орлуулагч бол Completeness)."""
    found = []
    for n, r in rows:
        sid = r["staff_id"]
        if not is_placeholder(sid) and not STAFF_ID.fullmatch(sid):
            found.append((n, f"V1 staff_id формат буруу ({sid!r})"))

        email = r["email"]
        if not is_placeholder(email):
            parts = [p for p in EMAIL_SEPARATORS.split(email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V3 нэг нүдэнд {len(parts)} и-мэйл ({email!r})"))
            elif not EMAIL.fullmatch(email):
                found.append((n, f"V2 и-мэйлийн формат буруу ({email!r})"))

        phone = r["ext_phone"]
        if phone and not is_placeholder(phone) and not PHONE.fullmatch(phone):
            found.append((n, f"V4 ext_phone яг 4 орон биш ({phone!r})"))

        room = r["room"]
        if room and not is_placeholder(room) and not ROOM.fullmatch(room):
            found.append((n, f"V5 room формат буруу ({room!r})"))

        hire = r["hire_date"]
        if not is_placeholder(hire):
            d = parse_date(hire)
            if d is None:
                found.append((n, f"V6 hire_date YYYY-MM-DD бодит огноо биш ({hire!r})"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of ({AS_OF})-оос хойш ({hire})"))

        upd = r["updated_at"]
        if not is_placeholder(upd) and parse_date(upd) is None:
            found.append((n, f"V8 updated_at YYYY-MM-DD бодит огноо биш ({upd!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Нэг зүйл нэг л янзаар бичигдсэн үү: бичиг үсэг (K1), зай (K2), ангилал (K3, K4)."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue
            if re.search(r"\s", v):
                found.append((n, f"K2 {col}-д илүү зай ({v!r})"))
            compact = re.sub(r"\s+", "", v)
            if not NAME.fullmatch(compact):
                bad = sorted({c for c in compact if not NAME_CHAR.fullmatch(c)})
                chars = ", ".join(f"{c!r} U+{ord(c):04X}" for c in bad) or "зураасны байрлал"
                found.append((n, f"K1 {col}-д кирилл бус тэмдэгт: {chars} ({v!r})"))
        edu = r["education"]
        if not is_placeholder(edu) and edu not in EDUCATION:
            found.append((n, f"K3 education хяналттай жагсаалтад алга ({edu!r})"))
        job = r["job_title"]
        if not is_placeholder(job) and job not in JOB_TITLES:
            found.append((n, f"K4 job_title хяналттай жагсаалтад алга ({job!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """units.csv лавлахтай тулгах. units = {"U01": "Компьютерийн ухааны тэнхим", ...}"""
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад алга ({uid!r})"))
        elif not is_placeholder(name) and name != units[uid]:
            found.append((n, f"A2 {uid}-ийн нэр {name!r} ≠ лавлахын {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """updated_at < 2024-09-01 бол хуучирсан. Буруу огноо бол V8 (энд давхар тоолохгүй)."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at={d} ({STALE_BEFORE}-ээс өмнө, 2+ жил шинэчлэгдээгүй)"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combo = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combo[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
