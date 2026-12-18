"""
validators.py-ийн тестүүд, СПЕЦИФИКАЦИ (модулийн docstring)-ийн дагуу бичсэн.

AI: Claude Opus 5.5 (claude-opus-5-5), 2026-12-18. Prompt: prompts/ajil2.md.
Код спецификациас зөрвөл тест СПЕЦИФИКАЦИЙГ дагана, тиймээс унасан тест бол олдвор.

Шаардлагын код:
  E1 '@' яг нэг     E2 '@'-ийн дараа '.'     E3 '@'-ийн өмнөх хэсэг хоосон биш
  E4 test.com домэйн хүлээж авахгүй          E0 бүх дүрэм биелвэл True
  P1 weak (урт < 8)  P2 medium (>= 8, тоо эсвэл үсэг дутуу)  P3 strong (>= 8, тоо БА үсэг)
"""
import pytest

from validators import is_valid_email, password_strength


# ============================================================ is_valid_email

# E0: бүх дүрэм биелсэн хаягууд
@pytest.mark.parametrize("email", [
    "user@example.com",
    "first.last@mail.example.org",
    "a@b.co",           # спецификацийн жишээ домэйн
])
def test_E0_valid_email_accepted(email):
    assert is_valid_email(email) is True


# E1: '@' яг НЭГ
def test_E1_no_at_sign_rejected():
    assert is_valid_email("userexample.com") is False


def test_E1_two_adjacent_at_signs_rejected():
    assert is_valid_email("user@@example.com") is False


def test_E1_two_separate_at_signs_rejected():
    assert is_valid_email("a@b@example.com") is False


# E2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.'
def test_E2_domain_without_dot_rejected():
    assert is_valid_email("user@localhost") is False


def test_E2_dot_only_in_local_part_rejected():
    # '.' нь '@'-ийн ӨМНӨ байгаа ч дараа нь алга
    assert is_valid_email("first.last@example") is False


def test_E2_boundary_single_dot_in_domain_accepted():
    # Хамгийн бага хүчинтэй домэйн: нэг '.'
    assert is_valid_email("a@b.c") is True


def test_E2_dot_right_after_at_accepted_per_literal_spec():
    # Спецификаци зөвхөн "'@'-ийн дараа '.' байх" гэж шаардана. "a@.com" үүнийг
    # хангана. Домэйны шошго хоосон байгаа нь бодит амьдралд буруу ч
    # спецификацид заагаагүй тул тодруулах асуулт.
    assert is_valid_email("a@.com") is True


# E3: '@'-ийн ӨМНӨХ хэсэг хоосон биш
def test_E3_empty_local_part_rejected():
    assert is_valid_email("@example.com") is False


def test_E3_boundary_one_char_local_part_accepted():
    assert is_valid_email("a@example.com") is True


# E4: test.com домэйныг хүлээж авахгүй
def test_E4_test_com_domain_rejected():
    assert is_valid_email("user@test.com") is False


def test_E4_test_com_domain_uppercase_rejected():
    # Домэйн нэр том, жижиг үсэг ялгадаггүй (RFC 5321), тиймээс TEST.COM бол test.com
    assert is_valid_email("USER@TEST.COM") is False


@pytest.mark.parametrize("email", [
    "user@mytest.com",       # test.com-оор төгссөн ч өөр домэйн
    "user@test.co",
    "user@test.com.mn",
    "test.com@example.com",  # 'test.com' нь локал хэсэгт
])
def test_E4_similar_but_different_domain_accepted(email):
    assert is_valid_email(email) is True


# Алдааны зам: спецификаци exception заагаагүй тул буруу оролт False буцаана
def test_E_empty_string_rejected_without_exception():
    assert is_valid_email("") is False


# ============================================================ password_strength

# P1: урт < 8 бол 'weak'
@pytest.mark.parametrize("pw", ["", "a", "abc12"])
def test_P1_short_password_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_P1_boundary_length_7_with_letter_and_digit_is_weak():
    # 7 < 8: тоо, үсэг хоёулаа байсан ч weak
    assert password_strength("abcdef1") == "weak"


# P2: урт >= 8, тоо ЭСВЭЛ үсэг дутуу бол 'medium'
def test_P2_boundary_length_8_letters_only_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_P2_boundary_length_8_digits_only_is_medium():
    assert password_strength("12345678") == "medium"


def test_P2_symbols_only_is_medium():
    # тоо ч, үсэг ч алга. "дутуу" тул weak биш medium
    assert password_strength("!@#$%^&*") == "medium"


# P3: урт >= 8, дор хаяж нэг тоо БА нэг үсэг бол 'strong'
def test_P3_boundary_length_8_letter_and_digit_is_strong():
    assert password_strength("abcdefg1") == "strong"


def test_P3_long_mixed_password_is_strong():
    assert password_strength("Password2026!") == "strong"


def test_P3_cyrillic_letters_count_as_letters():
    # Спецификаци "үсэг" гэсэн, латин гэж хязгаарлаагүй
    assert password_strength("нууцүг12") == "strong"
