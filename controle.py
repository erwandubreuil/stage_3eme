import streamlit as st
import numpy as np
import plotly.graph_objects as go

def app():

    if 'scenario_config' not in st.session_state:
        st.error("⚠️ Veuillez repasser par l'accueil pour charger la configuration.")
        return

    config = st.session_state.scenario_config
    beam = st.session_state.beam_model
    TARGET_RPM = config["target_rpm"]

    # --- 1. PARAMÈTRES TEMPORELS ---
    DT_DISPLAY = 0.01       # Rafraichissement graphique (20 fps)
    SIM_TIME = 10.0         
    
    SUB_STEPS = 50          # 50 pas de physique par image suffisent avec RK4
    DT_PHYSICS = DT_DISPLAY / SUB_STEPS  

    # Paramètres Mécaniques
    INERTIA = 0.2           
    FRICTION = 0.05         
    MOTOR_LAG = 0.4         
    ALARM_LEVEL = config.get("alarm_level", 0.0007)       
    OVERSHOOT_LIMIT = TARGET_RPM * 1.1

    if "control_level" not in st.session_state: st.session_state.control_level = 1 

    col_text, col_obj = st.columns([2, 1])
    with col_text:
        st.title("🎛️ Mission Finale : Le Pilote du Système")
    with col_obj:
        st.info(f"🎯 Cible : {TARGET_RPM} tr/min")

    st.markdown("---")

    # --- CONTRÔLES ---
    col_ctrl, col_plot = st.columns([1, 2])
    with col_ctrl:
        st.subheader("🎚️ Réglages")
        
        # --- NOUVEAU : ACTIVATION ABSORBEUR ---
        col_tg, col_txt = st.columns([0.4, 0.6])
        use_absorber = col_tg.toggle("🛡️ Activer", value=True)
        col_txt.markdown(f"<div style='padding-top:5px; font-weight:bold; color:{'green' if use_absorber else 'red'}'>{'✅ Connecté' if use_absorber else '⚠️ Déconnecté'}</div>", unsafe_allow_html=True)
                    
        st.write(" **Configuration Contrôleur**")
        
        kp = st.slider("⚡ Puissance (P)", 0.0, 1.0, 0.1, 0.01)
        st.caption("*Donne de l'énergie quand on est loin de la cible.*")
        kd = st.slider("🧠 Stabilité (D)", 0.0, 1.0, 0.0, 0.01)
        st.caption("*Freine si la vitesse change trop vite (Anticipation).*")
        
        ki = 0.0
        if st.session_state.control_level >= 2:
            ki = st.slider("💾 Correction Mémoire (I)", 0.0, 0.5, 0.0, 0.01)
            st.caption("*Compense les frottements qui nous empêchent de finir le trajet.*")

    # --- INITIALISATION STATE SPACE ---
    # Récupération ou valeurs par défaut
    abs_x = st.session_state.get('absorbeur_x', 0.5)
    if abs_x is None: abs_x = 0.5 # Fallback si non défini
    
    # Sécurité si les params n'existent pas
    if "target_freq" in config:
        default_freq = config["target_freq"]
    else:
        default_freq = 14.0 # Valeur fallback

    # LOGIQUE D'ACTIVATION / DÉSACTIVATION
    # Si désactivé, on met une masse quasi-nulle (1e-6)
    # Cela découple mathématiquement l'absorbeur de la poutre sans casser la matrice
    ratio_masse = 5 if use_absorber else 0.00001
    
    abs_params = {
        'mass_ratio': ratio_masse, 
        'f_abs': default_freq, 
        'z_abs': 0.02
    }
    
    capteurs_pos = st.session_state.get('capteurs', [0.3, 0.7])
    if not capteurs_pos: capteurs_pos = [0.5]
    
    point_impact = st.session_state.get('point_impact', 0.5)
    condition = config.get("condition", "Appuyée-Appuyée")

    # Construction Matrices (A, B, C)
    # A = Matrice dynamique, B = Matrice d'entrée (Force)
    A_sys, B_sys, C_sys = beam.build_state_space(abs_params, abs_x, point_impact, capteurs_pos, condition)
    
    # Optimisation : On aplatit B pour les calculs vectoriels
    B_flat = B_sys.flatten()
    
    num_states = A_sys.shape[0]
    X_state = np.zeros(num_states) 

    # --- BOUCLE DE SIMULATION ---
    display_steps = int(SIM_TIME / DT_DISPLAY)
    time_axis = np.linspace(0, SIM_TIME, display_steps)
    
    rpm_history = np.zeros(display_steps)
    sensor_history = np.zeros((display_steps, len(capteurs_pos)))
    
    current_rpm = 0.0
    current_torque = 0.0
    integral_error = 0.0
    prev_rpm = 0.0
    phase_angle = 0.0 
    
    max_vib_reached = 0.0
    prog_bar = st.progress(0)

    # --- FONCTION DYNAMIQUE (dX/dt = AX + Bu) ---
    def system_dynamics(x, u_val):
        return A_sys @ x + (B_flat * u_val)

    for i in range(display_steps):
        # --- 1. CONTRÔLEUR PID (Temps lent) ---
        error = TARGET_RPM - current_rpm
        
        P_term = kp * error
        integral_error += error * DT_DISPLAY
        integral_error = np.clip(integral_error, -1000, 1000) # Anti-windup
        I_term = ki * integral_error
        
        d_rpm = (current_rpm - prev_rpm) / DT_DISPLAY
        D_term = -kd * d_rpm
        
        command_torque = P_term + I_term + D_term
        
        # Modèle Moteur
        current_torque += (command_torque - current_torque) * (DT_DISPLAY / MOTOR_LAG)
        prev_rpm = current_rpm
        
        resistive_torque = FRICTION * current_rpm
        net_torque = current_torque - resistive_torque
        acceleration = net_torque / INERTIA
        
        current_rpm += acceleration * DT_DISPLAY
        if current_rpm < 0: current_rpm = 0
        
        rpm_history[i] = current_rpm

        # --- 2. PHYSIQUE VIBRATOIRE (Runge-Kutta 4) ---
        # C'est ici que la magie opère pour la stabilité
        for _ in range(SUB_STEPS):
            # Mise à jour continue de la phase
            freq_hz = current_rpm / 60.0
            omega = 2 * np.pi * freq_hz
            phase_angle += omega * DT_PHYSICS
            
            # Calcul Force (Balourd)
            force_mag = (freq_hz / (default_freq + 1e-6))**2 
            u_t = force_mag * np.sin(phase_angle)
            
            # --- ALGORITHME RK4 ---
            # k1 = Pente au début
            k1 = system_dynamics(X_state, u_t)
            
            # k2 = Pente à mi-chemin (basée sur k1)
            k2 = system_dynamics(X_state + 0.5 * DT_PHYSICS * k1, u_t)
            
            # k3 = Pente à mi-chemin (basée sur k2)
            k3 = system_dynamics(X_state + 0.5 * DT_PHYSICS * k2, u_t)
            
            # k4 = Pente à la fin
            k4 = system_dynamics(X_state + DT_PHYSICS * k3, u_t)
            
            # Moyenne pondérée pour avancer
            X_state += (DT_PHYSICS / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
            
            # SÉCURITÉ ANTI-EXPLOSION
            # Si jamais ça part à l'infini, on coupe pour ne pas casser le graph
            if np.max(np.abs(X_state)) > 1e4:
                X_state = np.clip(X_state, -1e4, 1e4)

        # Sortie Capteurs
        y_sensors = C_sys @ X_state
        sensor_history[i, :] = y_sensors
        
        # Max hold
        local_max = np.max(np.abs(y_sensors))
        if local_max > max_vib_reached: max_vib_reached = local_max
        
        if i % 10 == 0: prog_bar.progress(i / display_steps)

    prog_bar.empty()

    # --- GRAPHIQUES ---
    with col_plot:
        # Plot 1: RPM
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=time_axis, y=rpm_history, name="RPM Moteur", line=dict(color='blue', width=2)))
        fig1.add_hline(y=TARGET_RPM, line_dash="dash", line_color="green")
        fig1.add_hline(y=OVERSHOOT_LIMIT, line_dash="dot", line_color="red")
        fig1.update_layout(title="⏱️ Régime Moteur", height=200, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig1, width='stretch')

        # Plot 2: Vibrations
        fig2 = go.Figure()
        palette = ['#FF0000', '#FF8C00', '#9400D3', '#0000FF']
        
        for k in range(len(capteurs_pos)):
            color = palette[k % len(palette)]
            fig2.add_trace(go.Scatter(
                x=time_axis, y=sensor_history[:, k], 
                name=f"C{k+1}", line=dict(color=color, width=1), opacity=0.8
            ))
            
        fig2.add_hline(y=ALARM_LEVEL, line_color="red", line_width=2, annotation_text="DANGER")
        fig2.add_hline(y=-ALARM_LEVEL, line_color="red", line_width=2)
        
        status_text = " (Absorbeur ACTIF)" if use_absorber else " (Absorbeur INACTIF)"
        fig2.update_layout(
            title="〰️ Déplacement Capteurs" + status_text, 
            yaxis_title="Amplitude", margin=dict(l=0, r=0, t=30, b=0), height=250,
        )
        st.plotly_chart(fig2, width='stretch')

    # --- ANALYSE ---
    final_rpm = rpm_history[-1]
    max_rpm = np.max(rpm_history)
    
    success_speed = abs(final_rpm - TARGET_RPM) < (TARGET_RPM * 0.02)
    fail_overshoot = max_rpm > OVERSHOOT_LIMIT
    fail_alarm = max_vib_reached > ALARM_LEVEL

    st.subheader("📝 Analyse")
    c1, c2, c3 = st.columns(3)
    
    if success_speed: c1.success(f"Vitesse : {int(final_rpm)} rpm (OK)")
    else: c1.warning(f"Vitesse : {int(final_rpm)} rpm")
        
    if fail_overshoot: c2.error(f"Overshoot : {int(max_rpm)} rpm !")
    else: c2.success("Stabilité : OK")

    if fail_alarm: c3.error(f"Vibration : {max_vib_reached:.2f} (ALARME)")
    else: c3.success(f"Vibration : {max_vib_reached:.2f} (OK)")
    
    if not use_absorber and fail_alarm:
        st.warning("⚠️ **Sans absorbeur**, le passage de la résonance déclenche l'alarme !")
    elif fail_alarm and not fail_overshoot:
        st.info("💡 Conseil : Traversez la zone critique plus vite (augmentez P).")
    elif fail_overshoot:
        st.info("💡 Conseil : Vous allez trop vite ! Augmentez D pour freiner.")

    # Cas : Manque de I (Erreur statique)
    elif not success_speed and not fail_alarm and not fail_overshoot:
        st.warning("🤔 **Problème :** Le système est stable, mais il n'arrive pas à atteindre exactement la cible. Les frottements le ralentissent.")
        if st.session_state.control_level == 1:
            st.write("Le contrôleur P+D ne suffit plus. Il faut une 'mémoire' pour compenser l'erreur permanente.")
            if st.button("🛠️ Installer l'Intégrateur (I)"):
                st.session_state.control_level = 2
                st.rerun()

    # Cas : Victoire
    elif success_speed and not fail_alarm and not fail_overshoot:
        if use_absorber:
            st.balloons()
            st.success("🏆 **SYSTEME STABILISÉ !**")
            st.write("""
            Bravo ! Vous avez trouvé l'équilibre parfait :
            * Le contrôleur accélère suffisament pour traverser les zones de résonances rapidement.
            * Le contrôleur permet d'atteindre la vitesse désirée.
            * L'absorbeur évite que le système résonne à la vitesse désirée.
            """)
            st.divider()
            col_next, _ = st.columns([1, 2])
            with col_next:
                if st.button("➡️ Passer à la conclusion", type="primary", width='stretch'):
                    st.session_state.step_unlocked = 5
                    st.rerun()
        else:
            st.success("✅ Système stable (mais risqué sans absorbeur)")
        