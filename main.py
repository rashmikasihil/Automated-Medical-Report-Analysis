import streamlit as st
import pytesseract
from PIL import Image, ImageEnhance
import re

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

st.set_page_config(page_title="රසායනාගාර වාර්තා විශ්ලේෂක", layout="wide")

# ==================== සම්පූර්ණ පරීක්ෂණ දත්ත ගබඩාව ====================
if 'LAB_TESTS' not in st.session_state:
    st.session_state.LAB_TESTS = {
        # ==================== 1. COMPLETE BLOOD COUNT (CBC) - රුධිර පරීක්ෂණ ====================
        "HEMOGLOBIN": {
            "patterns": ["HEMOGLOBIN", "HAEMOGLOBIN", "HB", "Hb", "HGB"],
            "unit": "g/dL", "min": 12.0, "max": 15.0,
            "full_name": "Hemoglobin (හිමොග්ලොබින්)",
            "si": "රතු රුධිර සෛල තුළ ඔක්සිජන් ගෙන යන ප්‍රෝටීනය. අඩුනම් රක්තහීනතාව.",
            "ta": "சிவப்பு இரத்த அணுக்களில் ஆக்ஸிஜனை எடுத்துச் செல்லும் புரதம். குறைவு இரத்த சோகை.",
            "en": "Protein that carries oxygen in red blood cells. Low = Anemia."
        },
        "RBC": {
            "patterns": ["RBC", "RED BLOOD CELL", "RED BLOOD CELLS", "RBC COUNT", "ERYTHROCYTES"],
            "unit": "millions/cu mm", "min": 3.8, "max": 4.8,
            "full_name": "RBC - Red Blood Cells (රතු රුධිරාණු)",
            "si": "රතු රුධිර සෛල ගණන. ඔක්සිජන් රැගෙන යයි.",
            "ta": "சிவப்பு இரத்த அணுக்களின் எண்ணிக்கை. ஆக்ஸிஜனைக் கொண்டு செல்கிறது.",
            "en": "Number of red blood cells. Carries oxygen."
        },
        "WBC": {
            "patterns": ["WBC", "WHITE BLOOD CELL", "WHITE BLOOD CELLS", "TOTAL COUNT", "TC", "TOTAL WBC COUNT", "LEUKOCYTES"],
            "unit": "Thous/cu mm", "min": 4.0, "max": 10.0,
            "full_name": "WBC - White Blood Cells (සුදු රුධිරාණු)",
            "si": "සුදු රුධිර සෛල. ආසාදන වලට එරෙහිව සටන් කරයි. වැඩිනම් ආසාදනයක්.",
            "ta": "வெள்ளை இரத்த அணுக்கள். தொற்றுகளை எதிர்க்கும். அதிகம் = தொற்று.",
            "en": "White blood cells. Fight infections. High = Infection."
        },
        "PLATELETS": {
            "patterns": ["PLATELET", "PLATELETS", "PLT", "PLATELET COUNT", "THROMBOCYTES"],
            "unit": "Thous/cu mm", "min": 150, "max": 450,
            "full_name": "Platelets (පට්ටිකා)",
            "si": "රුධිරය කැටි ගැසීමට උදව් කරයි. ඩෙංගු රෝගයේදී වැදගත්. අඩුනම් ලේ ගැලීමේ අවදානම.",
            "ta": "இரத்தம் உறைய உதவுகிறது. டெங்குவில் முக்கியம். குறைவு = இரத்தப்போக்கு.",
            "en": "Help blood clot. Important in dengue. Low = Bleeding risk."
        },
        "PCV": {
            "patterns": ["PCV", "HEMATOCRIT", "PACKED CELL VOLUME", "HCT"],
            "unit": "%", "min": 36, "max": 46,
            "full_name": "PCV - Packed Cell Volume / Hematocrit (පැක් කරපු සෛල පරිමාව)",
            "si": "රුධිරයේ රතු සෛල ප්‍රතිශතය. අඩුනම් රක්තහීනතාව.",
            "ta": "இரத்தத்தில் சிவப்பு அணுக்களின் சதவீதம். குறைவு = இரத்த சோகை.",
            "en": "Percentage of red cells in blood. Low = Anemia."
        },
        "MCV": {
            "patterns": ["MCV", "MEAN CORPUSCULAR VOLUME"],
            "unit": "fL", "min": 83, "max": 101,
            "full_name": "MCV - Mean Corpuscular Volume (සාමාන්‍ය සෛල පරිමාව)",
            "si": "රතු රුධිර සෛලයක සාමාන්‍ය ප්‍රමාණය. විශාලනම් B12 ඌනතාවය.",
            "ta": "சிவப்பு அணுவின் சராசரி அளவு. பெரியது = B12 குறைபாடு.",
            "en": "Average size of red blood cell. Large = B12 deficiency."
        },
        "MCH": {
            "patterns": ["MCH", "MEAN CORPUSCULAR HEMOGLOBIN"],
            "unit": "pg", "min": 27, "max": 32,
            "full_name": "MCH - Mean Corpuscular Hemoglobin (සාමාන්‍ය සෛල හිමොග්ලොබින්)",
            "si": "එක් රතු සෛලයක ඇති හිමොග්ලොබින් ප්‍රමාණය.",
            "ta": "ஒரு சிவப்பு அணுவில் உள்ள ஹீமோகுளோபின் அளவு.",
            "en": "Amount of hemoglobin in one red cell."
        },
        "MCHC": {
            "patterns": ["MCHC", "MEAN CORPUSCULAR HEMOGLOBIN CONCENTRATION"],
            "unit": "g/dL", "min": 31.5, "max": 34.5,
            "full_name": "MCHC - Mean Corpuscular Hb Concentration (සාමාන්‍ය සෛල හිමොග්ලොබින් සාන්ද්‍රණය)",
            "si": "රතු සෛලවල හිමොග්ලොබින් සාන්ද්‍රණය.",
            "ta": "சிவப்பு அணுக்களில் ஹீமோகுளோபின் செறிவு.",
            "en": "Concentration of hemoglobin in red cells."
        },
        "RDW": {
            "patterns": ["RDW", "RED CELL DISTRIBUTION WIDTH"],
            "unit": "%", "min": 11.5, "max": 14.5,
            "full_name": "RDW - Red Cell Distribution Width (රතු සෛල ව්‍යාප්තිය)",
            "si": "රතු රුධිර සෛලවල ප්‍රමාණයේ විචලනය. වැඩිනම් විවිධ රක්තහීනතා.",
            "ta": "சிவப்பு அணுக்களின் அளவு மாறுபாடு.",
            "en": "Variation in red blood cell size. High = Different anemias."
        },
        "MPV": {
            "patterns": ["MPV", "MEAN PLATELET VOLUME"],
            "unit": "fL", "min": 7.5, "max": 11.5,
            "full_name": "MPV - Mean Platelet Volume (සාමාන්‍ය පට්ටිකා පරිමාව)",
            "si": "පට්ටිකා වල සාමාන්‍ය ප්‍රමාණය.",
            "ta": "பிளேட்லெட்டுகளின் சராசரி அளவு.",
            "en": "Average size of platelets."
        },
        
        # ==================== 2. DIFFERENTIAL COUNT (DC) - අවකලන ගණන ====================
        "NEUTROPHILS": {
            "patterns": ["NEUTROPHIL", "NEUTROPHILS", "NEUTRO"],
            "unit": "%", "min": 40, "max": 75,
            "full_name": "Neutrophils (නියුට්රොෆිල්)",
            "si": "බැක්ටීරියා ආසාදන වලට එරෙහිව සටන් කරන සෛල. වැඩිනම් බැක්ටීරියා ආසාදනයක්.",
            "ta": "பாக்டீரியா தொற்றுகளை எதிர்க்கும் செல்கள். அதிகம் = பாக்டீரியா தொற்று.",
            "en": "Fight bacterial infections. High = Bacterial infection."
        },
        "LYMPHOCYTES": {
            "patterns": ["LYMPHOCYTE", "LYMPHOCYTES", "LYMPHO"],
            "unit": "%", "min": 20, "max": 40,
            "full_name": "Lymphocytes (ලිම්ෆොසයිට්)",
            "si": "වෛරස් ආසාදන වලට එරෙහිව සටන් කරන සෛල. වැඩිනම් වෛරස් ආසාදනයක්.",
            "ta": "வைரஸ் தொற்றுகளை எதிர்க்கும் செல்கள். அதிகம் = வைரஸ் தொற்று.",
            "en": "Fight viral infections. High = Viral infection."
        },
        "MONOCYTES": {
            "patterns": ["MONOCYTE", "MONOCYTES", "MONO"],
            "unit": "%", "min": 2, "max": 10,
            "full_name": "Monocytes (මොනොසයිට්)",
            "si": "දිගුකාලීන ආසාදන සහ දැවිල්ල වලදී වැඩි වේ.",
            "ta": "நீண்டகால தொற்றுகள் மற்றும் வீக்கத்தில் அதிகரிக்கும்.",
            "en": "Increase in long-term infections and inflammation."
        },
        "EOSINOPHILS": {
            "patterns": ["EOSINOPHIL", "EOSINOPHILS", "EOSINO"],
            "unit": "%", "min": 1, "max": 6,
            "full_name": "Eosinophils (ඉයොසිනොෆිල්)",
            "si": "අසාත්මිකතා (Allergy) සහ පණු ආසාදන වලදී වැඩි වේ.",
            "ta": "ஒவ்வாமை மற்றும் புழு தொற்றுகளில் அதிகரிக்கும்.",
            "en": "Increase in allergies and worm infections."
        },
        "BASOPHILS": {
            "patterns": ["BASOPHIL", "BASOPHILS", "BASO"],
            "unit": "%", "min": 0, "max": 2,
            "full_name": "Basophils (බෙසොෆිල්)",
            "si": "දරුණු අසාත්මිකතා ප්‍රතික්‍රියා සහ දැවිල්ල වලදී වැඩි වේ.",
            "ta": "கடுமையான ஒவ்வாமை எதிர்வினைகள் மற்றும் வீக்கத்தில் அதிகரிக்கும்.",
            "en": "Increase in severe allergic reactions and inflammation."
        },
        
        # ==================== 3. DIABETES / SUGAR TESTS - දියවැඩියා / සීනි පරීක්ෂණ ====================
        "FASTING BLOOD SUGAR": {
            "patterns": ["FASTING", "FBS", "FASTING BLOOD SUGAR", "FASTING GLUCOSE"],
            "unit": "mg/dL", "min": 70, "max": 100,
            "full_name": "Fasting Blood Sugar (නිරාහාර රුධිර සීනි)",
            "si": "පැය 8-10 ක් නිරාහාරව සිටීමෙන් පසු සීනි මට්ටම. 100ට වැඩිනම් දියවැඩියා අවදානම.",
            "ta": "8-10 மணி நேரம் உண்ணாவிரதத்திற்குப் பின் சர்க்கரை. 100க்கு மேல் நீரிழிவு ஆபத்து.",
            "en": "Sugar after 8-10 hours fasting. Above 100 = Diabetes risk."
        },
        "POSTPRANDIAL BLOOD SUGAR": {
            "patterns": ["POSTPRANDIAL", "PPBS", "POST MEAL", "POST MEAL SUGAR", "PP SUGAR"],
            "unit": "mg/dL", "min": 70, "max": 140,
            "full_name": "Postprandial Blood Sugar (ආහාරයෙන් පසු සීනි)",
            "si": "කෑමෙන් පැය 2 කට පසු සීනි මට්ටම. 140ට වැඩිනම් දියවැඩියා අවදානම.",
            "ta": "உணவுக்குப் பின் 2 மணி நேரத்தில் சர்க்கரை. 140க்கு மேல் நீரிழிவு ஆபத்து.",
            "en": "Sugar 2 hours after meal. Above 140 = Diabetes risk."
        },
        "RANDOM BLOOD SUGAR": {
            "patterns": ["RANDOM", "RBS", "RANDOM BLOOD SUGAR", "RANDOM GLUCOSE"],
            "unit": "mg/dL", "min": 70, "max": 140,
            "full_name": "Random Blood Sugar (ඕනෑම වේලාවක සීනි)",
            "si": "ඕනෑම වේලාවක රුධිර සීනි මට්ටම. 200ට වැඩිනම් දියවැඩියාව.",
            "ta": "எந்த நேரத்திலும் இரத்த சர்க்கரை. 200க்கு மேல் நீரிழிவு.",
            "en": "Blood sugar at any time. Above 200 = Diabetes."
        },
        "HbA1c": {
            "patterns": ["HBA1C", "HB A1C", "GLYCATED HEMOGLOBIN", "A1C", "HEMOGLOBIN A1C"],
            "unit": "%", "min": 4.0, "max": 5.7,
            "full_name": "HbA1c - Glycated Hemoglobin (ග්ලයිකේටඩ් හීමොග්ලොබින්)",
            "si": "පසුගිය මාස 2-3 තුළ සාමාන්‍ය සීනි මට්ටම. 5.7ට වැඩිනම් දියවැඩියා අවදානම.",
            "ta": "கடந்த 2-3 மாதங்களில் சராசரி சர்க்கரை. 5.7க்கு மேல் நீரிழிவு ஆபத்து.",
            "en": "Average sugar over past 2-3 months. Above 5.7 = Diabetes risk."
        },
        "INSULIN": {
            "patterns": ["INSULIN", "FASTING INSULIN"],
            "unit": "µIU/mL", "min": 2.6, "max": 24.9,
            "full_name": "Insulin (ඉන්සියුලින්)",
            "si": "රුධිරයේ ඉන්සියුලින් හෝමෝන මට්ටම. දියවැඩියාව හඳුනාගැනීමට.",
            "ta": "இரத்தத்தில் இன்சுலின் அளவு. நீரிழிவு கண்டறிதல்.",
            "en": "Insulin level in blood. Diabetes diagnosis."
        },
        
        # ==================== 4. LIPID PROFILE - කොලෙස්ටරෝල් පරීක්ෂණ ====================
        "TOTAL CHOLESTEROL": {
            "patterns": ["TOTAL CHOLESTEROL", "CHOLESTEROL", "SERUM CHOLESTEROL", "CHOL"],
            "unit": "mg/dL", "min": 125, "max": 200,
            "full_name": "Total Cholesterol (සම්පූර්ණ කොලෙස්ටරෝල්)",
            "si": "රුධිරයේ ඇති සම්පූර්ණ මේදය. 200ට වැඩිනම් හෘද රෝග අවදානම.",
            "ta": "இரத்தத்தில் உள்ள மொத்த கொழுப்பு. 200க்கு மேல் இதய நோய் ஆபத்து.",
            "en": "Total blood fat. Above 200 = Heart disease risk."
        },
        "HDL CHOLESTEROL": {
            "patterns": ["HDL", "HDL CHOLESTEROL", "HIGH DENSITY LIPOPROTEIN", "HDL-C"],
            "unit": "mg/dL", "min": 40, "max": 60,
            "full_name": "HDL Cholesterol - Good Cholesterol (හොඳ කොලෙස්ටරෝල්)",
            "si": "හොඳ කොලෙස්ටරෝල්. හෘද රෝග වලින් ආරක්ෂා කරයි. වැඩි වීම හොඳයි.",
            "ta": "நல்ல கொழுப்பு. இதய நோயிலிருந்து பாதுகாக்கிறது. அதிகமாக இருப்பது நல்லது.",
            "en": "Good cholesterol. Protects heart. Higher is better."
        },
        "LDL CHOLESTEROL": {
            "patterns": ["LDL", "LDL CHOLESTEROL", "LOW DENSITY LIPOPROTEIN", "LDL-C"],
            "unit": "mg/dL", "min": 0, "max": 100,
            "full_name": "LDL Cholesterol - Bad Cholesterol (නරක කොලෙස්ටරෝල්)",
            "si": "නරක කොලෙස්ටරෝල්. රුධිර නාල වල තැන්පත් වී හෘද රෝග ඇති කරයි. අඩු වීම හොඳයි.",
            "ta": "கெட்ட கொழுப்பு. இரத்த நாளங்களில் படிந்து இதய நோயை ஏற்படுத்துகிறது. குறைவது நல்லது.",
            "en": "Bad cholesterol. Clogs arteries. Lower is better."
        },
        "VLDL CHOLESTEROL": {
            "patterns": ["VLDL", "VERY LOW DENSITY LIPOPROTEIN"],
            "unit": "mg/dL", "min": 5, "max": 40,
            "full_name": "VLDL Cholesterol (VLDL කොලෙස්ටරෝල්)",
            "si": "රුධිරයේ ට්‍රයිග්ලිසරයිඩ් රැගෙන යන කොලෙස්ටරෝල් වර්ගයක්.",
            "ta": "ட்ரைகிளிசரைடுகளை எடுத்துச் செல்லும் கொழுப்பு.",
            "en": "Carries triglycerides in blood."
        },
        "TRIGLYCERIDES": {
            "patterns": ["TRIGLYCERIDES", "TRIGLYCERIDE", "TG"],
            "unit": "mg/dL", "min": 0, "max": 150,
            "full_name": "Triglycerides (ට්‍රයිග්ලිසරයිඩ්)",
            "si": "ශරීරයේ ගබඩා වන මේද වර්ගයක්. වැඩිනම් හෘද රෝග හා දියවැඩියා අවදානම.",
            "ta": "உடலில் சேமிக்கப்படும் கொழுப்பு. அதிகம் = இதய நோய் மற்றும் நீரிழிவு.",
            "en": "Stored body fat. High = Heart disease & diabetes risk."
        },
        "CHOLESTEROL HDL RATIO": {
            "patterns": ["CHOL/HDL", "CHOLESTEROL/HDL RATIO", "TOTAL/HDL"],
            "unit": "ratio", "min": 0, "max": 5,
            "full_name": "Cholesterol/HDL Ratio (කොලෙස්ටරෝල්/HDL අනුපාතය)",
            "si": "සම්පූර්ණ කොලෙස්ටරෝල් සහ HDL අතර අනුපාතය. 5 ට වැඩිනම් හෘද රෝග අවදානම.",
            "ta": "மொத்த கொழுப்புக்கும் HDL க்கும் இடையிலான விகிதம்.",
            "en": "Ratio between total cholesterol and HDL. Above 5 = Heart disease risk."
        },
        
        # ==================== 5. KIDNEY FUNCTION TESTS (RFT) - වකුගඩු පරීක්ෂණ ====================
        "CREATININE": {
            "patterns": ["CREATININE", "CREAT", "SERUM CREATININE"],
            "unit": "mg/dL", "min": 0.5, "max": 1.1,
            "full_name": "Creatinine (ක්‍රියටිනින්)",
            "si": "වකුගඩු ක්‍රියාකාරිත්වය පෙන්වයි. 1.1ට වැඩිනම් වකුගඩු හානියක් විය හැක.",
            "ta": "சிறுநீரக செயல்பாட்டைக் காட்டுகிறது. 1.1க்கு மேல் சிறுநீரக பாதிப்பு.",
            "en": "Shows kidney function. Above 1.1 = Kidney damage risk."
        },
        "UREA": {
            "patterns": ["UREA", "BLOOD UREA", "BUN", "BLOOD UREA NITROGEN"],
            "unit": "mg/dL", "min": 7, "max": 20,
            "full_name": "Urea / BUN (යූරියා)",
            "si": "වකුගඩු ක්‍රියාකාරිත්වය පෙන්වයි. වැඩිනම් වකුගඩු ගැටලුවක් හෝ විජලනය.",
            "ta": "சிறுநீரக செயல்பாட்டைக் காட்டுகிறது. அதிகம் = சிறுநீரக பிரச்சனை.",
            "en": "Shows kidney function. High = Kidney problem or dehydration."
        },
        "URIC ACID": {
            "patterns": ["URIC ACID", "URATE"],
            "unit": "mg/dL", "min": 2.4, "max": 6.0,
            "full_name": "Uric Acid (යූරික් අම්ලය)",
            "si": "වැඩිනම් සන්ධි වේදනාව (ගවුට් රෝගය) සහ වකුගඩු ගල් ඇති විය හැක.",
            "ta": "அதிகமாக இருந்தால் மூட்டு வலி (கௌட்) மற்றும் சிறுநீரக கற்கள்.",
            "en": "High levels cause joint pain (Gout) and kidney stones."
        },
        "SODIUM": {
            "patterns": ["SODIUM", "NA", "SERUM SODIUM"],
            "unit": "mmol/L", "min": 135, "max": 145,
            "full_name": "Sodium (සෝඩියම්)",
            "si": "ශරීරයේ ජල සමතුලිතතාවය සහ ස්නායු ක්‍රියාකාරිත්වය සඳහා වැදගත්.",
            "ta": "உடலில் நீர் சமநிலை மற்றும் நரம்பு செயல்பாட்டிற்கு முக்கியம்.",
            "en": "Important for fluid balance and nerve function."
        },
        "POTASSIUM": {
            "patterns": ["POTASSIUM", "K", "SERUM POTASSIUM"],
            "unit": "mmol/L", "min": 3.5, "max": 5.1,
            "full_name": "Potassium (පොටෑසියම්)",
            "si": "හෘද ක්‍රියාකාරිත්වය, මාංශ පේශි හැකිලීම සහ ස්නායු ක්‍රියාකාරිත්වය සඳහා වැදගත්.",
            "ta": "இதய செயல்பாடு, தசை சுருக்கம் மற்றும் நரம்பு செயல்பாட்டிற்கு முக்கியம்.",
            "en": "Important for heart function, muscle contraction, and nerve function."
        },
        "CHLORIDE": {
            "patterns": ["CHLORIDE", "CL", "SERUM CHLORIDE"],
            "unit": "mmol/L", "min": 98, "max": 107,
            "full_name": "Chloride (ක්ලෝරයිඩ්)",
            "si": "ශරීරයේ අම්ල-ක්ෂාර සමතුලිතතාවය සහ ජල ප්‍රමාණය පවත්වා ගැනීමට උදව් කරයි.",
            "ta": "உடலில் அமில-கார சமநிலை மற்றும் நீர் அளவை பராமரிக்க உதவுகிறது.",
            "en": "Helps maintain acid-base balance and fluid levels."
        },
        "CALCIUM": {
            "patterns": ["CALCIUM", "CA", "SERUM CALCIUM"],
            "unit": "mg/dL", "min": 8.5, "max": 10.2,
            "full_name": "Calcium (කැල්සියම්)",
            "si": "අස්ථි සෞඛ්‍යය, මාංශ පේශි හැකිලීම, ස්නායු සම්ප්‍රේෂණය සඳහා වැදගත්.",
            "ta": "எலும்பு ஆரோக்கியம், தசை சுருக்கம், நரம்பு கடத்தலுக்கு முக்கியம்.",
            "en": "Important for bone health, muscle contraction, nerve transmission."
        },
        "PHOSPHORUS": {
            "patterns": ["PHOSPHORUS", "PHOSPHATE", "P", "SERUM PHOSPHORUS"],
            "unit": "mg/dL", "min": 2.5, "max": 4.5,
            "full_name": "Phosphorus (පොස්පරස්)",
            "si": "අස්ථි සෞඛ්‍යය, ශක්ති නිෂ්පාදනය සහ සෛල පටල සෑදීම සඳහා වැදගත්.",
            "ta": "எலும்பு ஆரோக்கியம், ஆற்றல் உற்பத்தி, செல் சவ்வு உருவாக்கம்.",
            "en": "Important for bone health, energy production, cell membranes."
        },
        
        # ==================== 6. LIVER FUNCTION TESTS (LFT) - අක්මා පරීක්ෂණ ====================
        "SGOT/AST": {
            "patterns": ["SGOT", "AST", "ASPARTATE AMINOTRANSFERASE", "GOT"],
            "unit": "U/L", "min": 9, "max": 48,
            "full_name": "SGOT/AST - Liver Enzyme (අක්මා එන්සයිමය)",
            "si": "අක්මාවේ සෞඛ්‍යය පෙන්වන එන්සයිමයක්. වැඩිනම් අක්මාවට හානියක්.",
            "ta": "கல்லீரல் ஆரோக்கியத்தைக் காட்டும் நொதி. அதிகம் = கல்லீரல் பாதிப்பு.",
            "en": "Liver health enzyme. High = Liver damage."
        },
        "SGPT/ALT": {
            "patterns": ["SGPT", "ALT", "ALANINE AMINOTRANSFERASE", "GPT"],
            "unit": "U/L", "min": 10, "max": 40,
            "full_name": "SGPT/ALT - Liver Enzyme (අක්මා එන්සයිමය)",
            "si": "අක්මාවේ සෞඛ්‍යය පෙන්වන එන්සයිමයක්. වැඩිනම් අක්මාවට හානියක්.",
            "ta": "கல்லீரல் ஆரோக்கியத்தைக் காட்டும் நொதி. அதிகம் = கல்லீரல் பாதிப்பு.",
            "en": "Liver health enzyme. High = Liver damage."
        },
        "ALP": {
            "patterns": ["ALP", "ALKALINE PHOSPHATASE", "ALK PHOS"],
            "unit": "U/L", "min": 40, "max": 480,
            "full_name": "ALP - Alkaline Phosphatase (ක්ෂාරීය පොස්පේටේස්)",
            "si": "අක්මාවේ සහ අස්ථි වල සෞඛ්‍යය පෙන්වයි. වැඩිනම් අක්මා රෝග හෝ අස්ථි රෝග.",
            "ta": "கல்லீரல் மற்றும் எலும்பு ஆரோக்கியத்தைக் காட்டுகிறது.",
            "en": "Shows liver and bone health. High = Liver or bone disease."
        },
        "GGT": {
            "patterns": ["GGT", "GAMMA GT", "GAMMA GLUTAMYL TRANSFERASE"],
            "unit": "U/L", "min": 9, "max": 48,
            "full_name": "GGT - Gamma Glutamyl Transferase (ගැමා ග්ලූටමයිල් ට්‍රාන්ස්ෆරේස්)",
            "si": "අක්මාවේ සහ පිත්තාශයේ රෝග හඳුනාගැනීමට. මත්පැන් පානය කිරීමේදී වැඩි වේ.",
            "ta": "கல்லீரல் மற்றும் பித்தப்பை நோய்களைக் கண்டறிதல்.",
            "en": "Detects liver and bile duct disease. Increases with alcohol use."
        },
        "TOTAL BILIRUBIN": {
            "patterns": ["TOTAL BILIRUBIN", "BILIRUBIN TOTAL", "TBIL"],
            "unit": "mg/dL", "min": 0.3, "max": 1.2,
            "full_name": "Total Bilirubin (සම්පූර්ණ බිලිරුබින්)",
            "si": "රතු රුධිර සෛල බිඳ වැටීමේ අතුරු නිෂ්පාදනයක්. වැඩිනම් සෙංගමාලය.",
            "ta": "சிவப்பு அணுக்கள் உடைப்பின் துணை பொருள். அதிகம் = மஞ்சள் காமாலை.",
            "en": "Breakdown product of red blood cells. High = Jaundice."
        },
        "DIRECT BILIRUBIN": {
            "patterns": ["DIRECT BILIRUBIN", "CONJUGATED BILIRUBIN", "DBIL"],
            "unit": "mg/dL", "min": 0, "max": 0.3,
            "full_name": "Direct Bilirubin (සෘජු බිලිරුබින්)",
            "si": "අක්මාව මගින් සකස් කරන ලද බිලිරුබින්. වැඩිනම් අක්මාව හෝ පිත්තාශයේ ගැටලුව.",
            "ta": "கல்லீரலால் செயலாக்கப்பட்ட பிலிரூபின்.",
            "en": "Bilirubin processed by liver. High = Liver or bile duct problem."
        },
        "INDIRECT BILIRUBIN": {
            "patterns": ["INDIRECT BILIRUBIN", "UNCONJUGATED BILIRUBIN", "IBIL"],
            "unit": "mg/dL", "min": 0.2, "max": 0.8,
            "full_name": "Indirect Bilirubin (අසෘජු බිලිරුබින්)",
            "si": "රතු රුධිර සෛල බිඳ වැටීමෙන් සෑදෙන බිලිරුබින්. වැඩිනම් රක්තහීනතාව.",
            "ta": "சிவப்பு அணுக்கள் உடைப்பிலிருந்து உருவாகும் பிலிரூபின்.",
            "en": "Bilirubin from red blood cell breakdown. High = Anemia."
        },
        "TOTAL PROTEIN": {
            "patterns": ["TOTAL PROTEIN", "TP", "SERUM TOTAL PROTEIN"],
            "unit": "g/dL", "min": 6.0, "max": 8.3,
            "full_name": "Total Protein (සම්පූර්ණ ප්‍රෝටීන)",
            "si": "රුධිරයේ ඇති සම්පූර්ණ ප්‍රෝටීන ප්‍රමාණය. අක්මාව, වකුගඩු, පෝෂණ තත්ත්වය පෙන්වයි.",
            "ta": "இரத்தத்தில் உள்ள மொத்த புரத அளவு.",
            "en": "Total protein in blood. Shows liver, kidney, nutritional status."
        },
        "ALBUMIN": {
            "patterns": ["ALBUMIN", "ALB"],
            "unit": "g/dL", "min": 3.5, "max": 5.0,
            "full_name": "Albumin (ඇල්බියුමින්)",
            "si": "රුධිරයේ ඇති ප්‍රධාන ප්‍රෝටීනය. අඩුනම් අක්මා රෝග හෝ පෝෂණ ඌනතාවය.",
            "ta": "இரத்தத்தில் உள்ள முக்கிய புரதம்.",
            "en": "Main protein in blood. Low = Liver disease or malnutrition."
        },
        "GLOBULIN": {
            "patterns": ["GLOBULIN", "GLOB"],
            "unit": "g/dL", "min": 2.0, "max": 3.5,
            "full_name": "Globulin (ග්ලොබියුලින්)",
            "si": "ප්‍රතිශක්තිකරණ පද්ධතියේ කොටසක්. වැඩිනම් ආසාදන හෝ දැවිල්ල.",
            "ta": "நோயெதிர்ப்பு மண்டலத்தின் ஒரு பகுதி.",
            "en": "Part of immune system. High = Infection or inflammation."
        },
        "A/G RATIO": {
            "patterns": ["A/G RATIO", "ALBUMIN/GLOBULIN RATIO"],
            "unit": "ratio", "min": 1.0, "max": 2.5,
            "full_name": "Albumin/Globulin Ratio (ඇල්බියුමින්/ග්ලොබියුලින් අනුපාතය)",
            "si": "ඇල්බියුමින් සහ ග්ලොබියුලින් අතර අනුපාතය. අඩුනම් අක්මා රෝග හෝ ප්‍රතිශක්ති ගැටලු.",
            "ta": "அல்புமின் மற்றும் குளோபுலின் விகிதம்.",
            "en": "Ratio between albumin and globulin. Low = Liver disease or immune issues."
        },
        
        # ==================== 7. THYROID TESTS - තයිරොයිඩ් පරීක්ෂණ ====================
        "TSH": {
            "patterns": ["TSH", "THYROID STIMULATING HORMONE", "THYROTROPIN"],
            "unit": "mIU/L", "min": 0.4, "max": 4.0,
            "full_name": "TSH - Thyroid Stimulating Hormone (තයිරොයිඩ් උත්තේජක හෝමෝනය)",
            "si": "තයිරොයිඩ් ග්‍රන්ථියේ ක්‍රියාකාරිත්වය. වැඩිනම් තයිරොයිඩ් අඩුයි (හයිපෝතයිරොයිඩ්). අඩුනම් තයිරොයිඩ් වැඩියි (හයිපර්තයිරොයිඩ්).",
            "ta": "தைராய்டு செயல்பாடு. அதிகம் = தைராய்டு குறைவு. குறைவு = தைராய்டு அதிகம்.",
            "en": "Thyroid function. High = Underactive thyroid. Low = Overactive thyroid."
        },
        "T3": {
            "patterns": ["T3", "TRIIODOTHYRONINE", "FREE T3", "FT3"],
            "unit": "ng/dL", "min": 80, "max": 200,
            "full_name": "T3 - Triiodothyronine (ට්‍රයිඅයඩොතයිරොනීන්)",
            "si": "තයිරොයිඩ් හෝමෝනයක්. අඩුනම් තයිරොයිඩ් අඩු ක්‍රියාකාරීත්වය.",
            "ta": "தைராய்டு ஹார்மோன். குறைவு = தைராய்டு குறைவு.",
            "en": "Thyroid hormone. Low = Underactive thyroid."
        },
        "FREE T3": {
            "patterns": ["FREE T3", "FT3", "FREE TRIIODOTHYRONINE"],
            "unit": "pg/mL", "min": 2.3, "max": 4.2,
            "full_name": "Free T3 (නිදහස් T3)",
            "si": "ක්‍රියාකාරී තයිරොයිඩ් හෝමෝනය. ශරීරයේ පරිවෘත්තීය නියාමනය කරයි.",
            "ta": "செயலில் உள்ள தைராய்டு ஹார்மோன்.",
            "en": "Active thyroid hormone. Regulates metabolism."
        },
        "T4": {
            "patterns": ["T4", "THYROXINE", "FREE T4", "FT4"],
            "unit": "μg/dL", "min": 5, "max": 12,
            "full_name": "T4 - Thyroxine (තයිරොක්සීන්)",
            "si": "තයිරොයිඩ් හෝමෝනයක්. අඩුනම් තයිරොයිඩ් අඩු ක්‍රියාකාරීත්වය.",
            "ta": "தைராய்டு ஹார்மோன். குறைவு = தைராய்டு குறைவு.",
            "en": "Thyroid hormone. Low = Underactive thyroid."
        },
        "FREE T4": {
            "patterns": ["FREE T4", "FT4", "FREE THYROXINE"],
            "unit": "ng/dL", "min": 0.8, "max": 1.8,
            "full_name": "Free T4 (නිදහස් T4)",
            "si": "නිදහස් තයිරොයිඩ් හෝමෝනය. තයිරොයිඩ් ක්‍රියාකාරිත්වය පිළිබඳ නිවැරදි දර්ශකයක්.",
            "ta": "இலவச தைராய்டு ஹார்மோன்.",
            "en": "Free thyroid hormone. Accurate indicator of thyroid function."
        },
        
        # ==================== 8. INFLAMMATORY MARKERS - දැවිල්ල සලකුණු ====================
        "ESR": {
            "patterns": ["ESR", "ERYTHROCYTE SEDIMENTATION RATE", "SED RATE"],
            "unit": "mm/hr", "min": 0, "max": 20,
            "full_name": "ESR - Erythrocyte Sedimentation Rate (රතු සෛල අවසාදිත වේගය)",
            "si": "ශරීරයේ දැවිල්ල පෙන්වන පරීක්ෂණයක්. වැඩිනම් ආසාදනයක් හෝ දැවිල්ලක්.",
            "ta": "உடலில் வீக்கத்தைக் காட்டும் சோதனை. அதிகம் = தொற்று அல்லது வீக்கம்.",
            "en": "Shows inflammation in the body. High = Infection or inflammation."
        },
        "CRP": {
            "patterns": ["CRP", "C REACTIVE PROTEIN", "C-REACTIVE PROTEIN"],
            "unit": "mg/L", "min": 0, "max": 5,
            "full_name": "CRP - C-Reactive Protein (C-ප්‍රතික්‍රියාශීලී ප්‍රෝටීනය)",
            "si": "ශරීරයේ උග්ර දැවිල්ල පෙන්වයි. ආසාදන, තුවාල, හෘද රෝග වලදී වැඩි වේ.",
            "ta": "உடலில் கடுமையான வீக்கத்தைக் காட்டுகிறது.",
            "en": "Shows acute inflammation. Increases in infection, injury, heart disease."
        },
        "HS-CRP": {
            "patterns": ["HS-CRP", "HIGH SENSITIVITY CRP", "HSCRP"],
            "unit": "mg/L", "min": 0, "max": 1,
            "full_name": "hs-CRP - High Sensitivity CRP (අධි සංවේදී CRP)",
            "si": "හෘද රෝග අවදානම තක්සේරු කිරීමට භාවිතා කරයි. 1 ට වැඩිනම් අවදානම.",
            "ta": "இதய நோய் ஆபத்தை மதிப்பிட பயன்படுகிறது.",
            "en": "Used to assess heart disease risk. Above 1 = increased risk."
        },
        
        # ==================== 9. IRON STUDIES - යකඩ අධ්‍යයන ====================
        "SERUM IRON": {
            "patterns": ["SERUM IRON", "IRON", "FE"],
            "unit": "μg/dL", "min": 60, "max": 170,
            "full_name": "Serum Iron (රුධිර යකඩ)",
            "si": "රුධිරයේ ඇති යකඩ ප්‍රමාණය. අඩුනම් යකඩ ඌනතා රක්තහීනතාව.",
            "ta": "இரத்தத்தில் உள்ள இரும்பு அளவு.",
            "en": "Amount of iron in blood. Low = Iron deficiency anemia."
        },
        "TIBC": {
            "patterns": ["TIBC", "TOTAL IRON BINDING CAPACITY"],
            "unit": "μg/dL", "min": 250, "max": 450,
            "full_name": "TIBC - Total Iron Binding Capacity (සම්පූර්ණ යකඩ බන්ධන ධාරිතාව)",
            "si": "රුධිරයේ යකඩ බන්ධනය කිරීමේ ධාරිතාව. වැඩිනම් යකඩ ඌනතාව.",
            "ta": "இரத்தத்தில் இரும்பை பிணைக்கும் திறன்.",
            "en": "Blood's ability to bind iron. High = Iron deficiency."
        },
        "FERRITIN": {
            "patterns": ["FERRITIN", "SERUM FERRITIN"],
            "unit": "ng/mL", "min": 20, "max": 200,
            "full_name": "Ferritin (ෆෙරිටින්)",
            "si": "ශරීරයේ ගබඩා වී ඇති යකඩ ප්‍රමාණය. අඩුනම් යකඩ ඌනතාව.",
            "ta": "உடலில் சேமிக்கப்பட்ட இரும்பு அளவு.",
            "en": "Stored iron in the body. Low = Iron deficiency."
        },
        "TRANSFERRIN": {
            "patterns": ["TRANSFERRIN", "TF"],
            "unit": "mg/dL", "min": 200, "max": 360,
            "full_name": "Transferrin (ට්‍රාන්ස්ෆෙරින්)",
            "si": "රුධිරයේ යකඩ ප්‍රවාහනය කරන ප්‍රෝටීනය.",
            "ta": "இரத்தத்தில் இரும்பைக் கொண்டு செல்லும் புரதம்.",
            "en": "Protein that carries iron in blood."
        },
        
        # ==================== 10. VITAMINS AND NUTRIENTS - විටමින් සහ පෝෂක ====================
        "VITAMIN B12": {
            "patterns": ["VITAMIN B12", "B12", "COBALAMIN"],
            "unit": "pg/mL", "min": 200, "max": 900,
            "full_name": "Vitamin B12 (විටමින් B12)",
            "si": "ස්නායු පද්ධතියේ සෞඛ්‍යය සහ රතු රුධිර සෛල නිෂ්පාදනය සඳහා වැදගත්. අඩුනම් රක්තහීනතාව සහ ස්නායු ගැටලු.",
            "ta": "நரம்பு மண்டல ஆரோக்கியம் மற்றும் சிவப்பு அணு உற்பத்திக்கு முக்கியம்.",
            "en": "Important for nerve health and red blood cell production."
        },
        "VITAMIN D": {
            "patterns": ["VITAMIN D", "25-OH VITAMIN D", "25 HYDROXY VITAMIN D"],
            "unit": "ng/mL", "min": 30, "max": 100,
            "full_name": "Vitamin D (විටමින් D)",
            "si": "අස්ථි සෞඛ්‍යය, කැල්සියම් අවශෝෂණය, ප්‍රතිශක්තිකරණ පද්ධතිය සඳහා වැදගත්.",
            "ta": "எலும்பு ஆரோக்கியம், கால்சியம் உறிஞ்சுதல், நோயெதிர்ப்பு அமைப்பு.",
            "en": "Important for bone health, calcium absorption, immune system."
        },
        "FOLATE": {
            "patterns": ["FOLATE", "FOLIC ACID", "VITAMIN B9"],
            "unit": "ng/mL", "min": 3, "max": 17,
            "full_name": "Folate / Folic Acid (ෆෝලික් අම්ලය)",
            "si": "රතු රුධිර සෛල නිෂ්පාදනය සහ ගර්භණී සමයේදී කලල ස්නායු වර්ධනය සඳහා වැදගත්.",
            "ta": "சிவப்பு அணு உற்பத்தி மற்றும் கர்ப்ப காலத்தில் கரு நரம்பு வளர்ச்சிக்கு முக்கியம்.",
            "en": "Important for red blood cell production and fetal nerve development."
        },
        
        # ==================== 11. HORMONES - හෝමෝන ====================
        "CORTISOL": {
            "patterns": ["CORTISOL", "SERUM CORTISOL"],
            "unit": "μg/dL", "min": 5, "max": 25,
            "full_name": "Cortisol (කෝටිසෝල්)",
            "si": "ආතති හෝමෝනය. ශරීරයේ පරිවෘත්තීය, රුධිර සීනි, ප්‍රතිශක්තිය නියාමනය කරයි.",
            "ta": "மன அழுத்த ஹார்மோன்.",
            "en": "Stress hormone. Regulates metabolism, blood sugar, immunity."
        },
        "PROLACTIN": {
            "patterns": ["PROLACTIN", "PRL"],
            "unit": "ng/mL", "min": 4, "max": 23,
            "full_name": "Prolactin (ප්‍රෝලැක්ටින්)",
            "si": "කිරි නිෂ්පාදනය උත්තේජනය කරන හෝමෝනය. වැඩිනම් පිටියුටරි ගෙඩියක් විය හැක.",
            "ta": "பால் உற்பத்தியைத் தூண்டும் ஹார்மோன்.",
            "en": "Hormone that stimulates milk production."
        },
        "TESTOSTERONE": {
            "patterns": ["TESTOSTERONE", "TOTAL TESTOSTERONE"],
            "unit": "ng/dL", "min": 300, "max": 1000,
            "full_name": "Testosterone (ටෙස්ටොස්ටෙරෝන්)",
            "si": "පිරිමි ලිංගික හෝමෝනය. මාංශ පේශි, අස්ථි, ලිබිඩෝ සඳහා වැදගත්.",
            "ta": "ஆண் பாலியல் ஹார்மோன்.",
            "en": "Male sex hormone. Important for muscles, bones, libido."
        },
        "ESTRADIOL": {
            "patterns": ["ESTRADIOL", "E2"],
            "unit": "pg/mL", "min": 30, "max": 400,
            "full_name": "Estradiol (එස්ට්‍රැඩියෝල්)",
            "si": "ගැහැණු ලිංගික හෝමෝනය. ප්‍රජනන පද්ධතිය, ඔසප් චක්‍රය සඳහා වැදගත්.",
            "ta": "பெண் பாலியல் ஹார்மோன்.",
            "en": "Female sex hormone. Important for reproductive system, menstrual cycle."
        },
        "PROGESTERONE": {
            "patterns": ["PROGESTERONE", "P4"],
            "unit": "ng/mL", "min": 0.1, "max": 25,
            "full_name": "Progesterone (ප්‍රොජෙස්ටරෝන්)",
            "si": "ගර්භණී සමයේදී වැදගත් හෝමෝනය. ඔසප් චක්‍රය නියාමනය කරයි.",
            "ta": "கர்ப்ப காலத்தில் முக்கியமான ஹார்மோன்.",
            "en": "Important hormone during pregnancy. Regulates menstrual cycle."
        },
        
        # ==================== 12. TUMOR MARKERS - පිළිකා සලකුණු ====================
        "CEA": {
            "patterns": ["CEA", "CARCINOEMBRYONIC ANTIGEN"],
            "unit": "ng/mL", "min": 0, "max": 3,
            "full_name": "CEA - Carcinoembryonic Antigen (CEA)",
            "si": "මහා බඩවැලේ පිළිකා සහ අනෙකුත් පිළිකා සඳහා සලකුණක්.",
            "ta": "பெருங்குடல் புற்றுநோய் மற்றும் பிற புற்றுநோய்களுக்கான குறிப்பான்.",
            "en": "Marker for colon cancer and other cancers."
        },
        "CA 19-9": {
            "patterns": ["CA 19-9", "CA19-9"],
            "unit": "U/mL", "min": 0, "max": 37,
            "full_name": "CA 19-9 (CA 19-9)",
            "si": "අග්න්‍යාශයේ පිළිකා සඳහා සලකුණක්.",
            "ta": "கணைய புற்றுநோய்க்கான குறிப்பான்.",
            "en": "Marker for pancreatic cancer."
        },
        "CA 125": {
            "patterns": ["CA 125", "CA125"],
            "unit": "U/mL", "min": 0, "max": 35,
            "full_name": "CA 125 (CA 125)",
            "si": "ඩිම්බකෝෂ පිළිකා සඳහා සලකුණක්.",
            "ta": "கருப்பை புற்றுநோய்க்கான குறிப்பான்.",
            "en": "Marker for ovarian cancer."
        },
        "PSA": {
            "patterns": ["PSA", "PROSTATE SPECIFIC ANTIGEN"],
            "unit": "ng/mL", "min": 0, "max": 4,
            "full_name": "PSA - Prostate Specific Antigen (PSA)",
            "si": "පුරස්ථි ග්‍රන්ථියේ පිළිකා සඳහා සලකුණක්.",
            "ta": "புரோஸ்டேட் புற்றுநோய்க்கான குறிப்பான்.",
            "en": "Marker for prostate cancer."
        },
        "AFP": {
            "patterns": ["AFP", "ALPHA FETOPROTEIN"],
            "unit": "ng/mL", "min": 0, "max": 10,
            "full_name": "AFP - Alpha Fetoprotein (AFP)",
            "si": "අක්මා පිළිකා සඳහා සලකුණක්.",
            "ta": "கல்லீரல் புற்றுநோய்க்கான குறிப்பான்.",
            "en": "Marker for liver cancer."
        },
        
        # ==================== 13. COAGULATION TESTS - රුධිර කැටි ගැසීමේ පරීක්ෂණ ====================
        "PT": {
            "patterns": ["PT", "PROTHROMBIN TIME"],
            "unit": "seconds", "min": 11, "max": 13.5,
            "full_name": "PT - Prothrombin Time (PT)",
            "si": "රුධිරය කැටි ගැසීමට ගතවන කාලය. වැඩිනම් රුධිරය කැටි ගැසීමේ ගැටලු.",
            "ta": "இரத்தம் உறைய எடுக்கும் நேரம்.",
            "en": "Time for blood to clot. High = Clotting problem."
        },
        "INR": {
            "patterns": ["INR", "INTERNATIONAL NORMALIZED RATIO"],
            "unit": "ratio", "min": 0.8, "max": 1.2,
            "full_name": "INR - International Normalized Ratio (INR)",
            "si": "රුධිරය කැටි ගැසීම සඳහා ප්‍රමිතිගත අනුපාතය. වෝෆරින් ඖෂධ ගන්නා අයට වැදගත්.",
            "ta": "இரத்தம் உறைவதற்கான தரப்படுத்தப்பட்ட விகிதம்.",
            "en": "Standardized ratio for blood clotting. Important for Warfarin users."
        },
        "APTT": {
            "patterns": ["APTT", "PTT", "ACTIVATED PTT"],
            "unit": "seconds", "min": 25, "max": 35,
            "full_name": "APTT - Activated Partial Thromboplastin Time (APTT)",
            "si": "රුධිරය කැටි ගැසීමේ අභ්‍යන්තර මාර්ගය පරීක්ෂා කරයි.",
            "ta": "இரத்தம் உறைவதற்கான உள் பாதையை சரிபார்க்கிறது.",
            "en": "Checks the intrinsic pathway of blood clotting."
        },
        
        # ==================== 14. CARDIAC MARKERS - හෘද සලකුණු ====================
        "TROPONIN I": {
            "patterns": ["TROPONIN I", "TROPONIN", "TNI"],
            "unit": "ng/mL", "min": 0, "max": 0.04,
            "full_name": "Troponin I (ට්‍රොපොනින් I)",
            "si": "හෘදයාබාධයක් (හාර්ට් ඇටෑක්) හඳුනාගැනීමට වඩාත් නිවැරදි පරීක්ෂණය.",
            "ta": "மாரடைப்பைக் கண்டறிய மிகவும் துல்லியமான சோதனை.",
            "en": "Most accurate test for detecting heart attack."
        },
        "CK-MB": {
            "patterns": ["CK-MB", "CREATINE KINASE MB"],
            "unit": "U/L", "min": 0, "max": 25,
            "full_name": "CK-MB (CK-MB)",
            "si": "හෘදයාබාධයක් හඳුනාගැනීමට භාවිතා කරන එන්සයිමයක්.",
            "ta": "மாரடைப்பைக் கண்டறிய பயன்படுத்தப்படும் நொதி.",
            "en": "Enzyme used to detect heart attack."
        },
        "LDH": {
            "patterns": ["LDH", "LACTATE DEHYDROGENASE"],
            "unit": "U/L", "min": 100, "max": 200,
            "full_name": "LDH - Lactate Dehydrogenase (LDH)",
            "si": "හෘදයාබාධ, අක්මා රෝග, රක්තහීනතාව වලදී වැඩි වේ.",
            "ta": "மாரடைப்பு, கல்லீரல் நோய், இரத்த சோகையில் அதிகரிக்கும்.",
            "en": "Increases in heart attack, liver disease, anemia."
        },
        
        # ==================== 15. URINE TESTS - මුත්රා පරීක්ෂණ ====================
        "URINE PROTEIN": {
            "patterns": ["URINE PROTEIN", "PROTEINURIA", "URINE PROTEIN"],
            "unit": "mg/dL", "min": 0, "max": 30,
            "full_name": "Urine Protein (මුත්රා ප්‍රෝටීන)",
            "si": "මුත්රා වල ප්‍රෝටීන තිබේදැයි පරීක්ෂා කරයි. වකුගඩු රෝග වලදී වැඩි වේ.",
            "ta": "சிறுநீரில் புரதம் உள்ளதா என சரிபார்க்கிறது.",
            "en": "Checks for protein in urine. Increases in kidney disease."
        },
        "URINE MICROALBUMIN": {
            "patterns": ["MICROALBUMIN", "URINE MICROALBUMIN"],
            "unit": "mg/24h", "min": 0, "max": 30,
            "full_name": "Urine Microalbumin (මුත්රා ක්ෂුද්ර ඇල්බියුමින්)",
            "si": "දියවැඩියාවෙන් වකුගඩු වලට සිදුවන මුල් අදියරේ හානිය හඳුනාගැනීමට.",
            "ta": "நீரிழிவு நோயால் சிறுநீரகத்திற்கு ஏற்படும் ஆரம்ப கட்ட பாதிப்பைக் கண்டறிய.",
            "en": "Detects early kidney damage from diabetes."
        }
    }

