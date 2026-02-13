import streamlit as st
import numpy as np
import plotly.graph_objects as go

# -------------------------
# CONSTANTES D'AFFICHAGE
# -------------------------
L_POUTRE = 1.0
PALETTE_CAPTEURS = ['#FF0000', '#FF8C00', '#9400D3', '#0000FF', '#008000']

def app():
    st.title("🛡️ Ingénierie : Conception de l'Absorbeur")

    # --- RÉCUPÉRATION DU CONTEXTE GLOBAL ---
    if 'beam_model' not in st.session_state:
        st.error("⚠️ Erreur : Modèle non chargé. Veuillez repasser par l'accueil.")
        return
    
    # Vérification de l'accès (Doit avoir réussi l'étape 2)
    if st.session_state.step_unlocked < 3:
        st.warning("🔒 Ce module est verrouillé. Veuillez valider l'étape d'Identification d'abord.")
        return

    beam = st.session_state.beam_model
    config = st.session_state.scenario_config
    condition_limites = config.get("condition", "Appuyée-Appuyée")
    
    # Cibles dynamiques définies dans le Main
    TARGET_MODE = config["target_mode_id"]
    TARGET_FREQ = config["target_freq"]
    TARGET_RPM = config["target_rpm"]

    # Initialisation des variables locales
    if "capteurs" not in st.session_state: st.session_state.capteurs = [0.5] 
    if "absorbeur_x" not in st.session_state: st.session_state.absorbeur_x = None

    # -------------------------
    # 1. ANALYSE VISUELLE (MODES)
    # -------------------------
    st.subheader("1. Analyse de la 'Signature' de la Poutre")
    
    col_select, col_visu = st.columns([1, 3])

    with col_select:
        st.markdown("🔍 **Explorateur**")
        st.write("La poutre peut vibrer selon plusieurs formes.")
        
        selected_mode_view = st.radio(
            "Mode à visualiser :", 
            [1, 2, 3, 4, 5], 
            horizontal=True,
            index=TARGET_MODE-1 
        )
        
        if selected_mode_view == TARGET_MODE:
            st.error(f"⚠️ **ATTENTION !**\nC'est ce Mode {TARGET_MODE} qui est excité par le moteur à {TARGET_RPM} tr/min !")
        else:
            st.info(f"Ce n'est pas le mode critique pour l'instant.")

    with col_visu:
        shape = beam.get_mode_shape(selected_mode_view, condition=condition_limites)
        freq_mode = beam.get_natural_freq(selected_mode_view)

        fig_m = go.Figure()
        fig_m.add_trace(go.Scatter(x=beam.x, y=np.zeros_like(beam.x), mode='lines', line=dict(color='lightgray', width=2), name="Repos", hoverinfo='skip'))
        
        color_line = 'red' if selected_mode_view == TARGET_MODE else '#1f77b4'
        fig_m.add_trace(go.Scatter(x=beam.x, y=shape, mode='lines', line=dict(color=color_line, width=4), name=f"Déformée (+)"))
        fig_m.add_trace(go.Scatter(x=beam.x, y=-shape, mode='lines', line=dict(color=color_line, width=2, dash='dot'), name=f"Déformée (-)", showlegend=False))

        fig_m.update_layout(
            title=f"Visualisation du Mode {selected_mode_view} (Fréquence propre : {freq_mode:.1f} Hz)",
            yaxis=dict(range=[-1.5, 1.5], visible=False),
            template="plotly_white", height=300, margin=dict(t=40, b=20, l=20, r=20)
        )
        st.plotly_chart(fig_m, width='stretch')

    # -------------------------
    # 2. PLACEMENT ABSORBEUR
    # -------------------------
    st.divider()
    st.subheader("2. Installation de l'Absorbeur")
    
    col_inst, col_graph = st.columns([1, 3])
    with col_inst:
        st.info("👈 **Cliquez sur le graphique** pour fixer l'absorbeur.")
        if st.button("🗑️ Retirer l'absorbeur"):
            st.session_state.absorbeur_x = None
            st.rerun()

    with col_graph:
        fig_place = go.Figure()

        # Grille interactive (invisible)
        x_grid, y_grid = np.meshgrid(np.linspace(0, L_POUTRE, 50), np.linspace(-2, 2, 10))
        fig_place.add_trace(go.Scatter(x=x_grid.flatten(), y=y_grid.flatten(), mode="markers", marker=dict(size=10, opacity=0), hoverinfo="none", showlegend=False))

        # Poutre & Supports
        fig_place.add_trace(go.Scatter(x=beam.x, y=np.zeros(beam.nx), mode='lines', line=dict(color='lightgray', width=4), name="Poutre"))
        if condition_limites == "Appuyée-Appuyée":
            fig_place.add_trace(go.Scatter(x=[0, L_POUTRE], y=[-0.2, -0.2], mode="markers", marker=dict(symbol="triangle-up", size=20, color="black"), showlegend=False))
        else:
            fig_place.add_trace(go.Scatter(x=[0, 0], y=[-0.5, 0.5], mode='lines', line=dict(color='black', width=6), showlegend=False))

        # Point d'Impact & Capteurs
        fig_place.add_trace(go.Scatter(x=[st.session_state.point_impact], y=[0], marker=dict(size=15, color="green", symbol="x"), name="Impact"))
        for i, cx in enumerate(st.session_state.capteurs):
            color = PALETTE_CAPTEURS[i % len(PALETTE_CAPTEURS)]
            fig_place.add_trace(go.Scatter(x=[cx], y=[0], mode='markers', marker=dict(color=color, size=12, line=dict(width=2, color='black')), name=f"Capteur {i+1}"))

        # Absorbeur
        if st.session_state.absorbeur_x is not None:
            ax = st.session_state.absorbeur_x
            fig_place.add_trace(go.Scatter(x=[ax, ax], y=[0, 0.4], mode='lines', line=dict(color='blue', width=2), showlegend=False, hoverinfo='skip'))
            fig_place.add_trace(go.Scatter(x=[ax], y=[0.4], mode='markers', marker=dict(symbol="square", size=20, color="blue"), name="Absorbeur Actif"))

        fig_place.update_layout(yaxis=dict(range=[-2, 2], fixedrange=True, visible=False), xaxis=dict(range=[-L_POUTRE*0.05, L_POUTRE*1.05], fixedrange=True, title="Position (m)"), height=280, margin=dict(l=20, r=20, t=30, b=20), template="none", title="Zone de configuration (Cliquez pour éditer)")
        
        event = st.plotly_chart(fig_place, on_select="rerun", selection_mode="points", width='stretch')
        if event and event["selection"]["points"]:
            st.session_state.absorbeur_x = event["selection"]["points"][0]["x"]
            st.rerun()

    # -------------------------
    # 3. RÉGLAGE & TEST (SIMULATION TEMPORELLE)
    # -------------------------
    if st.session_state.absorbeur_x is not None:
        st.divider()
        st.subheader("3. Tuning de l'Absorbeur")
        
        col_params, col_simu = st.columns([1, 2])
        
        # --- A. PARAMÈTRES ---
        with col_params:
            st.markdown("🛠️ **Panneau de Contrôle**")
            mass_ratio = st.slider("Masse ajoutée (%)", 1, 20, 5)
            
            f_min, f_max = float(TARGET_FREQ * 0.7), float(TARGET_FREQ * 1.3)
            f_abs = st.slider("Fréquence propre (Hz)", f_min, f_max, float(TARGET_FREQ * 0.9), step=0.05, help=f"Cible : {TARGET_FREQ:.2f} Hz")
            z_abs = st.slider("Amortissement (Huile)", 0.005, 0.2, 0.02, step=0.005, format="%.3f")

            abs_params = {'mass_ratio': mass_ratio, 'f_abs': f_abs, 'z_abs': z_abs}

        # --- B. APPEL MOTEUR PHYSIQUE ---
        with col_simu:
            x_exc = st.session_state.get('point_impact', 0.5)
            x_abs = st.session_state.absorbeur_x
            
            # APPEL AU NOUVEAU CODE DANS POUTRE.PY
            q_poutre, x_abs_complexe, q_ref = beam.solve_steady_state(
                exc_freq=TARGET_FREQ,
                exc_x=x_exc,
                abs_x=x_abs,
                abs_params=abs_params,
                target_mode=TARGET_MODE,
                condition=condition_limites
            )
            
            # Calcul des Amplitudes pour métriques
            amp_modale_poutre = np.abs(q_poutre)
            amp_absorbeur = np.abs(x_abs_complexe)
            amp_modale_sans = np.abs(q_ref)

            # --- C. GRAPHIQUE OSCILLOSCOPE ---
            t = np.linspace(0, 2, 500)
            omega = 2 * np.pi * TARGET_FREQ
            fig_time = go.Figure()

            # Courbe Absorbeur
            phase_abs = np.angle(x_abs_complexe)
            y_abs = amp_absorbeur * np.sin(omega * t + phase_abs)
            fig_time.add_trace(go.Scatter(x=t, y=y_abs, mode='lines', line=dict(color='black', width=2), name="Masse Absorbeur", opacity=0.8))

            # Courbes Capteurs
            phi = beam.get_mode_shape(TARGET_MODE, condition=condition_limites)
            
            for i, c_pos in enumerate(st.session_state.capteurs):
                phi_c = np.interp(c_pos, beam.x, phi)
                
                # SANS Absorbeur (Fantôme)
                y_sans = (amp_modale_sans * abs(phi_c)) * np.sin(omega * t)
                fig_time.add_trace(go.Scatter(x=t, y=y_sans, mode='lines', line=dict(color='red', width=1, dash='dot'), opacity=0.3, showlegend=(i==0), name="Poutre SANS"))
                
                # AVEC Absorbeur
                signe = np.sign(phi_c)
                phase_poutre = np.angle(q_poutre)
                y_avec = (amp_modale_poutre * abs(phi_c)) * np.sin(omega * t + phase_poutre) * signe
                color = PALETTE_CAPTEURS[i % len(PALETTE_CAPTEURS)]
                fig_time.add_trace(go.Scatter(x=t, y=y_avec, mode='lines', line=dict(color=color, width=3), name=f"Capteur {i+1}"))

            max_y = max(amp_modale_sans, amp_absorbeur) * 1.2 or 1.0
            fig_time.update_layout(title=f"Oscilloscope ({TARGET_RPM} rpm)", xaxis_title="Temps (s)", yaxis=dict(range=[-max_y, max_y]), template="plotly_white", height=400, margin=dict(t=40, b=20, l=20, r=20))
            st.plotly_chart(fig_time, width='stretch')

        # --- D. VERDICT & MÉTRIQUES ---
        efficacite = (1 - (amp_modale_poutre / amp_modale_sans)) * 100 if amp_modale_sans > 0 else 0
        if efficacite < 0: efficacite = 0

        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Efficacité", f"{efficacite:.1f} %")
        col_m2.metric("Amp. Poutre", f"{amp_modale_poutre:.3f}")
        
        seuil_danger_abs = amp_modale_sans * 8
        col_m3.metric("Amp. Absorbeur", f"{amp_absorbeur:.3f}", 
                        delta="Risque de casse !" if amp_absorbeur > seuil_danger_abs else "OK",
                        delta_color="inverse" if amp_absorbeur > seuil_danger_abs else "normal")

        # --- E. FINALE : ANALYSE SPECTRALE ---
        if efficacite > 90 and amp_absorbeur < seuil_danger_abs:
            st.divider()
            st.subheader("4. Le verdict du Marteau")
            
            if st.button("🔨 Lancer l'analyse spectrale complète", type="primary"):
                freq_range = np.linspace(0, 60, 1000)
                
                # On utilise la position de l'absorbeur comme point d'écoute témoin
                x_ecoute = st.session_state.absorbeur_x 
                
                # APPEL AU NOUVEAU CODE DANS POUTRE.PY
                y_sans, y_avec = beam.compute_spectrum_response(
                    freq_range=freq_range,
                    exc_x=x_exc,
                    abs_x=x_abs,
                    abs_params=abs_params,
                    sensor_x=x_ecoute,
                    target_mode=TARGET_MODE,
                    condition=condition_limites
                )

                fig_fft = go.Figure()
                fig_fft.add_vline(x=TARGET_FREQ, line_width=2, line_dash="dash", line_color="green", annotation_text=" Moteur")
                fig_fft.add_trace(go.Scatter(x=freq_range, y=y_sans, name="Avant (Poutre seule)", line=dict(color='red', width=1), fill='tozeroy', fillcolor='rgba(255, 0, 0, 0.1)'))
                fig_fft.add_trace(go.Scatter(x=freq_range, y=y_avec, name="Avec Absorbeur", line=dict(color='blue', width=2)))

                modes_freqs = [beam.get_natural_freq(i) for i in [1, 2, 3, 4]]
                for i, f in enumerate(modes_freqs):
                    fig_fft.add_annotation(x=f, y=0, text=f"Mode {i+1}", showarrow=True, arrowhead=2, ay=-20)

                fig_fft.update_layout(title="Spectre complet des fréquences (0 - 60 Hz)", xaxis_title="Fréquence (Hz)", yaxis=dict(type="log", autorange=True), template="plotly_white", height=400)
                st.plotly_chart(fig_fft, width='stretch')
                
                st.success("Analyse terminée ! Le pic principal est divisé en deux pics plus petits.")
                
            st.divider()
            col_next, _ = st.columns([1, 2])
            with col_next:
                if st.button("➡️ Passer au Contrôle du Démarrage", type="primary", use_container_width=True):
                    st.session_state.step_unlocked = 4
                    st.rerun()