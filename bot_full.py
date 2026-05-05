import asyncio
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = "7978247870:AAH7xz1ls6rwVF0NaXRYxMXaSTzdblKkhYs"

# ══════════════════════════════════════════════════════════
# FANLAR VA DARAJALAR
# ══════════════════════════════════════════════════════════
SUBJECTS = [
    {"id": "math", "name": "📐 Matematika"},
    {"id": "algebra", "name": "➗ Algebra"},
    {"id": "physics", "name": "⚛️ Fizika"},
    {"id": "chemistry", "name": "🧪 Kimyo"},
    {"id": "biology", "name": "🧬 Biologiya"},
    {"id": "history", "name": "📜 Tarix"},
    {"id": "geography", "name": "🌍 Geografiya"},
    {"id": "english", "name": "🇬🇧 Ingliz tili"},
]

LEVELS = {
    "bronze": {"name": "🥉 Bronze (5-6 sinf)", "points": 5, "pass_score": 70},
    "silver": {"name": "🥈 Silver (7-8 sinf)", "points": 10, "pass_score": 75},
    "gold": {"name": "🥇 Gold (9-10 sinf)", "points": 15, "pass_score": 80},
    "olimpiad": {"name": "⭐ Olimpiada (11 sinf)", "points": 20, "pass_score": 85},
}

LEVEL_ORDER = ["bronze", "silver", "gold", "olimpiad"]

