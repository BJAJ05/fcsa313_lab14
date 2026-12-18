# Ажил 3 - Self-healing: prompt ба AI-ийн гаралт

- AI: Claude Code (Claude Opus 5.5)
- Огноо: 2026-12-18
- Оролт: demo-v2.html-ийн DOM бүтнээрээ, мөн эвдэрсэн тестийн алдааны мессеж (results/pw-v2-broken.txt).

## Prompt

````
Playwright тест UI шинэчлэгдсэний дараа эвдэрсэн:

  await page.locator('#loginBtn').click();
  TimeoutError: locator.click: Timeout 10000ms exceeded.
    - waiting for locator('#loginBtn')

Хуучин (v1) элемент: <button id="loginBtn" type="submit">Нэвтрэх</button>
Шинэ хуудасны (v2) DOM:

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго,
итгэлцлийн үндэслэлээ тайлбарла.
````

## AI-ийн хариулт

> Хуучин элементийн "хурууны хээ": `button` таг, `type="submit"`, харагдах текст "Нэвтрэх", нэвтрэх формын цорын ганц илгээх товч. v2-д `id` устсан ч бусад шинж хэвээр. Эдгээр шинжийг тулгаж нэр дэвшигчдийг эрэмбэлэв:
>
> | # | Локатор | Итгэлцэл | Үндэслэл |
> |---|---|---|---|
> | 1 | `form.auth-form button[type="submit"]` | 0.93 | Хуудсан дахь цорын ганц формын цорын ганц submit товч. Таг, type, формд эзлэх үүрэг нь хуучин элементтэй ижил. Сул тал: шинэ `auth-form` класст тулгуурласан. |
> | 2 | `button.btn-primary` | 0.85 | Одоогоор хуудсанд ганц. Гэхдээ `btn-primary` бол загварын (CSS) класс: дараагийн дизайнд өөр товч ("Бүртгүүлэх") primary болж болно. |
> | 3 | `text=Нэвтрэх` | 0.60 | v2-д текст зөвхөн товчинд таарна. Гэвч v1-д гарчиг (`<h1>Нэвтрэх</h1>`) мөн таардаг тул текст дангаараа хоёрдмол утгатай. |
>
> Санал: self-healing засварт №1 `form.auth-form button[type="submit"]`-ийг хэрэглэ. Урт хугацаанд CSS бүтцэд тулгуурлахаас илүүтэй хэрэглэгчийн хардаг утгаар хайдаг `getByRole('button', { name: 'Нэвтрэх' })` нь ийм эвдрэлээс урьдчилан сэргийлнэ.

## Шалгалт (AI-ийн итгэлцлийг баталгаажуулах)

Санал болгосон локатор бүр хэдэн элементэд таарч байгааг Playwright-ийн `locator.count()`-оор хоёр хуудсан дээр тоолов:

| Локатор                                    | v1  | v2  |
| ------------------------------------------ | --- | --- |
| `#loginBtn`                                | 1   | 0   |
| `form.auth-form button[type="submit"]`     | 0   | 1   |
| `button.btn-primary`                       | 0   | 1   |
| `text=Нэвтрэх`                             | 2   | 1   |
| `getByRole('button', { name: 'Нэвтрэх' })` | 1   | 1   |

AI-ийн №3-ын тухай анхааруулга (v1-д хоёр элемент) зөв байв. AI засвар (№1, №2) нь зөвхөн v2-т тохирно, v1 дээр 0 элемент олно. Хоёр хувилбарт яг нэг элемент олдог цорын ганц локатор бол семантик `getByRole`.

Сонголт: тестэд №1-ийг хэрэглэсэн ([tests_pw/login.spec.ts](../tests_pw/login.spec.ts), "self-healing" тест), үр дүн: [results/pw-v2-healed.txt](../results/pw-v2-healed.txt).
