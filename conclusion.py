import streamlit as st
import os

def app():
    st.title("🚀 Mission Accomplie : Et maintenant ?")

    # Chemin vers le dossier images
    current_dir = os.path.dirname(os.path.abspath(__file__))
    img_folder = os.path.join(current_dir, "images")

    # --- 1. LE RÉCAPITULATIF ---
    st.success("Bravo ! Tu as réussi à stabiliser la centrifugeuse.")
    st.write("""
    Tu viens de toucher du doigt le quotidien d'un **Ingénieur Système**. 
    Tu as analysé un problème, tu as compris la physique (les vibrations), tu as conçu une solution (l'absorbeur) et tu as piloté le tout (le contrôle).
    """)
    st.markdown("---")

    # --- 2. LA RÉALITÉ (COMPLEXITÉ) ---
    st.header("1. Ce n'était qu'un échauffement...")
    
    col_txt_complex, col_img_complex = st.columns([1, 1])
    
    with col_txt_complex:
        st.write("""
        Dans notre simulation, nous avions une seule poutre et un seul moteur. 
        **Dans la vraie vie, tout est lié.** C'est ce qu'on appelle la **Multiphysique**.
        
        Imagine une voiture électrique :
        * Si tu changes la batterie pour aller plus loin 🔋...
        * La voiture est plus lourde ⚖️...
        * Donc les suspensions doivent être plus dures 🔩...
        * Donc ça vibre plus fort dans l'habitacle 〰️...
        * Et le moteur chauffe plus vite 🔥 !
        
        L'ingénieur système est celui qui garde la vue d'ensemble pour éviter que la modification d'une petite pièce ne casse tout le reste.
        """)

        st.markdown("---")

        st.markdown("**Le cerveau de la machine (Loi de Commande PID) :**")
        # On explique que P = Présent, I = Passé (Intégrale), D = Futur (Dérivée)
        st.latex(r'''
            u(t) = \underbrace{K_p e(t)}_{\text{Présent}} + \underbrace{K_i \int e(t) dt}_{\text{Passé (Mémoire)}} + \underbrace{K_d \frac{de(t)}{dt}}_{\text{Futur (Anticipation)}}
            ''')
        st.caption("C'est la formule cachée derrière les boutons que tu as réglés tout à l'heure !")


        st.markdown("**La méthode mathématique nous permettant de simuler des systèmes complexes :**")
        st.latex(r'''
            \begin{bmatrix} \dot{x} \\ \ddot{x} \end{bmatrix} = 
            \begin{bmatrix} 0 & 1 \\ -K/M & -C/M \end{bmatrix} 
            \begin{bmatrix} x \\ \dot{x} \end{bmatrix} + 
            \begin{bmatrix} 0 \\ 1/M \end{bmatrix} u(t)
            ''')
        st.caption("Le langage mathématique qu'on utilise pour décrire le monde.")

        st.markdown("**L'algorithme qui prédit l'avenir (Filtre de Kalman) :**")
        # Equation du filtre de Kalman (Mise à jour de l'état)
        # On montre : Nouvelle Estimation = Prédiction + Gain * (Mesure - Prédiction)
        st.latex(r'''
            \hat{x}_{k} = \underbrace{\mathbf{A} \hat{x}_{k-1} + \mathbf{B} u_{k-1}}_{\text{Prédiction (Théorie)}} + \underbrace{\mathbf{K}_k (z_k - \mathbf{H} \hat{x}_{k-1})}_{\text{Correction (Capteurs)}}
            ''')
        st.caption("C'est cette formule qui permet à une fusée de savoir où elle est, même si son GPS coupe une seconde.")

    with col_img_complex:
            # Image : Projet Robotique (Complexité)
            img_path = os.path.join(img_folder, "Projet_Robotique.png")
            if os.path.exists(img_path):
                st.image(img_path, caption="Un projet que je fais avec des amis pour contrôler un brat robotique de 2m de haut !", width='stretch')
            else:
                st.warning(f"Image introuvable : {img_path}")

    # --- 3. LES SUPER-POUVOIRS DE L'INGÉNIEUR ---
    st.markdown("---")
    st.header("2. Tes futurs super-pouvoirs")
    
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.subheader("🔮 Prévoir le futur")
        st.write("**La Simulation (Jumeau Numérique)**")
        st.write("On construit la machine dans l'ordinateur avant de la construire en vrai. Ça permet de crasher 1000 avions virtuels pour être sûr que le vrai ne tombera jamais.")
    
    with c2:
        st.subheader("🛡️ Protéger")
        st.write("**La Sûreté de Fonctionnement**")
        st.write("Comme tu l'as fait avec l'absorbeur : on identifie les dangers (résonance, surchauffe, panne) et on invente des systèmes pour protéger les humains et le matériel.")

    with c3:
        st.subheader("🧠 Donner vie")
        st.write("**Le Contrôle & l'IA**")
        st.write("C'est toi qui codes le cerveau de la machine. C'est toi qui décides comment le robot bouge, comment le drone se stabilise ou comment la voiture freine toute seule.")

    # --- 4. LES SECTEURS (INSPIRATION) ---
    st.markdown("---")
    st.header("3. Où peux-tu travailler ?")
    st.write("L'ingénierie système est partout. Choisis ton aventure :")

    tabs = st.tabs(["🚀 Spatial", "🏎️ Transport", "⚡ Énergie", "🤖 Robotique/Santé"])
    
    # TAB 1 : SPATIAL
    with tabs[0]:
        col_s1, col_s2 = st.columns([1, 1])
        with col_s1:
            st.write("""
            **Le défi :** Une fusée, c'est une bombe contrôlée. 
            Les vibrations au décollage sont terrifiantes. Si on ne les maîtrise pas, les satellites sont détruits avant d'arriver en orbite.
            """)
            st.caption("🌌 *ArianeGroup, SpaceX, NASA, Airbus...*")
        with col_s2:
            img_path = os.path.join(img_folder, "SpaceX_Control.png")
            if os.path.exists(img_path):
                st.image(img_path, caption="Interface de contrôle SpaceX", width='stretch')
    
    # TAB 2 : TRANSPORT (RAFALE)
    with tabs[1]:
        col_t1, col_t2 = st.columns([1, 1])
        with col_t1:
            st.write("""
            **Le défi :** Faire voler un avion de chasse instable par nature, ou concevoir le métro automatique de demain.
            Sans l'ordinateur de bord qui corrige la trajectoire 100 fois par seconde, ces avions ne pourraient même pas voler ! 
            Mais il y a aussi la voiture autonome, les trains à sustentation magnétique, ou les drones de livraison qui sont des terrains de jeu passionnants pour les ingénieurs systèmes.
            """)
            st.caption("✈️ *Dassault Aviation, Thales, Safran, Alstom...*")
        with col_t2:
            img_path = os.path.join(img_folder, "Rafale_Control.png")
            if os.path.exists(img_path):
                st.image(img_path, caption="Systèmes embarqués (Rafale)", width='stretch')

    # TAB 3 : ÉNERGIE (ÉOLIENNE)
    with tabs[2]:
        col_e1, col_e2 = st.columns([1, 1])
        with col_e1:
            st.write("""
            **Le défi :** Piloter l'orientation des pales d'une éolienne en pleine tempête pour récupérer le maximum d'énergie sans qu'elle ne se brise.
            """)
            st.caption("⚡ *EDF, Vestas, General Electric, Engie...*")
        with col_e2:
            img_path = os.path.join(img_folder, "WindTurbine_Control.png")
            if os.path.exists(img_path):
                st.image(img_path, caption="Simulation de flux (Éolien)", width='stretch')

    # TAB 4 : ROBOTIQUE
    with tabs[3]:
        col_r1, col_r2 = st.columns([1, 1])
        with col_r1:
            st.write("""
            **Le défi :** Créer des robots qui peuvent marcher, sauter, ou opérer des patients avec une précision chirurgicale.
            C'est le mélange parfait entre mécanique, électronique et intelligence artificielle.
            """)
            st.caption("🦿 *Boston Dynamics, Aldebaran, Medtronic...*")
        with col_r2:
            img_path = os.path.join(img_folder, "Robotic_Control.png")
            if os.path.exists(img_path):
                st.image(img_path, caption="Robotique avancée", width='stretch')

    # --- 5. FINAL CALL TO ACTION ---
    st.markdown("---")
    st.info("""
    ### 🎓 Le mot de la fin

    L'ingénieur n'est pas celui qui connaît toutes les réponses par cœur.
    C'est celui qui n'a pas peur de se poser les questions, de tester, de se tromper, et de recommencer jusqu'à ce que ça marche.

    **Le monde a besoin de gens curieux comme toi pour construire demain.**
    """)