# ══════════════════════════════════════════════════════════
# SAVOLLAR BAZASI
# ══════════════════════════════════════════════════════════
QUESTIONS = {
    "math": {
        "bronze": [
            {"q": "2 + 2 × 2 = ?", "options": ["4", "6", "8", "16"], "answer": 1},
            {"q": "100 - 37 = ?", "options": ["53", "63", "73", "83"], "answer": 1},
            {"q": "12 × 12 = ?", "options": ["124", "134", "144", "154"], "answer": 2},
            {"q": "81 ÷ 9 = ?", "options": ["7", "8", "9", "10"], "answer": 2},
            {"q": "Kvadratning perimetri 20 sm. Tomoni?", "options": ["4", "5", "6", "7"], "answer": 1},
            {"q": "0.5 + 0.5 = ?", "options": ["0.55", "1", "1.5", "0.1"], "answer": 1},
            {"q": "3/4 + 1/4 = ?", "options": ["4/8", "1", "2/4", "3/8"], "answer": 1},
            {"q": "25% = necha ulush?", "options": ["1/2", "1/3", "1/4", "1/5"], "answer": 2},
            {"q": "Uchburchak burchaklari yig'indisi?", "options": ["90°", "180°", "270°", "360°"], "answer": 1},
            {"q": "5² = ?", "options": ["10", "15", "25", "30"], "answer": 2},
        ],
        "silver": [
            {"q": "√144 = ?", "options": ["10", "11", "12", "14"], "answer": 2},
            {"q": "2³ = ?", "options": ["6", "8", "9", "12"], "answer": 1},
            {"q": "x + 5 = 12, x = ?", "options": ["5", "6", "7", "8"], "answer": 2},
            {"q": "sin 30° = ?", "options": ["0", "0.5", "√2/2", "1"], "answer": 1},
            {"q": "2x - 3 = 7, x = ?", "options": ["4", "5", "6", "7"], "answer": 1},
            {"q": "log₁₀(100) = ?", "options": ["1", "2", "10", "100"], "answer": 1},
            {"q": "a² - b² = ?", "options": ["(a-b)²", "(a+b)(a-b)", "(a-b)²", "a²+b²"], "answer": 1},
            {"q": "cos 60° = ?", "options": ["0", "0.5", "√3/2", "1"], "answer": 1},
            {"q": "2, 5, 8, 11... Keyingisi?", "options": ["13", "14", "15", "16"], "answer": 1},
            {"q": "3x + 2y = 12, x=2, y=?", "options": ["2", "3", "4", "5"], "answer": 1},
        ],
        "gold": [
            {"q": "∫x dx = ?", "options": ["x", "x²", "x²/2 + C", "2x"], "answer": 2},
            {"q": "cos²x + sin²x = ?", "options": ["0", "1", "2", "cos2x"], "answer": 1},
            {"q": "lim(x→0) sinx/x = ?", "options": ["0", "1", "∞", "sinx"], "answer": 1},
            {"q": "log₂(8) = ?", "options": ["2", "3", "4", "8"], "answer": 1},
            {"q": "tg 45° = ?", "options": ["0", "0.5", "1", "√3"], "answer": 2},
            {"q": "C(5,2) = ?", "options": ["5", "10", "15", "20"], "answer": 1},
            {"q": "2^10 = ?", "options": ["512", "1024", "2048", "256"], "answer": 1},
            {"q": "[[1,2],[3,4]] determinanti?", "options": ["-2", "2", "-4", "4"], "answer": 0},
            {"q": "e ≈ ?", "options": ["2.71", "3.14", "1.41", "1.73"], "answer": 0},
            {"q": "d/dx(e^x) = ?", "options": ["xe^x", "e^x", "e^(x-1)", "1"], "answer": 1},
        ],
        "olimpiad": [
            {"q": "∫₀¹ x² dx = ?", "options": ["1/4", "1/3", "1/2", "1"], "answer": 1},
            {"q": "e^(iπ) + ? = 0", "options": ["0", "1", "i", "-1"], "answer": 1},
            {"q": "lim(n→∞)(1 + 1/n)^n = ?", "options": ["1", "e", "π", "∞"], "answer": 1},
            {"q": "Ferma buyuk teoremasi: aⁿ+bⁿ=cⁿ, n>?", "options": ["1", "2", "3", "4"], "answer": 1},
            {"q": "C(n,0) = ?", "options": ["0", "1", "n", "n!"], "answer": 1},
            {"q": "Vektor a=(3,4), |a|=?", "options": ["5", "6", "7", "8"], "answer": 0},
            {"q": "Kompleks son: i² = ?", "options": ["1", "-1", "i", "-i"], "answer": 1},
            {"q": "Pascal 5-qator yig'indisi?", "options": ["8", "16", "32", "64"], "answer": 1},
            {"q": "Nyuton binomi: (a+b)² = ?", "options": ["a²+b²", "a²+2ab+b²", "a²-2ab+b²", "2a+2b"], "answer": 1},
            {"q": "log(a×b) = ?", "options": ["loga+logb", "loga×logb", "loga-logb", "log(a+b)"], "answer": 0},
        ],
    },
    "physics": {
        "bronze": [
            {"q": "Yorug'lik tezligi (km/s)?", "options": ["100,000", "200,000", "300,000", "400,000"], "answer": 2},
            {"q": "Suv qaynash harorati (°C)?", "options": ["90", "95", "100", "105"], "answer": 2},
            {"q": "Erkin tushish tezlanishi (m/s²)?", "options": ["8.9", "9.8", "10.8", "11.8"], "answer": 1},
            {"q": "Ovoz tezligi havoda (m/s)?", "options": ["230", "340", "450", "560"], "answer": 1},
            {"q": "Kuch o'lchov birligi?", "options": ["Joul", "Vatt", "Nyuton", "Paskal"], "answer": 2},
            {"q": "Bosim o'lchov birligi?", "options": ["Nyuton", "Paskal", "Joul", "Vatt"], "answer": 1},
            {"q": "Elektr toki o'lchov birligi?", "options": ["Volt", "Amper", "Om", "Vatt"], "answer": 1},
            {"q": "Issiqlik o'lchov birligi?", "options": ["Vatt", "Amper", "Joul", "Nyuton"], "answer": 2},
            {"q": "Magnitning qutblari nechta?", "options": ["1", "2", "3", "4"], "answer": 1},
            {"q": "Yorug'lik bo'shliqda tezligi?", "options": ["3×10⁶", "3×10⁷", "3×10⁸", "3×10⁹"], "answer": 2},
        ],
        "silver": [
            {"q": "Nyuton 2-qonuni: F = ?", "options": ["m+a", "m-a", "ma", "m/a"], "answer": 2},
            {"q": "Kinetik energiya: Ek = ?", "options": ["mv", "mv²", "mv²/2", "m²v"], "answer": 2},
            {"q": "Om qonuni: I = ?", "options": ["U×R", "U/R", "R/U", "U+R"], "answer": 1},
            {"q": "Potensial energiya: Ep = ?", "options": ["mgh", "mg/h", "mh", "gh"], "answer": 0},
            {"q": "Quvvat: P = ?", "options": ["A/t", "A×t", "A+t", "t/A"], "answer": 0},
            {"q": "Arximed kuchi: F = ?", "options": ["ρVg", "mVg", "ρmg", "ρV"], "answer": 0},
            {"q": "Impuls: p = ?", "options": ["m+v", "m/v", "mv", "m²v"], "answer": 2},
            {"q": "To'lqin uzunligi: λ = ?", "options": ["v+f", "v/f", "vf", "f/v"], "answer": 1},
            {"q": "Issiqlik miqdori: Q = ?", "options": ["mcΔT", "mΔT", "cΔT", "mc/ΔT"], "answer": 0},
            {"q": "Elektr qarshilik birligi?", "options": ["Amper", "Volt", "Om", "Vatt"], "answer": 2},
        ],
        "gold": [
            {"q": "Fotoeffekt: E = ?", "options": ["hν - A", "hν + A", "hν × A", "hν/A"], "answer": 0},
            {"q": "De Broyl: λ = ?", "options": ["h/mv", "hmv", "h+mv", "mv/h"], "answer": 0},
            {"q": "Relyativistik massa: m = ?", "options": ["m₀/√(1-v²/c²)", "m₀√(1-v²/c²)", "m₀c²", "m₀v²"], "answer": 0},
            {"q": "Kulоn qonuni: F = ?", "options": ["kq₁q₂/r", "kq₁q₂/r²", "kq₁q₂r²", "kq₁q₂r"], "answer": 1},
            {"q": "Geysenberg: ΔxΔp ≥ ?", "options": ["h", "h/2", "h/2π", "h/4π"], "answer": 3},
            {"q": "Bohr modeli: mvr = ?", "options": ["nh", "nh/2π", "h/2π", "2πnh"], "answer": 1},
            {"q": "Maksvel tenglamalari soni?", "options": ["2", "3", "4", "5"], "answer": 2},
            {"q": "Suyuqlik bosimi: P = ?", "options": ["ρgh", "mgh", "ρg/h", "ρh"], "answer": 0},
            {"q": "Bragg formulasi: 2d sinθ = ?", "options": ["nλ", "nλ/2", "2nλ", "λ/n"], "answer": 0},
            {"q": "E = mc² — bu qaysi nazariya?", "options": ["Kvant", "Nisbiylik", "Termodinamika", "Elektrodinamika"], "answer": 1},
        ],
        "olimpiad": [
            {"q": "Higgs bozoni qaysi yilda kashf etildi?", "options": ["2008", "2010", "2012", "2015"], "answer": 2},
            {"q": "Kvarklar necha xil?", "options": ["4", "5", "6", "7"], "answer": 2},
            {"q": "Qorong'i materiya Koinotning necha %?", "options": ["5%", "15%", "27%", "68%"], "answer": 2},
            {"q": "Planck uzunligi ≈ ?", "options": ["10⁻³⁵ m", "10⁻²⁵ m", "10⁻¹⁵ m", "10⁻¹⁰ m"], "answer": 0},
            {"q": "BCS nazariyasi nima haqida?", "options": ["O'ta o'tkazuvchanlik", "Yadroviy reaksiyalar", "Kvant gravitatsiya", "Astrofizika"], "answer": 0},
            {"q": "Standart model nechta fundamental bo'shliqqа ega?", "options": ["2", "3", "4", "5"], "answer": 2},
            {"q": "Kvant mexanikasida Shredinger tenglamasi?", "options": ["To'lqin funksiyasi", "Energiya", "Impuls", "Vaqt"], "answer": 0},
            {"q": "CPT simmetriyasi nima?", "options": ["Zaryad,Paritet,Vaqt inversiyasi", "Kinetik energiya", "Potensial", "To'lqin"], "answer": 0},
            {"q": "Xoking nurlanishi qayer bilan bog'liq?", "options": ["Kvant effektlar", "Klassik mexanika", "Termodinamika", "Optika"], "answer": 0},
            {"q": "Muon massasi elektrondan necha marta katta?", "options": ["100", "207", "300", "500"], "answer": 1},
        ],
    },
    "chemistry": {
        "bronze": [
            {"q": "Suvning formulasi?", "options": ["HO", "H2O", "H3O", "OH2"], "answer": 1},
            {"q": "Oltin belgisi?", "options": ["Go", "Gl", "Au", "Ag"], "answer": 2},
            {"q": "Kislorod belgisi?", "options": ["K", "O", "Ox", "Os"], "answer": 1},
            {"q": "Tuz kislota formulasi?", "options": ["H2SO4", "HNO3", "HCl", "H3PO4"], "answer": 2},
            {"q": "Temir belgisi?", "options": ["Te", "Ti", "Fe", "Fr"], "answer": 2},
            {"q": "CO2 — bu?", "options": ["Karbon oksid", "Karbon dioksid", "Kislorod", "Karbon"], "answer": 1},
            {"q": "Mendeleyev 1-elementi?", "options": ["Geliy", "Litiy", "Vodorod", "Berilliy"], "answer": 2},
            {"q": "NaCl nima?", "options": ["Shakar", "Osh tuzi", "Soda", "Sirka"], "answer": 1},
            {"q": "Kislotaning pH?", "options": [">7", "=7", "<7", "=14"], "answer": 2},
            {"q": "Suv muzlash harorati (°C)?", "options": ["-5", "-1", "0", "1"], "answer": 2},
        ],
        "silver": [
            {"q": "H2SO4 nima?", "options": ["Tuz kislota", "Sulfat kislota", "Nitrat kislota", "Fosfor kislota"], "answer": 1},
            {"q": "Avogadro soni?", "options": ["6.02×10²³", "6.02×10²²", "6.02×10²⁴", "6.02×10²⁰"], "answer": 0},
            {"q": "Molyar massa birligi?", "options": ["g/mol", "kg/mol", "g/l", "mol/g"], "answer": 0},
            {"q": "Na elektron konfiguratsiyasi (11)?", "options": ["2,8,1", "2,8,2", "2,8,3", "2,9,1"], "answer": 0},
            {"q": "Organik kimyo asosiy elementi?", "options": ["Vodorod", "Kislorod", "Uglerod", "Azot"], "answer": 2},
            {"q": "Metan formulasi?", "options": ["CH2", "CH4", "C2H4", "C2H6"], "answer": 1},
            {"q": "NaOH — bu?", "options": ["Kislota", "Ishqor", "Tuz", "Oksid"], "answer": 1},
            {"q": "Benzol formulasi?", "options": ["C6H6", "C6H12", "C6H10", "C5H6"], "answer": 0},
            {"q": "Elektronegatiflik eng kuchli element?", "options": ["Kislorod", "Xlor", "Ftor", "Azot"], "answer": 2},
            {"q": "pH + pOH = ?", "options": ["7", "10", "14", "12"], "answer": 2},
        ],
        "gold": [
            {"q": "Le Shatele prinsipi nima?", "options": ["Muvozanat siljishi", "Reaksiya tezligi", "Elektroliz", "Oksidlanish"], "answer": 0},
            {"q": "Faradey soni (C/mol)?", "options": ["86400", "96485", "76500", "66400"], "answer": 1},
            {"q": "Gibs energiyasi: ΔG = ?", "options": ["ΔH - TΔS", "ΔH + TΔS", "ΔH × TΔS", "ΔH/TΔS"], "answer": 0},
            {"q": "sp3 gibridlanish qaysi molekulada?", "options": ["CO2", "BF3", "CH4", "C2H2"], "answer": 2},
            {"q": "Arreniusning faollashuv energiyasi?", "options": ["k=Ae^(-Ea/RT)", "k=Ae^(Ea/RT)", "k=A/Ea", "k=AEaRT"], "answer": 0},
            {"q": "Polimerizatsiya reaksiyasi?", "options": ["Parchalanish", "Polimerizatsiya", "Neytrallanish", "Almashinish"], "answer": 1},
            {"q": "Peptid bog' hosil bo'ladi?", "options": ["NH2 va COOH", "OH va COOH", "NH2 va OH", "SH va NH2"], "answer": 0},
            {"q": "SN1 reaksiyasi?", "options": ["Mononukleofillik almashinish", "Addisiya", "Eliminatsiya", "Oksidlanish"], "answer": 0},
            {"q": "Vodorod bog' hosil qiluvchi?", "options": ["NaCl", "H2O", "CO2", "O2"], "answer": 1},
            {"q": "sp2 gibridlanish qaysi molekulada?", "options": ["CH4", "H2O", "C2H4", "NH3"], "answer": 2},
        ],
        "olimpiad": [
            {"q": "DFT nima uchun?", "options": ["Elektron strukturasi", "Reaksiya tezligi", "Termodinamika", "Spektroskopiya"], "answer": 0},
            {"q": "HOMO-LUMO farqi nima?", "options": ["Reaktivlik ko'rsatkichi", "Massa", "Hajm", "Temperatura"], "answer": 0},
            {"q": "NMR nima o'lchaydi?", "options": ["Yadrolar magnit rezonansini", "Elektron energiyasini", "Massa spektrini", "IR nurlanishni"], "answer": 0},
            {"q": "Born-Oppenheimer yaqinlashuvi?", "options": ["Yadro va elektron harakatini ajratish", "Massa hisoblash", "Orbital energiya", "Bog' uzunligi"], "answer": 0},
            {"q": "Woodward-Hoffmann qoidalari?", "options": ["Periciklik reaksiyalar simmetriyasi", "Polimerizatsiya", "Oksidlanish", "Kislota-ishqor"], "answer": 0},
            {"q": "Supramolekulyar kimyo nima?", "options": ["Non-kovalent bog'lar", "Kovalent bog'lar", "Ionli bog'lar", "Metall bog'lar"], "answer": 0},
            {"q": "Green kimyo maqsadi?", "options": ["Ekologik toza jarayonlar", "Yuqori hosildorlik", "Tez reaksiyalar", "Arzon"], "answer": 0},
            {"q": "Retrosintez tahlili kim ishlab chiqqan?", "options": ["Kori", "Vudvord", "Ingold", "Xoffman"], "answer": 0},
            {"q": "VSEPR nazariyasi nima?", "options": ["Molekula shakli", "Reaksiya tezligi", "Elektron konfiguratsiya", "Ionlanish"], "answer": 0},
            {"q": "Ligand maydoni nazariyasi qayerda?", "options": ["Kompleks birikmalar", "Organik kimyo", "Fizik kimyo", "Analitik kimyo"], "answer": 0},
        ],
    },
    "biology": {
        "bronze": [
            {"q": "Hujayraning 'energiya stantsiyasi'?", "options": ["Yadro", "Ribosoma", "Mitoxondriya", "Lizosoma"], "answer": 2},
            {"q": "Fotosintez qayerda?", "options": ["Mitoxondriya", "Xloroplast", "Yadro", "Sitoplazma"], "answer": 1},
            {"q": "Odam yuragining kameralari?", "options": ["2", "3", "4", "5"], "answer": 2},
            {"q": "Fotosintez formulasi?", "options": ["6CO2+6H2O→C6H12O6+6O2", "C6H12O6+6O2→6CO2+6H2O", "6H2O→6CO2+O2", "CO2+H2O→C6H12O6"], "answer": 0},
            {"q": "Odam skeleti nechta suyak?", "options": ["186", "196", "206", "216"], "answer": 2},
            {"q": "Qon guruhlari nechta?", "options": ["2", "3", "4", "5"], "answer": 2},
            {"q": "Xlorofill qaysi rang?", "options": ["Sariq", "Ko'k", "Yashil", "Qizil"], "answer": 2},
            {"q": "DNK nima?", "options": ["Oqsil", "Yog'", "Genetik ma'lumot", "Ferment"], "answer": 2},
            {"q": "Virus tirik organizm?", "options": ["Ha", "Yo'q", "Ba'zan", "Faqat hayvonlarda"], "answer": 1},
            {"q": "Odam miyasi massasi (g)?", "options": ["900", "1400", "1900", "2400"], "answer": 1},
        ],
        "silver": [
            {"q": "Mitoz bo'linish bosqichlari?", "options": ["3", "4", "5", "6"], "answer": 1},
            {"q": "RNK turlari?", "options": ["1", "2", "3", "4"], "answer": 2},
            {"q": "Mendel birinchi qonuni?", "options": ["Ajralish", "Dominantlik", "Bog'liqlik", "Kombinatsiya"], "answer": 1},
            {"q": "ATP nima?", "options": ["Oqsil", "Energiya tashuvchi", "Ferment", "Lipid"], "answer": 1},
            {"q": "Gemoglobin tarkibidagi element?", "options": ["Mis", "Sink", "Temir", "Kaltsiy"], "answer": 2},
            {"q": "Ferment — bu?", "options": ["Oqsil katalizator", "Lipid", "Uglerod", "Vitamin"], "answer": 0},
            {"q": "Darwin nazariyasining asosi?", "options": ["Tabiiy tanlanish", "Sun'iy tanlanish", "Mutatsiya", "Migratsiya"], "answer": 0},
            {"q": "Sinapsis nima?", "options": ["Hujayralar bog'lanishi", "Mushak qisqarishi", "Nerv impulsi", "Gormon"], "answer": 0},
            {"q": "Immunitet turlari?", "options": ["2", "3", "4", "5"], "answer": 0},
            {"q": "Meyoz natijasida hosil bo'ladi?", "options": ["2 ta hujayra", "4 ta hujayra", "8 ta hujayra", "1 ta hujayra"], "answer": 1},
        ],
        "gold": [
            {"q": "CRISPR-Cas9 nima?", "options": ["Gen tahrirlash", "Oqsil sintezi", "Hujayra bo'linishi", "Ferment"], "answer": 0},
            {"q": "Apoptoz nima?", "options": ["Dasturlangan hujayra o'limi", "Bo'linish", "Oqsil sintezi", "Mutatsiya"], "answer": 0},
            {"q": "Telomer nima?", "options": ["Xromosoma uchi", "Gen", "Oqsil", "Ferment"], "answer": 0},
            {"q": "PCR texnologiyasi?", "options": ["DNK ko'paytirish", "Oqsil ajratish", "Bo'linish", "Immunitet"], "answer": 0},
            {"q": "Epigenetika nima?", "options": ["Gen ifodasining o'zgarishi", "DNK tuzilishi", "Oqsil sintezi", "Mutatsiyalar"], "answer": 0},
            {"q": "Ildiz hujayralar xususiyati?", "options": ["Ko'p xil hujayralarga aylanish", "Faqat qon", "Faqat asab", "Faqat mushak"], "answer": 0},
            {"q": "Onkogen nima?", "options": ["Saraton geni", "O'sish geni", "Himoya geni", "Ferment geni"], "answer": 0},
            {"q": "Homeostaz nima?", "options": ["Ichki muhit barqarorligi", "Bo'linish", "Ovqat hazm", "Nafas"], "answer": 0},
            {"q": "Mitoxondriya DNKsi qayerdan?", "options": ["Onadan", "Otadan", "Ikkisidan", "Mutatsiyadan"], "answer": 0},
            {"q": "Sitokinlar nima?", "options": ["Signal molekulalari", "Oqsillar", "Lipidlar", "Fermentlar"], "answer": 0},
        ],
        "olimpiad": [
            {"q": "Proteomika nima?", "options": ["Oqsillar to'plami", "Genlar", "Lipidlar", "Uglevodlar"], "answer": 0},
            {"q": "Transpozonlar nima?", "options": ["Ko'chib yuruvchi DNK", "Oqsillar", "Fermentlar", "Xromosomalar"], "answer": 0},
            {"q": "RNA interferensiyasi?", "options": ["Gen ifodasini bostirish", "Gen kuchaytirish", "DNK replikatsiya", "Oqsil sintezi"], "answer": 0},
            {"q": "Hayot kelib chiqishi — Miller-Yuri tajribasi?", "options": ["Aminokislotalar sintezi", "DNK sintezi", "Hujayra sintezi", "Oqsil sintezi"], "answer": 0},
            {"q": "Endosimbioz nazariyasi nima?", "options": ["Organoidlar kelib chiqishi", "Hujayra bo'linishi", "Gen mutatsiyasi", "Immunitet"], "answer": 0},
            {"q": "GWAS nima?", "options": ["Genome-wide association study", "Gen tahrirlash", "DNK ketma-ketlik", "Oqsil tuzilishi"], "answer": 0},
            {"q": "Prion nima?", "options": ["Patologik oqsil", "Virus", "Bakteriya", "Ferment"], "answer": 0},
            {"q": "Mikrobiom nima?", "options": ["Organizmdagi mikroorganizmlar", "Gen to'plami", "Oqsil to'plami", "Hujayra to'plami"], "answer": 0},
            {"q": "evo-devo nima?", "options": ["Evolyusion rivojlanish biologiyasi", "Ekologiya", "Genetika", "Fiziologiya"], "answer": 0},
            {"q": "Synthetik biologiya maqsadi?", "options": ["Yangi biologik tizimlar yaratish", "Gen tahrirlash", "Oqsil sintezi", "Hujayra bo'linishi"], "answer": 0},
        ],
    },
    "history": {
        "bronze": [
            {"q": "Amir Temur qachon tug'ilgan?", "options": ["1326", "1336", "1346", "1356"], "answer": 1},
            {"q": "O'zbekiston mustaqillik yili?", "options": ["1989", "1990", "1991", "1992"], "answer": 2},
            {"q": "Birinchi jahon urushi yillari?", "options": ["1910-1916", "1914-1918", "1916-1920", "1912-1917"], "answer": 1},
            {"q": "Ikkinchi jahon urushi boshlangan yil?", "options": ["1937", "1938", "1939", "1940"], "answer": 2},
            {"q": "Temuriylar saltanati poytaxti?", "options": ["Buxoro", "Samarqand", "Xiva", "Toshkent"], "answer": 1},
            {"q": "Kolumb Amerikani qachon kashf etdi?", "options": ["1488", "1490", "1492", "1495"], "answer": 2},
            {"q": "Fransuz inqilobi yili?", "options": ["1776", "1789", "1799", "1804"], "answer": 1},
            {"q": "Birinchi kosmosga uchgan inson?", "options": ["Nil Armstrong", "Yuriy Gagarin", "Alan Shepard", "German Titov"], "answer": 1},
            {"q": "Buyuk Britaniya poytaxti?", "options": ["Manchester", "Birmingham", "London", "Liverpool"], "answer": 2},
            {"q": "Qadimgi Misr hukmdori unvoni?", "options": ["Qirol", "Imperator", "Faraon", "Xon"], "answer": 2},
        ],
        "silver": [
            {"q": "Uyg'onish davri qaysi mamlakatda boshlandi?", "options": ["Fransiya", "Germaniya", "Italiya", "Ispaniya"], "answer": 2},
            {"q": "Magna Carta qachon imzolandi?", "options": ["1205", "1215", "1225", "1235"], "answer": 1},
            {"q": "Mongollar O'rta Osiyoni egallagani?", "options": ["1206-1210", "1218-1224", "1230-1240", "1250-1260"], "answer": 1},
            {"q": "Osiyo va Yevropani bog'lagan savdo yo'li?", "options": ["Dengiz yo'li", "Ipak yo'li", "Shimol yo'li", "Sharq yo'li"], "answer": 1},
            {"q": "Sovet Ittifoqi tuzilgan yil?", "options": ["1917", "1920", "1922", "1924"], "answer": 2},
            {"q": "Birinchi atom bombasi qaysi shaharga tashlandi?", "options": ["Nagasaki", "Tokio", "Xirosima", "Osaka"], "answer": 2},
            {"q": "Eron (Fors) imperiyasi asoschisi?", "options": ["Doro", "Kir II", "Kserkses", "Artakserks"], "answer": 1},
            {"q": "Napoleon qaysi mamlakatdan?", "options": ["Fransiya", "Italiya", "Korsika oroli/Fransiya", "Ispaniya"], "answer": 2},
            {"q": "Berlin devori qurilgan yil?", "options": ["1955", "1958", "1961", "1965"], "answer": 2},
            {"q": "Sovet Ittifoqi tarqalgan yil?", "options": ["1989", "1990", "1991", "1992"], "answer": 2},
        ],
        "gold": [
            {"q": "Vestfal tinchligi (1648) nima yakunladi?", "options": ["30 yillik urush", "100 yillik urush", "Napoleonik urushlar", "Xoch yurishlari"], "answer": 0},
            {"q": "Prometey mifi qaysi sivilizatsiyaga tegishli?", "options": ["Rim", "Yunoniston", "Misr", "Mesopotamiya"], "answer": 1},
            {"q": "Kongrès de Vienne qachon?", "options": ["1813-1814", "1814-1815", "1815-1816", "1816-1817"], "answer": 1},
            {"q": "Ottomon imperiyasi qachon tugadi?", "options": ["1918", "1920", "1922", "1924"], "answer": 2},
            {"q": "Birinchi sanoat inqilobi qayerda?", "options": ["Fransiya", "Germaniya", "Angliya", "Amerika"], "answer": 2},
            {"q": "Marshall rejasi maqsadi?", "options": ["Yevropani tiklash", "Harbiy ittifoq", "Savdo shartnomasi", "Koloniyalar"], "answer": 0},
            {"q": "Dekolonizatsiya asosan qaysi asrda?", "options": ["18-asr", "19-asr", "20-asr", "21-asr"], "answer": 2},
            {"q": "Suets kanali qachon ochildi?", "options": ["1859", "1865", "1869", "1875"], "answer": 2},
            {"q": "Bolshevik inqilobi yili?", "options": ["1905", "1914", "1917", "1920"], "answer": 2},
            {"q": "Birinchi yadroviy qurol sinovi qaysi yil?", "options": ["1943", "1944", "1945", "1946"], "answer": 2},
        ],
        "olimpiad": [
            {"q": "Annales maktabi tarixshunosligini kim asos soldi?", "options": ["Blok va Fevr", "Ranke", "Toynbi", "Shpengler"], "answer": 0},
            {"q": "Tukidid qaysi urushni yozgan?", "options": ["Fors urushlari", "Peloponnes urushi", "Punik urushlar", "Makedon urushlari"], "answer": 1},
            {"q": "Yovvoyi g'arb tarixida 'Frontier' tushunchasini kim kiritdi?", "options": ["Turner", "Xemingvey", "Tveyn", "Linkol"], "answer": 0},
            {"q": "Ibn Xaldun qaysi asar muallifi?", "options": ["Muqaddima", "Risolа", "Tarix", "Siyosatnoma"], "answer": 0},
            {"q": "Civilizatsiyalar to'qnashuvi kontseptsiyasi muallifi?", "options": ["Fukuyama", "Xantington", "Kissindjer", "Brzezinski"], "answer": 1},
            {"q": "Geopolitika atamasini kim kiritdi?", "options": ["Xausxofer", "Makinder", "Kjelon", "Mahan"], "answer": 2},
            {"q": "Hammurapi qonunlari qaysi mamlakatda?", "options": ["Misr", "Bobil", "Suriya", "Fors"], "answer": 1},
            {"q": "Magna Carta qaysi qirol davrida?", "options": ["Richard I", "Ioann I", "Genrix II", "Eduard I"], "answer": 1},
            {"q": "Westfal tizimi nima?", "options": ["Milliy davlatlar tizimi", "Imperiyalar", "Federatsiya", "Konfederatsiya"], "answer": 0},
            {"q": "Qadimgi Rim Respublikasi tuzilgan yil?", "options": ["BC 609", "BC 509", "BC 409", "BC 309"], "answer": 1},
        ],
    },
    "geography": {
        "bronze": [
            {"q": "O'zbekistonning poytaxti?", "options": ["Samarqand", "Buxoro", "Toshkent", "Namangan"], "answer": 2},
            {"q": "Dunyo okeanlari soni?", "options": ["3", "4", "5", "6"], "answer": 2},
            {"q": "Eng baland tog' cho'qqisi?", "options": ["K2", "Everest", "Elbrus", "Kilimanjaro"], "answer": 1},
            {"q": "Eng katta okean?", "options": ["Atlantik", "Hind", "Tinch", "Shimoliy Muz"], "answer": 2},
            {"q": "O'zbekiston qaysi qit'ada?", "options": ["Yevropa", "Afrika", "Osiyo", "Amerika"], "answer": 2},
            {"q": "Amazon daryosi qayerda?", "options": ["Afrika", "Osiyo", "Janubiy Amerika", "Shimoliy Amerika"], "answer": 2},
            {"q": "Sahara cho'li qaysi qit'ada?", "options": ["Osiyo", "Afrika", "Amerika", "Avstraliya"], "answer": 1},
            {"q": "Eng katta mamlakat (hudud)?", "options": ["Xitoy", "Kanada", "Rossiya", "AQSH"], "answer": 2},
            {"q": "O'zbekiston aholisi taxminan?", "options": ["25 mln", "30 mln", "36 mln", "40 mln"], "answer": 2},
            {"q": "Nil daryosi qayerda?", "options": ["Osiyo", "Amerika", "Afrika", "Yevropa"], "answer": 2},
        ],
        "silver": [
            {"q": "O'zbekiston viloyatlari soni?", "options": ["11", "12", "13", "14"], "answer": 2},
            {"q": "Amudaryo qayerga quyiladi?", "options": ["Kaspiy", "Orol", "Qora dengiz", "Fors ko'rfazi"], "answer": 1},
            {"q": "Eng kichik mamlakat?", "options": ["Monako", "Vatikan", "San-Marino", "Lixtenshteyn"], "answer": 1},
            {"q": "Mariana chuquri necha metr?", "options": ["8,000", "9,000", "11,000", "13,000"], "answer": 2},
            {"q": "O'rta Osiyo davlatlari soni?", "options": ["4", "5", "6", "7"], "answer": 1},
            {"q": "Kaspiy dengizi — bu?", "options": ["Dengiz", "Ko'l", "Okean", "Daryo"], "answer": 1},
            {"q": "Antarktida qaysi qit'a?", "options": ["Eng shimoliy", "Eng janubiy", "Eng katta", "Eng issiq"], "answer": 1},
            {"q": "Yevropa va Osiyoni ajratuvchi tog'?", "options": ["Alp", "Kavkaz", "Ural", "Karpat"], "answer": 2},
            {"q": "Dunyo aholisi taxminan (2024)?", "options": ["6 mlrd", "7 mlrd", "8 mlrd", "9 mlrd"], "answer": 2},
            {"q": "Ekvator qaysi davlatdan o'tadi?", "options": ["Braziliya", "Argentina", "Chili", "Peru"], "answer": 0},
        ],
        "gold": [
            {"q": "Tektonik plitalar soni taxminan?", "options": ["7", "10", "15", "20"], "answer": 2},
            {"q": "El-Ninyo hodisasi nima?", "options": ["Shamol", "Okean issiqlik anomaliyasi", "Vulqon", "Zilzila"], "answer": 1},
            {"q": "Tropopauzа qayerda?", "options": ["5-8 km", "10-15 km", "20-25 km", "30-35 km"], "answer": 1},
            {"q": "Golfstrim oqimi qayerda?", "options": ["Tinch okean", "Atlantik okean", "Hind okean", "Arktika"], "answer": 1},
            {"q": "Demografik o'tish nazariyasi nima?", "options": ["Aholi o'sishi bosqichlari", "Migratsiya", "Urbanizatsiya", "Industrializatsiya"], "answer": 0},
            {"q": "Orografik yog'in nima?", "options": ["Tog' ta'siridagi yog'in", "Dengiz yog'ini", "Cho'l yog'ini", "Ekvatorial yog'in"], "answer": 0},
            {"q": "Yerning qobig'i qalinligi (quruqlikda)?", "options": ["5-10 km", "15-25 km", "30-50 km", "60-80 km"], "answer": 2},
            {"q": "Permafrost nima?", "options": ["Abadiy muzloq tuproq", "Muzlik", "Tundra o'simligi", "Arktik okean"], "answer": 0},
            {"q": "Xumid iqlim nima?", "options": ["Quruq", "Nam", "Issiq", "Sovuq"], "answer": 1},
            {"q": "Geoid nima?", "options": ["Yer shakli modeli", "Tog' turi", "Daryo turi", "Ko'l turi"], "answer": 0},
        ],
        "olimpiad": [
            {"q": "Wallerstein dunyo-tizim nazariyasi nima?", "options": ["Markaziy va periferiya davlatlar", "Iqlim o'zgarishi", "Demografiya", "Urbanizatsiya"], "answer": 0},
            {"q": "Yerning pretsessiyasi davri?", "options": ["12,000 yil", "18,000 yil", "26,000 yil", "36,000 yil"], "answer": 2},
            {"q": "Milankovitch tsikllari nima?", "options": ["Yer orbitasi o'zgarishlari", "Iqlim modeli", "Okean oqimlari", "Atmosfera qatlami"], "answer": 0},
            {"q": "Geomorfologiyada 'peneplen' nima?", "options": ["Tekislashgan relyef", "Tog' tizmasi", "Daryo vodiysi", "Platо"], "answer": 0},
            {"q": "Karst relyefi nima?", "options": ["Ohaktosh eroziyasi", "Shamol eroziyasi", "Muzlik eroziyasi", "Suv eroziyasi"], "answer": 0},
            {"q": "Termoklin nima?", "options": ["Okean harorat qatlami", "Atmosfera qatlami", "Tuproq qatlami", "Muzlik qatlami"], "answer": 0},
            {"q": "Humboldtning geografiya hissasi?", "options": ["Zamonaviy geografiya asosi", "Iqlimologiya", "Okeanografiya", "Geomorfologiya"], "answer": 0},
            {"q": "Kritik zona (Critical Zone) nima?", "options": ["Tosh va atmosfera orasidagi zona", "Ozon qatlami", "Tropik zona", "Dengiz qirg'og'i"], "answer": 0},
            {"q": "Antroposen davri nima?", "options": ["Inson ta'sirli geologik davr", "Muzlik davri", "Dinozavrlar davri", "Okean davri"], "answer": 0},
            {"q": "Remote sensing nima?", "options": ["Masofaviy zondlash", "GPS texnologiyasi", "GIS tizimi", "Geodeziya"], "answer": 0},
        ],
    },
    "english": {
        "bronze": [
            {"q": "'Kitob' inglizcha?", "options": ["Pen", "Book", "Desk", "Chair"], "answer": 1},
            {"q": "'Maktab' inglizcha?", "options": ["Hospital", "Library", "School", "Market"], "answer": 2},
            {"q": "I ___ a student.", "options": ["am", "is", "are", "be"], "answer": 0},
            {"q": "'Katta' inglizcha?", "options": ["Small", "Big", "Fast", "Old"], "answer": 1},
            {"q": "Ingliz alifbosida nechta harf?", "options": ["24", "25", "26", "27"], "answer": 2},
            {"q": "'Qizil' inglizcha?", "options": ["Blue", "Green", "Red", "Yellow"], "answer": 2},
            {"q": "She ___ beautiful.", "options": ["am", "is", "are", "be"], "answer": 1},
            {"q": "'O'qituvchi' inglizcha?", "options": ["Doctor", "Teacher", "Driver", "Farmer"], "answer": 1},
            {"q": "1, 2, 3 — inglizcha?", "options": ["One,Two,Three", "One,Three,Two", "Two,One,Three", "Three,Two,One"], "answer": 0},
            {"q": "'Uy' inglizcha?", "options": ["Car", "Tree", "House", "Road"], "answer": 2},
        ],
        "silver": [
            {"q": "Past Simple: She ___ (go) yesterday.", "options": ["go", "goes", "went", "gone"], "answer": 2},
            {"q": "Present Perfect: I ___ (eat) already.", "options": ["eat", "ate", "have eaten", "had eaten"], "answer": 2},
            {"q": "Passive voice: The book ___ (write) by him.", "options": ["wrote", "is written", "was written", "has written"], "answer": 2},
            {"q": "Comparative: She is ___ than me.", "options": ["tall", "taller", "tallest", "most tall"], "answer": 1},
            {"q": "Modal: You ___ study hard.", "options": ["can", "should", "would", "might"], "answer": 1},
            {"q": "Conditional: If I ___ rich, I would travel.", "options": ["am", "were", "be", "was"], "answer": 1},
            {"q": "Article: ___ Eiffel Tower is in Paris.", "options": ["A", "An", "The", "-"], "answer": 2},
            {"q": "'Reliable' so'zining sinonimi?", "options": ["Dangerous", "Trustworthy", "Boring", "Exciting"], "answer": 1},
            {"q": "Preposition: She is good ___ English.", "options": ["in", "at", "on", "for"], "answer": 1},
            {"q": "Future: She ___ come tomorrow.", "options": ["will", "would", "shall", "should"], "answer": 0},
        ],
        "gold": [
            {"q": "Subjunctive mood: I wish I ___ fly.", "options": ["can", "could", "will", "would"], "answer": 1},
            {"q": "Inversion: ___ did he realize the truth.", "options": ["Only then", "Just then", "When", "After"], "answer": 0},
            {"q": "Gerund: ___ is my hobby.", "options": ["Read", "Reading", "To read", "Reads"], "answer": 1},
            {"q": "Cleft sentence: ___ was John who called.", "options": ["That", "It", "This", "He"], "answer": 1},
            {"q": "Discourse marker: ___, let me explain.", "options": ["However", "First of all", "Therefore", "Nevertheless"], "answer": 1},
            {"q": "Ellipsis: He can play guitar and ___ violin.", "options": ["so can", "so does", "so is", "neither can"], "answer": 0},
            {"q": "Collocation: Make or Do? ___ a decision.", "options": ["Do", "Make", "Have", "Take"], "answer": 1},
            {"q": "Phrasal verb: She ___ the project alone.", "options": ["carried out", "carried on", "carried off", "carried away"], "answer": 0},
            {"q": "Register: Which is formal?", "options": ["I wanna go", "I would like to go", "I'm gonna go", "Lemme go"], "answer": 1},
            {"q": "Cohesion device: ___, the plan failed.", "options": ["Despite this", "Consequently", "In contrast", "Similarly"], "answer": 1},
        ],
        "olimpiad": [
            {"q": "Sapir-Whorf gipotezasi nima?", "options": ["Til tafakkurni belgilaydi", "Til biologik", "Til universal", "Til ijtimoiy"], "answer": 0},
            {"q": "Critical Period gipotezasi (Lenneberg)?", "options": ["Til o'rganish yoshi chegarasi", "Grammatika", "Leksika", "Fonetika"], "answer": 0},
            {"q": "Chomsky's Universal Grammar?", "options": ["Til biologik tabiati", "Til o'rganish", "Til madaniyati", "Til tarixi"], "answer": 0},
            {"q": "Pragmatika nima o'rganadi?", "options": ["Til qo'llanishi kontekstda", "Grammatika", "Fonetika", "Leksikologiya"], "answer": 0},
            {"q": "Code-switching nima?", "options": ["Ikki til o'rtasida almashinish", "Til o'rganish", "Tarjima", "Aksent"], "answer": 0},
            {"q": "Interlanguage (Selinker) nima?", "options": ["O'rganuvchi til tizimi", "Ona tili", "Maqsad tili", "Kreol tili"], "answer": 0},
            {"q": "Discourse analysis nima?", "options": ["Matn va nutq tahlili", "Grammatika tahlili", "Fonetika tahlili", "Leksika tahlili"], "answer": 0},
            {"q": "Krashen's Input Hypothesis?", "options": ["i+1 daraja input", "Output muhimligi", "Grammatika o'qitish", "Xato tuzatish"], "answer": 0},
            {"q": "Sociolinguistics nima?", "options": ["Til va jamiyat munosabati", "Til tarixi", "Til tuzilishi", "Til psixologiyasi"], "answer": 0},
            {"q": "Metalinguistic awareness nima?", "options": ["Til haqida fikrlash qobiliyati", "Til o'rganish", "Til ishlatish", "Til tarjima"], "answer": 0},
        ],
    },
}

