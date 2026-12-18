# Ажил 4 - Synthetic өгөгдөл: prompt-ын хувилбарууд ба AI-ийн гаралт

## v1 - эхний prompt (Лекц 14, 15-р слайдын загвар)

- AI: Claude Code (Claude Opus 5.5)
- Огноо: 2026-12-18
- Гаралт: [users-v1.csv](../users-v1.csv) (эхэндээ users.csv нэртэй байсан, v2 үүсгэхэд хуучин хувилбарыг ингэж хадгалсан), засваргүй.

### Prompt

```
PII агуулаагүй 20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV-ээр:
name,email,age,country,role. Бодит мэт боловч бүрэн зохиомол.
```

### AI-ийн хариулт

> Бүх нэр нь санамсаргүй хослуулсан зохиомол нэр, и-мэйлүүд нь баримт бичигт зориулж нөөцөлсөн `example.com`, `example.org`, `example.net` домэйнтэй (RFC 2606) тул бодит хүнд хамаарахгүй.

```csv
name,email,age,country,role
Bat-Erdene Dorj,bat-erdene.dorj@example.com,34,Mongolia,admin
Saruul Ganbold,saruul.ganbold@example.com,27,Mongolia,user
Emma Lindqvist,emma.lindqvist@example.org,41,Sweden,editor
Kenji Watanabe,kenji.watanabe@example.net,29,Japan,user
Amara Okafor,amara.okafor@example.com,36,Nigeria,viewer
Lucas Moreau,lucas.moreau@example.org,52,France,user
Priya Raman,priya.raman@example.com,23,India,editor
Diego Alvarez,diego.alvarez@example.net,45,Mexico,user
Hannah Becker,hannah.becker@example.com,31,Germany,viewer
Oyun-Erdene Batbayar,oyunerdene.b@example.com,19,Mongolia,user
Mateus Silva,mateus.silva@example.org,38,Brazil,admin
Sofia Rossi,sofia.rossi@example.com,26,Italy,user
Liam O'Connor,liam.oconnor@example.net,47,Ireland,editor
Min-ji Park,minji.park@example.com,33,South Korea,user
Aleksander Nowak,aleksander.nowak@example.org,58,Poland,viewer
Zainab Haddad,zainab.haddad@example.com,29,Jordan,user
Noah Thompson,noah.thompson@example.net,64,Canada,user
Tuya Enkhbold,tuya.enkhbold@example.com,22,Mongolia,editor
Isabella Costa,isabella.costa@example.org,35,Portugal,user
Arjun Mehta,arjun.mehta@example.com,43,India,viewer
```

### Шалгалт

`python3 check_data.py users.csv 2>&1 | tee results/check-v1.txt` → "Нийт 20 мөрөөс 0 асуудал олдлоо." ([results/check-v1.txt](../results/check-v1.txt)). Одоо `python3 check_data.py users-v1.csv`-ээр яг ижил гаралт гарна.

Скрипт илрүүлдэггүй зүйлсийг нүдээр шалгав: нэрс нь санамсаргүй хослол, и-мэйлүүд нь нөөц `example.*` домэйнтэй. Гэвч v1 prompt нас, role-ийн утга, улсын олон янз байдал, хоосон нүдийг тодорхой заагаагүй тул цэвэр гарсан нь prompt-ын баталгаа биш, AI-ийн өөрийн сонголт байв.

## v2 - сайжруулсан prompt

- AI: Claude (Anthropic), загвар Claude Opus 5.5 (`claude-opus-5-5`), VS Code дахь Claude Code-оор
- Огноо: 2026-12-18
- Гаралт: [users.csv](../users.csv) (эцсийн хувилбар), засваргүй.
- Өөрчлөлтийн шалтгаан: v1 цэвэр гарсан ч prompt нь шалгалтын нөхцлүүдийг (давтагдашгүй и-мэйл, насны муж, хоосон нүдгүй) болон PII-ийн хамгаалалтыг (нөөц домэйн, алдартай хүний нэргүй) тодорхой шаардаагүй. v2 эдгээрийг ил тод болгосон.

### Prompt

```
Та тест өгөгдөл бэлтгэгч. PII агуулаагүй, бодит мэт боловч бүрэн зохиомол
20 мөр хэрэглэгчийн өгөгдлийг CSV-ээр гарга.
- Багана яг энэ дарааллаар: name,email,age,country,role (толгой мөр + 20 мөр).
- name: нэр, овог хоёр хэсэгтэй, олон улсын холимог. Бодит алдартай хүн,
  брэнд, түүхэн зүтгэлтний нэр БҮҮ ашигла.
- email: давтагдашгүй, жижиг үсгээр, local@domain.tld хэлбэртэй, зөвхөн
  RFC 2606-ийн нөөц домэйн (example.com, example.org, example.net).
- age: бүхэл тоо, 18-75 хооронд.
- country: бодит улсын англи нэр, дор хаяж 8 өөр улс.
- role: зөвхөн admin, editor, viewer, user-ийн аль нэг.
- Хоосон нүд, илүү зай, таслал агуулсан утга бүү оруул.
Зөвхөн CSV-г кодын блокт гарга.
```

### AI-ийн хариулт

> 20 мөр, 17 өөр улс, нас 22-70, role дөрвөн төрөл. Алдартай хүн, брэндтэй давхцах нэрсээс (жишээ нь Sukhbaatar, Ferrari, Kapoor) зориуд зайлсхийсэн.

```csv
name,email,age,country,role
Ganzorig Altankhuyag,ganzorig.a@example.com,41,Mongolia,admin
Clara Johansson,clara.johansson@example.org,33,Sweden,editor
Hiroshi Tanaka,hiroshi.tanaka@example.net,57,Japan,viewer
Chiamaka Eze,chiamaka.eze@example.com,26,Nigeria,user
Julien Garnier,julien.garnier@example.org,38,France,user
Ananya Iyer,ananya.iyer@example.net,24,India,editor
Valeria Torres,valeria.torres@example.com,31,Mexico,user
Felix Hartmann,felix.hartmann@example.org,49,Germany,viewer
Enkhjargal Purev,enkhjargal.purev@example.net,35,Mongolia,user
Rafael Mendes,rafael.mendes@example.com,44,Brazil,admin
Giulia Marchetti,giulia.marchetti@example.org,28,Italy,user
Ciaran Doyle,ciaran.doyle@example.net,52,Ireland,editor
Seo-yeon Choi,seoyeon.choi@example.com,30,South Korea,user
Katarzyna Wojcik,katarzyna.wojcik@example.org,46,Poland,viewer
Layla Nasser,layla.nasser@example.net,27,Jordan,user
Ethan Clarke,ethan.clarke@example.com,61,Canada,user
Solongo Baatar,solongo.baatar@example.org,22,Mongolia,editor
Tiago Ferreira,tiago.ferreira@example.net,39,Portugal,user
Rohan Desai,rohan.desai@example.com,55,India,viewer
Ingrid Solberg,ingrid.solberg@example.org,70,Norway,user
```

### Шалгалт

`python3 check_data.py users.csv 2>&1 | tee results/check-v2.txt` → "Нийт 20 мөрөөс 0 асуудал олдлоо." ([results/check-v2.txt](../results/check-v2.txt)).
