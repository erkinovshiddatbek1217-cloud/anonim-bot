# TARIXIY XARITA

**Interaktiv tarixiy xarita platformasi**

Muallif: **Shiddat Erkinov**

O‘quvchi dunyo siyosiy xaritasidan davlatni tanlaydi — va o‘sha davlatning
poytaxti, bayrog‘i, pul birligi hamda administrator kiritgan tarixiy
ma’lumotlari (davrlar, voqealar, shaxslar, maqolalar, manbalar) professional
panelda ochiladi.

---

## Mundarija

1. [Qanday texnologiyalar ishlatilgan](#1-qanday-texnologiyalar-ishlatilgan)
2. [Loyiha tuzilishi](#2-loyiha-tuzilishi)
3. [Ma’lumotlar bazasi tuzilishi](#3-malumotlar-bazasi-tuzilishi)
4. [Qanday ishga tushirish](#4-qanday-ishga-tushirish)
5. [Admin panelga qanday kirish](#5-admin-panelga-qanday-kirish)
6. [Yangi davlat qanday qo‘shiladi](#6-yangi-davlat-qanday-qoshiladi)
7. [Yangi tarixiy ma’lumot qanday kiritiladi](#7-yangi-tarixiy-malumot-qanday-kiritiladi)
8. [Interfeys imkoniyatlari](#8-interfeys-imkoniyatlari)
9. [Xavfsizlik](#9-xavfsizlik)
10. [Testlar](#10-testlar)
11. [Ishlab chiqarishga joylash](#11-ishlab-chiqarishga-joylash)
12. [Kelajakdagi kengaytmalar](#12-kelajakdagi-kengaytmalar)

---

## 1. Qanday texnologiyalar ishlatilgan

| Qatlam | Texnologiya | Nima uchun shu tanlangan |
| --- | --- | --- |
| Frontend | **React 18 + TypeScript + Vite** | Tez build, qat’iy tiplar, kod bo‘linishi (code splitting) |
| Xarita | **D3-geo + TopoJSON + Canvas 2D** | Tashqi tile-server va API kalitisiz ishlaydi; 200+ hududni 60 kadr/sek tezlikda chizadi |
| Holat | **Zustand** | Mavzu, rejim va xarita sozlamalarini `localStorage` da saqlaydi |
| Backend | **FastAPI + SQLAlchemy 2.0 + Pydantic v2** | Tiplashtirilgan API, avtomatik hujjatlar (`/api/docs`) |
| Baza | **SQLite** (standart) yoki **PostgreSQL** | Hech narsa sozlamasdan ishga tushadi; katta yuklama uchun `DATABASE_URL` ni almashtirish kifoya |
| Auth | **JWT + bcrypt** | Admin panelni himoyalash |

### Xarita bo‘yicha texnik qaror

Xarita uchun **MapLibre/Mapbox tile-serveri ishlatilmadi**, chunki ular
internet aloqasi va (odatda) API kalit talab qiladi. Buning o‘rniga:

* dunyo siyosiy xaritasi **lokal vektor asset** sifatida loyihada saqlanadi —
  `frontend/public/data/countries-110m.json` (108 KB) va
  `countries-50m.json` (yuqori aniqlik, kerak bo‘lganda yuklanadi);
* geometriya **D3-geo** yordamida **Canvas 2D** ga chiziladi.

Natijada platforma **to‘liq internetsiz ishlaydi**, hech qanday API kalit
talab qilinmaydi va dars vaqtida tarmoq uzilsa ham xarita ochiq qoladi.

> Vektor ma’lumot manbasi: [world-atlas](https://github.com/topojson/world-atlas)
> (Natural Earth, public domain).

**Nima uchun SVG emas, Canvas?** Globus aylanayotganda har kadrda 200 ga yaqin
ko‘pburchak qayta chiziladi. SVG’da bu 200 ta DOM tugunini yangilashni
anglatadi va kadr tezligi keskin tushadi; Canvas esa bitta rasm sifatida
chizadi va `devicePixelRatio` hisobga olinadi (4K va projektor ekranlarida aniq).

---

## 2. Loyiha tuzilishi

```
tarixiy-xarita/
├── backend/
│   ├── app/
│   │   ├── main.py                 FastAPI ilovasi, xatolarni qayta ishlash, SPA tarqatish
│   │   ├── core/
│   │   │   ├── config.py           Sozlamalar (.env orqali)
│   │   │   ├── security.py         Parol hash va JWT
│   │   │   ├── blocks.py           Kontent bloklarini tekshirish/tozalash (XSS himoyasi)
│   │   │   └── text.py             Slug hosil qilish
│   │   ├── db/
│   │   │   ├── base.py             SQLAlchemy bazasi
│   │   │   ├── session.py          Ulanish va sessiya
│   │   │   ├── init_db.py          Jadval yaratish, birinchi administrator
│   │   │   ├── world_registry.py   205 ta davlat reyestri (o‘zbekcha nomlar)
│   │   │   └── seed.py             Demo tarixiy kontent
│   │   ├── models/                 Country, Period, Event, Figure, Article, Source, Image, …
│   │   ├── schemas/                Pydantic sxemalari (API kontrakti)
│   │   └── api/
│   │       ├── crud.py             Umumiy CRUD router generatori
│   │       └── routes/             auth, countries, content, maps, search, uploads, settings
│   ├── tests/                      54 ta pytest sinovi
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── public/data/                Xarita vektor ma’lumotlari (TopoJSON)
    └── src/
        ├── map/
        │   ├── atlas.ts            TopoJSON yuklash, chegara va markazlarni hisoblash
        │   ├── camera.ts           Proyeksiyalar, masshtab, hududga «uchish»
        │   ├── render.ts           Canvas renderi (okean, chegaralar, yorliqlar)
        │   └── MapCanvas.tsx       Interaktiv xarita komponenti
        ├── components/             Panel, qidiruv, vaqt chizig‘i, kontent bloklari, …
        │   └── admin/              Blok muharriri, forma maydonlari
        ├── pages/
        │   ├── ExplorerPage.tsx    Asosiy sahifa (xarita + panel)
        │   └── admin/              Admin panel sahifalari
        ├── lib/                    API mijozi, tiplar, formatlash, inline matn
        ├── state/                  UI holati va autentifikatsiya
        ├── styles/                 Dizayn tokenlari va uslublar
        └── __tests__/              29 ta vitest sinovi
```

---

## 3. Ma’lumotlar bazasi tuzilishi

```
Country (davlatlar)
 ├── map_id            xaritadagi hudud kaliti (ISO 3166-1 raqamli kod, masalan "860")
 ├── name, official_name, name_en
 ├── capital, currency, currency_code
 ├── iso2, iso3, iso_numeric, flag_emoji, flag_url
 ├── continent, region, languages, population, area_km2
 ├── short_description
 ├── content            ← boy kontent (blok JSON)
 └── is_published, sort_order, created_at, updated_at

HistoricalPeriod (tarixiy davrlar)   → country_id (bo‘sh bo‘lsa — umumiy davr)
 └── name, slug, start_year, end_year, description, color, sort_order

HistoricalEvent (tarixiy voqealar)   → country_id, period_id, image_id
 └── title, date_text, start_year, end_year, summary, content, tags, importance

HistoricalFigure (tarixiy shaxslar)  → country_id, period_id, image_id
 └── name, role, birth/death (yil va matn), summary, biography, tags

Article (maqolalar)                  → country_id, period_id, cover_image_id
 └── title, slug, summary, content, tags, sort_order

Source (manbalar)                    → country_id
 └── title, author, publication, year, url, notes

Image (rasmlar)                      → country_id
 └── url, filename, title, caption, credit, kind

Category (kategoriyalar)             erkin taksonomiya: name, slug, kind, color
MapSnapshot (xarita qatlamlari)      name, year, geojson, is_published
User (foydalanuvchilar)              username, hashed_password, role (admin/editor/viewer)
Setting (sozlamalar)                 key, value
```

Voqea, shaxs va maqolalar manbalar bilan **ko‘pdan-ko‘pga** bog‘lanadi
(`event_sources`, `figure_sources`, `article_sources`).

### Nima uchun kontent HTML emas, JSON bloklar?

Tarixiy matn bazada `[{"type": "heading", …}, {"type": "fact", …}]`
ko‘rinishida saqlanadi. Bu:

* **XSS xavfini yo‘q qiladi** — frontend hech qachon `dangerouslySetInnerHTML`
  ishlatmaydi, har bir blok o‘z React komponentiga aylanadi;
* bir xil kontentni turli joyda (panel, projektor rejimi) turlicha
  ko‘rsatishga imkon beradi;
* yangi blok turi qo‘shish uchun bitta komponent yozish kifoya.

Qo‘llab-quvvatlanadigan bloklar: `heading`, `paragraph`, `list`, `quote`,
`fact` (muhim fakt kartasi), `note`, `timeline`, `table`, `image`, `gallery`,
`source`, `divider`. Matn ichida `**qalin**`, `*kursiv*` va
`[matn](https://havola)` ishlaydi.

---

## 4. Qanday ishga tushirish

Talablar: **Python 3.11+** va **Node.js 18+**.

### 4.1. Backend

```bash
cd tarixiy-xarita/backend

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # sozlamalarni tahrirlang (ayniqsa SECRET_KEY)

uvicorn app.main:app --reload --port 8000
```

Birinchi ishga tushirishda avtomatik ravishda:

* jadvallar yaratiladi;
* administrator hisobi yaratiladi;
* **205 ta davlat** reyestri va **10 ta demo davlat** uchun tarixiy kontent joylanadi.

API hujjatlari: <http://127.0.0.1:8000/api/docs>

### 4.2. Frontend

Yangi terminalda:

```bash
cd tarixiy-xarita/frontend
npm install
npm run dev
```

Sayt ochiladi: <http://localhost:5173>
(dev-server `/api` so‘rovlarini backendga o‘zi yo‘naltiradi).

### 4.3. Bitta serverda (ishlab chiqarish uchun)

```bash
cd tarixiy-xarita/frontend && npm run build
cd ../backend && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Backend yig‘ilgan frontendni avtomatik topadi va hammasi bitta manzildan
ishlaydi: <http://127.0.0.1:8000>

### 4.4. PostgreSQL bilan ishlatish

`.env` faylida:

```
DATABASE_URL=postgresql+psycopg://foydalanuvchi:parol@localhost:5432/tarixiy_xarita
```

Boshqa hech narsani o‘zgartirish shart emas.

---

## 5. Admin panelga qanday kirish

1. Saytning yuqori o‘ng burchagidagi **«Kirish»** tugmasini bosing
   (yoki to‘g‘ridan-to‘g‘ri `/admin/kirish` manziliga o‘ting).
2. Standart hisob:

   | Login | Parol |
   | --- | --- |
   | `admin` | `TarixiyXarita2026!` |

> ⚠️ **Birinchi kirishdanoq parolni almashtiring.** Buning uchun `.env` faylida
> `FIRST_ADMIN_PASSWORD` ni o‘zgartiring (bo‘sh bazada) yoki admin paneldagi
> **Foydalanuvchilar** bo‘limidan parolni yangilang.

### Rollar

| Rol | Huquqlari |
| --- | --- |
| **admin** | Barcha kontent + foydalanuvchilarni boshqarish |
| **editor** (muharrir) | Faqat kontent yaratish/tahrirlash/o‘chirish |
| **viewer** | Faqat o‘qish |

O‘quvchi hech qanday admin tugmasini ko‘rmaydi — admin bo‘limlari faqat
tizimga kirgandan keyin ochiladi.

---

## 6. Yangi davlat qanday qo‘shiladi

Odatda **shart emas**: dunyodagi barcha davlatlar allaqachon bazada mavjud,
sizga faqat ularni **tahrirlash** kerak bo‘ladi.

**Mavjud davlatni tahrirlash:**

1. Admin panel → **Davlatlar**.
2. Qidiruv orqali davlatni toping va nomini bosing.
3. Nomi, poytaxti, pul birligi, bayrog‘i va qisqa tavsifini kiriting.
4. **Tarixiy kontent** bo‘limida bloklar qo‘shing (pastda batafsil).
5. **Saqlash**.

**Butunlay yangi hudud qo‘shish** (masalan tarixiy davlat uchun):

1. Admin panel → **Davlatlar** → **+ Davlat**.
2. Majburiy maydonlar:
   * **Nomi** — masalan `Xorazm davlati`;
   * **Xarita kodi** (`map_id`) — xaritadagi hudud bilan bog‘lovchi kalit.

     Bu kod `frontend/public/data/countries-110m.json` faylidagi hudud
     `id` si — ISO 3166-1 **raqamli** kodi. Masalan:

     | Davlat | Kod |
     | --- | --- |
     | O‘zbekiston | `860` |
     | AQSH | `840` |
     | Misr | `818` |
     | Turkiya | `792` |
     | Xitoy | `156` |

     Agar hudud xaritada mavjud bo‘lmasa, istalgan noyob kod yozing
     (masalan `X-Xorazm`) — yozuv bazada bo‘ladi, qidiruvda topiladi,
     lekin xaritada bosiladigan hudud bo‘lmaydi.
3. **Yaratish** → so‘ng yozuvni ochib qolgan ma’lumotlarni to‘ldiring.

---

## 7. Yangi tarixiy ma’lumot qanday kiritiladi

### 7.1. Tarixiy davr yaratish

Admin panel → **Tarixiy davrlar** → **+ Tarixiy davr**

* **Nomi** — masalan `Temuriylar davri`
* **Davlat** — `O‘zbekiston` (bo‘sh qoldirsangiz davr umumiy bo‘ladi)
* **Boshlanish / tugash yili** — `1370` va `1507`

> Miloddan avvalgi sanalar **manfiy son** bilan yoziladi: `-329` →
> interfeysda `mil.avv. 329` ko‘rinadi.

Davr nomlari kodda qotirilmagan — istalgan nomdagi davrni o‘zingiz yaratasiz.

### 7.2. Tarixiy voqea qo‘shish

Admin panel → **Tarixiy voqealar** → **+ Tarixiy voqea**

| Maydon | Misol |
| --- | --- |
| Nomi | `Amir Temur hokimiyat tepasiga kelishi` |
| Davlat | `O‘zbekiston` |
| Tarixiy davr | `Temuriylar davri` |
| Sana (matn) | `1370-yil` |
| Boshlanish / tugash yili | `1370` / `1405` |
| Qisqa izoh | Panelda darhol ko‘rinadigan 1–2 jumla |
| Batafsil kontent | Blok muharriri (pastda) |
| Ahamiyati | `1–5` — xronologiyadagi belgi kattaligi |

### 7.3. Blok muharriridan foydalanish

Pastdagi tugmalar bilan blok qo‘shasiz:

| Tugma | Natija |
| --- | --- |
| **+ Sarlavha** | Bo‘lim sarlavhasi (katta / o‘rta / kichik) |
| **+ Matn** | Oddiy xatboshi |
| **+ Ro‘yxat** | Belgili yoki raqamli ro‘yxat |
| **+ Muhim fakt** | Alohida ajratilgan oltin rangli karta |
| **+ Iqtibos** | Muallifi ko‘rsatilgan iqtibos |
| **+ Xronologiya** | Yil + voqea ko‘rinishidagi vaqt chizig‘i |
| **+ Jadval** | Ustun va qatorli jadval |
| **+ Rasm** / **+ Galereya** | Rasm(lar); bosilganda kattalashadi |
| **+ Eslatma** | Ma’lumot / ogohlantirish bloki |
| **+ Manba** | Havolali manba satri |

Bloklarni **↑ ↓** tugmalari bilan joylashtirasiz, **✕** bilan o‘chirasiz,
**«Ko‘rib chiqish»** tugmasi natijani o‘quvchi ko‘radigan holatda ko‘rsatadi.

Matn ichida:

```
**qalin matn**        → qalin matn
*kursiv*              → kursiv
[matn](https://...)   → havola
```

### 7.4. Tarixiy shaxs qo‘shish

Admin panel → **Tarixiy shaxslar** → **+ Tarixiy shaxs**:
ismi, faoliyati, tug‘ilgan/vafot yillari, qisqa izoh va tarjimai hol (bloklar).

### 7.5. Rasm yuklash

Admin panel → **Rasmlar** → **+ Rasm** →
**«Kompyuterdan rasm yuklash»** (JPEG, PNG, WEBP, GIF; 8 MB gacha).
Yuklangandan keyin rasmni voqea, shaxs yoki maqolaga biriktirish mumkin.

### 7.6. Manba qo‘shish

Admin panel → **Manbalar**: nomi, muallifi, nashriyoti, yili, havolasi.
Manbalar davlat paneldagi **«Manbalar»** bo‘limida ko‘rinadi.

### 7.7. Natijani ko‘rish

Xaritaga qayting, davlatni bosing — kiritgan ma’lumotingiz darhol panelda
ko‘rinadi (qayta yuklash yoki kodni o‘zgartirish shart emas).

---

## 8. Interfeys imkoniyatlari

### Xarita bilan ishlash

| Amal | Natija |
| --- | --- |
| Sichqonchani olib borish | Hudud yorishadi + nomi tooltipda chiqadi |
| Bosish | Hudud tanlanadi, ma’lumot paneli ochiladi |
| Ikki marta bosish | Hududga yaqinlashadi |
| G‘ildirak | Kursor ostidagi nuqtani saqlagan holda masshtablash |
| Sudrash | Xaritani surish (globusda — aylantirish) |
| `Esc` | Panelni yopish |
| `Ctrl` / `Cmd` + `K` | Qidiruvni ochish |
| `←↑→↓` | Xaritani surish (klaviatura orqali) |
| `+` / `−` / `0` | Masshtab va boshlang‘ich holat |

### Rejimlar

* **Tekis xarita / Globus** — ikkita proyeksiya.
* **Nomlar** — davlat yorliqlarini yoqish/o‘chirish.
* **Aniqlik: standart / yuqori** — 110m yoki 50m vektor qatlam.
* **Qorong‘i / yorug‘ mavzu** — ☾ / ☀ tugmasi.
* **Projektor rejimi** (▣) — dars uchun: yiriklashtirilgan shrift, yuqori
  kontrast, ortiqcha elementlarsiz 16:9 layout.
* **Vaqt chizig‘i** — tarixiy xarita rejimi (pastda).

### Qidiruv

`Ctrl+K` → natijalar turlarga ajratiladi: **davlatlar**, **tarixiy shaxslar**,
**voqealar**, **maqolalar**, **davrlar**. `↑ ↓` bilan tanlab `Enter` bosing —
tegishli davlat xaritada ochiladi.

### Moslashuvchanlik

| Ekran | Ko‘rinish |
| --- | --- |
| Desktop / projektor | Xarita chapda, panel o‘ngda |
| Planshet | Panel kengligi kichrayadi |
| Mobil | Panel pastdan ko‘tariladigan varaq (bottom sheet) |

---

## 9. Xavfsizlik

* **Parollar** `bcrypt` bilan hashlanadi (ochiq matnda saqlanmaydi).
* **JWT** tokenlar; muddati tugagach avtomatik chiqish.
* Yozish amallari (`POST/PATCH/DELETE`) faqat muharrir yoki administrator
  uchun; o‘qish hammaga ochiq.
* **XSS**: kontent HTML emas, strukturaviy bloklar sifatida saqlanadi;
  serverda `bleach` bilan tozalanadi; frontendda `dangerouslySetInnerHTML`
  umuman ishlatilmaydi. `javascript:` va boshqa xavfli havolalar rad etiladi.
* **SQL injection**: barcha so‘rovlar SQLAlchemy ORM parametrlari orqali.
* **Fayl yuklash**: faqat rastr rasm formatlari; content-type va fayl
  imzosi (magic bytes) tekshiriladi; fayl nomi serverda qayta generatsiya
  qilinadi (path traversal himoyasi). SVG ataylab qabul qilinmaydi.
* **Ma’lumot tekshiruvi**: barcha kirish maydonlari Pydantic sxemalari orqali
  (uzunlik, yil oralig‘i, tur).
* Login xatosida bir xil xabar qaytariladi — mavjud loginlarni aniqlab
  olishning oldini oladi.

**Ishlab chiqarishda albatta:**

1. `.env` da `SECRET_KEY` ni uzun tasodifiy qiymatga almashtiring;
2. standart administrator parolini o‘zgartiring;
3. HTTPS orqali xizmat ko‘rsating;
4. `CORS_ORIGINS` ni faqat o‘z domeningizga cheklang.

---

## 10. Testlar

```bash
# Backend — 54 ta sinov
cd backend && .venv/bin/python -m pytest -q

# Frontend — 29 ta sinov + tiplar + lint + build
cd frontend
npm test
npm run typecheck
npm run lint
npm run build
```

Qamrab olingan sohalar: davlat tanlash, davlat ma’lumotlari, qidiruv,
autentifikatsiya va rollar, admin CRUD, voqea yaratish, kontent
sanitizatsiyasi (XSS), fayl yuklash tekshiruvlari, xarita kamerasi va
proyeksiyalari, sana formatlash, kontent bloklarining ko‘rinishi.

---

## 11. Ishlab chiqarishga joylash

```bash
# 1. Frontendni yig'ish
cd frontend && npm ci && npm run build

# 2. Backendni ishga tushirish (frontend avtomatik ulanadi)
cd ../backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Tavsiya: oldiga **nginx** qo‘yib HTTPS va statik fayllarni keshlash.
Yuklangan rasmlar `backend/media/` papkasida saqlanadi — uni zaxiralashni
unutmang.

---

## 12. Kelajakdagi kengaytmalar

Arxitektura quyidagilarga tayyor:

* **Tarixiy xarita qatlamlari.** `MapSnapshot` modeli va
  `/api/map-snapshots` endpointlari mavjud. Admin panelning
  **«Xarita qatlamlari»** bo‘limiga ma’lum bir yil uchun GeoJSON
  `FeatureCollection` yuklansa va qatlam chop etilsa, vaqt slayderi o‘sha
  davr chegaralarini ko‘rsata boshlaydi. Hozircha 10 ta davr belgisi
  (mil.avv. 500-yildan 1991-yilgacha) geometriyasiz yaratilgan, shuning
  uchun slayder ko‘rsatuv holatida ishlaydi va xarita zamonaviy chegaralarni
  saqlab qoladi.
* **Ko‘p tillilik.** Barcha interfeys matnlari komponentlar ichida
  markazlashgan; `Country` modelida `name` va `name_en` allaqachon ajratilgan.
* **Yangi kontent turlari.** Backendda `build_crud_router`, frontendda
  `resources.ts` — yangi model qo‘shish uchun har ikkalasiga bittadan yozuv
  qo‘shish kifoya.
* **Yangi blok turlari.** `core/blocks.py` ga tur qo‘shib,
  `ContentBlocks.tsx` ga bitta komponent yozish yetarli.

---

© 2026 **TARIXIY XARITA** · Muallif: **Shiddat Erkinov**
