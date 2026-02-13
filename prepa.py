import streamlit as st
import os

def app():
    st.title("👨‍🔬 Découverte du Métier : Ingénieur Système")
    st.markdown("---")

    # --- PARTIE 1 : LA PHYSIQUE DU SYSTÈME ---
    st.header("1. Tout est une histoire d'Énergie")
    
    # Bloc Introduction (Pleine largeur)
    st.write("""
    Pour comprendre mon métier, il faut d'abord regarder le monde comme un **échange d'énergie**.
    Imaginez n'importe quel système (une voiture, une centrale, un grille-pain) comme une boîte :
    
    1.  **L'Entrée** : On apporte de l'énergie (électricité, essence...).
    2.  **Le Système** : Il utilise cette énergie pour sa mission.
    3.  **La Sortie** : L'énergie qu'on n'a pas utilisée s'échappe (chaleur, bruit).
    """)
    
    st.info("Le secret, c'est ce qui se passe à l'intérieur de la boîte. L'énergie ne disparaît jamais : elle se stocke ou se transforme.")

    # Système en 2 colonnes comme demandé
    col_stock, col_transfo = st.columns(2)

    with col_stock:
        st.subheader("🔋 Le Stockage")
        st.caption("Comment garder l'énergie pour plus tard ?")
        
        st.write("""
        L'énergie s'accumule sous deux formes principales :
        
        * **Forme Potentielle (La Force) :** C'est une énergie "en attente". Comme un **ressort comprimé**, un arc tendu, ou de la pression dans une cocotte-minute. Le système "veut" revenir au repos.
            
        * **Forme Cinétique (La Vitesse) :** C'est l'énergie du mouvement. Comme un **vélo lancé**. Il a de l'**inertie**, c'est-à-dire qu'il veut continuer à avancer même si on arrête de pédaler.
        """)

    with col_transfo:
        st.subheader("🔄 La Transformation")
        st.caption("Comment l'énergie change de costume ?")
        
        st.write("""
        C'est là que ça devient intéressant ! L'énergie voyage tout le temps :
        
        1.  **Entre Domaines :** On peut transformer l'électricité en chaleur (grille-pain) ou le magnétisme en mouvement (moteur).
            
        2.  **L'Échange Dynamique :** Imaginez une masse au bout d'un ressort.
            * Le ressort pousse la masse ➔ Il lui donne de la **Vitesse** (Cinétique).
            * La masse, avec son élan, écrase le ressort ➔ Elle lui redonne de la **Force** (Potentielle).
        """)
        
    st.info("💡 Ce petit jeu de ping-pong entre la masse et le ressort, c'est ce qu'on appelle... une **VIBRATION** !")

    # --- PARTIE 2 : LE RÔLE DE L'INGÉNIEUR ---
    st.markdown("---")
    st.header("2. Mon Rôle : L'Architecte du Mouvement")
    
    st.write("""
    Dans une équipe, il y a des spécialistes : l'ingénieur électronique fait la carte à puce, le mécanicien fait le moteur, le thermicien gère le refroidissement. 
    Ils sont très forts dans leur domaine, mais ils ne regardent souvent que leur propre pièce du puzzle.
    
    **Moi, je suis l'Ingénieur Système.**
    """)
    
    with st.expander("🧐 Voir un exemple concret (La Centrale Nucléaire)", expanded=False):
        st.write("""
        Prenons une centrale nucléaire. C'est une chaîne de transformation complexe :
        1.  **Nucléaire → Thermique** : On casse des atomes pour chauffer de l'eau.
        2.  **Thermique → Pression** : L'eau devient vapeur et monte en pression (comme un ressort géant !).
        3.  **Pression → Mouvement** : La vapeur pousse une turbine (comme le vent sur une éolienne).
        4.  **Mouvement → Électricité** : La turbine fait tourner un alternateur.
        """)
        
        # Ajout du GIF ici.
        current_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(os.path.join(current_dir, "images"), "Reacteur_eau_pressurisee.gif")
        st.image(image_path, caption="Schéma simplifié : la transformation de la chaleur en électricité.")

        st.write("""
        Mon travail ici serait d'optimiser chaque transformation d'énergie pour qu'elle passe d'une étape à l'autre en se dissipant le moins possible !
        """)

    st.info("""
    **Ma mission :**
    Je dois comprendre comment ces énergies interagissent. 
    * Si on dissipe trop d'énergie ? **Ça chauffe** et ça gaspille.
    * Si on dissipe peu d'énergie et qu'elle n'a pas d'endroit ou aller ? **Ça vibre** et ça fatigue les structures.
    * Si on stocke trop d'énergie sans la dissiper ? **Ça casse** et ça coûte cher.
    """)

    # --- PARTIE 3 : LE PHÉNOMÈNE VIBRATOIRE ---
    st.markdown("---")
    st.header("3. Les Vibrations : Cœur du Réacteur")
    
    st.write("""
    C'est ici que les choses se compliquent. Les phénomènes vibratoires ne sont **pas très intuitifs**. 
    C'est invisible, c'est rapide, et ça peut avoir des conséquences énormes.
    """)

    col_utile, col_danger = st.columns(2)

    with col_utile:
        st.success("✅ Quand la vibration est UTILE")
        st.caption("L'exemple de l'Électronique")
        st.write("""
        Parfois, on crée des vibrations volontairement ! 
        Dans vos téléphones ou ordinateurs, un petit cristal (le quartz) vibre à une fréquence très précise.
        
        Cela crée une **horloge** : c'est comme le batteur d'un groupe de musique, ça permet à tous les composants de se synchroniser pour travailler ensemble.
        """)

    with col_danger:
        st.error("⚠️ Quand la vibration est DANGEREUSE")
        st.caption("L'exemple de la Mécanique")
        st.write("""
        Mais le plus souvent, pour une structure, la vibration est l'ennemi n°1.
        Si l'énergie s'accumule et fait vibrer une pièce trop fort, elle fatigue le matériau jusqu'à la rupture.
        
        Réduire ces vibrations n'est pas simple. L'énergie est têtue : si on l'empêche de sortir par la porte, elle essaiera de passer par la fenêtre !
        """)
        # 

    # --- PARTIE 4 : LA MISSION ---
    st.markdown("---")
    st.header("3. Notre Mission Aujourd'hui")
    
    col_mission, col_image = st.columns([1, 1])
    
    with col_mission:
        st.write("""
        Le domaine où on m'appelle le plus souvent, c'est justement la **Vibration**.
        
        Une machine qui vibre, c'est une machine qui a de l'énergie en trop et qui ne sait pas comment s'en débarrasser. 
        Elle la transmet au sol, aux murs... C'est désagréable, et surtout, ça peut détruire la structure.
        
        **Le cas client :**
        Un industriel a installé une **centrifugeuse** (une grosse essoreuse). 
        Il l'a suspendue à une poutre au bout d'un ressort pour éviter que les vibrations ne se transmettent à tout le bâtiment par le sol. 
        """)
        st.warning("""
        🚨 **L'Urgence :**
        L'industriel a oublié un détail : la poutre est souple. Elle agit comme un ressort.
        La machine a un défaut (un balourd). Elle agit comme un excitateur.
        
        Résultat : **Tout tremble.** L'usine est à l'arrêt.
        """)
        st.write("Il ne veut pas tout reconstruire (€). Il nous appelle pour trouver une solution intelligente pour calmer l'énergie de sa machine.")
    
    with col_image:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(os.path.join(current_dir, "images"), "centrifugeuse.png")
        st.image(image_path, caption="Photo conceptuelle : la centrifugeuse suspendue à une poutre.")


    st.markdown("---")
    
    # --- BOUTON D'ACTION ---
    st.markdown("### 👉 À vous de jouer : Enfilez votre casquette d'ingénieur système !")
    
    _, col_btn, _ = st.columns([1, 2, 1])
    with col_btn:
        # C'est ici qu'on débloque le niveau suivant (Niveau 1 : Intro)
        if st.button("🚀 Relever le défi !", type="primary", use_container_width=True):
            st.session_state.step_unlocked = 1
            st.toast("Accès autorisé au dossier technique...", icon="🔓")
            st.rerun()