"""Full UI, question, answer-option, and risk-label translations (EN / MR / HI)."""

from __future__ import annotations

from typing import Dict

LANG_EN = "English"
LANG_MR = "मराठी (Marathi)"
LANG_HI = "हिंदी (Hindi)"

UI_TEXT: Dict[str, Dict[str, str]] = {
    LANG_EN: {
        "title": "Anonymous Student Wellbeing Check-In",
        "subtitle": "100% Anonymous | Zero PII Stored | Early Screening & Support Routing",
        "privacy": "Privacy Guarantee: This screening tool does not collect names, emails, roll numbers, or phone numbers.",
        "sec_demo": "Section A: Academic & Living Context",
        "sec_life": "Section B: Lifestyle & Stress Indicators",
        "sec_barriers": "Section C: Coping & Help-Seeking Barriers",
        "submit": "Run Anonymous Wellbeing Check",
        "low_msg": "Continue healthy sleep, physical activity, and peer connection habits.",
        "mod_msg": "Early stress signals detected. Consider micro-relaxation exercises and talking with a trusted peer or campus counselor.",
        "high_msg": "Elevated vulnerability detected. Please reach out for free, confidential support immediately.",
        "helpline_hdr": "24/7 Confidential Support Helplines (India)",
        "helpline_lines": (
            "- **Tele-MANAS (Govt. of India, 24/7 Multilingual):** Call `14416` or `1800-891-4416`\n"
            "- **Vandrevala Foundation (24/7):** `+91 9999 666 555`\n"
            "- **iCall (TISS Mumbai, Mon-Sat 8 AM-10 PM):** `9152987821`"
        ),
        "audit_hdr": "Screening Probabilities & Safety Audit",
        "disclaimer": "Disclaimer: This tool is an early non-clinical screening prototype, not a medical diagnosis.",
        "hours_unit": "hours",
        "analyzing": "Analyzing responses safely without storing any personal data...",
        "prob_hdr": "Model Risk Confidence Breakdown",
        "override_badge": "Safety Override Active",
        "calibrated_badge": "Hybrid Lifestyle Calibration",
        "tips_hdr": "Personalized Wellbeing Micro-Actions",
        "breathe_hdr": "Guided 4-7-8 Calming Breath",
        "breathe_sub": "Follow the circle: Inhale (4s) -> Hold (7s) -> Exhale (8s)",
        "breathe_label": "Breathe",
        "call_btn": "Call Now",
        "tip_sleep": "Sleep Support: Your recent sleep is under 6 hours. Aim to wind down 30 minutes earlier without reels or screens.",
        "tip_exercise": "Movement Boost: Even a 20-minute brisk walk 3 days a week significantly lowers stress vulnerability.",
        "tip_stress": "Stress Load: Try the 4-7-8 breathing cycle below and break upcoming exam or career tasks into one small 25-minute block.",
        "tip_connect": "Connection: Consider sharing how you feel with a trusted friend, sibling, or a free confidential helpline like Tele-MANAS (14416).",
        "tip_healthy": "Keep It Up: Your lifestyle indicators look balanced. Maintain regular sleep, physical movement, and social connection.",
        "q1": "1. Where is your college or home primarily located?",
        "q2": "2. What is your current academic level / year of study?",
        "q3": "3. What is your current living arrangement during college?",
        "q4": "4. Which language feels most natural when expressing stress or emotions?",
        "q5": "5. Stress from studying or presenting in English compared to schooling language (1-5)",
        "q6": "6. Average daily sleep over the past 2 weeks",
        "q7": "7. Average daily recreational screen time (social media, reels, gaming)",
        "q8": "8. Days per week with physical exercise, sports, or a 20+ minute walk",
        "q9": "9. Academic, exam & placement pressure level (1-10)",
        "q10": "10. Financial or family expectation stress (1-10)",
        "q11": "11. Stress from peer comparison, social media FOMO, or isolation (1-10)",
        "q12": "12. Over the past month, how often has stress interfered with studies/classes?",
        "q13": "13. When overwhelmed or stressed, how do you usually cope?",
        "q14": "14. In a serious emotional crisis, who would you reach out to FIRST?",
        "q15": "15. Does your college have an accessible mental health counselor?",
        "q16": "16. Biggest barriers preventing students from getting professional help",
        "q17": "17. Comfort using a 100% anonymous regional-language self-check tool (%)",
        "q18": "18. Which features would make a student wellbeing platform genuinely useful?",
    },
    LANG_MR: {
        "title": "निनावी विद्यार्थी मानसिक स्वास्थ्य तपासणी",
        "subtitle": "१००% निनावी | कोणतीही वैयक्तिक माहिती साठवली जात नाही | प्राथमिक तपासणी व मदत मार्गदर्शन",
        "privacy": "गोपनीयता हमी: हे साधन तुमचे नाव, ईमेल, रोल नंबर किंवा फोन नंबर गोळा करत नाही.",
        "sec_demo": "विभाग अ: शैक्षणिक आणि राहणीमान संदर्भ",
        "sec_life": "विभाग ब: जीवनशैली आणि तणाव निर्देशक",
        "sec_barriers": "विभाग क: तणाव निवारण आणि मदतीतील अडथळे",
        "submit": "निनावी तपासणी पूर्ण करा",
        "low_msg": "तुमची झोप, व्यायाम आणि मित्रांशी संवाद या चांगल्या सवयी सुरू ठेवा.",
        "mod_msg": "सुरुवातीचा तणाव जाणवत आहे. श्वसनाचे व्यायाम करा आणि विश्वासू मित्र किंवा समुपदेशकांशी बोला.",
        "high_msg": "उच्च मानसिक ताण आढळला आहे. कृपया तातडीने मोफत व गोपनीय मदत घ्या.",
        "helpline_hdr": "२४x७ मोफत व गोपनीय मदत हेल्पलाइन (भारत)",
        "helpline_lines": (
            "- **टेली-मानस (भारत सरकार, २४x७ बहुभाषिक):** `14416` किंवा `1800-891-4416`\n"
            "- **वंद्रेवाला फाउंडेशन (२४x७):** `+91 9999 666 555`\n"
            "- **आय-कॉल (TISS मुंबई, सोम-शनि सकाळी ८ ते रात्री १०):** `9152987821`"
        ),
        "audit_hdr": "तपासणी संभाव्यता आणि सुरक्षा अहवाल",
        "disclaimer": "टीप: हे प्राथमिक तपासणी साधन आहे, वैद्यकीय निदान नाही.",
        "hours_unit": "तास",
        "analyzing": "कोणताही वैयक्तिक डेटा न साठवता तुमच्या प्रतिसादांचे सुरक्षित विश्लेषण सुरू आहे...",
        "prob_hdr": "जोखीम स्तर संभाव्यता विश्लेषण",
        "override_badge": "सुरक्षा संरक्षण सक्रिय",
        "calibrated_badge": "जीवनशैली संतुलन मूल्यांकन",
        "tips_hdr": "तुमच्यासाठी उपयुक्त छोटे आरोग्य उपाय",
        "breathe_hdr": "४-७-८ शांत श्वसन व्यायाम",
        "breathe_sub": "वर्तुळाचे अनुसरण करा: श्वास घ्या (४ से.) -> थांबा (७ से.) -> सोडा (८ से.)",
        "breathe_label": "श्वास",
        "call_btn": "आता कॉल करा",
        "tip_sleep": "झोपेची काळजी: तुमची झोप ६ तासांपेक्षा कमी आहे. झोपण्यापूर्वी ३० मिनिटे आधी मोबाइल स्क्रीन बंद करण्याचा प्रयत्न करा.",
        "tip_exercise": "शारीरिक हालचाल: आठवड्यातून ३ दिवस फक्त २० मिनिटे चालण्यानेही मानसिक ताण लक्षणीयरीत्या कमी होतो.",
        "tip_stress": "ताण नियोजन: खालील ४-७-८ श्वसन व्यायाम करा आणि अभ्यास किंवा करिअरचे काम २५ मिनिटांच्या छोट्या टप्प्यांत विभागा.",
        "tip_connect": "संवाद साधा: जवळचा मित्र, कुटुंबातील सदस्य किंवा टेली-मानस (14416) सारख्या मोफत हेल्पलाइनशी मोकळेपणाने बोला.",
        "tip_healthy": "उत्तम सवयी: तुमची जीवनशैली संतुलित दिसत आहे. नियमित झोप, व्यायाम आणि मित्रांशी संवाद असाच सुरू ठेवा.",
        "q1": "१. तुमचे महाविद्यालय किंवा घर प्रामुख्याने कोणत्या भागात आहे?",
        "q2": "२. तुमचा सध्याचा शैक्षणिक स्तर / अभ्यासक्रम कोणता आहे?",
        "q3": "३. महाविद्यालयादरम्यान तुमची सध्याची राहण्याची व्यवस्था काय आहे?",
        "q4": "४. ताण किंवा भावना व्यक्त करताना कोणती भाषा सर्वात नैसर्गिक वाटते?",
        "q5": "५. शालेय भाषेच्या तुलनेत इंग्रजीतून शिकताना किंवा सादरीकरण करताना किती ताण येतो? (१-५)",
        "q6": "६. मागील २ आठवड्यांतील दररोजची सरासरी झोप",
        "q7": "७. दररोजचा मनोरंजनासाठी स्क्रीन टाइम (सोशल मीडिया, रील्स, गेमिंग)",
        "q8": "८. आठवड्यातून किती दिवस तुम्ही व्यायाम, खेळ किंवा २०+ मिनिटे चालता?",
        "q9": "९. शैक्षणिक, परीक्षा आणि प्लेसमेंटचा ताण पातळी (१-१०)",
        "q10": "१०. आर्थिक किंवा कौटुंबिक अपेक्षांचा ताण (१-१०)",
        "q11": "११. समवयस्कांशी तुलना, सोशल मीडिया FOMO किंवा एकटेपणाचा ताण (१-१०)",
        "q12": "१२. मागील महिन्यात भावनिक ताणामुळे अभ्यासात किंवा वर्गात लक्ष केंद्रित करण्यात किती वेळा अडथळा आला?",
        "q13": "१३. जास्त ताण आल्यावर तुम्ही सहसा कसे सामोरे जाता?",
        "q14": "१४. गंभीर भावनिक संकटात तुम्ही सर्वप्रथम कोणाशी संपर्क साधाल?",
        "q15": "१५. तुमच्या महाविद्यालयात सहज उपलब्ध मानसिक आरोग्य समुपदेशक आहेत का?",
        "q16": "१६. व्यावसायिक मदत घेण्यापासून विद्यार्थ्यांना रोखणारे सर्वात मोठे अडथळे कोणते?",
        "q17": "१७. १००% निनावी व प्रादेशिक भाषेतील स्व-तपासणी साधन वापरण्यास तुम्ही किती सोयीस्कर आहात? (%)",
        "q18": "१८. विद्यार्थी कल्याण प्लॅटफॉर्मवर कोणती वैशिष्ट्ये खरोखर उपयुक्त ठरतील?",
    },
    LANG_HI: {
        "title": "गुमनाम छात्र मानसिक स्वास्थ्य जांच",
        "subtitle": "100% गुमनाम | कोई व्यक्तिगत डेटा संग्रहीत नहीं | प्रारंभिक जांच व सहायता मार्गदर्शन",
        "privacy": "गोपनीयता गारंटी: यह टूल आपका नाम, ईमेल, रोल नंबर या फोन नंबर एकत्र नहीं करता है।",
        "sec_demo": "खंड A: शैक्षणिक और आवास संदर्भ",
        "sec_life": "खंड B: जीवनशैली और तनाव संकेतक",
        "sec_barriers": "खंड C: मुकाबला करने के तरीके और बाधाएं",
        "submit": "गुमनाम जांच शुरू करें",
        "low_msg": "अपनी स्वस्थ नींद, व्यायाम और मित्रों से संवाद की आदतें जारी रखें।",
        "mod_msg": "शुरुआती तनाव के संकेत हैं। विश्राम अभ्यास अपनाएं और किसी विश्वसनीय मित्र या काउंसलर से बात करें।",
        "high_msg": "उच्च मानसिक तनाव पाया गया है। कृपया तुरंत निःशुल्क और गोपनीय सहायता लें।",
        "helpline_hdr": "24/7 निःशुल्क और गोपनीय हेल्पलाइन (भारत)",
        "helpline_lines": (
            "- **टेली-मानस (भारत सरकार, 24/7 बहुभाषी):** `14416` या `1800-891-4416` पर कॉल करें\n"
            "- **वंद्रेवाला फाउंडेशन (24/7):** `+91 9999 666 555`\n"
            "- **आई-कॉल (TISS मुंबई, सोम-शनि सुबह 8 से रात 10):** `9152987821`"
        ),
        "audit_hdr": "जांच संभावनाएं और सुरक्षा ऑडिट",
        "disclaimer": "अस्वीकरण: यह एक प्रारंभिक स्क्रीनिंग प्रोटोटाइप है, चिकित्सकीय निदान नहीं।",
        "hours_unit": "घंटे",
        "analyzing": "बिना कोई व्यक्तिगत डेटा सहेजे आपके उत्तरों का सुरक्षित विश्लेषण हो रहा है...",
        "prob_hdr": "मॉडल जोखिम स्तर संभाव्यता विश्लेषण",
        "override_badge": "सुरक्षा ओवरराइड सक्रिय",
        "calibrated_badge": "जीवनशैली संतुलन मूल्यांकन",
        "tips_hdr": "आपके लिए व्यक्तिगत कल्याण सुझाव",
        "breathe_hdr": "4-7-8 शांत श्वास अभ्यास",
        "breathe_sub": "गोले का अनुसरण करें: सांस लें (4 से.) -> रोकें (7 से.) -> छोड़ें (8 से.)",
        "breathe_label": "श्वास",
        "call_btn": "अभी कॉल करें",
        "tip_sleep": "नींद सहायता: आपकी नींद 6 घंटे से कम है। सोने से 30 मिनट पहले स्क्रीन और रील्स से दूरी बनाने का प्रयास करें।",
        "tip_exercise": "शारीरिक गतिविधि: सप्ताह में 3 दिन केवल 20 मिनट की सैर भी मानसिक तनाव को काफी कम करती है।",
        "tip_stress": "तनाव प्रबंधन: नीचे दिया गया 4-7-8 श्वास चक्र अपनाएं और परीक्षा या करियर के काम को छोटे 25-मिनट के हिस्से में बांटें।",
        "tip_connect": "जुड़ाव बनाए रखें: किसी विश्वसनीय मित्र, परिवार के सदस्य या टेली-मानस (14416) जैसी मुफ्त गोपनीय हेल्पलाइन से बात करें।",
        "tip_healthy": "बहुत बढ़िया: आपकी जीवनशैली संतुलित दिख रही है। नियमित नींद, व्यायाम और सामाजिक जुड़ाव बनाए रखें।",
        "q1": "1. आपका कॉलेज या घर मुख्य रूप से किस क्षेत्र में स्थित है?",
        "q2": "2. आपका वर्तमान शैक्षणिक स्तर / अध्ययन वर्ष क्या है?",
        "q3": "3. कॉलेज के दौरान आपकी वर्तमान रहने की व्यवस्था क्या है?",
        "q4": "4. तनाव या भावनाएं व्यक्त करते समय कौन-सी भाषा सबसे स्वाभाविक लगती है?",
        "q5": "5. स्कूली भाषा की तुलना में अंग्रेजी में पढ़ने या प्रस्तुत करने से कितना तनाव होता है? (1-5)",
        "q6": "6. पिछले 2 सप्ताह की औसत दैनिक नींद",
        "q7": "7. मनोरंजन के लिए औसत दैनिक स्क्रीन समय (सोशल मीडिया, रील्स, गेमिंग)",
        "q8": "8. सप्ताह में कितने दिन आप व्यायाम, खेल या 20+ मिनट की सैर करते हैं?",
        "q9": "9. शैक्षणिक, परीक्षा और प्लेसमेंट दबाव का स्तर (1-10)",
        "q10": "10. वित्तीय या पारिवारिक अपेक्षाओं का तनाव (1-10)",
        "q11": "11. साथियों से तुलना, सोशल मीडिया FOMO या अकेलेपन का तनाव (1-10)",
        "q12": "12. पिछले महीने भावनात्मक तनाव ने पढ़ाई या कक्षाओं में ध्यान लगाने में कितनी बार बाधा डाली?",
        "q13": "13. अत्यधिक तनाव होने पर आप आमतौर पर कैसे निपटते हैं?",
        "q14": "14. गंभीर भावनात्मक संकट में आप सबसे पहले किससे संपर्क करेंगे?",
        "q15": "15. क्या आपके कॉलेज में सुलभ मानसिक स्वास्थ्य काउंसलर उपलब्ध हैं?",
        "q16": "16. पेशेवर मदद लेने से छात्रों को रोकने वाली सबसे बड़ी बाधाएं क्या हैं?",
        "q17": "17. 100% गुमनाम क्षेत्रीय-भाषा स्व-जांच टूल का उपयोग करने में आप कितने सहज हैं? (%)",
        "q18": "18. छात्र कल्याण मंच में कौन-सी सुविधाएं वास्तव में उपयोगी होंगी?",
    },
}

