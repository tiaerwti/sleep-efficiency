import streamlit as st
import numpy as np
import joblib
import pandas as pd

# Load model
model = joblib.load("model_sleep.pkl")

st.title("Prediksi Efisiensi Tidur")
st.markdown("Masukkan data gaya hidupmu, dan dapatkan prediksi efisiensi tidur secara otomatis!")

# Input pengguna
age = st.slider("Usia", 17, 35, 20)
caffeine = st.slider("Konsumsi Kafein (porsi/hari)", 0, 10, 0)
alcohol = st.slider("Konsumsi Alkohol (porsi/hari)", 0, 10, 0)
exercise = st.slider("Frekuensi Olahraga (per minggu)", 0, 10, 0)
smoking = st.selectbox("Status Merokok", ["Tidak Merokok", "Merokok"])
gender = st.selectbox("Jenis Kelamin", ["Perempuan", "Laki-laki"])
sleep_duration = st.slider("Durasi Tidur (jam)", 0.0, 12.0, 0.0)
rem_percentage = st.slider(
    "Persentase Tidur REM (%)",
    0.0, 100.0, 0.0,
    help="REM (Rapid Eye Movement) adalah fase tidur yang penting untuk konsolidasi memori dan mimpi."
)

deep_percentage = st.slider(
    "Persentase Tidur Deep (%)",
    0.0, 100.0, 0.0,
    help="Deep Sleep (Tidur Dalam) adalah fase paling nyenyak, penting untuk pemulihan fisik dan regenerasi sel."
)

light_percentage = st.slider(
    "Persentase Tidur Light (%)",
    0.0, 100.0, 0.0,
    help="Light Sleep adalah  fase tidur awal di mana tubuh mulai beristirahat tapi belum sepenuhnya tidur lelap "
)
awakenings = st.slider("Jumlah Terbangun Saat Tidur", 0, 10, 0)

# Encode variabel kategorikal
smoking_encoded = 1 if smoking == "Merokok" else 0
gender_encoded = 1 if gender == "Laki-laki" else 0

# Gabungkan fitur
features = np.array([[age, caffeine, alcohol, exercise,
                      smoking_encoded, gender_encoded,
                      sleep_duration, rem_percentage,
                      deep_percentage, light_percentage, awakenings]])

# Fungsi rekomendasi durasi tidur
def rekomendasi_tidur(usia, kafein, alkohol, merokok, olahraga):
    durasi = 8.5 if usia < 26 else 8.0
    if kafein > 2: durasi += 0.3
    if alkohol > 1: durasi += 0.2
    if merokok == 1: durasi += 0.4
    if olahraga >= 3: durasi -= 0.3
    elif olahraga == 0: durasi += 0.3
    return round(max(7.0, min(durasi, 9.0)), 1)

# Tombol prediksi
if st.button("🔍 Prediksi Efisiensi Tidur"):
    if sleep_duration < 1:
        st.error("❌ Durasi tidur terlalu pendek. Minimal 1 jam.")
    elif rem_percentage + deep_percentage + light_percentage > 100:
        st.error("❌ Total persentase tidur melebihi 100%.")
    else:
        try:
            prediction = model.predict(features)[0]
            nilai_prediksi = prediction * 100

            # Tampilkan hasil prediksi
            st.markdown(f"### ✅ Hasil Prediksi Efisiensi Tidur: **{nilai_prediksi:.2f}%**")

            # Interpretasi efisiensi
            if nilai_prediksi < 80:
                st.error("❗ Efisiensi tidur **rendah**. Perbaiki gaya hidup untuk kualitas tidur lebih baik.")
            elif nilai_prediksi <= 95:
                st.info("✔️ Efisiensi tidur **cukup baik**. Tetap jaga konsistensi gaya hidup sehat.")
            else:
                st.success("🌟 Efisiensi tidur **sangat baik**. Pertahankan kebiasaan tidur dan pola hidupmu!")

            # Analisis gaya hidup
            st.markdown("### 📌 Analisis Gaya Hidup:")
            if caffeine >= 3:
                st.warning("☕ Konsumsi kafein tinggi dapat mengganggu tidur.")
            if alcohol >= 3:
                st.warning("🍷 Alkohol berlebih bisa menurunkan kualitas tidur.")
            if smoking_encoded == 1:
                st.warning("🚬 Merokok mengganggu sistem saraf dan kualitas tidur.")
            if exercise >= 3:
                st.success("🏃 Olahraga rutin meningkatkan kualitas tidur.")
            elif exercise == 0:
                st.info("⚠️ Tidak berolahraga bisa membuat tidur tidak nyenyak.")
            if awakenings >= 3:
                st.info("🔁 Terbangun sering dapat menurunkan efisiensi tidur.")

            # Rekomendasi durasi tidur
            rekom = rekomendasi_tidur(age, caffeine, alcohol, smoking_encoded, exercise)
            st.markdown("### 🕒 Rekomendasi Durasi Tidur:")
            st.info(f"Disarankan tidur selama **{rekom} jam** per malam.")

        except Exception as e:
            st.error(f"❌ Terjadi kesalahan saat memprediksi: {e}")
