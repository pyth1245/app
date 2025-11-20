import hashlib
import requests
import streamlit as st
from datetime import datetime, timezone

# ---------------------------------------------------------
#  CONFIG - API du jeu (ne rien changer normalement)
# ---------------------------------------------------------
API_URL = "https://script.google.com/macros/s/AKfycbyNZNOE1DYNbd4GbGTISJsGrnJ4PYCuip0yjSw3Lr8KkD6-kadKI9mfpKNfiAHEWb0Osw/exec"

# Deadlines UTC (comme dans les consignes)
COMMIT_DEADLINE_UTC = datetime(2025, 11, 30, 22, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2025, 10, 21, 22, 0, 0, tzinfo=timezone.utc)

# ---------------------------------------------------------
#  Fonctions utiles
# ---------------------------------------------------------
def sha256(text: str) -> str:
    """Renvoie hash SHA256 du texte."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def now_utc():
    return datetime.now(tz=timezone.utc)

# ---------------------------------------------------------
#  Interface Streamlit
# ---------------------------------------------------------
st.set_page_config(page_title="NEOMA Beauty Contest", layout="centered")

st.title("🎯 NEOMA – Commit & Reveal Game")

phase = st.radio("Choisis une étape :", ["Commit", "Reveal"], horizontal=True)
st.write("---")

# ---------------------------------------------------------
#  PHASE COMMIT
# ---------------------------------------------------------
if phase == "Commit":
    st.header("🔐 Phase Commit")

    if now_utc() > COMMIT_DEADLINE_UTC:
        st.error("⛔ La période de commit est FERMÉE.")
    else:
        st.success("✅ La période de commit est OUVERTE.")

        uni_id = st.text_input("Ton NEOMA ID")
        number = st.number_input("Ton nombre (0-100)", min_value=0, max_value=100)
        nonce = st.text_input("Ton nonce secret (garde-le pour le reveal)", type="password")

        if st.button("Envoyer Commit"):
            if not uni_id or not nonce:
                st.error("❗ Tu dois remplir tous les champs.")
            else:
                # Construire le préimage et le hash
                preimage = f"{uni_id}|{int(number)}|{nonce}"
                commit_hash = sha256(preimage)

                st.write("### 📌 Voici ton commit :")
                st.code(f"Preimage : {preimage}")
                st.code(f"Hash : {commit_hash}")

                # Envoyer au serveur
                payload = {"kind": "commit", "uni_id": uni_id, "commit": commit_hash}

                try:
                    response = requests.post(API_URL, json=payload, timeout=10)
                    st.write("### 📨 Réponse du serveur :")
                    st.code(response.text)
                except Exception as e:
                    st.error(f"Erreur lors de l'envoi : {e}")

# ---------------------------------------------------------
#  PHASE REVEAL
# ---------------------------------------------------------
if phase == "Reveal":
    st.header("📤 Phase Reveal")

    if now_utc() < REVEAL_OPEN_UTC:
        st.error("⛔ La période de reveal n'est PAS encore ouverte.")
    else:
        st.success("✅ La période de reveal est OUVERTE.")

        uni_id = st.text_input("Ton NEOMA ID")
        number = st.number_input("Ton nombre (0-100)", min_value=0, max_value=100)
        nonce = st.text_input("Ton nonce secret", type="password")

        if st.button("Envoyer Reveal"):

            payload = {
                "kind": "reveal",
                "uni_id": uni_id,
                "number": int(number),
                "nonce": nonce
            }

            try:
                response = requests.post(API_URL, json=payload, timeout=10)
                st.write("### 📨 Réponse du serveur :")
                st.code(response.text)
            except Exception as e:
                st.error(f"Erreur lors de l'envoi : {e}")
