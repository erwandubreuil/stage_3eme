import numpy as np

class BeamSimulator:
    def __init__(self, length=1.0, nx=2000, fundamental_freq=3.5):
        self.L = length
        self.x = np.linspace(0, self.L, nx)
        self.nx = nx
        self.modes = 5 
        self.base_freq = fundamental_freq 
    
    def get_natural_freq(self, n):
        return self.base_freq * (n**2)

    def get_mode_shape(self, n, condition="Appuyée-Appuyée"):
        if condition == "Appuyée-Appuyée":
            return np.sin(n * np.pi * self.x / self.L)
        elif condition == "Encastrée-Libre":
            betas_L = [1.875, 4.694, 7.855, 10.996, 14.137]
            if n > 5: return np.zeros_like(self.x)
            bL = betas_L[n-1]
            sigma = (np.sinh(bL) - np.sin(bL)) / (np.cosh(bL) + np.cos(bL))
            arg = bL * self.x / self.L
            shape = (np.cosh(arg) - np.cos(arg)) - sigma * (np.sinh(arg) - np.sin(arg))
            return shape / np.max(np.abs(shape))
        return np.zeros_like(self.x)

    def _get_modal_properties(self, n):
        omega_n = 2 * np.pi * self.get_natural_freq(n)
        M = 1.0 
        K = M * (omega_n ** 2)
        C = 2 * 0.01 * np.sqrt(K * M) 
        return M, K, C

    def build_state_space(self, abs_params, abs_x, exc_x, sensor_xs, condition):
        """Construit le modèle d'état (A, B, C) pour le système couplé."""
        N = self.modes
        
        # 1. Absorbeur
        M1, _, _ = self._get_modal_properties(1) 
        ma = (abs_params['mass_ratio'] / 100.0) * M1
        ka = ma * (2 * np.pi * abs_params['f_abs'])**2
        ca = 2 * abs_params['z_abs'] * np.sqrt(ka * ma)

        # 2. Matrices Système (Coordonnées généralisées)
        M_sys = np.eye(N + 1)
        K_sys = np.zeros((N + 1, N + 1))
        C_sys = np.zeros((N + 1, N + 1))

        idx_abs = np.abs(self.x - abs_x).argmin()

        # Remplissage masse absorbeur
        M_sys[N, N] = ma 

        for i in range(N):
            mi, ki, ci = self._get_modal_properties(i+1)
            phi_i = self.get_mode_shape(i+1, condition)[idx_abs]

            # Diagonale Poutre
            K_sys[i, i] = ki + ka * (phi_i**2)
            C_sys[i, i] = ci + ca * (phi_i**2)

            # Croisement Poutre-Poutre (via absorbeur)
            for j in range(i + 1, N):
                phi_j = self.get_mode_shape(j+1, condition)[idx_abs]
                K_sys[i, j] = K_sys[j, i] = ka * phi_i * phi_j
                C_sys[i, j] = C_sys[j, i] = ca * phi_i * phi_j

            # Croisement Poutre-Absorbeur
            K_sys[i, N] = K_sys[N, i] = -ka * phi_i
            C_sys[i, N] = C_sys[N, i] = -ca * phi_i

        # Diagonale Absorbeur
        K_sys[N, N] = ka
        C_sys[N, N] = ca

        # 3. Inversion et passage en State Space (A, B)
        # X = [positions; vitesses]
        M_inv = np.linalg.inv(M_sys)
        dim = N + 1
        
        A = np.zeros((2*dim, 2*dim))
        A[:dim, dim:] = np.eye(dim)
        A[dim:, :dim] = -M_inv @ K_sys
        A[dim:, dim:] = -M_inv @ C_sys

        B = np.zeros((2*dim, 1))
        idx_exc = np.abs(self.x - exc_x).argmin()
        
        F_vec = np.zeros(dim)
        for i in range(N):
            # Force projetée sur les modes poutre
            F_vec[i] = self.get_mode_shape(i+1, condition)[idx_exc]
        
        B[dim:, 0] = M_inv @ F_vec

        # 4. Matrice C (Capteurs)
        num_sensors = len(sensor_xs)
        C = np.zeros((num_sensors, 2*dim))
        
        for k, sx in enumerate(sensor_xs):
            idx_s = np.abs(self.x - sx).argmin()
            for i in range(N):
                # Le capteur ne voit que la contribution des modes poutre
                C[k, i] = self.get_mode_shape(i+1, condition)[idx_s]
            
        return A, B, C

    # --- MÉTHODES UTILITAIRES POUR L'UI RESTANTES (calcul statique etc.) ---
    def compute_displacement(self, strike_x, t, condition, target_xs=None):
        # (Garder la version précédente pour identification.py)
        w = np.zeros(self.nx)
        w_sensors = []
        idx_strike = np.abs(self.x - strike_x).argmin()
        for n in range(1, self.modes + 1):
            phi_n = self.get_mode_shape(n, condition)
            amp = phi_n[idx_strike]
            omega = 2 * np.pi * self.get_natural_freq(n)
            w += phi_n * amp * np.cos(omega * t) * np.exp(-0.5 * t)
        if target_xs:
            for tx in target_xs: w_sensors.append(np.interp(tx, self.x, w))
        return w, w_sensors
    
    def solve_steady_state(self, exc_freq, exc_x, abs_x, abs_params, target_mode, condition):
        """
        Résout le système couplé (Poutre + Absorbeur) en régime permanent sinusoïdal.
        Retourne les amplitudes complexes.
        """
        omega = 2 * np.pi * exc_freq
        
        # 1. Propriétés Poutre (Mode Cible)
        M1, K1, C1 = self._get_modal_properties(target_mode)
        
        # 2. Propriétés Absorbeur
        # abs_params = {'mass_ratio': %, 'f_abs': Hz, 'z_abs': float}
        mu = abs_params['mass_ratio'] / 100.0
        ma = mu * M1
        ka = ma * (2 * np.pi * abs_params['f_abs'])**2
        ca = 2 * abs_params['z_abs'] * np.sqrt(ka * ma)

        # 3. Projections géométriques
        phi = self.get_mode_shape(target_mode, condition)
        phi_abs = np.interp(abs_x, self.x, phi) # Valeur modale au point d'accroche
        phi_exc = np.interp(exc_x, self.x, phi) # Valeur modale au point de frappe

        # 4. Impédances complexes
        # Z = -w²M + iwC + K
        Z_poutre = -omega**2 * M1 + 1j * omega * C1 + K1
        Z_abs_mass = -omega**2 * ma              
        Z_liaison  = 1j * omega * ca + ka        

        # 5. Construction du système matriciel A * X = B
        # Ligne 1 : Poutre, Ligne 2 : Absorbeur
        A11 = Z_poutre + (phi_abs**2 * Z_liaison)
        A12 = -phi_abs * Z_liaison
        A21 = -phi_abs * Z_liaison
        A22 = Z_abs_mass + Z_liaison
        
        A_mat = np.array([[A11, A12], [A21, A22]], dtype=complex)
        
        # Vecteur Force (Unitaire)
        F_modale = 1.0 * phi_exc 
        B_vec = np.array([F_modale, 0], dtype=complex)
        
        # 6. Résolution
        try:
            X_sol = np.linalg.solve(A_mat, B_vec)
            q_poutre = X_sol[0]      # Amplitude modale poutre
            x_absorbeur = X_sol[1]   # Déplacement absolu absorbeur
        except np.linalg.LinAlgError:
            q_poutre = 0
            x_absorbeur = 0
            
        # 7. Calcul Référence (SANS absorbeur) pour comparaison
        q_ref = F_modale / Z_poutre
        
        return q_poutre, x_absorbeur, q_ref

    def compute_spectrum_response(self, freq_range, exc_x, abs_x, abs_params, sensor_x, target_mode, condition):
        """
        Calcule la réponse fréquentielle globale (superposition des modes 1 à 4).
        """
        resp_sans = np.zeros_like(freq_range, dtype=complex)
        resp_avec = np.zeros_like(freq_range, dtype=complex)
        
        omega_axis = 2 * np.pi * freq_range

        # On boucle sur les modes significatifs
        for n in [1, 2, 3, 4, 5]:
            phi = self.get_mode_shape(n, condition)
            phi_exc_val = np.interp(exc_x, self.x, phi)
            phi_ecoute_val = np.interp(sensor_x, self.x, phi)
            phi_abs_val = np.interp(abs_x, self.x, phi) # Nécessaire pour le couplage

            Mn, Kn, Cn = self._get_modal_properties(n)

            # Impédance de base
            Z_poutre_vec = -omega_axis**2 * Mn + 1j * omega_axis * Cn + Kn
            
            # --- CAS SANS ABSORBEUR ---
            q_sans = (1.0 * phi_exc_val) / Z_poutre_vec
            resp_sans += q_sans * phi_ecoute_val

            # --- CAS AVEC ABSORBEUR ---
            if n == target_mode:
                # Calcul Vectorisé du système couplé pour toutes les fréquences
                # Params Absorbeur
                mu = abs_params['mass_ratio'] / 100.0
                ma = mu * Mn
                ka = ma * (2 * np.pi * abs_params['f_abs'])**2
                ca = 2 * abs_params['z_abs'] * np.sqrt(ka * ma)
                
                Z_abs_vec = -omega_axis**2 * ma
                Z_liaison_vec = 1j * omega_axis * ca + ka
                
                # Dénominateur (Déterminant)
                term1 = Z_poutre_vec + (phi_abs_val**2 * Z_liaison_vec)
                term2 = Z_abs_vec + Z_liaison_vec
                cross = (-phi_abs_val * Z_liaison_vec)**2
                det = term1 * term2 - cross
                
                # Résolution pour q (poutre) par Cramer
                num = (1.0 * phi_exc_val) * term2
                q_avec = num / det
            else:
                # L'absorbeur n'influence pas (ou peu) les autres modes dans ce modèle simplifié
                q_avec = q_sans
            
            resp_avec += q_avec * phi_ecoute_val
            
        return np.abs(resp_sans), np.abs(resp_avec)