"""Boshlang'ich ma'lumotlar.

Ikki qatlam:

1. **Reyestr** — dunyodagi barcha davlatlar (nomi, poytaxti, pul birligi, qit'asi).
   Shu tufayli xaritadagi istalgan hudud bosilganda tartibli panel ochiladi.
2. **Demo kontent** — 10 ta davlat uchun tarixiy davrlar, voqealar, shaxslar va
   manbalar. Bu ma'lumotlar faqat interfeys ishlashini ko'rsatish uchun; ularni
   admin panel orqali tahrirlash yoki o'chirish mumkin.
"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.core.text import slugify
from app.db.world_registry import WORLD, flag_emoji
from app.models import (
    Country,
    HistoricalEvent,
    HistoricalFigure,
    HistoricalPeriod,
    MapSnapshot,
    Source,
)

logger = logging.getLogger("tarixiy_xarita.seed")


# --------------------------------------------------------------------------- #
# Blok yordamchilari — kontentni o'qishga qulay yozish uchun
# --------------------------------------------------------------------------- #


def h(text: str, level: int = 2) -> dict[str, Any]:
    return {"type": "heading", "text": text, "level": level}


def p(text: str) -> dict[str, Any]:
    return {"type": "paragraph", "text": text}


def fact(text: str, title: str = "Muhim fakt") -> dict[str, Any]:
    return {"type": "fact", "title": title, "text": text}


def quote(text: str, attribution: str | None = None) -> dict[str, Any]:
    return {"type": "quote", "text": text, "attribution": attribution or ""}


def bullets(*items: str) -> dict[str, Any]:
    return {"type": "list", "style": "bullet", "items": list(items)}


def timeline(title: str, *rows: tuple[str, str, str]) -> dict[str, Any]:
    return {
        "type": "timeline",
        "title": title,
        "items": [{"year": year, "title": name, "text": text} for year, name, text in rows],
    }


def table(caption: str, headers: list[str], rows: list[list[str]]) -> dict[str, Any]:
    return {"type": "table", "caption": caption, "headers": headers, "rows": rows}


def note(text: str, variant: str = "info") -> dict[str, Any]:
    return {"type": "note", "variant": variant, "text": text}


# --------------------------------------------------------------------------- #
# Demo kontent
# --------------------------------------------------------------------------- #

DEMO: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------ #
    "860": {  # O'zbekiston
        "official_name": "Oʻzbekiston Respublikasi",
        "languages": "oʻzbek tili",
        "short_description": (
            "Markaziy Osiyoning qoq markazida joylashgan davlat. Buyuk Ipak yoʻli "
            "chorrahasida shakllangan Samarqand, Buxoro va Xiva shaharlari ming yillar "
            "davomida savdo, ilm-fan va meʼmorchilik markazlari boʻlib kelgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Oʻzbekiston — Markaziy Osiyodagi, Amudaryo bilan Sirdaryo oraligʻida "
                "joylashgan davlat. Bu hudud tarixda **Movarounnahr** (arabcha "
                "\"daryo ortidagi yer\") nomi bilan mashhur boʻlgan."
            ),
            fact(
                "Samarqand, Buxoro va Xiva shaharlari YUNESKOning Butunjahon merosi "
                "roʻyxatiga kiritilgan. Samarqand tarixi 2750 yildan ortiq."
            ),
            h("Tarixiy geografiya", 3),
            p(
                "Mamlakat hududidan oʻtgan Buyuk Ipak yoʻli Xitoyni Oʻrta yer dengizi "
                "bilan bogʻlagan. Aynan shu joylashuv Movarounnahrni savdo, ilm va "
                "madaniyat chorrahasiga aylantirdi."
            ),
            bullets(
                "Sugʻd — Zarafshon vodiysidagi qadimgi viloyat",
                "Xorazm — Amudaryoning quyi oqimidagi qadimgi davlat",
                "Baqtriya — janubiy hududlar, Surxondaryo vohasi",
                "Fargʻona vodiysi — sharqiy chekka, qadimgi Dovon davlati",
            ),
            timeline(
                "Asosiy bosqichlar",
                ("mil.avv. VIII–VII asr", "Qadimgi davlatchilik", "Xorazm, Sugʻd va Baqtriya shakllanadi."),
                ("mil.avv. 329", "Aleksandr yurishi", "Makedoniyalik Aleksandr Sugʻdga kiradi, Spitamen qarshilik koʻrsatadi."),
                ("VIII asr", "Arab istilosi", "Movarounnahr Xalifalik tarkibiga qoʻshiladi, islom tarqaladi."),
                ("IX–X asr", "Somoniylar", "Buxoro poytaxtga aylanadi, Sharq Uygʻonish davri boshlanadi."),
                ("1370", "Amir Temur davlati", "Samarqand poytaxt qilib belgilanadi."),
                ("1991", "Mustaqillik", "31-avgust kuni mustaqillik eʼlon qilinadi."),
            ),
            h("Ilm-fan va madaniyat", 3),
            p(
                "IX–XI asrlarda Movarounnahr va Xorazm dunyo ilm-fanining yetakchi "
                "markazlaridan biri boʻldi. Al-Xorazmiy algebra asoslarini yaratdi, "
                "Beruniy Yerning oʻlchamlarini hisobladi, Ibn Sino tibbiyot "
                "qomusini yozdi."
            ),
            quote(
                "Ilm — insonning eng katta boyligi, uni na oʻgʻri oladi, na suv oqizadi.",
                "Sharq hikmati",
            ),
        ],
        "periods": [
            ("Qadimgi davr", -1000, 712, "Xorazm, Sugʻd, Baqtriya davlatlari; Ahamoniylar, Aleksandr, Kushonlar davri."),
            ("Arab istilosi va ilk islom davri", 712, 819, "Movarounnahrning Xalifalik tarkibiga kirishi."),
            ("Somoniylar davri", 819, 999, "Buxoro markazidagi mustaqil davlat, Sharq Uygʻonish davri."),
            ("Qoraxoniylar va Xorazmshohlar", 999, 1220, "Turkiy sulolalar hukmronligi, Xorazm yuksalishi."),
            ("Mugʻullar istilosi", 1220, 1370, "Chingizxon yurishi va Chigʻatoy ulusi davri."),
            ("Temuriylar davri", 1370, 1507, "Amir Temur va temuriylar davlati, meʼmorchilik va ilm yuksalishi."),
            ("Shayboniylar va xonliklar", 1500, 1868, "Buxoro, Xiva va Qoʻqon xonliklari davri."),
            ("Rossiya imperiyasi davri", 1868, 1917, "Turkiston general-gubernatorligi."),
            ("Sovet davri", 1924, 1991, "Oʻzbekiston SSR."),
            ("Mustaqillik davri", 1991, None, "Mustaqil Oʻzbekiston Respublikasi."),
        ],
        "events": [
            {
                "title": "Aleksandr Makedonskiyning Sugʻdga yurishi",
                "date_text": "mil.avv. 329–327-yillar",
                "start_year": -329,
                "end_year": -327,
                "summary": "Makedoniyalik Aleksandr Movarounnahrni bosib oladi; Spitamen boshchiligidagi qarshilik uch yil davom etadi.",
                "period": "Qadimgi davr",
                "importance": 4,
                "tags": ["qadimgi davr", "urush"],
                "content": [
                    p(
                        "Ahamoniylar davlatini magʻlub etgan Aleksandr mil.avv. 329-yilda "
                        "Amudaryodan oʻtib Sugʻdga kiradi va Marokandani (hozirgi Samarqand) egallaydi."
                    ),
                    fact(
                        "Sugʻd sarkardasi **Spitamen** olib borgan partizan urushi Aleksandr "
                        "yurishlaridagi eng uzoq davom etgan qarshiliklardan biri boʻlgan."
                    ),
                ],
            },
            {
                "title": "Qutayba ibn Muslimning Movarounnahrni zabt etishi",
                "date_text": "705–715-yillar",
                "start_year": 705,
                "end_year": 715,
                "summary": "Arab qoʻshinlari Buxoro, Samarqand va Xorazmni egallaydi; hududda islom dini tarqala boshlaydi.",
                "period": "Arab istilosi va ilk islom davri",
                "importance": 5,
                "tags": ["arab istilosi", "din"],
                "content": [
                    p(
                        "Umaviylar xalifaligi sarkardasi Qutayba ibn Muslim oʻn yil ichida "
                        "Movarounnahrning yirik shaharlarini boʻysundiradi."
                    ),
                    p(
                        "Istilo hududning madaniy hayotini tubdan oʻzgartirdi: arab yozuvi "
                        "joriy etildi, keyinchalik esa mahalliy ilmiy maktablar Xalifalikning "
                        "ilmiy markazlariga aylandi."
                    ),
                ],
            },
            {
                "title": "Somoniylar davlatining tashkil topishi",
                "date_text": "819–999-yillar",
                "start_year": 819,
                "end_year": 999,
                "summary": "Buxoro poytaxt boʻlgan mustaqil davlat; fors-tojik va turkiy madaniyat, ilm-fan gullab-yashnaydi.",
                "period": "Somoniylar davri",
                "importance": 5,
                "tags": ["davlatchilik", "ilm-fan"],
                "content": [
                    p(
                        "Somoniylar davrida Buxoro islom dunyosining eng yirik ilmiy "
                        "markazlaridan biriga aylandi. Shahar kutubxonasi Ibn Sino kabi "
                        "olimlarni tarbiyaladi."
                    ),
                    fact("Somoniylar davlatining eng qudratli hukmdori — Ismoil Somoniy (892–907)."),
                ],
            },
            {
                "title": "Chingizxon qoʻshinlarining bostirib kirishi",
                "date_text": "1219–1221-yillar",
                "start_year": 1219,
                "end_year": 1221,
                "summary": "Mugʻul yurishi natijasida Xorazmshohlar davlati quladi, Buxoro va Samarqand vayron etildi.",
                "period": "Mugʻullar istilosi",
                "importance": 5,
                "tags": ["urush", "mugʻullar"],
                "content": [
                    p(
                        "Oʻtror voqeasidan keyin boshlangan yurish Markaziy Osiyo shaharlari "
                        "uchun ogʻir talafot boʻldi. Sugʻorish tizimlari buzildi, aholi keskin kamaydi."
                    ),
                ],
            },
            {
                "title": "Amir Temur hokimiyat tepasiga kelishi",
                "date_text": "1370-yil",
                "start_year": 1370,
                "end_year": 1405,
                "summary": "Amir Temur Movarounnahrda hokimiyatni qoʻlga oladi va Samarqandni poytaxt qilib belgilaydi.",
                "period": "Temuriylar davri",
                "importance": 5,
                "tags": ["Amir Temur", "davlatchilik", "Samarqand"],
                "content": [
                    h("Davlatning tashkil topishi", 3),
                    p(
                        "1370-yilda Balx qurultoyidan soʻng Amir Temur Movarounnahrning yagona "
                        "hukmdori deb tan olinadi. Uning davlati keyinchalik Kichik Osiyodan "
                        "Hindiston chegaralarigacha choʻzildi."
                    ),
                    fact("Amir Temur 1370-yilda Movarounnahrda hokimiyatni qoʻlga olgan."),
                    h("Meʼmorchilik", 3),
                    p(
                        "Temur davrida Samarqandda Bibixonim masjidi, Shohi Zinda majmuasi, "
                        "Shahrisabzda esa Oqsaroy qurildi."
                    ),
                    table(
                        "Temur davridagi yirik inshootlar",
                        ["Inshoot", "Shahar", "Qurilgan davri"],
                        [
                            ["Oqsaroy", "Shahrisabz", "1380–1404"],
                            ["Bibixonim masjidi", "Samarqand", "1399–1404"],
                            ["Shohi Zinda majmuasi", "Samarqand", "XIV–XV asr"],
                            ["Ahmad Yassaviy maqbarasi", "Turkiston", "1389–1399"],
                        ],
                    ),
                ],
            },
            {
                "title": "Ulugʻbek rasadxonasining qurilishi",
                "date_text": "1428–1429-yillar",
                "start_year": 1428,
                "end_year": 1429,
                "summary": "Samarqandda oʻrta asrlarning eng aniq astronomiya rasadxonasi barpo etiladi.",
                "period": "Temuriylar davri",
                "importance": 5,
                "tags": ["ilm-fan", "astronomiya", "Ulugʻbek"],
                "content": [
                    p(
                        "Rasadxonaning asosiy asbobi — radiusi 40 metrga yaqin ulkan sekstant "
                        "boʻlgan. Bu yerda tuzilgan **\"Zij-i jadidi Koʻragoniy\"** yulduzlar "
                        "katalogi 1018 ta yulduz oʻrnini keltiradi."
                    ),
                    fact(
                        "Ulugʻbek yulduz yilining davomiyligini 365 kun 6 soat 10 daqiqa 8 soniya "
                        "deb hisoblagan — hozirgi aniq qiymatdan atigi bir necha soniya farq qiladi."
                    ),
                ],
            },
            {
                "title": "Buxoro, Xiva va Qoʻqon xonliklari davri",
                "date_text": "XVI–XIX asrlar",
                "start_year": 1500,
                "end_year": 1868,
                "summary": "Movarounnahr uchta xonlikka boʻlinadi; savdo yoʻllarining oʻzgarishi bilan iqtisodiy tanazzul boshlanadi.",
                "period": "Shayboniylar va xonliklar",
                "importance": 4,
                "tags": ["xonliklar", "davlatchilik"],
                "content": [
                    p(
                        "Shayboniyxon boshchiligida temuriylar hokimiyati tugatilgach, hudud "
                        "asta-sekin uchta mustaqil xonlikka boʻlinib ketdi."
                    ),
                    bullets(
                        "Buxoro xonligi (keyinchalik amirligi) — 1500–1920",
                        "Xiva xonligi — 1511–1920",
                        "Qoʻqon xonligi — 1709–1876",
                    ),
                ],
            },
            {
                "title": "Toshkentning Rossiya imperiyasi tomonidan olinishi",
                "date_text": "1865-yil",
                "start_year": 1865,
                "end_year": 1865,
                "summary": "Rus qoʻshinlari Toshkentni egallaydi; 1867-yilda Turkiston general-gubernatorligi tashkil etiladi.",
                "period": "Rossiya imperiyasi davri",
                "importance": 4,
                "tags": ["mustamlaka", "urush"],
                "content": [
                    p(
                        "Toshkentning olinishi Markaziy Osiyoning Rossiya imperiyasi tarkibiga "
                        "kirish jarayonidagi hal qiluvchi bosqich boʻldi."
                    ),
                ],
            },
            {
                "title": "Oʻzbekiston SSRning tashkil etilishi",
                "date_text": "1924-yil 27-oktabr",
                "start_year": 1924,
                "end_year": 1924,
                "summary": "Milliy-hududiy chegaralanish natijasida Oʻzbekiston Sovet Sotsialistik Respublikasi tuziladi.",
                "period": "Sovet davri",
                "importance": 4,
                "tags": ["sovet davri", "chegaralar"],
                "content": [
                    p(
                        "Milliy-hududiy chegaralanish bugungi Markaziy Osiyo davlatlari "
                        "chegaralarining asosini belgilab berdi."
                    ),
                ],
            },
            {
                "title": "Oʻzbekiston mustaqilligining eʼlon qilinishi",
                "date_text": "1991-yil 31-avgust",
                "start_year": 1991,
                "end_year": 1991,
                "summary": "Oliy Kengash mustaqillik toʻgʻrisidagi qarorni qabul qiladi; 1-sentabr Mustaqillik kuni deb belgilanadi.",
                "period": "Mustaqillik davri",
                "importance": 5,
                "tags": ["mustaqillik", "davlatchilik"],
                "content": [
                    p(
                        "1991-yil 31-avgustda Oʻzbekiston Respublikasining davlat mustaqilligi "
                        "eʼlon qilindi. Shu kundan boshlab mamlakat mustaqil tashqi siyosat "
                        "yurita boshladi."
                    ),
                    fact("Mustaqillik kuni har yili 1-sentabrda nishonlanadi."),
                ],
            },
        ],
        "figures": [
            {
                "name": "Muhammad al-Xorazmiy",
                "role": "Matematik, astronom, geograf",
                "birth_year": 783,
                "death_year": 850,
                "birth_date_text": "taxminan 783-yil",
                "death_date_text": "taxminan 850-yil",
                "period": "Arab istilosi va ilk islom davri",
                "summary": "Algebra fanining asoschisi; uning nomidan \"algoritm\" atamasi kelib chiqqan.",
                "tags": ["ilm-fan", "matematika"],
                "biography": [
                    p(
                        "Bagʻdoddagi \"Bayt ul-hikma\" da ishlagan. **\"Al-kitob al-muxtasar fi "
                        "hisob al-jabr va-l-muqobala\"** asari algebra fanining mustaqil soha "
                        "sifatida shakllanishiga asos boʻldi."
                    ),
                    fact("\"Algoritm\" soʻzi olimning nomi — al-Xorazmiy — lotincha talaffuzidan kelib chiqqan."),
                ],
            },
            {
                "name": "Abu Ali ibn Sino",
                "role": "Tabib, faylasuf, olim",
                "birth_year": 980,
                "death_year": 1037,
                "birth_date_text": "980-yil, Afshona (Buxoro yaqinida)",
                "death_date_text": "1037-yil, Hamadon",
                "period": "Somoniylar davri",
                "summary": "\"Tib qonunlari\" asari muallifi; asar Yevropa universitetlarida bir necha asr davomida darslik boʻlgan.",
                "tags": ["tibbiyot", "falsafa", "ilm-fan"],
                "biography": [
                    p(
                        "Buxoro yaqinidagi Afshona qishlogʻida tugʻilgan. Yoshligidanoq "
                        "Somoniylar saroy kutubxonasidan foydalanish imkoniga ega boʻlgan."
                    ),
                    p(
                        "**\"Al-Qonun fit-tib\"** (Tib qonunlari) besh kitobdan iborat tibbiyot "
                        "qomusi boʻlib, XII asrda lotin tiliga tarjima qilingan."
                    ),
                ],
            },
            {
                "name": "Abu Rayhon Beruniy",
                "role": "Qomusiy olim, astronom, geograf",
                "birth_year": 973,
                "death_year": 1048,
                "birth_date_text": "973-yil, Kot (Xorazm)",
                "death_date_text": "1048-yil, Gʻazna",
                "period": "Somoniylar davri",
                "summary": "Yer sharining radiusini oʻrta asrlar uchun hayratlanarli aniqlikda hisoblab chiqqan olim.",
                "tags": ["astronomiya", "geografiya", "ilm-fan"],
                "biography": [
                    p(
                        "150 dan ortiq asar yozgan. \"Hindiston\" asari oʻrta asr sharqshunosligining "
                        "eng muhim manbalaridan biri hisoblanadi."
                    ),
                    fact(
                        "Beruniy togʻ balandligidan foydalanib Yer radiusini hisoblagan va "
                        "haqiqiy qiymatga juda yaqin natija olgan."
                    ),
                ],
            },
            {
                "name": "Amir Temur",
                "role": "Sarkarda, davlat asoschisi",
                "birth_year": 1336,
                "death_year": 1405,
                "birth_date_text": "1336-yil 9-aprel, Xoja Ilgʻor (Shahrisabz yaqinida)",
                "death_date_text": "1405-yil 18-fevral, Oʻtror",
                "period": "Temuriylar davri",
                "summary": "Movarounnahrda markazlashgan davlat asoschisi; poytaxti — Samarqand.",
                "tags": ["hukmdor", "sarkarda"],
                "biography": [
                    p(
                        "1370-yildan boshlab Movarounnahrning yagona hukmdori. Uning davrida "
                        "Samarqand dunyo miqyosidagi meʼmoriy va savdo markaziga aylandi."
                    ),
                    quote("Kuch — adolatdadir.", "Amir Temurga nisbat beriladigan hikmat"),
                ],
            },
            {
                "name": "Mirzo Ulugʻbek",
                "role": "Hukmdor, astronom, matematik",
                "birth_year": 1394,
                "death_year": 1449,
                "birth_date_text": "1394-yil 22-mart, Sultoniya",
                "death_date_text": "1449-yil 27-oktabr, Samarqand",
                "period": "Temuriylar davri",
                "summary": "Samarqand rasadxonasi asoschisi, \"Zij-i jadidi Koʻragoniy\" yulduzlar katalogi muallifi.",
                "tags": ["astronomiya", "hukmdor", "ilm-fan"],
                "biography": [
                    p(
                        "Amir Temurning nabirasi. 1409-yildan Movarounnahr hokimi, 1447-yildan "
                        "temuriylar davlati hukmdori."
                    ),
                    p(
                        "Uning rahbarligida tuzilgan yulduzlar katalogi Yevropada XVII asrgacha "
                        "eng aniq astronomik jadvallardan biri sanalgan."
                    ),
                ],
            },
            {
                "name": "Alisher Navoiy",
                "role": "Shoir, mutafakkir, davlat arbobi",
                "birth_year": 1441,
                "death_year": 1501,
                "birth_date_text": "1441-yil 9-fevral, Hirot",
                "death_date_text": "1501-yil 3-yanvar, Hirot",
                "period": "Temuriylar davri",
                "summary": "Oʻzbek adabiy tilining asoschisi, \"Xamsa\" muallifi.",
                "tags": ["adabiyot", "til"],
                "biography": [
                    p(
                        "**\"Xamsa\"** — besh dostondan iborat majmua; \"Muhokamat ul-lugʻatayn\" "
                        "asarida turkiy tilning badiiy imkoniyatlarini asoslab bergan."
                    ),
                ],
            },
            {
                "name": "Zahiriddin Muhammad Bobur",
                "role": "Hukmdor, shoir, memuarist",
                "birth_year": 1483,
                "death_year": 1530,
                "birth_date_text": "1483-yil 14-fevral, Andijon",
                "death_date_text": "1530-yil 26-dekabr, Agra",
                "period": "Shayboniylar va xonliklar",
                "summary": "Boburiylar saltanati asoschisi, \"Boburnoma\" muallifi.",
                "tags": ["hukmdor", "adabiyot"],
                "biography": [
                    p(
                        "Andijonda tugʻilgan. 1526-yilda Panipat jangidan soʻng Hindistonda "
                        "Boburiylar saltanatiga asos soldi."
                    ),
                    fact(
                        "\"Boburnoma\" — turkiy tildagi eng mashhur memuar asarlardan biri; "
                        "unda XV–XVI asr Markaziy Osiyo va Hindiston hayoti tasvirlangan."
                    ),
                ],
            },
        ],
        "sources": [
            ("Boburnoma", "Zahiriddin Muhammad Bobur", "Sharq nashriyoti", 2008, None),
            ("Temur tuzuklari", "Amir Temur (nisbat beriladi)", "Gʻafur Gʻulom nashriyoti", 2011, None),
            ("Buxoro tarixi", "Abu Bakr Narshaxiy", "Fan nashriyoti", 1966, None),
            ("Oʻzbekiston tarixi (umumiy taʼlim darsligi)", None, "Oʻqituvchi", 2020, None),
        ],
    },
    # ------------------------------------------------------------------ #
    "840": {  # AQSH
        "official_name": "Amerika Qoʻshma Shtatlari",
        "languages": "ingliz tili",
        "short_description": (
            "Shimoliy Amerikadagi federativ respublika. 1776-yilda Britaniya "
            "mustamlakalaridan mustaqillik eʼlon qilgan 13 shtat asosida tashkil topgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "AQSH — 50 shtatdan iborat federativ davlat. Konstitutsiyasi 1787-yilda "
                "qabul qilingan va hozirgacha amal qilib kelayotgan eng eski yozma "
                "konstitutsiyalardan biridir."
            ),
            fact("Mustaqillik deklaratsiyasi 1776-yil 4-iyulda qabul qilingan."),
        ],
        "periods": [
            ("Mustamlaka davri", 1607, 1776, "Britaniya mustamlakalari davri."),
            ("Mustaqillik va davlat qurilishi", 1776, 1861, "Mustaqillik urushi va konstitutsiyaviy tuzum."),
            ("Fuqarolar urushi va qayta qurish", 1861, 1877, "Shimol va Janub oʻrtasidagi urush."),
            ("XX asr", 1900, 1991, "Ikkala jahon urushi va sovuq urush davri."),
        ],
        "events": [
            {
                "title": "Mustaqillik deklaratsiyasining qabul qilinishi",
                "date_text": "1776-yil 4-iyul",
                "start_year": 1776,
                "end_year": 1776,
                "summary": "13 mustamlaka Britaniyadan mustaqilligini eʼlon qiladi.",
                "period": "Mustaqillik va davlat qurilishi",
                "importance": 5,
                "tags": ["mustaqillik"],
                "content": [p("Hujjat asosiy muallifi — Tomas Jefferson.")],
            },
            {
                "title": "AQSH Konstitutsiyasining qabul qilinishi",
                "date_text": "1787-yil",
                "start_year": 1787,
                "end_year": 1789,
                "summary": "Filadelfiyadagi konventsiya federativ tuzum asoslarini belgilaydi.",
                "period": "Mustaqillik va davlat qurilishi",
                "importance": 4,
                "tags": ["konstitutsiya", "davlatchilik"],
                "content": [p("Konstitutsiya 1789-yilda kuchga kirdi.")],
            },
            {
                "title": "Fuqarolar urushi",
                "date_text": "1861–1865-yillar",
                "start_year": 1861,
                "end_year": 1865,
                "summary": "Shimol va Janub oʻrtasidagi urush qullikning bekor qilinishi bilan yakunlanadi.",
                "period": "Fuqarolar urushi va qayta qurish",
                "importance": 5,
                "tags": ["urush", "qullik"],
                "content": [
                    p("1863-yilda Avraam Linkoln Ozodlik proklamatsiyasini eʼlon qildi."),
                    fact("13-tuzatish 1865-yilda qullikni butun mamlakat boʻylab bekor qildi."),
                ],
            },
        ],
        "figures": [
            {
                "name": "Jorj Vashington",
                "role": "Birinchi prezident, sarkarda",
                "birth_year": 1732,
                "death_year": 1799,
                "period": "Mustaqillik va davlat qurilishi",
                "summary": "Mustaqillik urushi qoʻmondoni va AQSHning birinchi prezidenti (1789–1797).",
                "tags": ["prezident"],
                "biography": [p("Kontinental armiya bosh qoʻmondoni boʻlgan.")],
            },
            {
                "name": "Avraam Linkoln",
                "role": "16-prezident",
                "birth_year": 1809,
                "death_year": 1865,
                "period": "Fuqarolar urushi va qayta qurish",
                "summary": "Fuqarolar urushi davridagi prezident; qullikni bekor qilish jarayoniga rahbarlik qilgan.",
                "tags": ["prezident"],
                "biography": [p("1863-yildagi Gettisberg nutqi Amerika siyosiy notiqligining namunasi hisoblanadi.")],
            },
        ],
        "sources": [
            ("Jahon tarixi. Yangi davr", None, "Oʻqituvchi", 2019, None),
        ],
    },
    # ------------------------------------------------------------------ #
    "826": {  # Buyuk Britaniya
        "official_name": "Buyuk Britaniya va Shimoliy Irlandiya Birlashgan Qirolligi",
        "languages": "ingliz tili",
        "short_description": (
            "Gʻarbiy Yevropadagi orol davlati. Parlament demokratiyasining "
            "vatani va sanoat toʻntarishi boshlangan mamlakat."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Birlashgan Qirollik toʻrtta tarixiy hududdan iborat: Angliya, Shotlandiya, "
                "Uels va Shimoliy Irlandiya."
            ),
            fact("Sanoat toʻntarishi XVIII asrning ikkinchi yarmida aynan Britaniyada boshlangan."),
        ],
        "periods": [
            ("Oʻrta asrlar", 1066, 1485, "Norman istilosidan Tyudorlargacha."),
            ("Tyudorlar va Styuartlar", 1485, 1714, "Qirollik hokimiyati va parlament kurashi."),
            ("Sanoat toʻntarishi", 1760, 1840, "Iqtisodiy va texnologik oʻzgarishlar davri."),
            ("Britaniya imperiyasi", 1815, 1945, "Dunyodagi eng yirik mustamlaka imperiyasi."),
        ],
        "events": [
            {
                "title": "Norman istilosi",
                "date_text": "1066-yil",
                "start_year": 1066,
                "end_year": 1066,
                "summary": "Vilgelm Fotih Hastings jangida gʻalaba qozonib Angliya taxtini egallaydi.",
                "period": "Oʻrta asrlar",
                "importance": 5,
                "tags": ["urush", "davlatchilik"],
                "content": [p("Istilo Angliya tili, huquqi va yer egaligi tizimini tubdan oʻzgartirdi.")],
            },
            {
                "title": "Magna Carta imzolanishi",
                "date_text": "1215-yil",
                "start_year": 1215,
                "end_year": 1215,
                "summary": "Qirol hokimiyatini cheklovchi birinchi hujjat imzolanadi.",
                "period": "Oʻrta asrlar",
                "importance": 5,
                "tags": ["huquq", "davlatchilik"],
                "content": [
                    fact("Magna Carta konstitutsiyaviy huquqning ilk namunalaridan biri hisoblanadi.")
                ],
            },
            {
                "title": "Sanoat toʻntarishining boshlanishi",
                "date_text": "XVIII asrning ikkinchi yarmi",
                "start_year": 1760,
                "end_year": 1840,
                "summary": "Bugʻ mashinasi va toʻqimachilik sanoati jamiyatni tubdan oʻzgartiradi.",
                "period": "Sanoat toʻntarishi",
                "importance": 5,
                "tags": ["iqtisodiyot", "texnologiya"],
                "content": [p("Jeyms Vatt takomillashtirgan bugʻ mashinasi sanoat ishlab chiqarishini tezlashtirdi.")],
            },
        ],
        "figures": [
            {
                "name": "Yelizaveta I",
                "role": "Angliya qirolichasi",
                "birth_year": 1533,
                "death_year": 1603,
                "period": "Tyudorlar va Styuartlar",
                "summary": "Uning hukmronligi Angliya madaniyati va dengiz qudratining yuksalish davri hisoblanadi.",
                "tags": ["hukmdor"],
                "biography": [p("1588-yilda ingliz floti Ispaniya \"Yengilmas armadasi\"ni magʻlub etdi.")],
            },
            {
                "name": "Uinston Cherchill",
                "role": "Bosh vazir",
                "birth_year": 1874,
                "death_year": 1965,
                "period": "Britaniya imperiyasi",
                "summary": "Ikkinchi jahon urushi davrida Britaniya hukumatini boshqargan siyosatchi.",
                "tags": ["siyosat"],
                "biography": [p("1953-yilda adabiyot boʻyicha Nobel mukofotiga sazovor boʻlgan.")],
            },
        ],
        "sources": [("Jahon tarixi. Oʻrta asrlar", None, "Oʻqituvchi", 2018, None)],
    },
    # ------------------------------------------------------------------ #
    "250": {  # Fransiya
        "official_name": "Fransiya Respublikasi",
        "languages": "fransuz tili",
        "short_description": (
            "Gʻarbiy Yevropadagi respublika. 1789-yilgi inqilob Yevropa siyosiy "
            "tafakkurini tubdan oʻzgartirgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Fransiya — Yevropaning yirik davlatlaridan biri. Uning tarixi "
                "franklar qirolligidan boshlanadi."
            ),
            fact("1789-yilgi Buyuk Fransuz inqilobi \"Inson va fuqaro huquqlari deklaratsiyasi\"ni dunyoga berdi."),
        ],
        "periods": [
            ("Franklar davlati", 481, 987, "Merovinglar va Karolinglar sulolalari."),
            ("Oʻrta asrlar qirolligi", 987, 1789, "Kapetinglar, Valua va Burbonlar."),
            ("Inqilob va imperiya", 1789, 1815, "Inqilob, respublika va Napoleon imperiyasi."),
            ("Zamonaviy respublika", 1870, None, "Uchinchidan beshinchi respublikagacha."),
        ],
        "events": [
            {
                "title": "Karl Buyukning imperator deb eʼlon qilinishi",
                "date_text": "800-yil",
                "start_year": 800,
                "end_year": 800,
                "summary": "Karl Buyuk Rimda imperator tojini kiyadi.",
                "period": "Franklar davlati",
                "importance": 4,
                "tags": ["davlatchilik"],
                "content": [p("Bu voqea Gʻarbiy Yevropada imperiya anʼanasining tiklanishi edi.")],
            },
            {
                "title": "Buyuk Fransuz inqilobi",
                "date_text": "1789–1799-yillar",
                "start_year": 1789,
                "end_year": 1799,
                "summary": "Bastiliya qamalidan boshlangan inqilob monarxiyani agʻdaradi.",
                "period": "Inqilob va imperiya",
                "importance": 5,
                "tags": ["inqilob"],
                "content": [
                    p("1789-yil 14-iyulda Bastiliya qamal qilindi — bu sana Fransiyaning milliy bayrami."),
                    fact("Inqilob shiori: \"Erkinlik, tenglik, birodarlik\"."),
                ],
            },
            {
                "title": "Napoleon imperiyasi",
                "date_text": "1804–1815-yillar",
                "start_year": 1804,
                "end_year": 1815,
                "summary": "Napoleon Bonapart imperator boʻladi; urushlar Yevropa xaritasini oʻzgartiradi.",
                "period": "Inqilob va imperiya",
                "importance": 5,
                "tags": ["urush", "imperiya"],
                "content": [p("1815-yilgi Vaterloo jangi imperiya tarixiga yakun yasadi.")],
            },
        ],
        "figures": [
            {
                "name": "Napoleon Bonapart",
                "role": "Sarkarda, imperator",
                "birth_year": 1769,
                "death_year": 1821,
                "period": "Inqilob va imperiya",
                "summary": "Fransuz imperatori; uning fuqarolik kodeksi koʻplab mamlakatlar huquqiga asos boʻlgan.",
                "tags": ["hukmdor", "sarkarda"],
                "biography": [p("1804-yilda imperator deb eʼlon qilingan.")],
            },
            {
                "name": "Janna dArk",
                "role": "Milliy qahramon",
                "birth_year": 1412,
                "death_year": 1431,
                "period": "Oʻrta asrlar qirolligi",
                "summary": "Yuz yillik urush davrida fransuz qoʻshinini ruhlantirgan tarixiy shaxs.",
                "tags": ["urush"],
                "biography": [p("1429-yilda Orlean qamalini bartaraf etishda ishtirok etgan.")],
            },
        ],
        "sources": [("Jahon tarixi. Yangi davr", None, "Oʻqituvchi", 2019, None)],
    },
    # ------------------------------------------------------------------ #
    "276": {  # Germaniya
        "official_name": "Germaniya Federativ Respublikasi",
        "languages": "nemis tili",
        "short_description": (
            "Markaziy Yevropadagi federativ respublika. 1871-yilda birlashgan, "
            "1990-yilda qayta birlashgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p("Germaniya 16 ta federal yerdan iborat. Poytaxti — Berlin."),
            fact("Berlin devori 1989-yil 9-noyabrda ochilgan; Germaniya 1990-yilda qayta birlashgan."),
        ],
        "periods": [
            ("Muqaddas Rim imperiyasi", 962, 1806, "Nemis knyazliklari ittifoqi davri."),
            ("Birlashish va imperiya", 1871, 1918, "Germaniya imperiyasi."),
            ("Boʻlinish davri", 1949, 1990, "GFR va GDR."),
            ("Qayta birlashgan Germaniya", 1990, None, "Zamonaviy federativ respublika."),
        ],
        "events": [
            {
                "title": "Martin Lyuterning 95 tezisi",
                "date_text": "1517-yil",
                "start_year": 1517,
                "end_year": 1517,
                "summary": "Reformatsiya boshlanadi va Yevropa diniy xaritasi oʻzgaradi.",
                "period": "Muqaddas Rim imperiyasi",
                "importance": 5,
                "tags": ["din", "reformatsiya"],
                "content": [p("Lyuter tezislarini Vittenberg cherkovi eshigiga osgan deb hisoblanadi.")],
            },
            {
                "title": "Germaniyaning birlashishi",
                "date_text": "1871-yil",
                "start_year": 1871,
                "end_year": 1871,
                "summary": "Prussiya boshchiligida Germaniya imperiyasi tuziladi.",
                "period": "Birlashish va imperiya",
                "importance": 5,
                "tags": ["davlatchilik"],
                "content": [p("Birlashish jarayoniga kansler Otto fon Bismark rahbarlik qilgan.")],
            },
            {
                "title": "Berlin devorining qulashi",
                "date_text": "1989-yil 9-noyabr",
                "start_year": 1989,
                "end_year": 1989,
                "summary": "Devorning ochilishi Germaniyaning qayta birlashishiga yoʻl ochadi.",
                "period": "Boʻlinish davri",
                "importance": 5,
                "tags": ["sovuq urush"],
                "content": [fact("Qayta birlashish rasman 1990-yil 3-oktabrda amalga oshdi.")],
            },
        ],
        "figures": [
            {
                "name": "Otto fon Bismark",
                "role": "Kansler",
                "birth_year": 1815,
                "death_year": 1898,
                "period": "Birlashish va imperiya",
                "summary": "Germaniyani birlashtirgan siyosatchi, \"temir kansler\".",
                "tags": ["siyosat"],
                "biography": [p("1871–1890-yillarda Germaniya imperiyasining birinchi kansleri boʻlgan.")],
            },
            {
                "name": "Iogann Gutenberg",
                "role": "Ixtirochi",
                "birth_year": 1400,
                "death_year": 1468,
                "period": "Muqaddas Rim imperiyasi",
                "summary": "Yevropada harakatlanuvchi harfli bosmaxonani joriy etgan.",
                "tags": ["texnologiya", "madaniyat"],
                "biography": [
                    fact("Gutenberg Injili — Yevropada bosma usulda chop etilgan ilk yirik kitob (taxminan 1455-yil).")
                ],
            },
        ],
        "sources": [("Jahon tarixi. Oʻrta asrlar", None, "Oʻqituvchi", 2018, None)],
    },
    # ------------------------------------------------------------------ #
    "643": {  # Rossiya
        "official_name": "Rossiya Federatsiyasi",
        "languages": "rus tili",
        "short_description": (
            "Maydoni boʻyicha dunyodagi eng yirik davlat. Sharqiy Yevropa va "
            "Shimoliy Osiyoda joylashgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p("Rossiya 11 ta soat mintaqasini qamrab oladi."),
            fact("SSSR 1991-yil dekabr oyida rasman tarqatib yuborilgan."),
        ],
        "periods": [
            ("Kiev Rusi", 882, 1240, "Ilk sharqiy slavyan davlati."),
            ("Moskva knyazligi", 1283, 1547, "Markazlashgan davlatning shakllanishi."),
            ("Rossiya imperiyasi", 1721, 1917, "Pyotr I dan inqilobgacha."),
            ("Sovet davri", 1922, 1991, "SSSR davri."),
        ],
        "events": [
            {
                "title": "Kiev Rusining shakllanishi",
                "date_text": "IX asr",
                "start_year": 882,
                "end_year": 882,
                "summary": "Kiev markazidagi ilk sharqiy slavyan davlati vujudga keladi.",
                "period": "Kiev Rusi",
                "importance": 4,
                "tags": ["davlatchilik"],
                "content": [p("988-yilda xristianlik davlat dini sifatida qabul qilindi.")],
            },
            {
                "title": "Pyotr I islohotlari",
                "date_text": "1682–1725-yillar",
                "start_year": 1682,
                "end_year": 1725,
                "summary": "Davlat boshqaruvi, armiya va maʼrifat sohasidagi keng islohotlar.",
                "period": "Rossiya imperiyasi",
                "importance": 5,
                "tags": ["islohot"],
                "content": [
                    p("1703-yilda Sankt-Peterburg shahriga asos solindi."),
                    fact("1721-yilda Rossiya imperiya deb eʼlon qilindi."),
                ],
            },
            {
                "title": "1917-yilgi inqiloblar",
                "date_text": "1917-yil",
                "start_year": 1917,
                "end_year": 1917,
                "summary": "Fevral va Oktabr inqiloblari imperiyani tugatadi.",
                "period": "Sovet davri",
                "importance": 5,
                "tags": ["inqilob"],
                "content": [p("1922-yilda SSSR tashkil topdi.")],
            },
        ],
        "figures": [
            {
                "name": "Pyotr I",
                "role": "Imperator",
                "birth_year": 1672,
                "death_year": 1725,
                "period": "Rossiya imperiyasi",
                "summary": "Rossiyani imperiyaga aylantirgan islohotchi hukmdor.",
                "tags": ["hukmdor", "islohot"],
                "biography": [p("Gʻarb texnologiyalarini oʻrganish uchun Yevropaga sayohat qilgan.")],
            },
            {
                "name": "Yekaterina II",
                "role": "Imperatritsa",
                "birth_year": 1729,
                "death_year": 1796,
                "period": "Rossiya imperiyasi",
                "summary": "Maʼrifatparvar mutlaqiyat davri hukmdori.",
                "tags": ["hukmdor"],
                "biography": [p("Uning davrida imperiya hududi janub va gʻarb tomon kengaydi.")],
            },
        ],
        "sources": [("Jahon tarixi. Yangi davr", None, "Oʻqituvchi", 2019, None)],
    },
    # ------------------------------------------------------------------ #
    "156": {  # Xitoy
        "official_name": "Xitoy Xalq Respublikasi",
        "languages": "xitoy tili",
        "short_description": (
            "Sharqiy Osiyodagi davlat; dunyodagi eng uzluksiz yozma tarixga ega "
            "sivilizatsiyalardan biri."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Xitoy sivilizatsiyasi Xuanxe va Yanszi daryolari vodiylarida "
                "shakllangan. Buyuk Ipak yoʻlining sharqiy uchi shu yerda boshlangan."
            ),
            fact("Buyuk Xitoy devorining turli qismlari mil.avv. III asrdan XVII asrgacha qurilgan."),
            timeline(
                "Yirik sulolalar",
                ("mil.avv. 221–206", "Sin", "Xitoyning birinchi markazlashgan imperiyasi."),
                ("mil.avv. 206 – mil. 220", "Xan", "Ipak yoʻlining rasman ochilishi."),
                ("618–907", "Tan", "Madaniyat va shahar hayotining yuksalishi."),
                ("1368–1644", "Min", "Dengiz safarlari va devorning qayta qurilishi."),
            ),
        ],
        "periods": [
            ("Qadimgi sulolalar", -2070, -221, "Sya, Shan va Chjou davri."),
            ("Imperiya davri", -221, 1912, "Sin sulolasidan Sin (Qing) sulolasigacha."),
            ("Zamonaviy davr", 1912, None, "Respublika va Xitoy Xalq Respublikasi."),
        ],
        "events": [
            {
                "title": "Xitoyning Sin sulolasi tomonidan birlashtirilishi",
                "date_text": "mil.avv. 221-yil",
                "start_year": -221,
                "end_year": -221,
                "summary": "Sin Shixuandi Xitoyni birlashtirib, birinchi imperiyani tuzadi.",
                "period": "Imperiya davri",
                "importance": 5,
                "tags": ["davlatchilik"],
                "content": [
                    p("Yozuv, oʻlchov birliklari va pul tizimi yagona holga keltirildi."),
                    fact("Sin Shixuandi maqbarasi yonidagi terrakota qoʻshini 1974-yilda topilgan."),
                ],
            },
            {
                "title": "Buyuk Ipak yoʻlining ochilishi",
                "date_text": "mil.avv. II asr",
                "start_year": -130,
                "end_year": -130,
                "summary": "Xan sulolasi davrida Gʻarb bilan muntazam savdo yoʻli yoʻlga qoʻyiladi.",
                "period": "Imperiya davri",
                "importance": 5,
                "tags": ["savdo", "ipak yoʻli"],
                "content": [
                    p(
                        "Elchi Chjan Syan safarlaridan soʻng Xitoy Markaziy Osiyo bilan "
                        "muntazam aloqa oʻrnatdi."
                    )
                ],
            },
            {
                "title": "Qogʻoz ixtirosi",
                "date_text": "105-yil",
                "start_year": 105,
                "end_year": 105,
                "summary": "Say Lun qogʻoz ishlab chiqarish texnologiyasini takomillashtiradi.",
                "period": "Imperiya davri",
                "importance": 4,
                "tags": ["texnologiya"],
                "content": [
                    fact("Qogʻoz VIII asrda Markaziy Osiyo orqali Gʻarbga tarqaldi; Samarqand qogʻozi mashhur boʻlgan.")
                ],
            },
        ],
        "figures": [
            {
                "name": "Konfutsiy",
                "role": "Faylasuf",
                "birth_year": -551,
                "death_year": -479,
                "period": "Qadimgi sulolalar",
                "summary": "Xitoy falsafasi va davlat boshqaruvi anʼanasiga asos solgan mutafakkir.",
                "tags": ["falsafa"],
                "biography": [p("Uning taʼlimoti \"Lun yuy\" (Suhbatlar) kitobida jamlangan.")],
            },
            {
                "name": "Sin Shixuandi",
                "role": "Birinchi imperator",
                "birth_year": -259,
                "death_year": -210,
                "period": "Imperiya davri",
                "summary": "Xitoyni birlashtirgan va imperiya tuzumini oʻrnatgan hukmdor.",
                "tags": ["hukmdor"],
                "biography": [p("Uning davrida devorning shimoliy qismlari yagona tizimga birlashtirildi.")],
            },
        ],
        "sources": [("Jahon tarixi. Qadimgi dunyo", None, "Oʻqituvchi", 2017, None)],
    },
    # ------------------------------------------------------------------ #
    "356": {  # Hindiston
        "official_name": "Hindiston Respublikasi",
        "languages": "hind, ingliz va boshqa tillar",
        "short_description": (
            "Janubiy Osiyodagi davlat; Hind vodiysi sivilizatsiyasidan boshlangan "
            "uzoq tarixga ega."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p("Hindiston — dunyodagi eng koʻp aholiga ega davlatlardan biri va yirik demokratiya."),
            fact("Hind vodiysi sivilizatsiyasi (Mohenjo-Daro, Xarappa) mil.avv. III ming yillikka oid."),
        ],
        "periods": [
            ("Hind vodiysi sivilizatsiyasi", -3300, -1300, "Xarappa va Mohenjo-Daro shaharlari."),
            ("Qadimgi imperiyalar", -321, 550, "Mauriylar va Guptalar davri."),
            ("Boburiylar davri", 1526, 1857, "Boburiylar saltanati."),
            ("Mustamlaka va mustaqillik", 1858, None, "Britaniya Hindistoni va mustaqil respublika."),
        ],
        "events": [
            {
                "title": "Mauriylar imperiyasi va Ashoka hukmronligi",
                "date_text": "mil.avv. 268–232-yillar",
                "start_year": -268,
                "end_year": -232,
                "summary": "Ashoka davrida buddizm keng tarqaladi.",
                "period": "Qadimgi imperiyalar",
                "importance": 4,
                "tags": ["din", "davlatchilik"],
                "content": [p("Ashoka ustunlaridagi bitiklar qadimgi hind yozuvining muhim manbasidir.")],
            },
            {
                "title": "Boburiylar saltanatining tashkil topishi",
                "date_text": "1526-yil",
                "start_year": 1526,
                "end_year": 1526,
                "summary": "Panipat jangidan soʻng Bobur Hindistonda yangi sulolaga asos soladi.",
                "period": "Boburiylar davri",
                "importance": 5,
                "tags": ["davlatchilik", "Bobur"],
                "content": [
                    p("Saltanat Markaziy Osiyo va Hindiston madaniyatlarining tutashuvi natijasi edi."),
                    fact("Toj Mahal 1632–1653-yillarda Shoh Jahon davrida qurilgan."),
                ],
            },
            {
                "title": "Hindiston mustaqilligi",
                "date_text": "1947-yil 15-avgust",
                "start_year": 1947,
                "end_year": 1947,
                "summary": "Britaniya hukmronligi tugaydi; Hindiston va Pokiston ajraladi.",
                "period": "Mustamlaka va mustaqillik",
                "importance": 5,
                "tags": ["mustaqillik"],
                "content": [p("Mustaqillik harakatiga Mahatma Gandi rahbarlik qilgan.")],
            },
        ],
        "figures": [
            {
                "name": "Mahatma Gandi",
                "role": "Siyosiy va maʼnaviy yetakchi",
                "birth_year": 1869,
                "death_year": 1948,
                "period": "Mustamlaka va mustaqillik",
                "summary": "Zoʻravonliksiz qarshilik (satyagraha) gʻoyasi asoschisi.",
                "tags": ["siyosat"],
                "biography": [p("Uning usullari keyinchalik dunyoning koʻplab harakatlariga taʼsir koʻrsatgan.")],
            },
            {
                "name": "Akbar",
                "role": "Boburiylar imperatori",
                "birth_year": 1542,
                "death_year": 1605,
                "period": "Boburiylar davri",
                "summary": "Diniy bagʻrikenglik siyosati bilan mashhur hukmdor.",
                "tags": ["hukmdor"],
                "biography": [p("Boburning nabirasi; saltanat hududini sezilarli kengaytirgan.")],
            },
        ],
        "sources": [("Jahon tarixi. Oʻrta asrlar", None, "Oʻqituvchi", 2018, None)],
    },
    # ------------------------------------------------------------------ #
    "818": {  # Misr
        "official_name": "Misr Arab Respublikasi",
        "languages": "arab tili",
        "short_description": (
            "Shimoliy Afrikadagi davlat. Nil daryosi vodiysida dunyodagi eng qadimgi "
            "davlatlardan biri shakllangan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Qadimgi Misr sivilizatsiyasi Nil daryosining yillik toshqinlariga "
                "asoslangan dehqonchilik tufayli barpo boʻlgan."
            ),
            fact("Xufu (Xeops) piramidasi taxminan mil.avv. 2560-yilda qurilgan."),
            timeline(
                "Qadimgi Misr bosqichlari",
                ("mil.avv. 3100", "Birlashish", "Yuqori va Quyi Misr yagona davlatga aylanadi."),
                ("mil.avv. 2686–2181", "Qadimgi shohlik", "Buyuk piramidalar davri."),
                ("mil.avv. 1550–1069", "Yangi shohlik", "Imperiya davri, Ramzes II hukmronligi."),
                ("mil.avv. 30", "Rim davri", "Misr Rim imperiyasi viloyatiga aylanadi."),
            ),
        ],
        "periods": [
            ("Qadimgi Misr", -3100, -30, "Fir'avnlar davri."),
            ("Yunon-Rim davri", -332, 641, "Aleksandr, Ptolemeylar va Rim hukmronligi."),
            ("Islom davri", 641, 1798, "Arab xalifaligi, Fotimiylar va Mamluklar."),
            ("Zamonaviy Misr", 1805, None, "Muhammad Ali islohotlaridan respublikagacha."),
        ],
        "events": [
            {
                "title": "Yuqori va Quyi Misrning birlashtirilishi",
                "date_text": "mil.avv. 3100-yil atrofida",
                "start_year": -3100,
                "end_year": -3100,
                "summary": "Yagona Misr davlati vujudga keladi.",
                "period": "Qadimgi Misr",
                "importance": 5,
                "tags": ["davlatchilik"],
                "content": [p("Anʼanaga koʻra birlashtiruvchi hukmdor — Narmer (Menes).")],
            },
            {
                "title": "Buyuk piramidalarning qurilishi",
                "date_text": "mil.avv. XXVI asr",
                "start_year": -2560,
                "end_year": -2500,
                "summary": "Gizada Xufu, Xafra va Menkaura piramidalari barpo etiladi.",
                "period": "Qadimgi Misr",
                "importance": 5,
                "tags": ["meʼmorchilik"],
                "content": [
                    fact("Xufu piramidasi 3800 yildan ortiq vaqt davomida dunyodagi eng baland inshoot boʻlgan.")
                ],
            },
            {
                "title": "Rozetta toshining topilishi",
                "date_text": "1799-yil",
                "start_year": 1799,
                "end_year": 1799,
                "summary": "Uch xil yozuvdagi bitik ieroglif yozuvini oʻqish kalitini beradi.",
                "period": "Zamonaviy Misr",
                "importance": 4,
                "tags": ["arxeologiya", "yozuv"],
                "content": [p("1822-yilda Jan-Fransua Shampolyon ieroglif yozuvini oʻqishga muvaffaq boʻldi.")],
            },
        ],
        "figures": [
            {
                "name": "Ramzes II",
                "role": "Fir'avn",
                "birth_year": -1303,
                "death_year": -1213,
                "period": "Qadimgi Misr",
                "summary": "Yangi shohlik davrining eng mashhur hukmdorlaridan biri.",
                "tags": ["hukmdor"],
                "biography": [p("Abu-Simbel ibodatxonalari uning davrida qurilgan.")],
            },
            {
                "name": "Kleopatra VII",
                "role": "Malika",
                "birth_year": -69,
                "death_year": -30,
                "period": "Yunon-Rim davri",
                "summary": "Ptolemeylar sulolasining soʻnggi hukmdori.",
                "tags": ["hukmdor"],
                "biography": [p("Uning vafotidan soʻng Misr Rim imperiyasi tarkibiga kirdi.")],
            },
        ],
        "sources": [("Jahon tarixi. Qadimgi dunyo", None, "Oʻqituvchi", 2017, None)],
    },
    # ------------------------------------------------------------------ #
    "792": {  # Turkiya
        "official_name": "Turkiya Respublikasi",
        "languages": "turk tili",
        "short_description": (
            "Yevropa va Osiyo tutashgan hududdagi davlat. Vizantiya va Usmonlilar "
            "imperiyalarining markazi boʻlgan."
        ),
        "content": [
            h("Umumiy maʼlumot"),
            p(
                "Anadoli yarim oroli ming yillar davomida turli sivilizatsiyalar "
                "chorrahasi boʻlib kelgan: xettlar, yunonlar, rimliklar, vizantiyaliklar va turklar."
            ),
            fact("Istanbul — Bosfor boʻgʻozi orqali ikki qitʼada joylashgan yirik shahar."),
        ],
        "periods": [
            ("Qadimgi Anadoli", -1600, -546, "Xettlar va boshqa qadimgi davlatlar."),
            ("Vizantiya davri", 330, 1453, "Sharqiy Rim imperiyasi."),
            ("Usmonlilar imperiyasi", 1299, 1922, "Uch qitʼaga yoyilgan imperiya."),
            ("Respublika davri", 1923, None, "Zamonaviy Turkiya Respublikasi."),
        ],
        "events": [
            {
                "title": "Konstantinopolning tashkil etilishi",
                "date_text": "330-yil",
                "start_year": 330,
                "end_year": 330,
                "summary": "Imperator Konstantin yangi poytaxtga asos soladi.",
                "period": "Vizantiya davri",
                "importance": 4,
                "tags": ["davlatchilik"],
                "content": [p("Shahar keyingi ming yil davomida Sharqiy Rim imperiyasining markazi boʻldi.")],
            },
            {
                "title": "Konstantinopolning zabt etilishi",
                "date_text": "1453-yil 29-may",
                "start_year": 1453,
                "end_year": 1453,
                "summary": "Mehmed II shaharni egallaydi; Vizantiya imperiyasi tugaydi.",
                "period": "Usmonlilar imperiyasi",
                "importance": 5,
                "tags": ["urush", "imperiya"],
                "content": [
                    fact("Bu sana koʻpincha oʻrta asrlar tugashi va yangi davr boshlanishi chegarasi sifatida qaraladi.")
                ],
            },
            {
                "title": "Turkiya Respublikasining eʼlon qilinishi",
                "date_text": "1923-yil 29-oktabr",
                "start_year": 1923,
                "end_year": 1923,
                "summary": "Mustafo Kamol Otaturk rahbarligida respublika tuziladi.",
                "period": "Respublika davri",
                "importance": 5,
                "tags": ["davlatchilik", "islohot"],
                "content": [p("Keyingi yillarda alifbo, taʼlim va huquq sohasida keng islohotlar amalga oshirildi.")],
            },
        ],
        "figures": [
            {
                "name": "Sulton Mehmed II",
                "role": "Usmonlilar sultoni",
                "birth_year": 1432,
                "death_year": 1481,
                "period": "Usmonlilar imperiyasi",
                "summary": "Konstantinopolni zabt etgan hukmdor.",
                "tags": ["hukmdor", "sarkarda"],
                "biography": [p("Zabt etilgandan soʻng shahar imperiya poytaxtiga aylandi.")],
            },
            {
                "name": "Mustafo Kamol Otaturk",
                "role": "Respublika asoschisi",
                "birth_year": 1881,
                "death_year": 1938,
                "period": "Respublika davri",
                "summary": "Zamonaviy Turkiya davlatining asoschisi va birinchi prezidenti.",
                "tags": ["siyosat", "islohot"],
                "biography": [p("1928-yilda lotin alifbosiga oʻtish islohotini amalga oshirgan.")],
            },
        ],
        "sources": [("Jahon tarixi. Oʻrta asrlar", None, "Oʻqituvchi", 2018, None)],
    },
}


#: Vaqt slayderi uchun tayyor qatlam belgilari. Geometriya (`geojson`) keyinchalik
#: administrator tomonidan yuklanadi — arxitektura shunga tayyor.
MAP_SNAPSHOT_MARKERS: list[tuple[str, int, str]] = [
    ("Miloddan avvalgi 500-yil", -500, "Ahamoniylar, qadimgi yunon polislari, Chjou Xitoyi davri."),
    ("Milodiy 1-yil", 1, "Rim imperiyasi, Parfiya, Xan sulolasi davri."),
    ("1000-yil", 1000, "Somoniylar, Vizantiya, Muqaddas Rim imperiyasi davri."),
    ("1200-yil", 1200, "Xorazmshohlar davlati va mugʻul yurishlari arafasi."),
    ("1400-yil", 1400, "Temuriylar saltanati va Usmonlilarning yuksalishi."),
    ("1500-yil", 1500, "Buyuk geografik kashfiyotlar boshlanishi."),
    ("1800-yil", 1800, "Napoleon urushlari davri Yevropasi."),
    ("1900-yil", 1900, "Mustamlaka imperiyalari davri."),
    ("1945-yil", 1945, "Ikkinchi jahon urushidan keyingi dunyo."),
    ("1991-yil", 1991, "SSSR tarqalgandan keyingi siyosiy xarita."),
]


# --------------------------------------------------------------------------- #
# Joylash
# --------------------------------------------------------------------------- #


def seed_countries(db: Session) -> dict[str, Country]:
    """Reyestr asosida barcha davlatlarni yaratadi."""
    countries: dict[str, Country] = {}
    for index, record in enumerate(WORLD):
        demo = DEMO.get(record.map_id, {})
        country = Country(
            map_id=record.map_id,
            name=record.name,
            name_en=record.name_en,
            official_name=demo.get("official_name"),
            capital=record.capital,
            currency=(
                f"{record.currency} ({record.currency_code})"
                if record.currency and record.currency_code
                else record.currency
            ),
            currency_code=record.currency_code,
            iso2=record.iso2,
            iso3=record.iso3,
            iso_numeric=record.map_id if record.map_id.isdigit() else None,
            flag_emoji=flag_emoji(record.iso2),
            continent=record.continent,
            languages=demo.get("languages"),
            short_description=demo.get("short_description"),
            content=demo.get("content", []),
            sort_order=index,
        )
        db.add(country)
        countries[record.map_id] = country
    db.flush()
    return countries


def seed_demo_content(db: Session, countries: dict[str, Country]) -> None:
    """Demo davlatlar uchun davrlar, voqealar, shaxslar va manbalarni joylaydi."""
    for map_id, demo in DEMO.items():
        country = countries.get(map_id)
        if country is None:
            continue

        periods: dict[str, HistoricalPeriod] = {}
        for order, (name, start, end, description) in enumerate(demo.get("periods", [])):
            period = HistoricalPeriod(
                country_id=country.id,
                name=name,
                slug=slugify(f"{country.name}-{name}"),
                start_year=start,
                end_year=end,
                description=description,
                sort_order=order,
            )
            db.add(period)
            periods[name] = period
        db.flush()

        sources: list[Source] = []
        for title, author, publication, year, url in demo.get("sources", []):
            source = Source(
                country_id=country.id,
                title=title,
                author=author,
                publication=publication,
                year=year,
                url=url,
            )
            db.add(source)
            sources.append(source)
        db.flush()

        for item in demo.get("events", []):
            period = periods.get(item.get("period", ""))
            event = HistoricalEvent(
                country_id=country.id,
                period_id=period.id if period else None,
                title=item["title"],
                date_text=item.get("date_text"),
                start_year=item.get("start_year"),
                end_year=item.get("end_year"),
                summary=item.get("summary"),
                content=item.get("content", []),
                tags=item.get("tags", []),
                importance=item.get("importance", 3),
            )
            event.sources = sources[:1]
            db.add(event)

        for item in demo.get("figures", []):
            period = periods.get(item.get("period", ""))
            figure = HistoricalFigure(
                country_id=country.id,
                period_id=period.id if period else None,
                name=item["name"],
                role=item.get("role"),
                birth_year=item.get("birth_year"),
                death_year=item.get("death_year"),
                birth_date_text=item.get("birth_date_text"),
                death_date_text=item.get("death_date_text"),
                summary=item.get("summary"),
                biography=item.get("biography", []),
                tags=item.get("tags", []),
            )
            figure.sources = sources[:1]
            db.add(figure)


def seed_map_snapshots(db: Session) -> None:
    """Vaqt slayderi uchun qatlam belgilarini yaratadi (geometriyasiz)."""
    for name, year, description in MAP_SNAPSHOT_MARKERS:
        db.add(
            MapSnapshot(
                name=name,
                year=year,
                description=description,
                geojson=None,
                is_published=False,
            )
        )


def seed_all(db: Session) -> None:
    """Barcha boshlang'ich ma'lumotlarni joylaydi."""
    countries = seed_countries(db)
    seed_demo_content(db, countries)
    seed_map_snapshots(db)
    db.commit()
    logger.info("Boshlangʻich ma'lumotlar joylandi: %s davlat", len(countries))
