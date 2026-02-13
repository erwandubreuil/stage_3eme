import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def app():
    # --- RÉCUPÉRATION DE LA CONFIGURATION (Uniformisation Main) ---
    config = st.session_state.scenario_config
    RPM_CIBLE = config["target_rpm"]
    FREQ_CIBLE = config["target_freq"]
    
    # ---------------------------------------------------------
    # FONCTION DE DESSIN DU SCHÉMA (Conservée de l'original)
    # ---------------------------------------------------------
    def dessiner_schema(angle_balourd=0):
        """Dessine la machine suspendue à la poutre"""
        fig, ax = plt.subplots(figsize=(8, 5))
        condition = config.get("condition", "Appuyée-Appuyée")
        
        # 1. La Poutre (Support)
        x = np.linspace(0, 1, 100)
        flexion = -0.05 * np.sin(np.pi * x)
        ax.plot(x, 1.0 + flexion, color='#555555', linewidth=8, solid_capstyle='round', label="Poutre (1m)")
        
        # Supports
        if condition == "Appuyée-Appuyée":
            p1 = patches.Polygon([[0, 0.95], [-0.05, 0.85], [0.05, 0.85]], closed=True, color='black')
            p2 = patches.Polygon([[1, 0.95], [0.95, 0.85], [1.05, 0.85]], closed=True, color='black')
            ax.add_patch(p1)
            ax.add_patch(p2)
        elif condition == "Encastrée-Libre":
            # Un gros mur à gauche
            rect_mur = patches.Rectangle((-0.1, 0.8), 0.1, 0.4, color='black')
            ax.add_patch(rect_mur)

        # 2. Les Suspensions
        y_accroche = 1.0 + (-0.05 * np.sin(np.pi * 0.5))
        ax.plot([0.5, 0.5], [y_accroche, 0.6], color='orange', linestyle='-', linewidth=2, marker='o')
        # Ressort
        y_ressort = np.linspace(y_accroche, 0.6, 20)
        x_ressort = 0.5 + 0.02 * np.sin(20 * np.pi * (y_ressort - y_accroche))
        ax.plot(x_ressort, y_ressort, color='orange', linewidth=1)

        # 3. La Machine
        rect = patches.Rectangle((0.35, 0.2), 0.3, 0.4, linewidth=2, edgecolor='#1f77b4', facecolor='#e6f2ff')
        ax.add_patch(rect)
        ax.text(0.5, 0.25, "Centrifugeuse", ha='center', fontsize=10, color='#1f77b4', fontweight='bold')

        # 4. Le Balourd
        circle = patches.Circle((0.5, 0.45), 0.12, linewidth=1, edgecolor='gray', facecolor='none', linestyle='--')
        ax.add_patch(circle)
        
        r = 0.12
        x_b = 0.5 + r * np.cos(np.radians(angle_balourd))
        y_b = 0.45 + r * np.sin(np.radians(angle_balourd))
        
        ax.plot([0.5, x_b], [0.45, y_b], color='black', lw=1)
        balourd = patches.Circle((x_b, y_b), 0.03, color='red', zorder=10)
        ax.add_patch(balourd)

        # Annotations
        ax.annotate('Poutre (1 mètre)', xy=(0.1, 1.05), fontsize=12, fontweight='bold', color='#555555')
        ax.annotate('Balourd (Masse)', xy=(x_b, y_b), xytext=(0.7, 0.5), 
                    arrowprops=dict(facecolor='red', arrowstyle='->'), color='red')
        ax.annotate('Suspension', xy=(0.52, 0.8), xytext=(0.7, 0.8), 
                    arrowprops=dict(facecolor='orange', arrowstyle='->'), color='orange')

        ax.set_xlim(-0.2, 1.2)
        ax.set_ylim(0, 1.2)
        ax.axis('off')
        return fig

    # ---------------------------------------------------------
    # INTERFACE UTILISATEUR
    # ---------------------------------------------------------

    st.title("🏭 Dossier Technique : La Centrifugeuse")
    st.markdown("---")

    col_text, col_img = st.columns([1, 1])

    with col_text:
        st.header("1. Le Problème")
        st.info("""
        **Situation :**
        Nous avons installé une **centrifugeuse industrielle** (comme une grosse essoreuse) dans l'usine.
        
        Pour éviter de faire trembler le sol, nous l'avons **suspendue** à une poutre métallique d'un mètre.
        """)
        
        st.warning("""
        **Danger identifié :**
        La machine possède un léger défaut d'équilibre (un **balourd**, point rouge sur le schéma). 
        Quand elle tourne, elle crée une force qui secoue la poutre.
        
        Si la vitesse de rotation de la machine correspond à la fréquence naturelle de la poutre, c'est la **RÉSONANCE**. La poutre risque de se tordre et de casser !
        """)

        st.markdown("### 2. Votre Mission")
        st.write("""
        1.  Calculer la fréquence de rotation de la machine (en Hz).
        2.  Vérifier sur le simulateur si cette fréquence est dangereuse.
        3.  Si oui, concevoir un absorbeur pour sauver l'installation.
        """)

    with col_img:
        st.write("**Schéma de l'installation :**")
        # angle = st.slider("Visualiser la rotation", 0, 360, 45, label_visibility="collapsed")
        fig = dessiner_schema(45)
        st.pyplot(fig)

    st.markdown("---")

    # ---------------------------------------------------------
    # DONNÉES DU PROBLÈME (DYNAMIQUE)
    # ---------------------------------------------------------
    st.header("📋 Données Techniques")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(label="Longueur Poutre", value="1.0 m")

    with col2:
        # Utilisation de la variable du main
        st.metric(label="Vitesse Moteur", value=f"{RPM_CIBLE} tr/min")
        st.caption("⚠️ Attention aux unités !")

    with col3:
        st.metric(label="Masse Balourd", value="0.5 kg")

    st.info("**💡 Indice :** Le simulateur parle en **Hertz (Hz)**, qui correspond au nombre de tours par **seconde**.")
        
    # --- ZONE DE VALIDATION (Uniformisée) ---
    
    # On vérifie l'étape débloquée via le main (step_unlocked)
    # 1 = Intro bloquée, 2 = Identif débloquée, 3 = Absorbeur débloqué
    if st.session_state.step_unlocked < 2:
        with st.form("check_freq_form"):
            reponse = st.number_input("Fréquence calculée (Hz) :", step=0.1, key="rep_intro")
            submit = st.form_submit_button("Valider et Accéder à l'Analyse")
            
            if submit:
                # Vérification dynamique avec la cible
                if abs(reponse - FREQ_CIBLE) < 0.15:
                    st.session_state.step_unlocked = 2
                    st.success("✅ Correct ! Accès autorisé.")
                    st.rerun()
                else:
                    st.error(f"❌ Incorrect. Rappel : 1 min = 60 secondes.")
    else:
        # Ce qui s'affiche une fois validé
        st.info("🔓 Accès à l'Analyse Modale débloqué.")
        st.write("Bienvenue dans le module d'analyse ! 🧪")
        if st.button("Passer à l'étape suivante 👉"):
            st.rerun()