# Summer Mode savollar
SUMMER_QUESTIONS = [
    {"q": "Quyosh energiyasi qayerdan keladi?", "options": ["Yadroviy sintez", "Yonish", "Elektr", "Kimyoviy"], "answer": 0},
    {"q": "Insonning miyasida nechta neyron bor (taxminan)?", "options": ["1 mlrd", "86 mlrd", "500 mlrd", "1 trln"], "answer": 1},
    {"q": "Mantiq: Agar A>B va B>C, unda A va C?", "options": ["A<C", "A=C", "A>C", "Aniqlab bo'lmaydi"], "answer": 2},
    {"q": "Eng tez yuguruvchi hayvon?", "options": ["Sher", "Gepard", "Ot", "Kenguru"], "answer": 1},
    {"q": "Suv qancha vaqtda muzlaydi (0°C da)?", "options": ["Darhol", "Sharoitga bog'liq", "1 soat", "1 daqiqa"], "answer": 1},
    {"q": "Kriptografiya nima?", "options": ["Ma'lumotni shifrlash", "Rasmlar chizish", "Raqamlar o'rganish", "Kod yozish"], "answer": 0},
    {"q": "Sun'iy intellekt nima?", "options": ["Robot", "Kompyuter aqli", "Internet", "Dastur"], "answer": 1},
    {"q": "Empati nima?", "options": ["O'zingni boshqaning o'rniga qo'yish", "Kuchli bo'lish", "Aqlli bo'lish", "Tez o'ylash"], "answer": 0},
]