# ==================== UNIT PATTERNS ====================
UNIT_PATTERNS = [
    r'g/dL', r'mg/dL', r'U/L', r'fL', r'pg', r'%', r'mIU/L', r'ng/dL',
    r'μg/dL', r'cells/cumm', r'Thous', r'millions', r'lakhs', r'mm/hr',
    r'g/L', r'g%', r'gm%', r'cumm', r'cu mm', r'FL', r'PG', r'g/dl',
    r'mg/dl', r'mmol/L', r'umol/L', r'k/uL', r'x10', r'cells/mm', r'/mm',
    r'ng/mL', r'pg/mL', r'mg/L', r'U/mL', r'seconds', r'ratio', r'mg/24h'
]

def is_valid_number(text):
    text = text.strip()
    if not text or len(text) > 15:
        return False
    for up in UNIT_PATTERNS:
        if re.search(up, text, re.IGNORECASE):
            return False
    if re.search(r'[a-zA-Z]', text):
        return False
    if re.match(r'^[\d,]+\.?\d*$', text):
        try:
            num = float(text.replace(',', ''))
            if 0 < num < 10000:
                return True
        except:
            return False
    return False

def enhance_image(image):
    if image.mode != 'RGB':
        image = image.convert('RGB')
    gray = image.convert('L')
    enhancer = ImageEnhance.Contrast(gray)
    enhanced = enhancer.enhance(2.0)
    return enhanced