RISK_LABELS_I18N: Dict[int, Dict[str, str]] = {
    0: {LANG_EN: "Low Risk", LANG_MR: "कमी जोखीम (Low Risk)", LANG_HI: "कम जोखिम (Low Risk)"},
    1: {LANG_EN: "Moderate Risk", LANG_MR: "मध्यम जोखीम (Moderate Risk)", LANG_HI: "मध्यम जोखिम (Moderate Risk)"},
    2: {LANG_EN: "High Risk", LANG_MR: "उच्च जोखीम (High Risk)", LANG_HI: "उच्च जोखिम (High Risk)"},
}

OPTION_I18N: Dict[str, Dict[str, str]] = {
    # Q1 Geography
    "Urban / Metro - Major City / Metropolitan Area": {
        LANG_MR: "शहरी / महानगर - मोठे शहर",
        LANG_HI: "शहरी / महानगर - बड़ा शहर",
    },
    "Semi-Urban - Tier-2 / Tier-3 Town or Suburb": {
        LANG_MR: "निम-शहरी - टियर-२ / टियर-३ शहर किंवा उपनगर",
        LANG_HI: "अर्ध-शहरी - टियर-2 / टियर-3 कस्बा या उपनगर",
    },
    "Rural Area - Village / Gram Panchayat / Taluka": {
        LANG_MR: "ग्रामीण भाग - गाव / ग्रामपंचायत / तालुका",
        LANG_HI: "ग्रामीण क्षेत्र - गांव / ग्राम पंचायत / तालुका",
    },
    # Q2 Academic Level
    "First Year Undergraduate (UG)": {
        LANG_MR: "प्रथम वर्ष पदवी (UG First Year)",
        LANG_HI: "प्रथम वर्ष स्नातक (UG First Year)",
    },
    "Second Year Undergraduate (UG)": {
        LANG_MR: "द्वितीय वर्ष पदवी (UG Second Year)",
        LANG_HI: "द्वितीय वर्ष स्नातक (UG Second Year)",
    },
    "Third / Final Year Undergraduate (UG)": {
        LANG_MR: "तृतीय / अंतिम वर्ष पदवी (UG Final Year)",
        LANG_HI: "तृतीय / अंतिम वर्ष स्नातक (UG Final Year)",
    },
    "Postgraduate - First Year (MCA / MBA / MSc / MA)": {
        LANG_MR: "पदव्युत्तर प्रथम वर्ष (MCA / MBA / MSc / MA)",
        LANG_HI: "स्नातकोत्तर प्रथम वर्ष (MCA / MBA / MSc / MA)",
    },
    "Postgraduate - Final Year / Research": {
        LANG_MR: "पदव्युत्तर अंतिम वर्ष / संशोधन",
        LANG_HI: "स्नातकोत्तर अंतिम वर्ष / शोध",
    },
    # Q3 Living Arrangement
    "Day Scholar (Living with Family)": {
        LANG_MR: "कुटुंबासोबत राहणारे (Day Scholar)",
        LANG_HI: "परिवार के साथ रहने वाले (Day Scholar)",
    },
    "Rented Flat with Friends / Roommates": {
        LANG_MR: "मित्रांसोबत भाड्याचा फ्लॅट / रूममेट्स",
        LANG_HI: "दोस्तों / रूममेट्स के साथ किराए का फ्लैट",
    },
    "Hostel / PG (Away from Home)": {
        LANG_MR: "वसतिगृह / पीजी (घरापासून दूर)",
        LANG_HI: "हॉस्टल / पीजी (घर से दूर)",
    },
    "Long Daily Commute (More than 2 hours round-trip)": {
        LANG_MR: "दररोजचा लांबचा प्रवास (येण्या-जाण्यास २+ तास)",
        LANG_HI: "लंबा दैनिक सफर (आने-जाने में 2+ घंटे)",
    },
    # Q4 Language Preference
    "Hinglish / Mixed (Marathi-English or Hindi-English)": {
        LANG_MR: "हिंग्लिश / मिश्र (मराठी-इंग्रजी किंवा हिंदी-इंग्रजी)",
        LANG_HI: "हिंग्लिश / मिश्रित (हिंदी-अंग्रेजी या मराठी-अंग्रेजी)",
    },
    "Regional Language (Marathi / Hindi / Mother Tongue)": {
        LANG_MR: "प्रादेशिक भाषा (मराठी / हिंदी / मातृभाषा)",
        LANG_HI: "क्षेत्रीय भाषा (हिंदी / मराठी / मातृभाषा)",
    },
    "English Only": {
        LANG_MR: "फक्त इंग्रजी",
        LANG_HI: "केवल अंग्रेजी",
    },
    # Q7 Screen Time
    "Less than 1 hour per day": {
        LANG_MR: "दररोज १ तासापेक्षा कमी",
        LANG_HI: "प्रतिदिन 1 घंटे से कम",
    },
    "1 to 3 hours per day": {
        LANG_MR: "दररोज १ ते ३ तास",
        LANG_HI: "प्रतिदिन 1 से 3 घंटे",
    },
    "3 to 5 hours per day": {
        LANG_MR: "दररोज ३ ते ५ तास",
        LANG_HI: "प्रतिदिन 3 से 5 घंटे",
    },
    "More than 5 hours per day": {
        LANG_MR: "दररोज ५ तासांपेक्षा जास्त",
        LANG_HI: "प्रतिदिन 5 घंटे से अधिक",
    },
    # Q8 Exercise
    "0 days (Rarely or never)": {
        LANG_MR: "० दिवस (क्वचितच किंवा कधीही नाही)",
        LANG_HI: "0 दिन (शायद ही कभी या बिल्कुल नहीं)",
    },
    "1 to 2 days per week": {
        LANG_MR: "आठवड्यातून १ ते २ दिवस",
        LANG_HI: "सप्ताह में 1 से 2 दिन",
    },
    "3 to 4 days per week": {
        LANG_MR: "आठवड्यातून ३ ते ४ दिवस",
        LANG_HI: "सप्ताह में 3 से 4 दिन",
    },
    "5 or more days per week": {
        LANG_MR: "आठवड्यातून ५ किंवा अधिक दिवस",
        LANG_HI: "सप्ताह में 5 या अधिक दिन",
    },
    # Q12 Interference
    "Never": {
        LANG_MR: "कधीही नाही",
        LANG_HI: "कभी नहीं",
    },
    "Rarely (Once or twice a month)": {
        LANG_MR: "क्वचितच (महिन्यातून एकदा किंवा दोनदा)",
        LANG_HI: "कदाचित ही (महीने में एक या दो बार)",
    },
    "Sometimes (1 to 2 days a week)": {
        LANG_MR: "कधीकधी (आठवड्यातून १ ते २ दिवस)",
        LANG_HI: "कभी-कभी (सप्ताह में 1 से 2 दिन)",
    },
    "Frequently (3 or more days a week)": {
        LANG_MR: "वारंवार (आठवड्यातून ३ किंवा अधिक दिवस)",
        LANG_HI: "अक्सर (सप्ताह में 3 या अधिक दिन)",
    },
    # Q13 Coping
    "Sleeping or isolating myself from others": {
        LANG_MR: "झोपणे किंवा इतरांपासून स्वतःला वेगळे ठेवणे",
        LANG_HI: "सो जाना या दूसरों से खुद को अलग कर लेना",
    },
    "Keeping it bottled up and focusing on work": {
        LANG_MR: "मनातच ठेवणे आणि कामावर लक्ष केंद्रित करणे",
        LANG_HI: "मन में दबाकर रखना और काम पर ध्यान देना",
    },
    "Praying, meditation, or spiritual practices": {
        LANG_MR: "प्रार्थना, ध्यान किंवा आध्यात्मिक सराव",
        LANG_HI: "प्रार्थना, ध्यान या आध्यात्मिक अभ्यास",
    },
    "Exercising, playing sports, or going for a walk": {
        LANG_MR: "व्यायाम करणे, खेळणे किंवा फिरायला जाणे",
        LANG_HI: "व्यायाम करना, खेलना या टहलने जाना",
    },
    "Talking to close friends, classmates, or siblings": {
        LANG_MR: "जवळचे मित्र, वर्गमित्र किंवा भावंडांशी बोलणे",
        LANG_HI: "करीबी दोस्तों, सहपाठियों या भाई-बहनों से बात करना",
    },
    "Listening to music, watching movies, or scrolling social media": {
        LANG_MR: "संगीत ऐकणे, चित्रपट पाहणे किंवा सोशल मीडिया स्क्रोल करणे",
        LANG_HI: "संगीत सुनना, फिल्में देखना या सोशल मीडिया स्क्रॉल करना",
    },
    # Q14 Crisis Reach
    "Close Friend / College Peer": {
        LANG_MR: "जवळचा मित्र / महाविद्यालयीन सहकारी",
        LANG_HI: "करीबी दोस्त / कॉलेज सहपाठी",
    },
    "Parents / Family Member": {
        LANG_MR: "आई-वडील / कुटुंबातील सदस्य",
        LANG_HI: "माता-पिता / परिवार का सदस्य",
    },
    "No One - I would prefer to handle it completely alone": {
        LANG_MR: "कोणीही नाही - मी ते पूर्णपणे एकट्याने हाताळणे पसंत करेन",
        LANG_HI: "कोई नहीं - मैं इसे पूरी तरह अकेले संभालना पसंद करूंगा",
    },
    "College Faculty / Mentor / Counselor": {
        LANG_MR: "प्राध्यापक / मार्गदर्शक / समुपदेशक",
        LANG_HI: "कॉलेज शिक्षक / मेंटर / काउंसलर",
    },
    "An Anonymous Online Helpline or Self-Help Tool": {
        LANG_MR: "निनावी ऑनलाइन हेल्पलाइन किंवा स्व-मदत साधन",
        LANG_HI: "एक गुमनाम ऑनलाइन हेल्पलाइन या स्व-सहायता टूल",
    },
    # Q15 Counselor Access
    "Yes, Active Counselor (And I know how to book a session)": {
        LANG_MR: "होय, सक्रिय समुपदेशक आहेत (आणि सत्र कसे बुक करायचे ते मला माहित आहे)",
        LANG_HI: "हां, सक्रिय काउंसलर हैं (और मुझे सत्र बुक करना आता है)",
    },
    "Not Sure / Never Informed": {
        LANG_MR: "खात्री नाही / कधीही माहिती दिली नाही",
        LANG_HI: "निश्चित नहीं / कभी सूचित नहीं किया गया",
    },
    "Yes, Counselor Exists (But the process feels awkward or unclear)": {
        LANG_MR: "होय, समुपदेशक आहेत (पण प्रक्रिया अवघडलेली किंवा अस्पष्ट वाटते)",
        LANG_HI: "हां, काउंसलर हैं (लेकिन प्रक्रिया असहज या अस्पष्ट लगती है)",
    },
    "No Counselor on Campus": {
        LANG_MR: "कॅम्पसवर समुपदेशक नाहीत",
        LANG_HI: "कैंपस में कोई काउंसलर नहीं है",
    },
    # Q16 Barriers
    'Social Stigma ("Lok kay mahntil/Log Kya Kahenge" / Fear of being labeled)': {
        LANG_MR: 'सामाजिक कलंक ("लोक काय म्हणतील" / लेबल लागण्याची भीती)',
        LANG_HI: 'सामाजिक कलंक ("लोग क्या कहेंगे" / लेबल लगने का डर)',
    },
    "Fear of Parents or Faculty finding out": {
        LANG_MR: "पालकांना किंवा प्राध्यापकांना समजण्याची भीती",
        LANG_HI: "माता-पिता या शिक्षकों को पता चलने का डर",
    },
    "Language Barrier (Most apps/counselors only use formal English)": {
        LANG_MR: "भाषेचा अडथळा (बहुतेक अॅप्स/समुपदेशक फक्त औपचारिक इंग्रजी वापरतात)",
        LANG_HI: "भाषा की बाधा (अधिकांश ऐप/काउंसलर केवल औपचारिक अंग्रेजी उपयोग करते हैं)",
    },
    "High Cost of Therapy / Counseling sessions": {
        LANG_MR: "थेरपी / समुपदेशन सत्रांचा जास्त खर्च",
        LANG_HI: "थेरेपी / काउंसलिंग सत्रों की अधिक लागत",
    },
    "Doubt about whether counseling actually helps": {
        LANG_MR: "समुपदेशनाने खरोखर फायदा होतो का याबद्दल शंका",
        LANG_HI: "संदेह कि काउंसलिंग वास्तव में मदद करती है या नहीं",
    },
    "No Local Counselors nearby (Especially in rural/semi-urban areas)": {
        LANG_MR: "जवळपास स्थानिक समुपदेशक उपलब्ध नाहीत (विशेषतः ग्रामीण/निम-शहरी भागात)",
        LANG_HI: "आस-पास कोई स्थानीय काउंसलर नहीं (विशेषकर ग्रामीण/अर्ध-शहरी क्षेत्रों में)",
    },
    "Poor Internet Connectivity or Heavy/Complex Apps": {
        LANG_MR: "कमकुवत इंटरनेट कनेक्टिव्हिटी किंवा जड/किचकट अॅप्स",
        LANG_HI: "कमजोर इंटरनेट कनेक्टिविटी या भारी/जटिल ऐप",
    },
    # Q18 Useful Features
    "100% Anonymous Self-Check Assessments (No login/email required)": {
        LANG_MR: "१००% निनावी स्व-तपासणी मूल्यांकन (लॉगिन/ईमेल आवश्यक नाही)",
        LANG_HI: "100% गुमनाम स्व-जांच मूल्यांकन (लॉगिन/ईमेल की आवश्यकता नहीं)",
    },
    "AI Chat Companion for venting without judgment": {
        LANG_MR: "कोणत्याही जजमेंटशिवाय मन मोकळे करण्यासाठी एआय चॅट साथी",
        LANG_HI: "बिना किसी जजमेंट के मन की बात कहने के लिए एआई चैट साथी",
    },
    "2-Minute Exam Anxiety & Sleep Relaxation Audio/Exercises": {
        LANG_MR: "२ मिनिटांचा परीक्षा ताण व झोप विश्रांती ऑडिओ/व्यायाम",
        LANG_HI: "2 मिनट का परीक्षा चिंता और नींद विश्राम ऑडियो/अभ्यास",
    },
    "Support in Marathi, Hindi, and Hinglish": {
        LANG_MR: "मराठी, हिंदी आणि हिंग्लिशमध्ये सहाय्य",
        LANG_HI: "मराठी, हिंदी और हिंग्लिश में सहायता",
    },
    "Direct one-tap access to free Government Helplines (like Tele-MANAS)": {
        LANG_MR: "मोफत सरकारी हेल्पलाइनवर (जसे की टेली-मानस) थेट एक-टॅप प्रवेश",
        LANG_HI: "मुफ्त सरकारी हेल्पलाइन (जैसे टेली-मानस) तक सीधा वन-टैप एक्सेस",
    },
    "Lightweight web app that works smoothly on slow mobile data": {
        LANG_MR: "मंद मोबाइल डेटावरही सहज चालणारे हलके वेब अॅप",
        LANG_HI: "धीमे मोबाइल डेटा पर भी आसानी से चलने वाला हल्का वेब ऐप",
    },
}


def translate_option(canonical_option: str, lang: str) -> str:
    """Return localized answer label while preserving canonical English value."""
    if lang == LANG_EN:
        return canonical_option
    return OPTION_I18N.get(canonical_option, {}).get(lang, canonical_option)