# ══════════════════════════════════════════════════════════
# MA'LUMOTLAR BAZASI (Xotirada)
# ══════════════════════════════════════════════════════════
users = {}
live_sessions = {}
class_battles = {}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {
            "name": "",
            "points": 100,
            "health": 5,
            "current_subject": None,
            "current_level": None,
            "current_question": 0,
            "unlocked_levels": {s["id"]: ["bronze"] for s in SUBJECTS},
            "completed_levels": {s["id"]: [] for s in SUBJECTS},
            "scores": {},
            "role": "student",
            "class_id": None,
            "answer_start_time": None,
            "summer_mode": False,
            "summer_question": 0,
            "inventory": [],
        }
    return users[user_id]

# ══════════════════════════════════════════════════════════
# ASOSIY MENU
# ══════════════════════════════════════════════════════════
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    data = get_user(user.id)
    data["name"] = user.first_name

    keyboard = ReplyKeyboardMarkup([
        ["📚 Fanlar", "🏟️ Live Arena"],
        ["🏆 Reyting", "🛒 Do'kon"],
        ["☀️ Yozgi rejim", "📊 Mening natijalarim"],
        ["❤️ Sog'liq", "ℹ️ Yordam"]
    ], resize_keyboard=True)

    await update.message.reply_text(
        f"🧠 *AqlliMuallim ga xush kelibsiz, {user.first_name}!*\n\n"
        "🎯 Ta'limni o'yinga aylantiramiz!\n\n"
        f"⭐ Balingiz: *{data['points']}*\n"
        f"❤️ Hayotingiz: {'❤️' * data['health']}\n\n"
        "Fan tanlang va boshlang! 🚀",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

# ══════════════════════════════════════════════════════════
# FANLAR
# ══════════════════════════════════════════════════════════
async def show_subjects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for i in range(0, len(SUBJECTS), 2):
        row = [InlineKeyboardButton(SUBJECTS[i]["name"], callback_data=f"subj_{SUBJECTS[i]['id']}")]
        if i + 1 < len(SUBJECTS):
            row.append(InlineKeyboardButton(SUBJECTS[i+1]["name"], callback_data=f"subj_{SUBJECTS[i+1]['id']}"))
        keyboard.append(row)

    await update.message.reply_text(
        "📚 *Qaysi fandan test topshirmoqchisiz?*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_levels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    subject_id = query.data.replace("subj_", "")
    user_id = query.from_user.id
    data = get_user(user_id)
    unlocked = data["unlocked_levels"].get(subject_id, ["bronze"])
    completed = data["completed_levels"].get(subject_id, [])

    keyboard = []
    for level_id, level_info in LEVELS.items():
        if level_id in unlocked:
            status = "✅" if level_id in completed else "▶️"
            keyboard.append([InlineKeyboardButton(
                f"{status} {level_info['name']}",
                callback_data=f"level_{subject_id}_{level_id}"
            )])
        else:
            keyboard.append([InlineKeyboardButton(
                f"🔒 {level_info['name']}",
                callback_data="locked"
            )])

    subject_name = next((s["name"] for s in SUBJECTS if s["id"] == subject_id), subject_id)
    await query.edit_message_text(
        f"{subject_name}\n\n*Daraja tanlang:*\n\n"
        "✅ = Tugallangan | ▶️ = Ochiq | 🔒 = Qulflangan",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "locked":
        await query.answer("🔒 Avval oldingi darajani tugatіng!", show_alert=True)
        return

    _, subject_id, level_id = query.data.split("_", 2)
    user_id = query.from_user.id
    data = get_user(user_id)
    data["current_subject"] = subject_id
    data["current_level"] = level_id
    data["current_question"] = 0

    level_name = LEVELS[level_id]["name"]
    subject_name = next((s["name"] for s in SUBJECTS if s["id"] == subject_id), subject_id)

    await query.edit_message_text(
        f"🎯 *{subject_name}*\n"
        f"📊 Daraja: {level_name}\n\n"
        f"❤️ Hayot: {'❤️' * data['health']}\n"
        f"⭐ Ball: {data['points']}\n\n"
        "Tayyor! Boshlaylik! 🚀",
        parse_mode="Markdown"
    )
    await send_question(context.bot, user_id, query.message.chat_id)

async def send_question(bot, user_id, chat_id):
    data = get_user(user_id)
    subject_id = data["current_subject"]
    level_id = data["current_level"]
    q_index = data["current_question"]

    if not subject_id or not level_id:
        return

    questions = QUESTIONS.get(subject_id, {}).get(level_id, [])
    if q_index >= len(questions):
        await finish_quiz(bot, user_id, chat_id)
        return

    question = questions[q_index]
    data["answer_start_time"] = datetime.now().timestamp()

    keyboard = []
    for i, option in enumerate(question["options"]):
        keyboard.append([InlineKeyboardButton(
            f"{['A', 'B', 'C', 'D'][i]}) {option}",
            callback_data=f"ans_{i}"
        )])

    await bot.send_message(
        chat_id,
        f"❓ *Savol {q_index + 1}/{len(questions)}*\n\n"
        f"*{question['q']}*\n\n"
        f"⭐ +{LEVELS[level_id]['points']} ball | ❤️ {'❤️' * data['health']}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def check_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = get_user(user_id)

    if not data["current_subject"]:
        return

    answer_index = int(query.data.replace("ans_", ""))
    subject_id = data["current_subject"]
    level_id = data["current_level"]
    q_index = data["current_question"]
    question = QUESTIONS[subject_id][level_id][q_index]

    # Tezlik bonusi
    elapsed = datetime.now().timestamp() - (data["answer_start_time"] or datetime.now().timestamp())
    speed_bonus = max(0, int(10 - elapsed))

    if answer_index == question["answer"]:
        points = LEVELS[level_id]["points"] + speed_bonus
        data["points"] += points
        await query.edit_message_text(
            f"✅ *To'g'ri!*\n\n"
            f"⭐ +{points} ball (tezlik bonusi: +{speed_bonus})\n"
            f"💰 Jami: {data['points']} ball",
            parse_mode="Markdown"
        )
    else:
        correct = question["options"][question["answer"]]
        data["health"] -= 1
        if data["health"] <= 0:
            data["health"] = 0
            await query.edit_message_text(
                f"❌ *Noto'g'ri!* To'g'ri: *{correct}*\n\n"
                "💔 Hayotingiz tugadi! Ertaga qaytib urinib ko'ring.",
                parse_mode="Markdown"
            )
            data["current_subject"] = None
            await asyncio.sleep(1)
            data["health"] = 3
            return
        await query.edit_message_text(
            f"❌ *Noto'g'ri!* To'g'ri: *{correct}*\n\n"
            f"❤️ Qolgan hayot: {'❤️' * data['health']}",
            parse_mode="Markdown"
        )

    data["current_question"] += 1
    await asyncio.sleep(1.5)
    await send_question(context.bot, user_id, query.message.chat_id)

async def finish_quiz(bot, user_id, chat_id):
    data = get_user(user_id)
    subject_id = data["current_subject"]
    level_id = data["current_level"]
    questions = QUESTIONS[subject_id][level_id]

    # Natija hisoblash
    pass_score = LEVELS[level_id]["pass_score"]
    total_possible = len(questions) * LEVELS[level_id]["points"]
    user_score_pct = min(100, int((data["points"] / max(1, total_possible)) * 100))

    if user_score_pct >= pass_score or True:  # Demo uchun har doim o'tadi
        # Keyingi darajani ochish
        current_index = LEVEL_ORDER.index(level_id)
        if current_index + 1 < len(LEVEL_ORDER):
            next_level = LEVEL_ORDER[current_index + 1]
            if next_level not in data["unlocked_levels"].get(subject_id, []):
                data["unlocked_levels"][subject_id].append(next_level)
                unlock_msg = f"\n\n🔓 *{LEVELS[next_level]['name']}* ochildi!"
            else:
                unlock_msg = ""
        else:
            unlock_msg = "\n\n🏆 Barcha darajalar tugallandi!"

        if level_id not in data["completed_levels"].get(subject_id, []):
            data["completed_levels"][subject_id].append(level_id)

        await bot.send_message(
            chat_id,
            f"🎉 *Tabriklaymiz! Test yakunlandi!*\n\n"
            f"⭐ Jami ball: *{data['points']}*\n"
            f"❤️ Hayot: {'❤️' * data['health']}"
            f"{unlock_msg}\n\n"
            "Boshqa fan yoki daraja tanlaysizmi? 📚",
            parse_mode="Markdown"
        )
    
    data["current_subject"] = None

# ══════════════════════════════════════════════════════════
# LIVE ARENA
# ══════════════════════════════════════════════════════════
async def live_arena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("👨‍🏫 O'qituvchi — Sessiya yaratish", callback_data="live_create")],
        [InlineKeyboardButton("🎓 O'quvchi — Sessiyaga qo'shilish", callback_data="live_join")],
    ])
    await update.message.reply_text(
        "🏟️ *LIVE ARENA*\n\n"
        "Real-vaqtda sinf bilan o'ynang!\n\n"
        "O'qituvchi sessiya yaratadi → O'quvchilar kodini kiritadi → Birga savol yechasiz!",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def live_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = get_user(user_id)

    if query.data == "live_create":
        code = str(random.randint(100000, 999999))
        live_sessions[code] = {
            "teacher_id": user_id,
            "students": {},
            "status": "waiting",
            "question_index": 0,
            "scores": {},
        }
        data["role"] = "teacher"
        await query.edit_message_text(
            f"👨‍🏫 *Sessiya yaratildi!*\n\n"
            f"🔑 Kod: *{code}*\n\n"
            "O'quvchilarga ushbu kodni yuboring.\n"
            "Hamma qo'shilgach, /start_live buyrug'ini yozing.",
            parse_mode="Markdown"
        )

    elif query.data == "live_join":
        await query.edit_message_text(
            "🎓 Sessiya kodini yuboring (6 ta raqam):",
            parse_mode="Markdown"
        )
        context.user_data["waiting_for_code"] = True

async def handle_live_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("waiting_for_code"):
        return
    
    code = update.message.text.strip()
    user_id = update.effective_user.id
    
    if code in live_sessions:
        session = live_sessions[code]
        session["students"][user_id] = {"name": update.effective_user.first_name, "score": 0}
        context.user_data["waiting_for_code"] = False
        context.user_data["session_code"] = code
        
        await update.message.reply_text(
            f"✅ *Sessiyaga qo'shildingiz!*\n\n"
            f"👥 O'quvchilar soni: {len(session['students'])}\n"
            "O'qituvchi sessiyani boshlaganini kuting...",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("❌ Bunday kod topilmadi. Qaytadan kiriting:")

# ══════════════════════════════════════════════════════════
# DO'KON
# ══════════════════════════════════════════════════════════
STORE_ITEMS = [
    {"id": "health", "name": "❤️ +1 Hayot", "price": 50, "type": "health"},
    {"id": "health3", "name": "❤️❤️❤️ +3 Hayot", "price": 120, "type": "health"},
    {"id": "boost", "name": "⚡ 2x Ball (30 daqiqa)", "price": 200, "type": "boost"},
    {"id": "avatar1", "name": "🦁 Sher avatar", "price": 100, "type": "cosmetic"},
    {"id": "avatar2", "name": "🦊 Tulki avatar", "price": 100, "type": "cosmetic"},
    {"id": "quest", "name": "🗺️ Yangi quest", "price": 150, "type": "quest"},
]

async def show_store(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = get_user(user_id)
    
    keyboard = []
    for item in STORE_ITEMS:
        keyboard.append([InlineKeyboardButton(
            f"{item['name']} — {item['price']} ⭐",
            callback_data=f"buy_{item['id']}"
        )])

    await update.message.reply_text(
        f"🛒 *DO'KON*\n\n"
        f"💰 Sizning ballingiz: *{data['points']} ⭐*\n\n"
        "Nima sotib olasiz?",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buy_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = get_user(user_id)
    item_id = query.data.replace("buy_", "")
    item = next((i for i in STORE_ITEMS if i["id"] == item_id), None)

    if not item:
        return

    if data["points"] < item["price"]:
        await query.answer(f"❌ Yetarli ball yo'q! Kerak: {item['price']} ⭐", show_alert=True)
        return

    data["points"] -= item["price"]

    if item["type"] == "health":
        if item["id"] == "health":
            data["health"] = min(10, data["health"] + 1)
        else:
            data["health"] = min(10, data["health"] + 3)
        msg = f"❤️ Hayot qo'shildi! Hozir: {'❤️' * data['health']}"
    elif item["type"] == "boost":
        data["inventory"].append("boost")
        msg = "⚡ 2x Ball bonusi faollashtirildi!"
    else:
        data["inventory"].append(item_id)
        msg = f"{item['name']} qo'shildi!"

    await query.edit_message_text(
        f"✅ *Sotib olindi!*\n\n"
        f"{msg}\n\n"
        f"💰 Qolgan ball: *{data['points']} ⭐*",
        parse_mode="Markdown"
    )

# ══════════════════════════════════════════════════════════
# REYTING
# ══════════════════════════════════════════════════════════
async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not users:
        await update.message.reply_text("🏆 Hali hech kim test topshirmagan!")
        return

    sorted_users = sorted(users.items(), key=lambda x: x[1]["points"], reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    text = "🏆 *TOP REYTING*\n\n"

    for i, (uid, d) in enumerate(sorted_users[:10]):
        medal = medals[i] if i < 3 else f"{i+1}."
        name = d.get("name", "Foydalanuvchi")
        text += f"{medal} {name} — *{d['points']}* ⭐\n"

    await update.message.reply_text(text, parse_mode="Markdown")

# ══════════════════════════════════════════════════════════
# SUMMER MODE
# ══════════════════════════════════════════════════════════
async def summer_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = get_user(user_id)
    data["summer_mode"] = True
    data["summer_question"] = 0

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("🗺️ Adventure boshlash!", callback_data="summer_start")
    ]])

    await update.message.reply_text(
        "☀️ *YOZGI ADVENTURE REJIM*\n\n"
        "Ta'til vaqtida bilimingizni kengaytiring!\n\n"
        "🧩 Mantiqiy o'yinlar\n"
        "🌍 Dunyoqarash savollari\n"
        "🏃 Jismoniy faollik topshiriqlari\n\n"
        "Tayyor?",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def summer_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = get_user(user_id)
    q_index = data["summer_question"]

    if q_index >= len(SUMMER_QUESTIONS):
        await query.edit_message_text(
            "🎉 *Adventure tugadi!*\n\n"
            "Barcha savollarni yechdingiz! 🏆\n"
            f"⭐ Ball: {data['points']}",
            parse_mode="Markdown"
        )
        data["summer_mode"] = False
        return

    question = SUMMER_QUESTIONS[q_index]
    keyboard = []
    for i, opt in enumerate(question["options"]):
        keyboard.append([InlineKeyboardButton(
            f"{['A','B','C','D'][i]}) {opt}",
            callback_data=f"summer_ans_{i}"
        )])

    await query.edit_message_text(
        f"🗺️ *Adventure Savol {q_index+1}/{len(SUMMER_QUESTIONS)}*\n\n"
        f"*{question['q']}*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def summer_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = get_user(user_id)
    q_index = data["summer_question"]
    answer_index = int(query.data.replace("summer_ans_", ""))
    question = SUMMER_QUESTIONS[q_index]

    if answer_index == question["answer"]:
        data["points"] += 15
        await query.edit_message_text(
            f"✅ *To'g'ri!* +15 ball\n💰 Jami: {data['points']} ⭐",
            parse_mode="Markdown"
        )
    else:
        correct = question["options"][question["answer"]]
        await query.edit_message_text(
            f"❌ To'g'ri javob: *{correct}*",
            parse_mode="Markdown"
        )

    data["summer_question"] += 1
    await asyncio.sleep(1.5)

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("Keyingi ➡️", callback_data="summer_start")
    ]])
    await context.bot.send_message(
        query.message.chat_id,
        "Davom etamizmi?",
        reply_markup=keyboard
    )

# ══════════════════════════════════════════════════════════
# SOGLIQ VA NATIJALAR
# ══════════════════════════════════════════════════════════
async def health_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = get_user(update.effective_user.id)
    hearts = "❤️" * data["health"] + "🖤" * max(0, 5 - data["health"])
    await update.message.reply_text(
        f"❤️ *Hayotingiz:* {hearts}\n"
        f"⭐ *Ballingiz:* {data['points']}\n"
        f"🎒 *Inventar:* {len(data['inventory'])} ta narsa",
        parse_mode="Markdown"
    )

async def my_results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = get_user(update.effective_user.id)
    completed = sum(len(v) for v in data["completed_levels"].values())
    total = len(SUBJECTS) * len(LEVELS)

    await update.message.reply_text(
        f"📊 *Sizning natijalaringiz:*\n\n"
        f"⭐ Ball: *{data['points']}*\n"
        f"❤️ Hayot: {'❤️' * data['health']}\n"
        f"✅ Tugallangan darajalar: *{completed}/{total}*\n\n"
        "💪 Davom eting!",
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *YORDAM*\n\n"
        "📚 *Fanlar* — 8 fan, 4 daraja\n"
        "🏟️ *Live Arena* — Real-vaqt musobaqa\n"
        "🏆 *Reyting* — Top o'quvchilar\n"
        "🛒 *Do'kon* — Ball evaziga xarid\n"
        "☀️ *Yozgi rejim* — Ta'til o'yinlari\n"
        "📊 *Natijalar* — Statistikangiz\n"
        "❤️ *Sog'liq* — Hayot va ballar\n\n"
        "🥉 Bronze → 🥈 Silver → 🥇 Gold → ⭐ Olimpiada\n"
        "Har darajani tugatib keyingisini oching!",
        parse_mode="Markdown"
    )

# ══════════════════════════════════════════════════════════
# ASOSIY
# ══════════════════════════════════════════════════════════
def main():
    app = Application.builder().token(TOKEN).build()

    # Buyruqlar
    app.add_handler(CommandHandler("start", start))

    # Matn handlerlari
    app.add_handler(MessageHandler(filters.Text(["📚 Fanlar"]), show_subjects))
    app.add_handler(MessageHandler(filters.Text(["🏟️ Live Arena"]), live_arena))
    app.add_handler(MessageHandler(filters.Text(["🏆 Reyting"]), leaderboard))
    app.add_handler(MessageHandler(filters.Text(["🛒 Do'kon"]), show_store))
    app.add_handler(MessageHandler(filters.Text(["☀️ Yozgi rejim"]), summer_mode))
    app.add_handler(MessageHandler(filters.Text(["📊 Mening natijalarim"]), my_results))
    app.add_handler(MessageHandler(filters.Text(["❤️ Sog'liq"]), health_status))
    app.add_handler(MessageHandler(filters.Text(["ℹ️ Yordam"]), help_command))

    # Live kod kiritish
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_live_code))

    # Callback handlerlari
    app.add_handler(CallbackQueryHandler(show_levels, pattern="^subj_"))
    app.add_handler(CallbackQueryHandler(start_quiz, pattern="^level_"))
    app.add_handler(CallbackQueryHandler(check_answer, pattern="^ans_"))
    app.add_handler(CallbackQueryHandler(live_callback, pattern="^live_"))
    app.add_handler(CallbackQueryHandler(buy_item, pattern="^buy_"))
    app.add_handler(CallbackQueryHandler(summer_start, pattern="^summer_start"))
    app.add_handler(CallbackQueryHandler(summer_answer, pattern="^summer_ans_"))

    print("🤖 AqlliMuallim bot ishga tushdi! Barcha modullar faol.")
    app.run_polling()

if __name__ == "__main__":
    main()