def analyze_report(image):
    """Report එකේ තියෙන පරීක්ෂණ පමණක් හඳුනාගන්න"""
    
    # ========== 1. IMAGE PRE-PROCESSING ==========
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Grayscale
    gray = image.convert('L')
    
    # High contrast
    enhancer = ImageEnhance.Contrast(gray)
    high_contrast = enhancer.enhance(3.0)
    
    # Sharpness
    sharpener = ImageEnhance.Sharpness(high_contrast)
    sharp = sharpener.enhance(2.0)
    
    # Resize if too small
    width, height = sharp.size
    if width < 1500:
        sharp = sharp.resize((width * 2, height * 2), Image.Resampling.LANCZOS)
    
    # ========== 2. OCR ==========
    try:
        text = pytesseract.image_to_string(sharp, config='--psm 6')
    except:
        text = pytesseract.image_to_string(sharp)
    
    st.session_state['ocr_text'] = text
    
    # ========== 3. SPLIT INTO LINES ==========
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # ========== 4. DETECT TESTS (NO SECOND PASS) ==========
    results = []
    used_tests = set()
    
    for line_idx, line in enumerate(lines):
        for test_key, test_info in st.session_state.LAB_TESTS.items():
            if test_key in used_tests:
                continue
                
            for pattern in test_info["patterns"]:
                if re.search(r'\b' + re.escape(pattern) + r'\b', line, re.IGNORECASE):
                    
                    # Find value - check current line
                    value = None
                    numbers = re.findall(r'(\d+[\d,]*\.?\d*)', line)
                    for num in numbers:
                        num_clean = num.replace(',', '')
                        if is_valid_number(num_clean):
                            value = float(num_clean)
                            break
                    
                    # Check next 3 lines
                    if value is None:
                        for offset in range(1, 4):
                            if line_idx + offset < len(lines):
                                next_line = lines[line_idx + offset]
                                numbers = re.findall(r'(\d+[\d,]*\.?\d*)', next_line)
                                for num in numbers:
                                    num_clean = num.replace(',', '')
                                    if is_valid_number(num_clean):
                                        value = float(num_clean)
                                        break
                                if value:
                                    break
                    
                    # Check previous 2 lines
                    if value is None:
                        for offset in range(1, 3):
                            if line_idx - offset >= 0:
                                prev_line = lines[line_idx - offset]
                                numbers = re.findall(r'(\d+[\d,]*\.?\d*)', prev_line)
                                for num in numbers:
                                    num_clean = num.replace(',', '')
                                    if is_valid_number(num_clean):
                                        value = float(num_clean)
                                        break
                                if value:
                                    break
                    
                    if value is not None:
                        used_tests.add(test_key)
                        
                        if value < test_info["min"]:
                            status = "LOW"
                        elif value > test_info["max"]:
                            status = "HIGH"
                        else:
                            status = "NORMAL"
                        
                        results.append({
                            "key": test_key,
                            "full_name": test_info.get("full_name", test_key),
                            "value": value,
                            "status": status,
                            "unit": test_info["unit"],
                            "min": test_info["min"],
                            "max": test_info["max"],
                            "si": test_info["si"],
                            "ta": test_info["ta"],
                            "en": test_info["en"],
                            "line_idx": line_idx
                        })
                        break
    
    # Sort by line order
    results.sort(key=lambda x: x.get("line_idx", 0))
    
    # Show statistics
    st.info(f"📊 හමු වූ පරීක්ෂණ ගණන: {len(results)}")
    
    # Show OCR text for debugging (only if needed)
    if len(results) == 0:
        with st.expander("🔍 OCR කියවපු පෙළ (Debugging සඳහා)"):
            st.code(text[:2000], language="text")
    
    return results

