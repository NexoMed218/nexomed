import streamlit as st
from datetime import datetime, timedelta, timezone
from google import genai
from google.genai import types
import json

st.set_page_config(page_title="NexoMed - Triaje Multilingüe", page_icon="🏥", layout="wide")
ZONA_MX = timezone(timedelta(hours=-6))
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

@st.cache_resource
def obtener_cola_global():
    return []

cola_global = obtener_cola_global()

TRADUCCIONES = {
    "Español": {
        "bandera": "🇲🇽  Español", "subtitulo": "Tu puente de comunicación médica",
        "instruccion": "Seleccione su nivel de malestar:",
        "verde": "🟢 Malestar Leve", "amarillo": "🟡 Malestar Moderado", "rojo": "🔴 EMERGENCIA INMEDIATA",
        "msg_rojo": "🚨 ALERTA ENVIADA AL MÉDICO. Permanezca en su lugar.",
        "msg_mic": "🎙️ Describa sus síntomas por voz o escríbalos abajo:",
        "placeholder": "Ej. Me duele mucho la cabeza...", "btn_enviar": "Enviar al médico",
        "procesando": "⏳ Escuchando y traduciendo síntomas...",
        "msg_exito": "✅ Síntomas enviados y traducidos al doctor.", "msg_vacio": "⚠️ Escriba o grabe sus síntomas.",
        "modo_kids": "🧸 Modo Infantil / Pediátrico",
        "kids_inst": "🧸 ¿Cómo te sientes hoy? Toca una carita:",
        "kids_rojo": "😭 Me siento MUY mal (Emergencia)",
        "kids_amarillo": "😟 Me duele mucho",
        "kids_verde": "🙂 Me duele poquito",
        "kids_donde": "Toca dónde te duele (opcional):",
        "kids_partes": ["🤕 Cabeza", "🤢 Pancita", "🤒 Fiebre / Garganta", "🩹 Golpe / Brazo"]
    },
    "English": {
        "bandera": "🇺🇸 English", "subtitulo": "Your medical communication bridge",
        "instruccion": "Select your level of discomfort:",
        "verde": "🟢 Mild Discomfort", "amarillo": "🟡 Moderate Discomfort", "rojo": "🔴 IMMEDIATE EMERGENCY",
        "msg_rojo": "🚨 ALERT SENT TO DOCTOR. Stay where you are.",
        "msg_mic": "🎙️ Describe your symptoms by voice or text:",
        "placeholder": "E.g. Severe headache...", "btn_enviar": "Send to doctor",
        "procesando": "⏳ Listening and translating symptoms...",
        "msg_exito": "✅ Symptoms sent and translated.", "msg_vacio": "⚠️ Write or record symptoms.",
        "modo_kids": "🧸 Kids / Pediatric Mode",
        "kids_inst": "🧸 How do you feel today? Tap a face:",
        "kids_rojo": "😭 I feel VERY bad (Emergency)",
        "kids_amarillo": "😟 It hurts a lot",
        "kids_verde": "🙂 It hurts a little bit",
        "kids_donde": "Tap where it hurts (optional):",
        "kids_partes": ["🤕 Head", "🤢 Tummy", "🤒 Fever / Throat", "🩹 Bump / Arm"]
    },
    "Náhuatl": {
        "bandera": "NAH Náhuatl", "subtitulo": "Motlahtolpalehuiliz tlen pahpatiliztli",
        "instruccion": "Xikpejpena kenijkatsa timokokoa:",
        "verde": "🟢 Tsikitsin kokolistli", "amarillo": "🟡 Tlahko kokolistli", "rojo": "🔴 NIMAN TLAPALEHUILISTLI",
        "msg_rojo": "🚨 YOTLATITLANKEH TLAHTOLI IPAN TEPATIANI. Ximokahua nikan.",
        "msg_mic": "🎙️ Xikijto tlen timokokoa ika motlahtol o xikijkuilo nikan:",
        "placeholder": "Ej. Nechkokoa notsontekon...", "btn_enviar": "Tlatitlani ipan tepatiani",
        "procesando": "⏳ Tikakij uan tikpatlaj motlahtol...",
        "msg_exito": "✅ Yotlatitlankeh motlahtol ipan tepatiani.", "msg_vacio": "⚠️ Xikijkuilo o xikijto tlen timokokoa.",
        "modo_kids": "🧸 Konemej (Modo Infantil)",
        "kids_inst": "🧸 ¿Kenijkatsa timomati axkan? Xiktsotsona se ixayakatl:",
        "kids_rojo": "😭 Neli nimokokoa miak (Niman tlapalehuilistli)",
        "kids_amarillo": "😟 Nechkokoa miak",
        "kids_verde": "🙂 Nechkokoa tsikitsin",
        "kids_donde": "¿Kampa mitzkokoa?:",
        "kids_partes": ["🤕 Tsontekontli", "🤢 Itetl (Pancita)", "🤒 Totonik (Fiebre)", "🩹 Kokolistli"]
    },
    "Hñähñu (Otomí)": {
        "bandera": "OTO Hñähñu", "subtitulo": "Ra ñäki pa ra 'ñethi",
        "instruccion": "Huahni te'ä gi tu:",
        "verde": "🟢 Ts'ʉtho ra ñ'u", "amarillo": "🟡 Madetho ra ñ'u", "rojo": "🔴 NT'A'MI PA RA 'ÑETHI",
        "msg_rojo": "🚨 XÄ MÄHNÄ RA 'ÑETHI. 'Bʉi gekua.",
        "msg_mic": "🎙️ Mää te gi tu ko ri ñäki o 'yot'i gekua:",
        "placeholder": "Ej. U ma ñäxu...", "btn_enviar": "Pehni ha ra 'ñethi",
        "procesando": "⏳ Di øde ne di pädihu ri ñäki...",
        "msg_exito": "✅ Xä mähni ha ra 'ñethi.", "msg_vacio": "⚠️ 'Yot'i o mää te gi tu.",
        "modo_kids": "🧸 Bätsi (Modo Infantil)",
        "kids_inst": "🧸 ¿Hanja gi senti nubya?:",
        "kids_rojo": "😭 Ndi u ndunthi (Nt'a'mi)",
        "kids_amarillo": "😟 U ndunthi",
        "kids_verde": "🙂 Ts'ʉtho ra ñ'u",
        "kids_donde": "¿Habu u?:",
        "kids_partes": ["🤕 Ñäxu", "🤢 Mbo'i (Pancita)", "🤒 Pa (Fiebre)", "🩹 'Yot'i"]
    },
    "한국어 (Coreano)": {
        "bandera": "🇰🇷 한국어", "subtitulo": "언어 장벽 없는 의료 소통 다리",
        "instruccion": "불편함의 정도를 선택하세요:",
        "verde": "🟢 가벼운 증상 (일반 진료)", "amarillo": "🟡 중간 정도 증상 (지속적인 통증)", "rojo": "🔴 즉각적인 응급 상황",
        "msg_rojo": "🚨 의사에게 긴급 알림이 전송되었습니다. 제자리에 계세요.",
        "msg_mic": "🎙️ 음성으로 증상을 말씀하시거나 아래에 입력하세요:",
        "placeholder": "예: 어제부터 머리가 너무 아픕니다...", "btn_enviar": "의사에게 전송",
        "procesando": "⏳ 증상을 듣고 번역하는 중...",
        "msg_exito": "✅ 증상이 의사에게 전송 및 번역되었습니다.", "msg_vacio": "⚠️ 증상을 입력하거나 녹음해 주세요.",
        "modo_kids": "🧸 어린이 모드 (Pediatric)",
        "kids_inst": "🧸 오늘 기분이 어때요? 표정을 눌러주세요:",
        "kids_rojo": "😭 너무 많이 아파요 (응급)",
        "kids_amarillo": "😟 많이 아파요",
        "kids_verde": "🙂 조금 아파요",
        "kids_donde": "어디가 아픈가요?:",
        "kids_partes": ["🤕 머리", "🤢 배", "🤒 열 / 목", "🩹 다쳤어요"]
    },
    "Français": {
        "bandera": "🇫🇷 Français", "subtitulo": "Votre pont de communication médicale",
        "instruccion": "Sélectionnez votre niveau d'inconfort :",
        "verde": "🟢 Inconfort Léger", "amarillo": "🟡 Inconfort Modéré", "rojo": "🔴 URGENCE IMMÉDIATE",
        "msg_rojo": "🚨 ALERTE ENVOYÉE AU MÉDECIN. Restez sur place.",
        "msg_mic": "🎙️ Décrivez vos symptômes :",
        "placeholder": "Ex. Mal à la tête...", "btn_enviar": "Envoyer",
        "procesando": "⏳ Écoute et traduction des symptômes...",
        "msg_exito": "✅ Symptômes envoyés et traduits.", "msg_vacio": "⚠️ Écrivez ou enregistrez vos symptômes.",
        "modo_kids": "🧸 Mode Enfant / Pédiatrique",
        "kids_inst": "🧸 Comment te sens-tu aujourd'hui ? Touche un visage :",
        "kids_rojo": "😭 J'ai TRÈS mal (Urgence)",
        "kids_amarillo": "😟 J'ai beaucoup mal",
        "kids_verde": "🙂 J'ai un petit peu mal",
        "kids_donde": "Touche où tu as mal :",
        "kids_partes": ["🤕 Tête", "🤢 Ventre", "🤒 Fièvre / Gorge", "🩹 Coup / Bras"]
    },
    "Mandarin": {
        "bandera": "🇨🇳 中文 (Mandarín)", "subtitulo": "医疗沟通桥梁",
        "instruccion": "请选择您的不适程度：",
        "verde": "🟢 轻度不适", "amarillo": "🟡 中度不适", "rojo": "🔴 紧急情况",
        "msg_rojo": "🚨 已向医生发送警报。请留在原地。",
        "msg_mic": "🎙️ 请语音或文字描述症状：",
        "placeholder": "例如：头疼...", "btn_enviar": "发送",
        "procesando": "⏳ 正在翻译症状...",
        "msg_exito": "✅ 已发送给医生。", "msg_vacio": "⚠️ 请填写或录制症状。",
        "modo_kids": "🧸 儿童模式 (Pediatric)",
        "kids_inst": "🧸 你今天感觉怎么样？点击一个表情：",
        "kids_rojo": "😭 我非常难受 (紧急)",
        "kids_amarillo": "😟 我很疼",
        "kids_verde": "🙂 我有一点疼",
        "kids_donde": "点击哪里疼：",
        "kids_partes": ["🤕 头疼", "🤢 肚子疼", "🤒 发烧 / 嗓子", "🩹 受伤 / 手臂"]
    },
    "Deutsch": {
        "bandera": "🇩🇪 Deutsch", "subtitulo": "Medizinische Kommunikationsbrücke",
        "instruccion": "Wählen Sie Ihren Beschwerdegrad:",
        "verde": "🟢 Leichte Beschwerden", "amarillo": "🟡 Mäßige Beschwerden", "rojo": "🔴 NOTFALL",
        "msg_rojo": "🚨 ALARM GESENDET. Bleiben Sie hier.",
        "msg_mic": "🎙️ Beschreiben Sie Ihre Symptome:",
        "placeholder": "Z.B. Kopfschmerzen...", "btn_enviar": "Senden",
        "procesando": "⏳ Symptome werden übersetzt...",
        "msg_exito": "✅ An den Arzt gesendet.", "msg_vacio": "⚠️ Bitte Symptome angeben.",
        "modo_kids": "🧸 Kindermodus (Pädiatrie)",
        "kids_inst": "🧸 Wie fühlst du dich heute? Tippe auf ein Gesicht:",
        "kids_rojo": "😭 Mir geht es SEHR schlecht (Notfall)",
        "kids_amarillo": "😟 Es tut sehr weh",
        "kids_verde": "🙂 Es tut ein bisschen weh",
        "kids_donde": "Tippe, wo es wehtut:",
        "kids_partes": ["🤕 Kopf", "🤢 Bauch", "🤒 Fieber / Hals", "🩹 Stoß / Arm"]
    },
    "Português": {
        "bandera": "🇧🇷 Português", "subtitulo": "Ponte de comunicação médica",
        "instruccion": "Selecione o nível de desconforto:",
        "verde": "🟢 Desconforto Leve", "amarillo": "🟡 Desconforto Moderado", "rojo": "🔴 EMERGÊNCIA",
        "msg_rojo": "🚨 ALERTA ENVIADO. Permaneça no local.",
        "msg_mic": "🎙️ Descreva os sintomas:",
        "placeholder": "Ex. Dor de cabeça...", "btn_enviar": "Enviar",
        "procesando": "⏳ Traduzindo sintomas...",
        "msg_exito": "✅ Enviado ao médico.", "msg_vacio": "⚠️ Escreva ou grave os sintomas.",
        "modo_kids": "🧸 Modo Infantil / Pediátrico",
        "kids_inst": "🧸 Como você está se sentindo hoje? Toque em uma carinha:",
        "kids_rojo": "😭 Estou muito mal (Emergência)",
        "kids_amarillo": "😟 Está doendo muito",
        "kids_verde": "🙂 Está doendo um pouquinho",
        "kids_donde": "Toque onde dói:",
        "kids_partes": ["🤕 Cabeça", "🤢 Barriguinha", "🤒 Febre / Garganta", "🩹 Machucado / Braço"]
    },
    "العربية (Árabe)": {
        "bandera": "🇸🇦 العربية", "subtitulo": "جسر التواصل الطبي بدون حواجز لغوية",
        "instruccion": "اختر مستوى الألم أو الانزعاج:",
        "verde": "🟢 انزعاج خفيف", "amarillo": "🟡 ألم متوسط مستمر", "rojo": "🔴 حالة طوارئ فورية",
        "msg_rojo": "🚨 تم إرسال تنبيه للطبيب. ابق في مكانك.",
"msg_mic": "🎙️ صف أعراضك بالصوت أو اكتبها أدناه:",
"placeholder": "مثال: أعاني من صداع شديد منذ أمس...", "btn_enviar": "إرسال للطبيب",
"procesando": "⏳ جاري الاستماع وترجمة الأعراض...",
"msg_exito": "✅ تم إرسال الأعراض وترجمتها للطبيب.", "msg_vacio": "⚠️ يرجى كتابة أو تسجيل الأعراض.",
"modo_kids": "🧸 وضع الأطفال (Pediatric)",
"kids_inst": "🧸 كيف تشعر اليوم؟ اضغط على وجه:",
"kids_rojo": "😭 أشعر بألم شديد جداً (طوارئ)",
"kids_amarillo": "😟 يؤلمني كثيراً",
"kids_verde": "🙂 يؤلمني قليلاً",
"kids_donde": "اضغط على مكان الألم:",
"kids_partes": ["🤕 الرأس", "🤢 البطن", "🤒 حمى / الحلق", "🩹 إصابة / الذراع"]
}
