import streamlit as st
import random
import numpy as np
from poutre import BeamSimulator
import prepa
import intro
import identification
import absorbeur
import controle
import conclusion

# -----------------------------------------------------------------------------
# INITIALISATION GLOBALE
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Dossier Technique : Vibration", layout="wide", page_icon="⚙️")

# 1. Chargement du modèle physique (une seule fois)
if 'beam_model' not in st.session_state:
    # Fréquence fondamentale par défaut
    st.session_state.beam_model = BeamSimulator(fundamental_freq=3.5)

# 2. Gestion de la progression
if 'step_unlocked' not in st.session_state:
    st.session_state.step_unlocked = 0

# -----------------------------------------------------------------------------
# INTERFACE DE NAVIGATION & CONFIGURATION
# -----------------------------------------------------------------------------
with st.sidebar:
    st.title("🗂️ Navigation")
    
    # --- MENU DE NAVIGATION ---
    step = st.session_state.step_unlocked
    
    pages = {}
    pages["0. Briefing Mission"] = 0
    if step >= 1: pages["1. Introduction"] = 1
    if step >= 2: pages["2. Identification Modale"] = 2
    if step >= 3: pages["3. Dimensionnement Absorbeur"] = 3
    if step >= 4: pages["4. Contrôle Démarrage"] = 4
    if step >= 5: pages["5. Conclusion"] = 5
    
    # Tri des pages pour l'affichage
    sorted_page_names = sorted(pages.keys())
    
    # Sélection de la page
    selection = st.radio("Modules :", sorted_page_names, index=min(step, len(sorted_page_names)-1))
    
    st.divider()

    # --- ZONE DE CONFIGURATION "CACHÉE" ---
    # C'est ici que l'on place les réglages administrateur
    with st.expander("⚙️ Configuration Scénario", expanded=False):
        st.caption("Zone réservée à l'instructeur")
        
        with st.form("config_form"):
            # Choix des paramètres existants
            new_mode = st.selectbox("Mode Cible (Danger)", [1, 2, 3, 4, 5], index=1)
            new_cond = st.selectbox("Conditions Limites", ["Appuyée-Appuyée", "Encastrée-Libre"], index=0)
            
            # --- AJOUT ICI ---
            # On ajoute le réglage du seuil d'alarme (par défaut 0.0007 m)
            new_alarm = st.number_input("Seuil Alarme Vibration (m)", value=0.0007, format="%.4f", step=0.0001)
            # -----------------

            apply_btn = st.form_submit_button("💾 Appliquer & Reset")

            if apply_btn:
                if 'scenario_config' in st.session_state:
                    del st.session_state['scenario_config']
                
                st.session_state._temp_mode = new_mode
                st.session_state._temp_cond = new_cond
                st.session_state._temp_alarm = new_alarm
                
                st.toast("Configuration mise à jour !", icon="✅")
                st.rerun()

# -----------------------------------------------------------------------------
# GÉNÉRATION DU SCÉNARIO (Si non existant ou reset)
# -----------------------------------------------------------------------------
if 'scenario_config' not in st.session_state:
    beam = st.session_state.beam_model
    
    # Récupération des valeurs
    TARGET_MODE_ID = st.session_state.get('_temp_mode', 2)
    CONDITION_LIMITES = st.session_state.get('_temp_cond', "Encastrée-Libre")
    ALARM_LEVEL = st.session_state.get('_temp_alarm', 0.0007) # <-- On récupère (défaut 0.0007)
    
    # Calcul des fréquences cibles
    target_freq = beam.get_natural_freq(TARGET_MODE_ID)
    target_rpm = int(target_freq * 60)
    
    # Génération du Quiz (un mode au hasard différent de la cible)
    available_modes = [1, 2, 3, 4, 5]
    if TARGET_MODE_ID in available_modes:
        available_modes.remove(TARGET_MODE_ID)
    quiz_mode_id = random.choice(available_modes)
    quiz_freq = beam.get_natural_freq(quiz_mode_id)

    st.session_state.scenario_config = {
        "target_mode_id": TARGET_MODE_ID,
        "target_freq": target_freq,
        "target_rpm": target_rpm,
        "quiz_mode_id": quiz_mode_id,
        "quiz_expected_freq": quiz_freq,
        "condition": CONDITION_LIMITES,
        "alarm_level": ALARM_LEVEL
    }

# Affichage discret de la config active en bas de sidebar (hors du form)
with st.sidebar:
    config = st.session_state.scenario_config
    st.caption(f"🔧 Config : {config['condition']} | Mode {config['target_mode_id']} ({config['target_rpm']} rpm)")

# -----------------------------------------------------------------------------
# ROUTAGE DES PAGES
# -----------------------------------------------------------------------------
page_id = pages[selection]

if page_id == 0:
    prepa.app()
elif page_id == 1:
    intro.app()
elif page_id == 2:
    identification.app()
elif page_id == 3:
    absorbeur.app()
elif page_id == 4:
    controle.app()
elif page_id == 5:
    conclusion.app()