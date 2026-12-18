"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def codes(found):
    """[(мөр, "V2 ...")] → [(мөр, "V2")]: зөвхөн мөр ба дүрмийн кодыг харьцуулна."""
    return [(n, why.split()[0]) for n, why in found]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_id_given_to_another_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_in_another_unit_is_not_a_violation():
    # Ижил ID, ижил хүн, өөр нэгж: толинд зөвхөн "өөр овог/нэртэй хүн" хориотой
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_uniqueness(rows) == []


def test_u2_name_typo_is_not_treated_as_another_person():
    # Илүү зай, латин 'o' нь бичлэгийн алдаа (Consistency), өөр хүн биш
    rows = rows_of(row(), row(lastname=" Бат", firstname="Бoлд", room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_email_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_all_placeholder_variants_in_required_field_are_found(value):
    # "мэдээлэл байхгvй": латин 'v' үсэгтэй, нүдэнд ижил харагдана
    assert codes(check_completeness(rows_of(row(education=value)))) == [(2, "C1")]


@pytest.mark.parametrize("field, value", [("room", "мэдээлэл байхгvй"), ("room", " "),
                                          ("room", "-"), ("ext_phone", "0")])
def test_c2_placeholder_in_optional_field_is_found(field, value):
    assert codes(check_completeness(rows_of(row(**{field: value})))) == [(2, "C2")]


def test_c_clean_row_and_truly_empty_optional_fields_are_not_flagged():
    rows = rows_of(row(), row(staff_id="S10002", ext_phone="", room=""))
    assert check_completeness(rows) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email", ["batbayar.s@example", "nomin.n@example.edu.",
                                   "ariunaa.s@@example.edu", "uyanga.bexample.edu"])
def test_v2_malformed_email_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V2")]


@pytest.mark.parametrize("email", ["a.b@example.edu; info@example.edu",
                                   "a.b@example.edu, info@example.edu",
                                   "a.b@example.edu;info@example.edu",
                                   "a.b@example.edu info@example.edu"])
def test_v3_two_emails_in_one_cell_is_v3_not_v2(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V3")]


@pytest.mark.parametrize("hire_date", ["2019/03/15", "15.03.2019", "2026-13-01", "2026-02-30"])
def test_v6_invalid_hire_date_is_found(hire_date):
    assert codes(check_validity(rows_of(row(hire_date=hire_date)))) == [(2, "V6")]


def test_v7_hire_date_one_day_after_as_of_is_found():
    assert codes(check_validity(rows_of(row(hire_date="2026-09-02")))) == [(2, "V7")]


def test_v7_boundary_hire_date_equal_to_as_of_is_valid():
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


@pytest.mark.parametrize("field, value, code", [
    ("staff_id", "S1234", "V1"), ("staff_id", "s10001", "V1"),
    ("ext_phone", "123", "V4"), ("ext_phone", "12345", "V4"),
    ("room", "3045", "V5"), ("room", "321a", "V5"),   # 'a' нь латин үсэг
    ("updated_at", "2026/03/01", "V8"),
])
def test_v_format_violations_are_found(field, value, code):
    assert codes(check_validity(rows_of(row(**{field: value})))) == [(2, code)]


def test_v_placeholder_values_are_left_to_completeness():
    # Утга байхгүй бол формат шалгахгүй: нэг алдааг C ба V-д давхар тоолохгүй
    rows = rows_of(row(email="", ext_phone="0", room="мэдээлэл байхгvй"))
    assert check_validity(rows) == []


def test_v_clean_rows_are_not_flagged():
    rows = rows_of(row(), row(room="321а", ext_phone="0123", email="b.o-l_d+1@mail.example.edu"))
    assert check_validity(rows) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("field, value", [("firstname", "Бoлд"),       # латин 'o'
                                          ("firstname", "Tэмүүлэн"),   # латин 'T'
                                          ("lastname", "Эpдэнэ")])     # латин 'p'
def test_k1_latin_homoglyph_in_name_is_found(field, value):
    assert codes(check_consistency(rows_of(row(**{field: value})))) == [(2, "K1")]


@pytest.mark.parametrize("value", [" Бат", "Бат ", "Бат  ", "Бат  Эрдэнэ"])
def test_k2_extra_space_in_name_is_found_without_k1(value):
    assert codes(check_consistency(rows_of(row(lastname=value)))) == [(2, "K2")]


@pytest.mark.parametrize("education", ["MSc", "Master", "магистр", "Магистр ",
                                       "Бакалавр.", "Доктор (Ph.D)"])
def test_k3_education_outside_controlled_list_is_found(education):
    assert codes(check_consistency(rows_of(row(education=education)))) == [(2, "K3")]


def test_k4_job_title_outside_controlled_list_is_found():
    assert codes(check_consistency(rows_of(row(job_title="Лектор")))) == [(2, "K4")]


def test_k_clean_cyrillic_names_with_hyphen_and_mongolian_letters_are_not_flagged():
    rows = rows_of(row(lastname="Бат-Эрдэнэ", firstname="Өлзийсүрэн", education="Доктор",
                       job_title="Ахлах мэргэжилтэн"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_not_matching_reference_is_found():
    rows = rows_of(row(unit_id="U02", unit_name="Компьютерийн ухааны тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a_rows_matching_reference_are_not_flagged():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_one_day_before_threshold_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t1_boundary_2024_09_01_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t1_invalid_date_is_left_to_validity():
    # "2019/01/01" бол V8, энд давхар тоолохгүй
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_returns_rows_with_unique_combination():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combinations_are_not_returned():
    rows = rows_of(row(), row(staff_id="S10002", lastname="Дорж"))
    assert k_anonymity(rows) == []
