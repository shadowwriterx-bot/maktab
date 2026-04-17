import streamlit as st
import pandas as pd

# 1. SAHIFA SOZLAMALARI
st.set_page_config(page_title="Smart School Pro", layout="wide")

# Parollar
ADMIN_KEY = "1030"
TEACHER_KEY = "1423"

# 2. MA'LUMOTLAR BAZASI (Session State orqali saqlash)
if 'students_db' not in st.session_state:
    # 5-dan 11-gacha sinflarni yaratish
    sinflar = [f"{i}-{j}" for i in range(5, 12) for j in ["A", "B"]]
    st.session_state.students_db = {sinf: [] for sinf in sinflar}

if 'teacher_status' not in st.session_state:
    st.session_state.teacher_status = {}

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

# 3. KIRISH QISMI
if not st.session_state.logged_in:
    st.title("🏫 Smart School - Monitoring System")
    fio = st.text_input("F.I.O ni kiriting:")
    parol = st.text_input("Maxfiy parolni kiriting:", type="password")
    
    if st.button("Tizimga kirish"):
        if parol == ADMIN_KEY:
            st.session_state.logged_in, st.session_state.role = True, "admin"
            st.rerun()
        elif parol == TEACHER_KEY and fio:
            st.session_state.logged_in, st.session_state.role, st.session_state.user = True, "teacher", fio
            if fio not in st.session_state.teacher_status:
                st.session_state.teacher_status[fio] = {"status": "🔴", "loc": "Noma'lum", "msg": ""}
            st.rerun()
        else:
            st.error("Parol xato yoki ismingizni kiritmadingiz!")

# 4. ADMIN PANELI
elif st.session_state.role == "admin":
    st.sidebar.title("🛡 Bosh Admin")
    menu = st.sidebar.selectbox("Menyu:", ["Svetofor Monitoring", "O'quvchilar Bazasi", "Statistika"])

    if menu == "Svetofor Monitoring":
        st.header("🚦 O'qituvchilar Svetofori (Real Vaqt)")
        if not st.session_state.teacher_status:
            st.info("Hozircha tizimga o'qituvchilar kirmadi.")
        else:
            cols = st.columns(3)
            for i, (name, data) in enumerate(st.session_state.teacher_status.items()):
                with cols[i % 3]:
                    st.metric(label=name, value=data["status"], delta=data["loc"])
                    if data["msg"]:
                        st.warning(f"Sabab: {data['msg']}")
                        if st.button(f"Tasdiqlash ({name})", key=f"exc_{name}"):
                            st.session_state.teacher_status[name]["status"] = "🟡"
                            st.session_state.teacher_status[name]["msg"] = ""
                            st.rerun()

    elif menu == "O'quvchilar Bazasi":
        st.header("📋 O'quvchilar ro'yxatini boshqarish")
        sinf_list = sorted(list(st.session_state.students_db.keys()))
        tanlangan_sinf = st.selectbox("Sinfni tanlang:", sinf_list)

        col1, col2 = st.columns([3, 1])
        yangi_oq = col1.text_input("Yangi o'quvchi qo'shish:")
        if col2.button("Qo'shish") and yangi_oq:
            st.session_state.students_db[tanlangan_sinf].append(yangi_oq)
            st.rerun()

        st.divider()
        st.subheader(f"{tanlangan_sinf} sinfi ro'yxati")
        for index, student in enumerate(st.session_state.students_db[tanlangan_sinf]):
            c1, c2 = st.columns([4, 1])
            c1.write(f"**{index + 1}. {student}**")
            if c2.button("❌", key=f"del_{tanlangan_sinf}_{index}"):
                st.session_state.students_db[tanlangan_sinf].pop(index)
                st.rerun()

    elif menu == "Statistika":
        st.header("📊 Maktab Davomat Statistikasi")
        st.write("Bugungi umumiy ko'rsatkichlar:")
        # Namuna uchun grafik
        chart_data = pd.DataFrame({"Sinf": ["5-A", "6-B", "9-A", "10-B"], "Davomat (%)": [95, 88, 100, 92]})
        st.bar_chart(chart_data, x="Sinf", y="Davomat (%)")

# 5. O'QITUVCHI PANELI
elif st.session_state.role == "teacher":
    user = st.session_state.user
    st.sidebar.title(f"👨‍🏫 {user}")
    t_menu = st.sidebar.radio("Bo'limlar:", ["📍 Lokatsiya & Jadval", "📝 Davomat olish", "📩 Sabab yozish"])

    if t_menu == "📍 Lokatsiya & Jadval":
        st.header("Sizning holatingiz")
        if st.button("📍 Maktabga keldim (Check-in)"):
            st.session_state.teacher_status[user]["status"] = "🟢"
            st.session_state.teacher_status[user]["loc"] = "Maktabda"
            st.success("Sizning holatingiz 'Maktabda' deb belgilandi.")

    elif t_menu == "📝 Davomat olish":
        st.header("O'quvchilar davomati")
        sinf_oq = st.selectbox("Sinfni tanlang:", sorted(list(st.session_state.students_db.keys())))
        royxat = st.session_state.students_db.get(sinf_oq, [])
        
        if royxat:
            st.write(f"**{sinf_oq} sinfi o'quvchilari:**")
            for s in royxat:
                st.checkbox(s, value=True, key=f"att_{s}")
            if st.button("Davomatni saqlash"):
                st.success("Davomat serverga yuborildi.")
        else:
            st.warning("Bu sinfda o'quvchilar yo'q. Admin panelidan qo'shing.")

    elif t_menu == "📩 Sabab yozish":
        st.header("Admin uchun tushuntirish")
        txt = st.text_area("Kechikish sababini yozing:")
        if st.button("Yuborish"):
            st.session_state.teacher_status[user]["msg"] = txt
            st.success("Xabaringiz adminga yuborildi.")

# 6. CHIQISH
if st.sidebar.button("Tizimdan chiqish"):
    st.session_state.logged_in = False
    st.rerun()