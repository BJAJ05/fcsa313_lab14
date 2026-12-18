import pytest

from validators import is_valid_email, password_strength


# ==========================================
# is_valid_email() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "email",
    [
        "",
        "user.example.com",
        "invalid-email",
    ],
    ids=[
        "empty-string",
        "missing-at-sign",
        "invalid-email-without-at",
    ],
)
def test_is_valid_email_returns_false_when_at_sign_is_missing(email):
    """@ тэмдэг агуулаагүй имэйл False буцаана."""
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "admin@test.com",
        "@test.com",
    ],
    ids=[
        "blocked-test-domain",
        "blocked-admin-address",
        "blocked-domain-with-empty-local-part",
    ],
)
def test_is_valid_email_returns_false_for_test_com_domain(email):
    """@test.com домэйнээр төгссөн хаягийг хориглоно."""
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "admin@gmail.com",
        "user@sub.test.com",
    ],
    ids=[
        "normal-email",
        "gmail-address",
        "subdomain-of-test-com",
    ],
)
def test_is_valid_email_returns_true_for_allowed_email(email):
    """@ агуулсан, @test.com-оор төгсөөгүй хаяг True буцаана."""
    assert is_valid_email(email) is True


def test_is_valid_email_returns_true_when_at_sign_is_at_end():
    """@ тэмдэг мөрийн төгсгөлд байхад одоогийн код True буцаана."""
    assert is_valid_email("user@") is True


def test_is_valid_email_returns_type_error_for_none_input():
    """None оролт өгөхөд TypeError үүснэ."""
    with pytest.raises(TypeError):
        is_valid_email(None)


def test_is_valid_email_returns_type_error_for_integer_input():
    """Тоон утгыг имэйл болгон дамжуулахад TypeError үүснэ."""
    with pytest.raises(TypeError):
        is_valid_email(12345)


# ==========================================
# password_strength() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "password",
    [
        "",
        "abc",
        "1234567",
        "abc1234",
    ],
    ids=[
        "empty-password",
        "three-characters",
        "seven-digit-characters",
        "seven-mixed-characters",
    ],
)
def test_password_strength_returns_weak_when_length_is_below_8(password):
    """8 тэмдэгтээс богино нууц үг weak байна."""
    assert password_strength(password) == "weak"


def test_password_strength_returns_weak_for_length_7_boundary():
    """7 тэмдэгттэй нууц үг weak байна."""
    assert password_strength("Abc1234") == "weak"


def test_password_strength_returns_strong_for_length_8_boundary():
    """Яг 8 тэмдэгттэй бөгөөд үсэг, тоо агуулсан нууц үг strong байна."""
    assert password_strength("Abc12345") == "strong"


@pytest.mark.parametrize(
    "password",
    [
        "abcdef12",
        "12345678",
        "abcdefgh",
        "!!!!!!!!",
    ],
    ids=[
        "letters-and-digits",
        "digits-only",
        "letters-only",
        "symbols-only",
    ],
)
def test_password_strength_returns_expected_result_for_length_8(password):
    """8 болон түүнээс дээш тэмдэгттэй нууц үгийн хүчийг шалгана."""
    expected = "strong" if any(c.isdigit() for c in password) and any(
        c.isalpha() for c in password
    ) else "medium"

    assert password_strength(password) == expected


def test_password_strength_returns_strong_when_password_has_letters_and_digits():
    """Үсэг болон тоо хоёуланг агуулсан нууц үг strong байна."""
    assert password_strength("MyPass123") == "strong"


def test_password_strength_returns_medium_when_password_has_only_letters():
    """Зөвхөн үсэг агуулсан, 8-аас доошгүй тэмдэгттэй нууц үг medium байна."""
    assert password_strength("MyPassword") == "medium"


def test_password_strength_returns_medium_when_password_has_only_digits():
    """Зөвхөн тоо агуулсан, 8-аас доошгүй тэмдэгттэй нууц үг medium байна."""
    assert password_strength("123456789") == "medium"


def test_password_strength_returns_type_error_for_none_input():
    """None оролтод len() ажиллах боломжгүй тул TypeError үүснэ."""
    with pytest.raises(TypeError):
        password_strength(None)


def test_password_strength_returns_type_error_for_integer_input():
    """Бүхэл тоог нууц үг болгон дамжуулахад TypeError үүснэ."""
    with pytest.raises(TypeError):
        password_strength(12345678)
