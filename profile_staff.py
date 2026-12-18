#!/usr/bin/env python3
"""
Лаб 14, Ажил 5а: staff.csv-ийн профайл (дүрэм бичихээс ӨМНӨ өгөгдлийг судлах).

Ажиллуулах:  python3 profile_staff.py staff.csv
Багана бүрийн өвөрмөц утга, хоосон/зөвхөн зайтай утга, орлуулагч мэт утга,
кирилл бус үсэг, бага өвөрмөц утгатай баганын давтамжийг хэвлэнэ.
"""
import csv
import re
import sys
from collections import Counter

PLACEHOLDER_LIKE = re.compile(r"^\s*$|^-$|^0$|мэдээлэл")
LOW_CARDINALITY = 15


def main(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"Нийт {len(rows)} өгөгдлийн мөр (толгой мөрийг тооцоогүй)\n")
    print(f"{'Багана':<11}{'Өвөрмөц':>9}{'Хоосон/зай':>12}{'Орлуулагч мэт':>15}{'Кирилл бус үсэг':>17}")
    for col in rows[0]:
        vals = [r[col] for r in rows]
        blank = sum(1 for v in vals if not v.strip())
        placeholder = sum(1 for v in vals if PLACEHOLDER_LIKE.search(v))
        latin = sum(1 for v in vals if any(c.isalpha() and not "Ѐ" <= c <= "ӿ" for c in v))
        print(f"{col:<11}{len(set(vals)):>9}{blank:>12}{placeholder:>15}{latin:>17}")

    for col in rows[0]:
        counts = Counter(r[col] for r in rows)
        if len(counts) <= LOW_CARDINALITY:
            print(f"\n== {col} ({len(counts)} утга) ==")
            for v, k in counts.most_common():
                print(f"  {k:>4}  {v!r}")

    ids = Counter(r["staff_id"] for r in rows)
    full = Counter(tuple(r.values()) for r in rows)
    print(f"\nstaff_id 2+ удаа гарсан: {sum(1 for k in ids.values() if k > 1)} ID")
    print(f"Бүх талбараараа давхардсан илүү хуулбар: {sum(k - 1 for k in full.values() if k > 1)} мөр")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 profile_staff.py staff.csv")
    main(sys.argv[1])
