import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_int_age(raw_value: str):
    if raw_value is None:
        return None

    stripped = raw_value.strip()
    if not stripped:
        return None
    if not re.fullmatch(r"[+-]?\d+", stripped):
        return None
    return int(stripped)


def check_users_csv(csv_path: Path) -> tuple[list[str], int]:
    issues: list[str] = []

    with csv_path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return ["Файл хоосон эсвэл header байхгүй байна"], 0
        rows = list(reader)

    actual_count = len(rows)
    if actual_count != EXPECTED_ROWS:
        issues.append(
            f"Мөрийн тоо {actual_count} байна (хүлээгдэж байсан: {EXPECTED_ROWS})"
        )

    email_rows = defaultdict(list)

    for row_num, row in enumerate(rows, start=2):
        raw_email = (row.get("email") or "").strip()
        if raw_email:
            email_rows[raw_email.lower()].append(row_num)
            if not EMAIL_RE.match(raw_email):
                issues.append(f"Мөр {row_num}: {raw_email} - и-мэйлийн формат буруу")

        raw_age = (row.get("age") or "").strip()
        if raw_age == "":
            issues.append(f"Мөр {row_num}: age хоосон байна")
        else:
            parsed_age = parse_int_age(raw_age)
            if parsed_age is None:
                issues.append(f"Мөр {row_num}: age={raw_age} - тоон утга биш")
            elif not (0 < parsed_age < 120):
                issues.append(f"Мөр {row_num}: age={parsed_age} - мужаас гадуур")

        empty_cols = [
            col.strip()
            for col, val in row.items()
            if col is not None and (val is None or val.strip() == "")
        ]
        if empty_cols:
            issues.append(f"Мөр {row_num}: хоосон талбартай ({', '.join(empty_cols)})")

    for norm_email, nums in email_rows.items():
        if len(nums) > 1:
            row_list = ", ".join(str(n) for n in nums)
            issues.append(f"Мөр {row_list}: {norm_email} давхардсан")

    return issues, actual_count


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 check_data.py <file.csv>", file=sys.stderr)
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"Файл олдсонгүй: {path}", file=sys.stderr)
        sys.exit(1)

    issues, count = check_users_csv(path)
    print(f"Нийт {count} мөрөөс {len(issues)} асуудал олдлоо.")
    for issue in issues:
        print(issue)


if __name__ == "__main__":
    main()
