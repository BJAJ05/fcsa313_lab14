# Ажил 2 - Код → нэгжийн тест: prompt ба AI-ийн гаралт

## 1. Спецификаци + код (tests_ai/)

- AI: Claude (Anthropic), загвар Claude Opus 5.5 (`claude-opus-5-5`), VS Code дахь Claude Code-оор
- Огноо: 2026-12-18
- Оролт: validators.py файлыг БҮТНЭЭР нь (docstring-ийн спецификаци + код) өгсөн.
- Гаралт: [tests_ai/test_validators.py](../tests_ai/test_validators.py). Файлыг засваргүй commit хийсэн (Ажил 2a).

### Prompt (Лекц 14, 33-р слайдын "сайн prompt")

````
Та туршлагатай QA инженер. Доорх СПЕЦИФИКАЦИ ба КОДЫГ харьцуул.
pytest тестүүд бич:
  - спецификацийн шаардлага бүрд дор хаяж нэг тест,
  - зааг утгууд (Л9-ийн boundary дүрмээр),
  - алдааны замууд (ValueError г.м.),
  - тест бүрийн нэрэнд аль шаардлагыг шалгаж буйг тусга.
Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич
(унасан тест нь олдвор болно).

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

### AI-ийн хариултын гол хэсэг

Тестийн кодоос гадна AI дараах тайлбарыг өгсөн:

> Шаардлагыг E0-E4 (и-мэйл), P1-P3 (нууц үг) гэж кодлож, тест бүрийн нэрэнд оруулсан. Нийт 29 тест (parametrize-ийг тусад нь тоолсон).
>
> Спецификаци ба кодыг харьцуулахад дараах зөрүү харагдаж байна. Эдгээрийг шалгах тестүүд одоогийн код дээр УНАХ ёстой:
> - E1: код зөвхөн `"@" in email`-ийг шалгадаг. `user@@example.com`, `a@b@example.com` True буцаана.
> - E2: '@'-ийн дараах '.'-ийг огт шалгадаггүй. `user@localhost`, `first.last@example` True буцаана.
> - E3: локал хэсэг хоосон эсэхийг шалгадаггүй. `@example.com` True буцаана.
> - E4: `endswith("@test.com")` нь том, жижиг үсэг ялгадаг. `USER@TEST.COM` True буцаана. Домэйн том, жижиг үсэг ялгадаггүй (RFC 5321) гэж үзсэн. Энэ бол тайлбарын асуудал.
>
> password_strength спецификацитай таарч байна. Зааг (урт 7/8), "зөвхөн тэмдэгт" (тоо ч, үсэг ч алга → medium), кирилл үсгийг шалгасан.
>
> Спецификаци exception заагаагүй тул ValueError-ийн тест бичээгүй. Оронд нь хоосон мөр exception-гүйгээр False буцаахыг шалгав.
>
> Тодруулах: `a@.com` нь үгчилсэн спецификацийн дагуу хүчинтэй (тестэд True гэж бичсэн). `None` зэрэг str биш оролтын зан төлөв заагаагүй.

### Ажиллуулалт

`pytest tests_ai/ -v 2>&1 | tee results/pytest-ai-before.txt` → 6 failed, 23 passed ([results/pytest-ai-before.txt](../results/pytest-ai-before.txt)).

## 2. Туршилт: ЗӨВХӨН код, docstring-гүй (tests_ai_code_only/)

- AI: ChatGPT (OpenAI), chatgpt.com
- Огноо: 2026-12-18
- Оролт: зөвхөн хоёр функцийн код. Спецификацийн docstring-ийг өгөөгүй.
- Гаралт: [tests_ai_code_only/test_validators.py](../tests_ai_code_only/test_validators.py). Тестийн кодыг засваргүй хадгалсан.
- Энэ хавтас pyproject.toml-ийн `testpaths`-д ороогүй тул энгийн `pytest` ажиллуулалтад орохгүй.

### Prompt

````
Та туршлагатай QA инженер. Доорх Python модуль (validators.py)-д pytest тестүүд бич:
  - функц бүрд тест,
  - зааг утгууд (boundary),
  - алдааны замууд (ValueError г.м.),
  - тест бүрийн нэрэнд юуг шалгаж буйг тусга.
Тест файл `from validators import is_valid_email, password_strength` гэж import хийнэ.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
````

### AI-ийн хариулт (тестийн кодоос бусад хэсэг, засваргүй)

> Доорх тестүүдийг `test_validators.py` файлд байрлуулна. Тестүүд нь функц бүрийн үндсэн ажиллагаа, зааг утгууд, хэвийн бус оролт болон алдааны нөхцөлүүдийг шалгана.
>
> (тестийн код: tests_ai_code_only/test_validators.py)
>
> Тест ажиллуулах: `pip install pytest`, `pytest -v`, эсвэл `pytest -v test_validators.py`
>
> **QA анхаарах зүйлс**
>
> Одоогийн кодын хувьд дараах зүйлийг анхаарах хэрэгтэй:
>
> 1. `is_valid_email("user@")` болон `is_valid_email("@example.com")` нь `True` буцаана. Өөрөөр хэлбэл жинхэнэ имэйл хаягийн бүтцийг бүрэн шалгахгүй.
> 2. `@test.com`-ийг зөвхөн жижиг, том үсгийн яг таарсан хэлбэрээр шалгаж байгаа тул `user@TEST.COM` нь `True` буцаана.
> 3. Хоёр функцэд `None` эсвэл тоон утга дамжуулахад `TypeError` үүснэ. Харин өгөгдсөн кодод зориудаар үүсгэх `ValueError` байхгүй.
>
> **Тайлбар:** Эдгээр нь одоогийн `validators.py` кодын бодит ажиллагааг шалгах characterization тестүүд юм. Имэйл хаягийг илүү хатуу шалгах шаардлага байгаа бол дээрх зарим `True` үр дүнг бизнес шаардлагын дагуу өөрчилж, эх кодыг мөн сайжруулах хэрэгтэй.

### Ажиллуулалт (validators.py засахаас ӨМНӨ)

`pytest tests_ai_code_only/ -v 2>&1 | tee results/pytest-ai-code-only.txt` → 27 passed ([results/pytest-ai-code-only.txt](../results/pytest-ai-code-only.txt)).