def display_results(results, lang_code):
    if not results:
        return
    
    st.markdown("---")
    st.markdown("### 📊 විශ්ලේෂණ ප්‍රතිඵල")
    
    high = sum(1 for r in results if r["status"] == "HIGH")
    normal = sum(1 for r in results if r["status"] == "NORMAL")
    low = sum(1 for r in results if r["status"] == "LOW")
    
    col1, col2, col3 = st.columns(3)
    with col1: st.metric("🔴 ඉහළ", high)
    with col2: st.metric("🟢 සාමාන්‍ය", normal)
    with col3: st.metric("🔵 අඩු", low)
    
    st.markdown("---")
    
    for idx, r in enumerate(results):
        status = r["status"]
        color = "#ef4444" if status == "HIGH" else ("#3b82f6" if status == "LOW" else "#22c55e")
        
        if lang_code == "si":
            status_text = "ඉහළයි" if status == "HIGH" else ("අඩුයි" if status == "LOW" else "සාමාන්‍යයි")
            icon = "🔴" if status == "HIGH" else ("🔵" if status == "LOW" else "🟢")
            desc = r.get("si", r.get("en", ""))
        elif lang_code == "ta":
            status_text = "அதிகம்" if status == "HIGH" else ("குறைவு" if status == "LOW" else "சாதாரணம்")
            icon = "🔴" if status == "HIGH" else ("🔵" if status == "LOW" else "🟢")
            desc = r.get("ta", r.get("en", ""))
        else:
            status_text = status
            icon = "🔴" if status == "HIGH" else ("🔵" if status == "LOW" else "🟢")
            desc = r.get("en", "")
        
        st.markdown(f"""
            <div style="background: white; border-radius: 12px; padding: 0.8rem; margin-bottom: 0.6rem; border-left: 4px solid {color}; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
                <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start;">
                    <div style="flex: 2; min-width: 150px;">
                        <div style="font-weight: bold; font-size: 0.95rem;">{r['full_name']}</div>
                        <div style="font-size: 0.7rem; color: #555; margin-top: 0.25rem;">{desc}</div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 1.3rem; font-weight: bold;">{r['value']} {r['unit']}</div>
                        <div style="font-size: 0.7rem; color: #666;">{icon} {status_text}</div>
                        <div style="font-size: 0.65rem; color: #888;">සාමාන්‍ය: {r['min']} - {r['max']} {r['unit']}</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            if st.button(f"✏️ Edit {r['key']}", key=f"edit_btn_{idx}", use_container_width=True):
                st.session_state['editing_test'] = r['key']
                st.session_state['editing_idx'] = idx
        
        if st.session_state.get('editing_test') == r['key']:
            st.markdown(f"**{r['full_name']} අගය නිවැරදි කිරීම:**")
            
            col_a, col_b = st.columns([2, 1])
            with col_a:
                current_val = float(r['value']) if isinstance(r['value'], (int, float)) else 0.0
                new_val = st.number_input("අගය", value=current_val, step=0.1, format="%.2f", key=f"new_val_{idx}")
            with col_b:
                new_unit = st.text_input("ඒකකය", value=r['unit'], key=f"new_unit_{idx}")
            
            col_c, col_d = st.columns(2)
            with col_c:
                if st.button("💾 Save", key=f"save_{idx}", use_container_width=True):
                    r['value'] = new_val
                    r['unit'] = new_unit
                    if new_val < r['min']:
                        r['status'] = "LOW"
                    elif new_val > r['max']:
                        r['status'] = "HIGH"
                    else:
                        r['status'] = "NORMAL"
                    del st.session_state['editing_test']
                    st.success(f"✅ {r['key']} යාවත්කාලීන කරන ලදී!")
                    st.rerun()
            with col_d:
                if st.button("❌ Cancel", key=f"cancel_{idx}", use_container_width=True):
                    del st.session_state['editing_test']
                    st.rerun()
    
    st.markdown("---")
    
    st.markdown("### ➕ හමු නොවූ පරීක්ෂණයක් එකතු කිරීම")
    
    all_test_names = list(st.session_state.LAB_TESTS.keys())
    selected_new_test = st.selectbox("පරීක්ෂණ නම තෝරන්න", [""] + all_test_names, key="new_test_select")
    
    if selected_new_test:
        test_info = st.session_state.LAB_TESTS[selected_new_test]
        auto_unit = test_info["unit"]
        auto_min = float(test_info["min"])
        auto_max = float(test_info["max"])
        auto_si = test_info["si"]
        auto_ta = test_info["ta"]
        auto_en = test_info["en"]
        auto_full_name = test_info.get("full_name", selected_new_test)
    else:
        auto_unit = ""
        auto_min = 0.0
        auto_max = 0.0
        auto_si = ""
        auto_ta = ""
        auto_en = ""
        auto_full_name = ""
    
    col_x, col_y = st.columns([1, 1])
    with col_x:
        new_test_value = st.number_input("අගය", value=None, step=0.1, format="%.2f", key="new_val_input")
        new_test_unit = st.text_input("ඒකකය (Unit)", value=auto_unit, key="new_unit_input")
        new_test_min = st.number_input("සාමාන්‍ය අවම අගය", value=auto_min, step=0.1, format="%.2f", key="new_min_input")
        new_test_max = st.number_input("සාමාන්‍ය උපරිම අගය", value=auto_max, step=0.1, format="%.2f", key="new_max_input")
    
    with col_y:
        new_desc_si = st.text_area("සිංහල විස්තරය", value=auto_si, key="new_si_input")
        new_desc_ta = st.text_area("தமிழ் விளக்கம்", value=auto_ta, key="new_ta_input")
        new_desc_en = st.text_area("English Description", value=auto_en, key="new_en_input")
    
    if st.button("➕ මෙම පරීක්ෂණය එකතු කරන්න", key="add_new_btn", use_container_width=True):
        if selected_new_test and new_test_value is not None:
            if new_test_value < new_test_min:
                status = "LOW"
            elif new_test_value > new_test_max:
                status = "HIGH"
            else:
                status = "NORMAL"
            
            new_result = {
                "key": selected_new_test.upper(),
                "full_name": auto_full_name or selected_new_test.upper(),
                "value": new_test_value,
                "status": status,
                "unit": new_test_unit,
                "min": new_test_min,
                "max": new_test_max,
                "si": new_desc_si or f"{selected_new_test} පිළිබඳ විස්තරය",
                "ta": new_desc_ta or f"{selected_new_test} பற்றிய விளக்கம்",
                "en": new_desc_en or f"Description for {selected_new_test}",
                "line_idx": 999
            }
            
            if 'results' not in st.session_state:
                st.session_state['results'] = []
            st.session_state['results'].append(new_result)
            st.success(f"✅ {selected_new_test} එකතු කරන ලදී!")
            st.rerun()

def main():
    st.markdown("""
        <style>
        .stApp { background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); }
        .header {
            text-align: center;
            background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 50%, #1e3a5f 100%);
            padding: 1.2rem;
            border-radius: 20px;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .header h1 { color: white; margin: 0; font-size: 1.3rem; text-shadow: 1px 1px 2px rgba(0,0,0,0.2); }
        .header p { color: #cbd5e1; margin: 0.3rem 0 0 0; font-size: 0.75rem; }
        div[style*="border-left: 4px solid"] { transition: all 0.3s ease; }
        div[style*="border-left: 4px solid"]:hover { transform: translateX(5px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
        .stButton > button { background: linear-gradient(90deg, #2d5a87, #1e3a5f); color: white; border: none; border-radius: 12px; font-weight: 600; transition: all 0.3s ease; }
        .stButton > button:hover { transform: scale(1.02); box-shadow: 0 4px 12px rgba(46, 90, 135, 0.3); }
        .stButton > button[data-testid="baseButton-primary"] { background: linear-gradient(90deg, #10b981, #059669); }
        .stButton > button[data-testid="baseButton-primary"]:hover { background: linear-gradient(90deg, #34d399, #10b981); }
        .stNumberInput input, .stTextInput input { border-radius: 10px; border: 1px solid #cbd5e1; }
        [data-testid="stMetric"] { background: white; border-radius: 15px; padding: 0.5rem; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
        @media (max-width: 768px) { .header h1 { font-size: 1rem; } .stButton > button { font-size: 0.75rem; } }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #e2e8f0; border-radius: 10px; }
        ::-webkit-scrollbar-thumb { background: #2d5a87; border-radius: 10px; }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <div class="header">
            <h1>🩸 රසායනාගාර වාර්තා විශ්ලේෂක</h1>
            <p>📋 වාර්තාවක් Upload කරන්න | ✏️ Edit කිරීමට බොත්තම ඔබන්න | ➕ අලුත් පරීක්ෂණ එකතු කරන්න</p>
        </div>
    """, unsafe_allow_html=True)
    
    lang = st.radio("🌐 භාෂාව", ["සිංහල", "தமிழ்", "English"], horizontal=True)
    lang_code = {"සිංහල": "si", "தமிழ்": "ta", "English": "en"}[lang]
    
    uploaded = st.file_uploader("### 📤 වාර්තාව Upload කරන්න", type=["png", "jpg", "jpeg", "webp"])
    
    if uploaded:
        image = Image.open(uploaded)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.image(image, use_container_width=True)
        
        with col2:
            if st.button("🔍 වාර්තාව විශ්ලේෂණය කරන්න", type="primary", use_container_width=True):
                with st.spinner("කියවමින්..."):
                    results = analyze_report(image)
                    st.session_state['results'] = results
                    if 'editing_test' in st.session_state:
                        del st.session_state['editing_test']
        
        if 'results' in st.session_state and st.session_state['results']:
            st.success(f"✅ පරීක්ෂණ {len(st.session_state['results'])} ක් හමු විය!")
            display_results(st.session_state['results'], lang_code)
            
            if 'ocr_text' in st.session_state:
                with st.expander("🔍 OCR කියවපු පෙළ"):
                    st.code(st.session_state['ocr_text'], language="text")
                    
        elif 'results' in st.session_state:
            st.warning("⚠️ කිසිදු පරීක්ෂණ අගයක් හමු නොවුණා.")
            st.info("💡 උපදෙස්: පැහැදිලි, අඳුරු නොවන වාර්තාවක් Upload කරන්න. පහත අතින් එකතු කළ හැක.")
            
            st.markdown("---")
            st.markdown("### ➕ පරීක්ෂණයක් අතින් එකතු කරන්න")
            
            all_test_names = list(st.session_state.LAB_TESTS.keys())
            selected_new_test = st.selectbox("පරීක්ෂණ නම තෝරන්න", [""] + all_test_names, key="manual_test_select")
            
            if selected_new_test:
                test_info = st.session_state.LAB_TESTS[selected_new_test]
                auto_unit = test_info["unit"]
                auto_min = float(test_info["min"])
                auto_max = float(test_info["max"])
                auto_si = test_info["si"]
                auto_ta = test_info["ta"]
                auto_en = test_info["en"]
                auto_full_name = test_info.get("full_name", selected_new_test)
            else:
                auto_unit = ""
                auto_min = 0.0
                auto_max = 0.0
                auto_si = ""
                auto_ta = ""
                auto_en = ""
                auto_full_name = ""
            
            col_a, col_b = st.columns([1, 1])
            with col_a:
                manual_value = st.number_input("අගය", value=None, step=0.1, format="%.2f", key="manual_val")
                manual_unit = st.text_input("ඒකකය", value=auto_unit, key="manual_unit")
                manual_min = st.number_input("සාමාන්‍ය අවම", value=auto_min, step=0.1, format="%.2f", key="manual_min")
                manual_max = st.number_input("සාමාන්‍ය උපරිම", value=auto_max, step=0.1, format="%.2f", key="manual_max")
            with col_b:
                manual_si = st.text_area("සිංහල විස්තරය", value=auto_si, key="manual_si")
                manual_ta = st.text_area("தமிழ் விளக்கம்", value=auto_ta, key="manual_ta")
                manual_en = st.text_area("English Description", value=auto_en, key="manual_en")
            
            if st.button("➕ එකතු කරන්න", key="manual_add", use_container_width=True):
                if selected_new_test and manual_value is not None:
                    if manual_value < manual_min:
                        status = "LOW"
                    elif manual_value > manual_max:
                        status = "HIGH"
                    else:
                        status = "NORMAL"
                    
                    st.session_state['results'] = [{
                        "key": selected_new_test.upper(),
                        "full_name": auto_full_name,
                        "value": manual_value,
                        "status": status,
                        "unit": manual_unit,
                        "min": manual_min,
                        "max": manual_max,
                        "si": manual_si,
                        "ta": manual_ta,
                        "en": manual_en,
                        "line_idx": 999
                    }]
                    st.success(f"✅ {selected_new_test} එකතු කරන ලදී!")
                    st.rerun()
            
            if 'ocr_text' in st.session_state:
                with st.expander("🔍 OCR කියවපු පෙළ"):
                    st.code(st.session_state['ocr_text'], language="text")
    
    else:
        st.info("📷 කරුණාකර රසායනාගාර වාර්තාවක් Upload කරන්න")
    
    st.markdown("---")
    st.markdown("""
        <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 0.8rem; border-radius: 12px; text-align: center; font-size: 0.7rem; color: #78350f; border-left: 4px solid #d97706; margin-top: 1rem;">
            <span style="font-size: 1rem;">⚠️</span> 
            <strong>වැදගත් දැනුම්දීමක්</strong><br>
            මෙම පද්ධතිය ඔබගේ පහසුව සඳහා නිර්මාණය කරන ලද්දක් පමණි.<br>
            මෙහි දක්වන ප්‍රතිඵල සම්පූර්ණයෙන්ම තහවුරු කර ගැනීම සඳහා කරුණාකර සුදුසුකම් ලත් වෛද්‍යවරයෙකුගේ උපදෙස් මත කටයුතු කරන්න.<br>
            © 2024 - මෙම පද්ධතිය වෛද්‍ය උපදෙස් සඳහා විකල්පයක් නොවේ.
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()