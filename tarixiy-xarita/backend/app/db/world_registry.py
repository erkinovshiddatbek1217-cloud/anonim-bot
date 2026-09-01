"""Dunyo davlatlari reyestri (o'zbek tilida).

Bu ro'yxat xaritadagi TopoJSON obyektlariga (`map_id` = ISO 3166-1 raqamli kod)
mos keladi. Shu tufayli o'quvchi xaritadagi **istalgan** hududni bosganda
"undefined" emas, balki tartibli ma'lumot ko'radi — tarixiy kontent esa
administrator tomonidan keyinchalik to'ldiriladi.

Ustunlar: map_id, ISO2, ISO3, nomi, poytaxti, pul birligi, valyuta kodi, qit'a.
Xalqaro tan olinmagan yoki ISO kodi yo'q hududlar uchun `map_id` "X-<nomi>"
ko'rinishida bo'ladi (TopoJSON'dagi kalit bilan bir xil).
"""

from __future__ import annotations

from typing import NamedTuple

ASIA = "Osiyo"
EUROPE = "Yevropa"
AFRICA = "Afrika"
NORTH_AMERICA = "Shimoliy Amerika"
SOUTH_AMERICA = "Janubiy Amerika"
OCEANIA = "Avstraliya va Okeaniya"
ANTARCTICA = "Antarktida"

CONTINENTS = [ASIA, EUROPE, AFRICA, NORTH_AMERICA, SOUTH_AMERICA, OCEANIA, ANTARCTICA]


class CountryRecord(NamedTuple):
    map_id: str
    iso2: str | None
    iso3: str | None
    name: str
    capital: str | None
    currency: str | None
    currency_code: str | None
    continent: str
    name_en: str


def flag_emoji(iso2: str | None) -> str | None:
    """ISO2 kodidan bayroq emojisini hosil qiladi (mintaqaviy indikator harflari)."""
    if not iso2 or len(iso2) != 2 or not iso2.isalpha():
        return None
    return "".join(chr(0x1F1E6 + ord(char) - ord("A")) for char in iso2.upper())


