"""
The sentences the matcher writes ("why you match" and "why you don't"),
in English, Hindi and Marathi. {placeholders} are filled in by the matcher.
Ask a Hindi and a Marathi speaker in the team to read these once.
"""

TEMPLATES = {
    "en": {
        "state_ok": "Open to students from {state}",
        "state_fail": "Only for students from {allowed}",
        "income_ok": "Family income {income} is within the {limit} limit",
        "income_fail": "Family income is {over} above the {limit} limit",
        "category_ok": "Open to the {category} category",
        "category_fail": "Only for these categories: {allowed}",
        "minority_ok": "For students from a minority community",
        "minority_fail": "Only for students from a minority community",
        "gender_ok": "For {gender} students",
        "gender_fail": "Only for {allowed} students",
        "pwd_ok": "For students with a disability of 40% or more",
        "pwd_fail": "Only for students with a disability of 40% or more",
        "course_ok": "Covers your course level ({course})",
        "course_fail": "Only for these course levels: {allowed}",
        "stream_ok": "Covers your stream ({stream})",
        "stream_fail": "Only for these streams: {allowed}",
        "marks_ok": "Your marks {marks}% meet the {min}% cut-off",
        "marks_fail": "Needs {min}% marks; you are {short} marks short",
        "first_year_ok": "For students in the first year of their course",
        "first_year_fail": "Only for first-year students",
        "or": " or ",
    },
    "hi": {
        "state_ok": "{state} के छात्रों के लिए खुली",
        "state_fail": "केवल {allowed} के छात्रों के लिए",
        "income_ok": "पारिवारिक आय {income}, सीमा {limit} के भीतर है",
        "income_fail": "पारिवारिक आय सीमा {limit} से {over} अधिक है",
        "category_ok": "{category} श्रेणी के लिए खुली",
        "category_fail": "केवल इन श्रेणियों के लिए: {allowed}",
        "minority_ok": "अल्पसंख्यक समुदाय के छात्रों के लिए",
        "minority_fail": "केवल अल्पसंख्यक समुदाय के छात्रों के लिए",
        "gender_ok": "{gender} छात्रों के लिए",
        "gender_fail": "केवल {allowed} छात्रों के लिए",
        "pwd_ok": "40% या अधिक दिव्यांगता वाले छात्रों के लिए",
        "pwd_fail": "केवल 40% या अधिक दिव्यांगता वाले छात्रों के लिए",
        "course_ok": "आपका कोर्स स्तर ({course}) शामिल है",
        "course_fail": "केवल इन कोर्स स्तरों के लिए: {allowed}",
        "stream_ok": "आपकी स्ट्रीम ({stream}) शामिल है",
        "stream_fail": "केवल इन स्ट्रीम के लिए: {allowed}",
        "marks_ok": "आपके {marks}% अंक {min}% की न्यूनतम सीमा पूरी करते हैं",
        "marks_fail": "{min}% अंक चाहिए; आप {short}% पीछे हैं",
        "first_year_ok": "कोर्स के पहले वर्ष के छात्रों के लिए",
        "first_year_fail": "केवल पहले वर्ष के छात्रों के लिए",
        "or": " या ",
    },
    "mr": {
        "state_ok": "{state} मधील विद्यार्थ्यांसाठी खुली",
        "state_fail": "फक्त {allowed} मधील विद्यार्थ्यांसाठी",
        "income_ok": "कौटुंबिक उत्पन्न {income}, मर्यादा {limit} च्या आत आहे",
        "income_fail": "कौटुंबिक उत्पन्न मर्यादा {limit} पेक्षा {over} जास्त आहे",
        "category_ok": "{category} प्रवर्गासाठी खुली",
        "category_fail": "फक्त या प्रवर्गांसाठी: {allowed}",
        "minority_ok": "अल्पसंख्याक समुदायातील विद्यार्थ्यांसाठी",
        "minority_fail": "फक्त अल्पसंख्याक समुदायातील विद्यार्थ्यांसाठी",
        "gender_ok": "{gender} विद्यार्थ्यांसाठी",
        "gender_fail": "फक्त {allowed} विद्यार्थ्यांसाठी",
        "pwd_ok": "40% किंवा अधिक दिव्यांगत्व असलेल्या विद्यार्थ्यांसाठी",
        "pwd_fail": "फक्त 40% किंवा अधिक दिव्यांगत्व असलेल्या विद्यार्थ्यांसाठी",
        "course_ok": "तुमचा अभ्यासक्रम स्तर ({course}) समाविष्ट आहे",
        "course_fail": "फक्त या अभ्यासक्रम स्तरांसाठी: {allowed}",
        "stream_ok": "तुमची शाखा ({stream}) समाविष्ट आहे",
        "stream_fail": "फक्त या शाखांसाठी: {allowed}",
        "marks_ok": "तुमचे {marks}% गुण {min}% किमान मर्यादा पूर्ण करतात",
        "marks_fail": "{min}% गुण आवश्यक; तुम्ही {short}% मागे आहात",
        "first_year_ok": "अभ्यासक्रमाच्या पहिल्या वर्षातील विद्यार्थ्यांसाठी",
        "first_year_fail": "फक्त पहिल्या वर्षाच्या विद्यार्थ्यांसाठी",
        "or": " किंवा ",
    },
}

# How dropdown values are shown inside sentences in each language.
VALUE_LABELS = {
    "hi": {
        "Female": "छात्रा", "Male": "छात्र", "Other": "अन्य",
        "Class 9-10": "कक्षा 9-10", "Class 11-12": "कक्षा 11-12", "Diploma": "डिप्लोमा",
        "UG": "स्नातक", "PG": "स्नातकोत्तर", "PhD": "पीएचडी",
        "Engineering": "इंजीनियरिंग", "Medical": "मेडिकल", "Science": "विज्ञान",
        "Commerce": "वाणिज्य", "Arts": "कला",
        "General": "सामान्य", "EWS": "ईडब्ल्यूएस", "OBC": "ओबीसी", "SC": "एससी", "ST": "एसटी",
        "Maharashtra": "महाराष्ट्र",
    },
    "mr": {
        "Female": "विद्यार्थिनी", "Male": "विद्यार्थी", "Other": "इतर",
        "Class 9-10": "इयत्ता 9-10", "Class 11-12": "इयत्ता 11-12", "Diploma": "पदविका",
        "UG": "पदवी", "PG": "पदव्युत्तर", "PhD": "पीएचडी",
        "Engineering": "अभियांत्रिकी", "Medical": "वैद्यकीय", "Science": "विज्ञान",
        "Commerce": "वाणिज्य", "Arts": "कला",
        "General": "खुला", "EWS": "ईडब्ल्यूएस", "OBC": "ओबीसी", "SC": "अनुसूचित जाती", "ST": "अनुसूचित जमाती",
        "Maharashtra": "महाराष्ट्र",
    },
    "en": {
        "Female": "female", "Male": "male", "Other": "other",
        "UG": "undergraduate (UG)", "PG": "postgraduate (PG)",
    },
}


def label(value, lang):
    return VALUE_LABELS.get(lang, {}).get(value, value)


def join_labels(values, lang):
    return TEMPLATES[lang]["or"].join(label(v, lang) for v in values)


def inr(amount):
    """Format a number the Indian way: 180000 -> '₹1,80,000'."""
    n = int(round(amount))
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        s = ",".join(groups) + "," + tail
    return ("-" if n < 0 else "") + "₹" + s


def say(lang, key, **params):
    return TEMPLATES[lang][key].format(**params)
