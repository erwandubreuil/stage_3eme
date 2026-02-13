import streamlit as st
from poutre import BeamSimulator
import numpy as np
import imageio.v2 as imageio
import io
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# -------------------------
# Configuration & Constantes
# -------------------------
PALETTE_CAPTEURS = ['#FF0000', '#FF8C00', '#9400D3', '#0000FF', '#008000']
L_POUTRE = 1.0

# -------------------------
# FONCTION PRINCIPALE
# -------------------------
def app():
    st.title("🔬 Analyse Modale & Identification")

    # --- RÉCUPÉRATION DU CONTEXTE GLOBAL ---
    if 'beam_model' not in st.session_state:
        st.error("⚠️ Erreur : Modèle non chargé. Veuillez repasser par l'accueil.")
        return
        
    beam = st.session_state.beam_model
    config = st.session_state.scenario_config

    # -------------------------
    # Session State Local
    # -------------------------
    if "capteurs" not in st.session_state: st.session_state.capteurs = []
    if "point_impact" not in st.session_state: st.session_state.point_impact = L_POUTRE/2
    if "gif_data" not in st.session_state: st.session_state.gif_data = None
    if "resultats_data" not in st.session_state: st.session_state.resultats_data = None

    # -------------------------
    # Sidebar Paramètres
    # -------------------------
    with st.sidebar:
        condition = config["condition"]       
        mode_clic = st.radio("Outil souris :", ["Point d'impact (Vert)", "Capteurs (Multicolore)"], index=1)
        st.header("Paramètres d'Essai")

        st.write("---")
        duration_phy = 10.0 
        fps = 25
        ralenti = st.slider("Ralenti (Slow Motion)", 1, 50, 20, format="x%d")

        st.write("---")
        calculer = st.button("🚀 LANCER L'IMPACT", type="primary", width='stretch')
        
        if st.button("🗑️ Reset Capteurs", width='stretch'):
            st.session_state.capteurs = []
            st.session_state.gif_data = None
            st.session_state.resultats_data = None
            st.rerun()

    # -------------------------
    # 1. Figure Interactive (Placement)
    # -------------------------
    st.subheader("1. Configuration de l'expérience")
    st.info("Cliquez sur la poutre pour placer les **capteurs** et le **point de frappe** (marteau).")

    fig_edit = go.Figure()

    # Grille invisible
    x_grid, y_grid = np.meshgrid(np.linspace(0, L_POUTRE, 50), np.linspace(-2, 2, 10))
    fig_edit.add_trace(go.Scatter(
        x=x_grid.flatten(), y=y_grid.flatten(), 
        mode="markers", marker=dict(size=10, opacity=0), 
        hoverinfo="none", showlegend=False
    ))

    # Poutre
    fig_edit.add_trace(go.Scatter(x=beam.x, y=np.zeros(beam.nx), mode='lines', line=dict(color='lightgray', width=4), name="Poutre"))

    # Supports
    if condition == "Appuyée-Appuyée":
        fig_edit.add_trace(go.Scatter(x=[0, L_POUTRE], y=[-0.2, -0.2], mode="markers", marker=dict(symbol="triangle-up", size=20, color="black"), showlegend=False))
    else:
        fig_edit.add_trace(go.Scatter(x=[0, 0], y=[-0.5, 0.5], mode='lines', line=dict(color='black', width=6), showlegend=False))

    # Point d'Impact
    fig_edit.add_trace(go.Scatter(x=[st.session_state.point_impact], y=[0], marker=dict(size=15, color="green", symbol="x"), name="Impact"))

    # Capteurs
    for i, cx in enumerate(st.session_state.capteurs):
        color = PALETTE_CAPTEURS[i % len(PALETTE_CAPTEURS)]
        fig_edit.add_trace(go.Scatter(x=[cx], y=[0], mode='markers', 
                                    marker=dict(color=color, size=12, line=dict(width=2, color='black')), 
                                    name=f"Capteur {i+1}"))

    fig_edit.update_layout(
        yaxis=dict(range=[-2, 2], fixedrange=True, visible=False), 
        xaxis=dict(range=[-L_POUTRE*0.05, L_POUTRE*1.05], fixedrange=True, title="Position (m)"), 
        height=280, margin=dict(l=20, r=20, t=30, b=20), template="none",
        title="Zone de configuration (Cliquez pour éditer)"
    )

    event = st.plotly_chart(fig_edit, key="editor", on_select="rerun", selection_mode="points", width='stretch')

    if event and "selection" in event and event["selection"]["points"]:
        new_x = event["selection"]["points"][0]["x"]
        
        if "Vert" in mode_clic:
            st.session_state.point_impact = new_x
        else:
            proches = [c for c in st.session_state.capteurs if abs(c - new_x) < L_POUTRE/50]
            if proches:
                st.session_state.capteurs.remove(proches[0])
            else:
                if len(st.session_state.capteurs) >= 4: st.session_state.capteurs.pop(0)
                st.session_state.capteurs.append(new_x)
        st.rerun()

    # -------------------------
    # 2. Calcul et Génération
    # -------------------------
    if calculer:
        total_frames = int(duration_phy * ralenti * fps)
        t_steps_physics = np.linspace(0, duration_phy, total_frames)
        
        history = {i: [] for i in range(len(st.session_state.capteurs))}
        frames = []
        
        prog_bar = st.progress(0, text="Simulation de l'impact en cours...")
        
        plt.style.use('default')
        fig_mpl, ax = plt.subplots(figsize=(10, 3), dpi=100)
        
        step_render = max(1, int(ralenti / 1.5)) 

        for i, t in enumerate(t_steps_physics):
            w_p, w_sensors = beam.compute_displacement(st.session_state.point_impact, t, condition, st.session_state.capteurs)
            
            for idx, val in enumerate(w_sensors):
                history[idx].append(val)
            
            if i % step_render == 0:
                ax.clear()
                ax.set_ylim(-1.5, 1.5)
                ax.set_xlim(-L_POUTRE*0.05, L_POUTRE*1.05)
                ax.axis('off')
                
                ax.plot(beam.x, w_p, color='#1f77b4', lw=3)
                
                if condition == "Appuyée-Appuyée":
                    ax.plot([0, L_POUTRE], [-0.1, -0.1], '^', color='black', ms=10)
                else:
                    ax.axvline(0, ymin=0.4, ymax=0.6, color='black', lw=5)

                ax.plot(st.session_state.point_impact, 0, 'x', color='green', ms=12, markeredgewidth=3)
                
                for idx_c, (cx, cy) in enumerate(zip(st.session_state.capteurs, w_sensors)):
                    color = PALETTE_CAPTEURS[idx_c % len(PALETTE_CAPTEURS)]
                    ax.plot(cx, cy, 'o', color=color, ms=10, markeredgecolor='black')
                    ax.plot([cx, cx], [0, cy], '--', color=color, alpha=0.6, lw=1)

                buf = io.BytesIO()
                fig_mpl.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
                buf.seek(0)
                frames.append(imageio.imread(buf))
            
            if i % 20 == 0: prog_bar.progress(i / total_frames)

        plt.close(fig_mpl)
        
        gif_buffer = io.BytesIO()
        imageio.mimsave(gif_buffer, frames, format='GIF', fps=fps, loop=0)
        
        st.session_state.gif_data = gif_buffer.getvalue()
        st.session_state.resultats_data = {
            "time": t_steps_physics,
            "values": history
        }
        st.rerun()

    # -------------------------
    # 3. Affichage Résultats
    # -------------------------
    if st.session_state.gif_data:
        st.divider()
        st.subheader("2. Visualisation Temporelle")
        st.image(st.session_state.gif_data, caption=f"Réponse Impulsionnelle (Ralenti x{ralenti})", width='stretch')

        st.subheader("3. Analyse Spectrale (FFT)")
        st.caption("L'analyse FFT permet d'identifier les fréquences propres contenues dans le signal.")
        
        if st.session_state.capteurs:
            data = st.session_state.resultats_data
            t_axis = data["time"]
            
            for i, cx in enumerate(st.session_state.capteurs):
                color = PALETTE_CAPTEURS[i % len(PALETTE_CAPTEURS)]
                signal = np.array(data["values"][i])
                
                fig_res = make_subplots(rows=1, cols=2, 
                                        subplot_titles=(f"Signal Temporel - Capteur {i+1}", f"Spectre FFT - Capteur {i+1}"))
                
                fig_res.add_trace(go.Scatter(x=t_axis, y=signal, mode='lines', name=f"C{i+1} (t)", line=dict(color=color)), row=1, col=1)
                
                N = len(signal)
                T = t_axis[1] - t_axis[0]
                yf = np.fft.rfft(signal)
                xf = np.fft.rfftfreq(N, T)
                magnitude = np.abs(yf)
                
                fig_res.add_trace(go.Scatter(x=xf, y=magnitude, mode='lines', name=f"C{i+1} (f)", line=dict(color=color), fill='tozeroy'), row=1, col=2)

                fig_res.update_layout(height=250, template="plotly_white", showlegend=False, margin=dict(t=30, b=10))
                fig_res.update_xaxes(title_text="Temps (s)", row=1, col=1)
                
                # --- MODIFICATION ICI ---
                # On calcule la fréquence du mode 5 et on ajoute 10%
                f_max_graph = beam.get_natural_freq(5) * 1.10
                fig_res.update_xaxes(title_text="Fréquence (Hz)", range=[0, f_max_graph], row=1, col=2) 
                
                st.plotly_chart(fig_res, width='stretch')
        else:
            st.warning("⚠️ Aucun capteur n'était actif.")

        # -------------------------
        # 4. Validation Technique
        # -------------------------
        st.divider()
        st.subheader("4. Validation Technique")
        
        quiz_id = config['quiz_mode_id']
        expected_freq = config['quiz_expected_freq']

        st.markdown(f"👉 **Relevez sur les graphiques la fréquence du Mode {quiz_id}.**")
        
        if st.session_state.step_unlocked < 3:
            with st.form("validation_form"):
                reponse = st.number_input(f"Quelle est la fréquence du Mode {quiz_id} (Hz) ?", step=0.1, key="rep_identif")
                submit = st.form_submit_button("Valider l'Identification")
                
                if submit:
                    if abs(reponse - expected_freq) < (expected_freq * 0.1): 
                        st.session_state.step_unlocked = 3
                        st.success("✅ Identification correcte ! Accès au dimensionnement autorisé.")
                        st.rerun()
                    else:
                        st.error(f"❌ Incorrect. La valeur attendue est autour de {expected_freq:.1f} Hz.")
        else:
            st.info(f"✅ Validation réussie (Mode {quiz_id} identifié à {expected_freq:.2f} Hz).")
            st.write("Le module d'absorption est maintenant accessible.")
            if st.button("Passer à l'étape suivante 👉"):
                st.rerun()