# fmt: off
WORLD: list[CountryRecord] = [
    CountryRecord(*row) for row in [
        ("004", "AF", "AFG", "Afgʻoniston", "Kobul", "Afgʻoni", "AFN", ASIA, "Afghanistan"),
        ("008", "AL", "ALB", "Albaniya", "Tirana", "Albaniya leki", "ALL", EUROPE, "Albania"),
        ("012", "DZ", "DZA", "Jazoir", "Jazoir", "Jazoir dinori", "DZD", AFRICA, "Algeria"),
        ("024", "AO", "AGO", "Angola", "Luanda", "Kvanza", "AOA", AFRICA, "Angola"),
        ("010", "AQ", "ATA", "Antarktida", None, None, None, ANTARCTICA, "Antarctica"),
        ("032", "AR", "ARG", "Argentina", "Buenos-Ayres", "Argentina pesosi", "ARS", SOUTH_AMERICA, "Argentina"),
        ("051", "AM", "ARM", "Armaniston", "Yerevan", "Dram", "AMD", ASIA, "Armenia"),
        ("036", "AU", "AUS", "Avstraliya", "Kanberra", "Avstraliya dollari", "AUD", OCEANIA, "Australia"),
        ("040", "AT", "AUT", "Avstriya", "Vena", "Yevro", "EUR", EUROPE, "Austria"),
        ("031", "AZ", "AZE", "Ozarbayjon", "Boku", "Manat", "AZN", ASIA, "Azerbaijan"),
        ("044", "BS", "BHS", "Bagama orollari", "Nassau", "Bagama dollari", "BSD", NORTH_AMERICA, "Bahamas"),
        ("050", "BD", "BGD", "Bangladesh", "Dakka", "Taka", "BDT", ASIA, "Bangladesh"),
        ("112", "BY", "BLR", "Belarus", "Minsk", "Belarus rubli", "BYN", EUROPE, "Belarus"),
        ("056", "BE", "BEL", "Belgiya", "Bryussel", "Yevro", "EUR", EUROPE, "Belgium"),
        ("084", "BZ", "BLZ", "Beliz", "Belmopan", "Beliz dollari", "BZD", NORTH_AMERICA, "Belize"),
        ("204", "BJ", "BEN", "Benin", "Porto-Novo", "KFA franki", "XOF", AFRICA, "Benin"),
        ("064", "BT", "BTN", "Butan", "Timphu", "Ngultrum", "BTN", ASIA, "Bhutan"),
        ("068", "BO", "BOL", "Boliviya", "Sukre", "Bolivano", "BOB", SOUTH_AMERICA, "Bolivia"),
        ("070", "BA", "BIH", "Bosniya va Gertsegovina", "Sarayevo", "Konvertatsiya markasi", "BAM", EUROPE, "Bosnia and Herz."),
        ("072", "BW", "BWA", "Botsvana", "Gaboroni", "Pula", "BWP", AFRICA, "Botswana"),
        ("076", "BR", "BRA", "Braziliya", "Braziliya", "Brazil reali", "BRL", SOUTH_AMERICA, "Brazil"),
        ("096", "BN", "BRN", "Bruney", "Bandar-Seri-Begavan", "Bruney dollari", "BND", ASIA, "Brunei"),
        ("100", "BG", "BGR", "Bolgariya", "Sofiya", "Lev", "BGN", EUROPE, "Bulgaria"),
        ("854", "BF", "BFA", "Burkina-Faso", "Uagadugu", "KFA franki", "XOF", AFRICA, "Burkina Faso"),
        ("108", "BI", "BDI", "Burundi", "Gitega", "Burundi franki", "BIF", AFRICA, "Burundi"),
        ("116", "KH", "KHM", "Kambodja", "Pnompen", "Riel", "KHR", ASIA, "Cambodia"),
        ("120", "CM", "CMR", "Kamerun", "Yaunde", "KFA franki", "XAF", AFRICA, "Cameroon"),
        ("124", "CA", "CAN", "Kanada", "Ottava", "Kanada dollari", "CAD", NORTH_AMERICA, "Canada"),
        ("140", "CF", "CAF", "Markaziy Afrika Respublikasi", "Bangi", "KFA franki", "XAF", AFRICA, "Central African Rep."),
        ("148", "TD", "TCD", "Chad", "Ndjamena", "KFA franki", "XAF", AFRICA, "Chad"),
        ("152", "CL", "CHL", "Chili", "Santyago", "Chili pesosi", "CLP", SOUTH_AMERICA, "Chile"),
        ("156", "CN", "CHN", "Xitoy", "Pekin", "Yuan", "CNY", ASIA, "China"),
        ("170", "CO", "COL", "Kolumbiya", "Bogota", "Kolumbiya pesosi", "COP", SOUTH_AMERICA, "Colombia"),
        ("178", "CG", "COG", "Kongo Respublikasi", "Brazzavil", "KFA franki", "XAF", AFRICA, "Congo"),
        ("188", "CR", "CRI", "Kosta-Rika", "San-Xose", "Kolon", "CRC", NORTH_AMERICA, "Costa Rica"),
        ("191", "HR", "HRV", "Xorvatiya", "Zagreb", "Yevro", "EUR", EUROPE, "Croatia"),
        ("192", "CU", "CUB", "Kuba", "Gavana", "Kuba pesosi", "CUP", NORTH_AMERICA, "Cuba"),
        ("196", "CY", "CYP", "Kipr", "Nikosiya", "Yevro", "EUR", EUROPE, "Cyprus"),
        ("203", "CZ", "CZE", "Chexiya", "Praga", "Chex kronasi", "CZK", EUROPE, "Czechia"),
        ("384", "CI", "CIV", "Kot-d-Ivuar", "Yamusukro", "KFA franki", "XOF", AFRICA, "Côte d'Ivoire"),
        ("180", "CD", "COD", "Kongo Demokratik Respublikasi", "Kinshasa", "Kongo franki", "CDF", AFRICA, "Dem. Rep. Congo"),
        ("208", "DK", "DNK", "Daniya", "Kopengagen", "Daniya kronasi", "DKK", EUROPE, "Denmark"),
        ("262", "DJ", "DJI", "Jibuti", "Jibuti", "Jibuti franki", "DJF", AFRICA, "Djibouti"),
        ("214", "DO", "DOM", "Dominikan Respublikasi", "Santo-Domingo", "Dominikan pesosi", "DOP", NORTH_AMERICA, "Dominican Rep."),
        ("218", "EC", "ECU", "Ekvador", "Kito", "AQSH dollari", "USD", SOUTH_AMERICA, "Ecuador"),
        ("818", "EG", "EGY", "Misr", "Qohira", "Misr funti", "EGP", AFRICA, "Egypt"),
        ("222", "SV", "SLV", "Salvador", "San-Salvador", "AQSH dollari", "USD", NORTH_AMERICA, "El Salvador"),
        ("226", "GQ", "GNQ", "Ekvatorial Gvineya", "Malabo", "KFA franki", "XAF", AFRICA, "Eq. Guinea"),
        ("232", "ER", "ERI", "Eritreya", "Asmara", "Nakfa", "ERN", AFRICA, "Eritrea"),
        ("233", "EE", "EST", "Estoniya", "Tallin", "Yevro", "EUR", EUROPE, "Estonia"),
        ("231", "ET", "ETH", "Efiopiya", "Addis-Abeba", "Bir", "ETB", AFRICA, "Ethiopia"),
        ("238", "FK", "FLK", "Folklend orollari", "Stenli", "Folklend funti", "FKP", SOUTH_AMERICA, "Falkland Is."),
        ("242", "FJ", "FJI", "Fiji", "Suva", "Fiji dollari", "FJD", OCEANIA, "Fiji"),
        ("246", "FI", "FIN", "Finlyandiya", "Xelsinki", "Yevro", "EUR", EUROPE, "Finland"),
        ("260", "TF", "ATF", "Fransiyaning janubiy yerlari", "Port-o-Fransa", "Yevro", "EUR", ANTARCTICA, "Fr. S. Antarctic Lands"),
        ("250", "FR", "FRA", "Fransiya", "Parij", "Yevro", "EUR", EUROPE, "France"),
        ("266", "GA", "GAB", "Gabon", "Librevil", "KFA franki", "XAF", AFRICA, "Gabon"),
        ("270", "GM", "GMB", "Gambiya", "Banjul", "Dalasi", "GMD", AFRICA, "Gambia"),
        ("268", "GE", "GEO", "Gruziya", "Tbilisi", "Lari", "GEL", ASIA, "Georgia"),
        ("276", "DE", "DEU", "Germaniya", "Berlin", "Yevro", "EUR", EUROPE, "Germany"),
        ("288", "GH", "GHA", "Gana", "Akkra", "Sedi", "GHS", AFRICA, "Ghana"),
        ("300", "GR", "GRC", "Gretsiya", "Afina", "Yevro", "EUR", EUROPE, "Greece"),
        ("304", "GL", "GRL", "Grenlandiya", "Nuuk", "Daniya kronasi", "DKK", NORTH_AMERICA, "Greenland"),
        ("320", "GT", "GTM", "Gvatemala", "Gvatemala", "Ketsal", "GTQ", NORTH_AMERICA, "Guatemala"),
        ("324", "GN", "GIN", "Gvineya", "Konakri", "Gvineya franki", "GNF", AFRICA, "Guinea"),
        ("624", "GW", "GNB", "Gvineya-Bisau", "Bisau", "KFA franki", "XOF", AFRICA, "Guinea-Bissau"),
        ("328", "GY", "GUY", "Gayana", "Jorjtaun", "Gayana dollari", "GYD", SOUTH_AMERICA, "Guyana"),
        ("332", "HT", "HTI", "Gaiti", "Port-o-Prens", "Gurd", "HTG", NORTH_AMERICA, "Haiti"),
        ("340", "HN", "HND", "Gonduras", "Tegusigalpa", "Lempira", "HNL", NORTH_AMERICA, "Honduras"),
        ("348", "HU", "HUN", "Vengriya", "Budapesht", "Forint", "HUF", EUROPE, "Hungary"),
        ("352", "IS", "ISL", "Islandiya", "Reykyavik", "Islandiya kronasi", "ISK", EUROPE, "Iceland"),
        ("356", "IN", "IND", "Hindiston", "Dehli", "Hind rupiyasi", "INR", ASIA, "India"),
        ("360", "ID", "IDN", "Indoneziya", "Jakarta", "Rupiya", "IDR", ASIA, "Indonesia"),
        ("364", "IR", "IRN", "Eron", "Tehron", "Eron riali", "IRR", ASIA, "Iran"),
        ("368", "IQ", "IRQ", "Iroq", "Bagʻdod", "Iroq dinori", "IQD", ASIA, "Iraq"),
        ("372", "IE", "IRL", "Irlandiya", "Dublin", "Yevro", "EUR", EUROPE, "Ireland"),
        ("376", "IL", "ISR", "Isroil", "Quddus", "Yangi shekel", "ILS", ASIA, "Israel"),
        ("380", "IT", "ITA", "Italiya", "Rim", "Yevro", "EUR", EUROPE, "Italy"),
        ("388", "JM", "JAM", "Yamayka", "Kingston", "Yamayka dollari", "JMD", NORTH_AMERICA, "Jamaica"),
        ("392", "JP", "JPN", "Yaponiya", "Tokio", "Iyena", "JPY", ASIA, "Japan"),
        ("400", "JO", "JOR", "Iordaniya", "Ammon", "Iordaniya dinori", "JOD", ASIA, "Jordan"),
        ("398", "KZ", "KAZ", "Qozogʻiston", "Ostona", "Tenge", "KZT", ASIA, "Kazakhstan"),
        ("404", "KE", "KEN", "Keniya", "Nayrobi", "Keniya shillingi", "KES", AFRICA, "Kenya"),
        ("X-Kosovo", "XK", "XKX", "Kosovo", "Prishtina", "Yevro", "EUR", EUROPE, "Kosovo"),
        ("414", "KW", "KWT", "Quvayt", "Quvayt", "Quvayt dinori", "KWD", ASIA, "Kuwait"),
        ("417", "KG", "KGZ", "Qirgʻiziston", "Bishkek", "Som", "KGS", ASIA, "Kyrgyzstan"),
        ("418", "LA", "LAO", "Laos", "Vyentyan", "Kip", "LAK", ASIA, "Laos"),
        ("428", "LV", "LVA", "Latviya", "Riga", "Yevro", "EUR", EUROPE, "Latvia"),
        ("422", "LB", "LBN", "Livan", "Bayrut", "Livan funti", "LBP", ASIA, "Lebanon"),
        ("426", "LS", "LSO", "Lesoto", "Maseru", "Loti", "LSL", AFRICA, "Lesotho"),
        ("430", "LR", "LBR", "Liberiya", "Monroviya", "Liberiya dollari", "LRD", AFRICA, "Liberia"),
        ("434", "LY", "LBY", "Liviya", "Tripoli", "Liviya dinori", "LYD", AFRICA, "Libya"),
        ("440", "LT", "LTU", "Litva", "Vilnyus", "Yevro", "EUR", EUROPE, "Lithuania"),
        ("442", "LU", "LUX", "Lyuksemburg", "Lyuksemburg", "Yevro", "EUR", EUROPE, "Luxembourg"),
        ("807", "MK", "MKD", "Shimoliy Makedoniya", "Skopye", "Denar", "MKD", EUROPE, "Macedonia"),
        ("450", "MG", "MDG", "Madagaskar", "Antananarivu", "Ariari", "MGA", AFRICA, "Madagascar"),
        ("454", "MW", "MWI", "Malavi", "Lilongve", "Malavi kvachasi", "MWK", AFRICA, "Malawi"),
        ("458", "MY", "MYS", "Malayziya", "Kuala-Lumpur", "Ringgit", "MYR", ASIA, "Malaysia"),
        ("466", "ML", "MLI", "Mali", "Bamako", "KFA franki", "XOF", AFRICA, "Mali"),
        ("478", "MR", "MRT", "Mavritaniya", "Nuakshot", "Uguya", "MRU", AFRICA, "Mauritania"),
        ("484", "MX", "MEX", "Meksika", "Mexiko", "Meksika pesosi", "MXN", NORTH_AMERICA, "Mexico"),
        ("498", "MD", "MDA", "Moldova", "Kishinyov", "Moldova leyi", "MDL", EUROPE, "Moldova"),
        ("496", "MN", "MNG", "Mongoliya", "Ulan-Bator", "Tugrik", "MNT", ASIA, "Mongolia"),
        ("499", "ME", "MNE", "Chernogoriya", "Podgoritsa", "Yevro", "EUR", EUROPE, "Montenegro"),
        ("504", "MA", "MAR", "Marokash", "Rabot", "Marokash dirhami", "MAD", AFRICA, "Morocco"),
        ("508", "MZ", "MOZ", "Mozambik", "Maputo", "Metikal", "MZN", AFRICA, "Mozambique"),
        ("104", "MM", "MMR", "Myanma", "Naypyidav", "Kyat", "MMK", ASIA, "Myanmar"),
        ("X-N. Cyprus", None, None, "Shimoliy Kipr", "Lefkosha", "Turk lirasi", "TRY", EUROPE, "N. Cyprus"),
        ("516", "NA", "NAM", "Namibiya", "Vindxuk", "Namibiya dollari", "NAD", AFRICA, "Namibia"),
        ("524", "NP", "NPL", "Nepal", "Katmandu", "Nepal rupiyasi", "NPR", ASIA, "Nepal"),
        ("528", "NL", "NLD", "Niderlandiya", "Amsterdam", "Yevro", "EUR", EUROPE, "Netherlands"),
        ("540", "NC", "NCL", "Yangi Kaledoniya", "Numea", "KFP franki", "XPF", OCEANIA, "New Caledonia"),
        ("554", "NZ", "NZL", "Yangi Zelandiya", "Vellington", "Yangi Zelandiya dollari", "NZD", OCEANIA, "New Zealand"),
        ("558", "NI", "NIC", "Nikaragua", "Managua", "Kordoba", "NIO", NORTH_AMERICA, "Nicaragua"),
        ("562", "NE", "NER", "Niger", "Niamey", "KFA franki", "XOF", AFRICA, "Niger"),
        ("566", "NG", "NGA", "Nigeriya", "Abuja", "Nayra", "NGN", AFRICA, "Nigeria"),
        ("408", "KP", "PRK", "Shimoliy Koreya", "Pxenyan", "Shimoliy Koreya voni", "KPW", ASIA, "North Korea"),
        ("578", "NO", "NOR", "Norvegiya", "Oslo", "Norvegiya kronasi", "NOK", EUROPE, "Norway"),
        ("512", "OM", "OMN", "Ummon", "Masqat", "Ummon riali", "OMR", ASIA, "Oman"),
        ("586", "PK", "PAK", "Pokiston", "Islomobod", "Pokiston rupiyasi", "PKR", ASIA, "Pakistan"),
        ("275", "PS", "PSE", "Falastin", "Ramalla", "Yangi shekel", "ILS", ASIA, "Palestine"),
        ("591", "PA", "PAN", "Panama", "Panama", "Balboa", "PAB", NORTH_AMERICA, "Panama"),
        ("598", "PG", "PNG", "Papua – Yangi Gvineya", "Port-Morsbi", "Kina", "PGK", OCEANIA, "Papua New Guinea"),
        ("600", "PY", "PRY", "Paragvay", "Asunson", "Guarani", "PYG", SOUTH_AMERICA, "Paraguay"),
        ("604", "PE", "PER", "Peru", "Lima", "Sol", "PEN", SOUTH_AMERICA, "Peru"),
        ("608", "PH", "PHL", "Filippin", "Manila", "Filippin pesosi", "PHP", ASIA, "Philippines"),
        ("616", "PL", "POL", "Polsha", "Varshava", "Zlotiy", "PLN", EUROPE, "Poland"),
        ("620", "PT", "PRT", "Portugaliya", "Lissabon", "Yevro", "EUR", EUROPE, "Portugal"),
        ("630", "PR", "PRI", "Puerto-Riko", "San-Xuan", "AQSH dollari", "USD", NORTH_AMERICA, "Puerto Rico"),
        ("634", "QA", "QAT", "Qatar", "Doha", "Qatar riali", "QAR", ASIA, "Qatar"),
        ("642", "RO", "ROU", "Ruminiya", "Buxarest", "Ley", "RON", EUROPE, "Romania"),
        ("643", "RU", "RUS", "Rossiya", "Moskva", "Rossiya rubli", "RUB", EUROPE, "Russia"),
        ("646", "RW", "RWA", "Ruanda", "Kigali", "Ruanda franki", "RWF", AFRICA, "Rwanda"),
        ("728", "SS", "SSD", "Janubiy Sudan", "Juba", "Janubiy Sudan funti", "SSP", AFRICA, "S. Sudan"),
        ("682", "SA", "SAU", "Saudiya Arabistoni", "Ar-Riyod", "Saudiya riyoli", "SAR", ASIA, "Saudi Arabia"),
        ("686", "SN", "SEN", "Senegal", "Dakar", "KFA franki", "XOF", AFRICA, "Senegal"),
        ("688", "RS", "SRB", "Serbiya", "Belgrad", "Serbiya dinori", "RSD", EUROPE, "Serbia"),
        ("694", "SL", "SLE", "Syerra-Leone", "Fritaun", "Leone", "SLE", AFRICA, "Sierra Leone"),
        ("703", "SK", "SVK", "Slovakiya", "Bratislava", "Yevro", "EUR", EUROPE, "Slovakia"),
        ("705", "SI", "SVN", "Sloveniya", "Lyublyana", "Yevro", "EUR", EUROPE, "Slovenia"),
        ("090", "SB", "SLB", "Solomon orollari", "Xoniara", "Solomon orollari dollari", "SBD", OCEANIA, "Solomon Is."),
        ("706", "SO", "SOM", "Somali", "Mogadisho", "Somali shillingi", "SOS", AFRICA, "Somalia"),
        ("X-Somaliland", None, None, "Somalilend", "Hargeysa", "Somalilend shillingi", None, AFRICA, "Somaliland"),
        ("710", "ZA", "ZAF", "Janubiy Afrika Respublikasi", "Pretoriya", "Rend", "ZAR", AFRICA, "South Africa"),
        ("410", "KR", "KOR", "Janubiy Koreya", "Seul", "Janubiy Koreya voni", "KRW", ASIA, "South Korea"),
        ("724", "ES", "ESP", "Ispaniya", "Madrid", "Yevro", "EUR", EUROPE, "Spain"),
        ("144", "LK", "LKA", "Shri-Lanka", "Kolombo", "Shri-Lanka rupiyasi", "LKR", ASIA, "Sri Lanka"),
        ("729", "SD", "SDN", "Sudan", "Xartum", "Sudan funti", "SDG", AFRICA, "Sudan"),
        ("740", "SR", "SUR", "Surinam", "Paramaribo", "Surinam dollari", "SRD", SOUTH_AMERICA, "Suriname"),
        ("752", "SE", "SWE", "Shvetsiya", "Stokgolm", "Shvetsiya kronasi", "SEK", EUROPE, "Sweden"),
        ("756", "CH", "CHE", "Shveytsariya", "Bern", "Shveytsariya franki", "CHF", EUROPE, "Switzerland"),
        ("760", "SY", "SYR", "Suriya", "Damashq", "Suriya funti", "SYP", ASIA, "Syria"),
        ("158", "TW", "TWN", "Tayvan", "Taybey", "Yangi Tayvan dollari", "TWD", ASIA, "Taiwan"),
        ("762", "TJ", "TJK", "Tojikiston", "Dushanbe", "Somoniy", "TJS", ASIA, "Tajikistan"),
        ("834", "TZ", "TZA", "Tanzaniya", "Dodoma", "Tanzaniya shillingi", "TZS", AFRICA, "Tanzania"),
        ("764", "TH", "THA", "Tailand", "Bangkok", "Bat", "THB", ASIA, "Thailand"),
        ("626", "TL", "TLS", "Sharqiy Timor", "Dili", "AQSH dollari", "USD", ASIA, "Timor-Leste"),
        ("768", "TG", "TGO", "Togo", "Lome", "KFA franki", "XOF", AFRICA, "Togo"),
        ("780", "TT", "TTO", "Trinidad va Tobago", "Port-of-Speyn", "Trinidad va Tobago dollari", "TTD", NORTH_AMERICA, "Trinidad and Tobago"),
        ("788", "TN", "TUN", "Tunis", "Tunis", "Tunis dinori", "TND", AFRICA, "Tunisia"),
        ("792", "TR", "TUR", "Turkiya", "Anqara", "Turk lirasi", "TRY", ASIA, "Turkey"),
        ("795", "TM", "TKM", "Turkmaniston", "Ashxobod", "Turkman manati", "TMT", ASIA, "Turkmenistan"),
        ("800", "UG", "UGA", "Uganda", "Kampala", "Uganda shillingi", "UGX", AFRICA, "Uganda"),
        ("804", "UA", "UKR", "Ukraina", "Kiyev", "Grivna", "UAH", EUROPE, "Ukraine"),
        ("784", "AE", "ARE", "Birlashgan Arab Amirliklari", "Abu-Dabi", "BAA dirhami", "AED", ASIA, "United Arab Emirates"),
        ("826", "GB", "GBR", "Buyuk Britaniya", "London", "Funt sterling", "GBP", EUROPE, "United Kingdom"),
        ("840", "US", "USA", "AQSH", "Vashington", "AQSH dollari", "USD", NORTH_AMERICA, "United States of America"),
        ("858", "UY", "URY", "Urugvay", "Montevideo", "Urugvay pesosi", "UYU", SOUTH_AMERICA, "Uruguay"),
        ("860", "UZ", "UZB", "Oʻzbekiston", "Toshkent", "Oʻzbekiston soʻmi", "UZS", ASIA, "Uzbekistan"),
        ("548", "VU", "VUT", "Vanuatu", "Port-Vila", "Vatu", "VUV", OCEANIA, "Vanuatu"),
        ("862", "VE", "VEN", "Venesuela", "Karakas", "Bolivar", "VES", SOUTH_AMERICA, "Venezuela"),
        ("704", "VN", "VNM", "Vyetnam", "Xanoy", "Dong", "VND", ASIA, "Vietnam"),
        ("732", "EH", "ESH", "Gʻarbiy Sahroyi Kabir", "El-Ayun", "Marokash dirhami", "MAD", AFRICA, "W. Sahara"),
        ("887", "YE", "YEM", "Yaman", "Sano", "Yaman riali", "YER", ASIA, "Yemen"),
        ("894", "ZM", "ZMB", "Zambiya", "Lusaka", "Zambiya kvachasi", "ZMW", AFRICA, "Zambia"),
        ("716", "ZW", "ZWE", "Zimbabve", "Xarare", "Zimbabve dollari", "ZWG", AFRICA, "Zimbabwe"),
        ("748", "SZ", "SWZ", "Esvatini", "Mbabane", "Lilangeni", "SZL", AFRICA, "eSwatini"),
        # Quyidagi kichik davlatlar faqat yuqori aniqlikdagi (50m) xarita
        # qatlamida ko'rinadi, lekin reyestrda oldindan mavjud.
        ("020", "AD", "AND", "Andorra", "Andorra-la-Velya", "Yevro", "EUR", EUROPE, "Andorra"),
        ("028", "AG", "ATG", "Antigua va Barbuda", "Sent-Jons", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "Antigua and Barb."),
        ("048", "BH", "BHR", "Bahrayn", "Manama", "Bahrayn dinori", "BHD", ASIA, "Bahrain"),
        ("052", "BB", "BRB", "Barbados", "Bridjtaun", "Barbados dollari", "BBD", NORTH_AMERICA, "Barbados"),
        ("132", "CV", "CPV", "Kabo-Verde", "Praya", "Kabo-Verde eskudosi", "CVE", AFRICA, "Cabo Verde"),
        ("174", "KM", "COM", "Komor orollari", "Moroni", "Komor franki", "KMF", AFRICA, "Comoros"),
        ("212", "DM", "DMA", "Dominika", "Rozo", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "Dominica"),
        ("296", "KI", "KIR", "Kiribati", "Tarava", "Avstraliya dollari", "AUD", OCEANIA, "Kiribati"),
        ("308", "GD", "GRD", "Grenada", "Sent-Jorjes", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "Grenada"),
        ("336", "VA", "VAT", "Vatikan", "Vatikan", "Yevro", "EUR", EUROPE, "Vatican"),
        ("438", "LI", "LIE", "Lixtenshteyn", "Vaduts", "Shveytsariya franki", "CHF", EUROPE, "Liechtenstein"),
        ("462", "MV", "MDV", "Maldiv orollari", "Male", "Rufiya", "MVR", ASIA, "Maldives"),
        ("470", "MT", "MLT", "Malta", "Valletta", "Yevro", "EUR", EUROPE, "Malta"),
        ("480", "MU", "MUS", "Mavrikiy", "Port-Luis", "Mavrikiy rupiyasi", "MUR", AFRICA, "Mauritius"),
        ("492", "MC", "MCO", "Monako", "Monako", "Yevro", "EUR", EUROPE, "Monaco"),
        ("520", "NR", "NRU", "Nauru", "Yaren", "Avstraliya dollari", "AUD", OCEANIA, "Nauru"),
        ("583", "FM", "FSM", "Mikroneziya", "Palikir", "AQSH dollari", "USD", OCEANIA, "Micronesia"),
        ("584", "MH", "MHL", "Marshall orollari", "Majuro", "AQSH dollari", "USD", OCEANIA, "Marshall Is."),
        ("585", "PW", "PLW", "Palau", "Ngerulmud", "AQSH dollari", "USD", OCEANIA, "Palau"),
        ("659", "KN", "KNA", "Sent-Kits va Nevis", "Basseter", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "St. Kitts and Nevis"),
        ("662", "LC", "LCA", "Sent-Lyusiya", "Kastri", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "Saint Lucia"),
        ("670", "VC", "VCT", "Sent-Vinsent va Grenadinlar", "Kingstaun", "Sharqiy Karib dollari", "XCD", NORTH_AMERICA, "St. Vin. and Gren."),
        ("674", "SM", "SMR", "San-Marino", "San-Marino", "Yevro", "EUR", EUROPE, "San Marino"),
        ("678", "ST", "STP", "San-Tome va Prinsipi", "San-Tome", "Dobra", "STN", AFRICA, "São Tomé and Principe"),
        ("690", "SC", "SYC", "Seyshel orollari", "Viktoriya", "Seyshel rupiyasi", "SCR", AFRICA, "Seychelles"),
        ("702", "SG", "SGP", "Singapur", "Singapur", "Singapur dollari", "SGD", ASIA, "Singapore"),
        ("776", "TO", "TON", "Tonga", "Nukualofa", "Paanga", "TOP", OCEANIA, "Tonga"),
        ("882", "WS", "WSM", "Samoa", "Apia", "Tala", "WST", OCEANIA, "Samoa"),
    ]
]
# fmt: on

WORLD_BY_MAP_ID: dict[str, CountryRecord] = {record.map_id: record for record in WORLD}
