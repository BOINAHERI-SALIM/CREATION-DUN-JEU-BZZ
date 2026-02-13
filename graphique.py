import tkiteasy as tki
from PIL import Image
from classes import NCASES


class InterfaceGraphique:
    """
    Gère l'affichage graphique du jeu avec tkiteasy.

    Cette classe s'adapte automatiquement à différentes tailles de grille
    en calculant dynamiquement la taille des cases et des éléments visuels.
    """

    def __init__(self, NCASES, marge, hauteur_zone_infos):
        """
        Initialise l'interface graphique avec une taille adaptative.

        Args:
            ncases (int): Nombre de cases par côté de la grille
            marge (int): Taille de la marge autour de la grille en pixels
            hauteur_zone_infos (int): Hauteur de la zone d'informations en bas
        """
        # Calcul adaptatif : la grille totale fait 640px, divisée par le nombre de cases
        # Exemple : 16 cases → 40px par case ; 32 cases → 20px par case
        self.taille_case = 640 // NCASES
        self.marge = marge
        self.hauteur_zone_infos = hauteur_zone_infos

        # Calcul des dimensions de la fenêtre
        largeur = NCASES * self.taille_case + 2 * self.marge
        hauteur = NCASES * self.taille_case + 2 * self.marge + self.hauteur_zone_infos

        # Création de la fenêtre et initialisation des caches
        self.canevas = tki.ouvrirFenetre(largeur, hauteur)
        self.images_abeilles = {}  # Cache pour les images d'abeilles redimensionnées
        self.boutons = []  # Liste des boutons cliquables

    def dessiner_interface(self, grille_fleurs, abeilles, stocks_ruches, ruches_pos,
                           couleurs_joueurs, joueur_actuel, tour_global, mode,
                           sous_mode=None, abeille_selectionnee=None):
        """
        Dessine l'ensemble de l'interface graphique du jeu.

        Args:
            grille_fleurs (dict): Dictionnaire des positions et fleurs
            abeilles (list): Liste des abeilles présentes sur la grille
            stocks_ruches (dict): Stocks de nectar par joueur
            ruches_pos (dict): Positions des ruches par joueur
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
            joueur_actuel (int): ID du joueur dont c'est le tour
            tour_global (int): Numéro du tour de jeu
            mode (str): Mode de jeu actuel ("ponte" ou "action")
            sous_mode (str, optional): Sous-mode de la phase action
            abeille_selectionnee (Abeille, optional): Abeille actuellement sélectionnée
        """
        # Fond vert pour toute la fenêtre
        largeur = self.canevas.winfo_reqwidth()
        hauteur = self.canevas.winfo_reqheight()
        self.canevas.dessinerRectangle(0, 0, largeur, hauteur, "forest green")

        # Dessin des différents éléments du jeu
        self.dessiner_grille_avec_zones_ruches(ruches_pos, couleurs_joueurs) # ce sont des appels de fonction
        self.dessiner_ruches_aux_coins(ruches_pos, couleurs_joueurs)  # ce sont des appels de fonction
        self.dessiner_fleurs_avec_nectar(grille_fleurs)  # ce sont des appels de fonction
        self.dessiner_toutes_les_abeilles(abeilles, couleurs_joueurs)  # ce sont des appels de fonction

        # Affichage des informations et boutons en bas
        self.afficher_infos(stocks_ruches, couleurs_joueurs, joueur_actuel,
                            tour_global, mode, sous_mode, abeille_selectionnee)

    def dessiner_grille_avec_zones_ruches(self, ruches_pos, couleurs_joueurs):
        """
        Dessine la grille de jeu avec les zones colorées autour des ruches.

        Args:
            ruches_pos (dict): Positions des ruches par joueur
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
        """
        # Couleurs pastel pour les zones de ruches
        couleurs_zones = {
            "blue": "light blue", "red": "misty rose",
            "yellow": "light yellow", "orange": "peach puff"
        }

        # Parcours de toutes les cases de la grille
        for colonne in range(NCASES):
            for ligne in range(NCASES):
                # Calcul de la position en pixels
                position_x = self.marge + colonne * self.taille_case
                position_y = self.marge + ligne * self.taille_case

                # Détermination de la couleur : zone de ruche ou terrain neutre
                couleur = "dark green"
                for id_joueur, position_ruche in ruches_pos.items():
                    # Zone de 4x4 autour de chaque ruche
                    if abs(colonne - position_ruche[0]) < 4 and abs(ligne - position_ruche[1]) < 4:  # ici on demande si la case est à 4 colonnes de la ruche et La case est-elle à moins de 4 lignes de la ruche si OUI CEST UNE ZONE PROTEGE DONC ON MET LA COULEUR DE L'EQUIPE
                        couleur = couleurs_zones[couleurs_joueurs[id_joueur]]
                        break

                # Dessin de la case avec sa couleur et ses bordures
                self.canevas.dessinerRectangle(position_x, position_y, self.taille_case, self.taille_case, couleur)
                self.canevas.dessinerLigne(position_x, position_y, position_x + self.taille_case, position_y, "black")
                self.canevas.dessinerLigne(position_x, position_y, position_x, position_y + self.taille_case, "black")

    def dessiner_ruches_aux_coins(self, ruches_pos, couleurs_joueurs):
        """
        Dessine les ruches aux quatre coins de la grille.

        Args:
            ruches_pos (dict): Positions des ruches par joueur
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
        """
        for id_joueur, position in ruches_pos.items():
            # Calcul du centre de la case où se trouve la ruche
            centre_x = self.marge + position[0] * self.taille_case + self.taille_case // 2
            centre_y = self.marge + position[1] * self.taille_case + self.taille_case // 2

            # Rayon adaptatif : 1/3 de la taille de case, minimum 8px
            # Plus la grille est grande, plus les ruches sont petites
            self.canevas.dessinerDisque(centre_x, centre_y, max(8, self.taille_case // 3), couleurs_joueurs[id_joueur])

    def dessiner_fleurs_avec_nectar(self, grille_fleurs):
        """
        Dessine les fleurs qui contiennent encore du nectar.

        Args:
            grille_fleurs (dict): Dictionnaire des positions et fleurs
        """
        for position, fleur in grille_fleurs.items():
            # Ne dessiner que les fleurs ayant encore du nectar
            if fleur.nectar > 0:
                # Calcul du centre de la case
                centre_x = self.marge + position[0] * self.taille_case + self.taille_case // 2
                centre_y = self.marge + position[1] * self.taille_case + self.taille_case // 2

                # Rayon adaptatif : 1/5 de la taille de case, minimum 5px
                self.canevas.dessinerDisque(centre_x, centre_y, max(5, self.taille_case // 5), "pink")

    def dessiner_toutes_les_abeilles(self, abeilles, couleurs_joueurs):
        """
        Dessine toutes les abeilles selon leur état (OK ou KO).

        Args:
            abeilles (list): Liste des abeilles à dessiner
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
        """
        for abeille in abeilles:
            if abeille.etat == "OK":
                self.dessiner_une_abeille_active(abeille, couleurs_joueurs)
            else:
                self.dessiner_une_abeille_ko(abeille)

    def dessiner_une_abeille_active(self, abeille, couleurs_joueurs):
        """
        Dessine une abeille en état actif avec son image et son nectar.

        Args:
            abeille (Abeille): L'abeille à dessiner
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
        """
        # Calcul du centre de la case
        centre_x = self.marge + abeille.position[0] * self.taille_case + self.taille_case // 2
        centre_y = self.marge + abeille.position[1] * self.taille_case + self.taille_case // 2

        # Correspondance entre couleurs anglaises et françaises pour les noms de fichiers
        mapping_couleurs = {"blue": "bleu", "red": "rouge", "yellow": "jaune", "orange": "orange"}
        nom_couleur = mapping_couleurs[couleurs_joueurs[abeille.id_joueur]]

        # Calcul adaptatif de la taille d'image : 75% de la case, minimum 20px
        taille_img = max(20, int(self.taille_case * 0.75))
        cle_cache = f"{abeille.variete}_{nom_couleur}_{taille_img}"

        # Chargement et mise en cache de l'image redimensionnée
        if cle_cache not in self.images_abeilles:
            image = Image.open(f"images/{abeille.variete}_{nom_couleur}.png")
            image = image.resize((taille_img, taille_img), Image.Resampling.LANCZOS)
            chemin_image = f"images/temp_{cle_cache}.png"
            image.save(chemin_image)
            self.images_abeilles[cle_cache] = chemin_image

        # Affichage de l'image de l'abeille
        self.canevas.afficherImage(centre_x, centre_y, self.images_abeilles[cle_cache], ancre="center")

        # Affichage du compteur de nectar si l'abeille en transporte
        if abeille.nectar > 0:
            # Position et taille adaptatives pour le texte
            self.canevas.afficherTexte(
                str(abeille.nectar),
                centre_x + self.taille_case // 4,  # Décalage à 1/4 de case
                centre_y - self.taille_case // 4,
                "gold",
                max(12, self.taille_case // 3)  # Taille de police adaptative
            )

    def dessiner_une_abeille_ko(self, abeille):
        """
        Dessine une abeille mise KO avec un disque gris et le temps restant.

        Args:
            abeille (Abeille): L'abeille KO à dessiner
        """
        # Calcul du centre de la case
        centre_x = self.marge + abeille.position[0] * self.taille_case + self.taille_case // 2
        centre_y = self.marge + abeille.position[1] * self.taille_case + self.taille_case // 2

        # Disque gris avec rayon adaptatif : 1/5 de la case, minimum 6px
        self.canevas.dessinerDisque(centre_x, centre_y, max(6, self.taille_case // 5), "gray")

        # Affichage du nombre de tours restants avant récupération
        self.canevas.afficherTexte(
            f"KO:{abeille.tours_ko_restants}",
            centre_x,
            centre_y + self.taille_case // 3,  # Légèrement en dessous du centre
            "white",
            max(7, self.taille_case // 5)  # Taille de police adaptative
        )

    def afficher_infos(self, stocks_ruches, couleurs_joueurs, joueur_actuel,
                       tour_global, mode, sous_mode=None, abeille_selectionnee=None):
        """
        Affiche les informations de jeu et les boutons dans la zone inférieure.

        Args:
            stocks_ruches (dict): Stocks de nectar par joueur
            couleurs_joueurs (dict): Couleurs associées à chaque joueur
            joueur_actuel (int): ID du joueur dont c'est le tour
            tour_global (int): Numéro du tour de jeu
            mode (str): Mode de jeu actuel ("ponte" ou "action")
            sous_mode (str, optional): Sous-mode de la phase action
            abeille_selectionnee (Abeille, optional): Abeille actuellement sélectionnée
        """
        # Calcul de la position de la zone d'informations (sous la grille)
        position_y_base = NCASES * self.taille_case + 2 * self.marge + 10
        centre_x = (NCASES * self.taille_case + 2 * self.marge) // 2

        # Affichage du joueur actuel et de ses statistiques
        noms_couleurs = {"blue": "Bleu", "red": "Rouge", "yellow": "Jaune", "orange": "Orange"}
        nom_couleur = noms_couleurs[couleurs_joueurs[joueur_actuel]]

        self.canevas.afficherTexte(f"Joueur {joueur_actuel} ({nom_couleur})", centre_x, position_y_base, "white", 14)
        self.canevas.afficherTexte(f"Nectar: {stocks_ruches[joueur_actuel]} | Tour: {tour_global}",
                                   centre_x, position_y_base + 20, "white", 14)

        # Réinitialisation de la liste des boutons
        self.boutons = []

        # Affichage des boutons selon la phase du jeu
        if mode == "ponte":
            self.afficher_boutons_phase_ponte(position_y_base + 45)
        else:
            self.afficher_boutons_phase_action(position_y_base + 45, centre_x, sous_mode, abeille_selectionnee)

    def afficher_boutons_phase_ponte(self, position_y_instructions):
        """
        Affiche les boutons de sélection d'abeille pendant la phase de ponte.

        Args:
            position_y_instructions (int): Position verticale de départ pour les boutons
        """
        centre_x = (NCASES * self.taille_case + 2 * self.marge) // 2

        # Instructions pour le joueur
        self.canevas.afficherTexte("PHASE PONTE - Choisissez une abeille:",
                                   centre_x, position_y_instructions, "yellow", 12)

        position_y_boutons = position_y_instructions + 20
        position_x_bouton = self.marge

        # Boutons pour chaque type d'abeille
        for nom_bouton, texte_bouton in [("ouvriere", "Ouvrière"), ("bourdon", "Bourdon"),
                                         ("eclaireuse", "Éclaireuse")]:
            self.boutons.append((nom_bouton, position_x_bouton, position_y_boutons, 90, 30))
            self.canevas.dessinerRectangle(position_x_bouton, position_y_boutons, 90, 30, "cyan")
            self.canevas.afficherTexte(texte_bouton, position_x_bouton + 45, position_y_boutons + 15, "black", 10)
            position_x_bouton += 95

        # Bouton pour passer la phase de ponte
        self.boutons.append(("passer_ponte", position_x_bouton, position_y_boutons, 90, 30))
        self.canevas.dessinerRectangle(position_x_bouton, position_y_boutons, 90, 30, "orange")
        self.canevas.afficherTexte("Passer", position_x_bouton + 45, position_y_boutons + 15, "black", 10)

    def afficher_boutons_phase_action(self, position_y_instructions, centre_x, sous_mode, abeille_selectionnee):
        """
        Affiche les boutons et instructions pendant la phase d'action.

        Args:
            position_y_instructions (int): Position verticale de départ
            centre_x (int): Position horizontale centrale
            sous_mode (str): Sous-mode actuel ("choix", "deplacement", etc.)
            abeille_selectionnee (Abeille): Abeille actuellement sélectionnée
        """
        position_y_boutons = position_y_instructions + 20

        # Bouton toujours présent pour terminer le tour
        self.boutons.append(("terminer_tour", self.marge, position_y_boutons, 150, 30))
        self.canevas.dessinerRectangle(self.marge, position_y_boutons, 150, 30, "lime green")
        self.canevas.afficherTexte("Terminer le tour", self.marge + 75, position_y_boutons + 15, "black", 11)

        # Affichage conditionnel selon le contexte
        if abeille_selectionnee:
            # Une abeille est sélectionnée : proposer déplacement et butinage
            self.canevas.afficherTexte("ACTION - Choisissez:", centre_x, position_y_instructions, "cyan", 12)

            # Bouton Déplacer
            position_x_deplacement = self.marge + 160
            self.boutons.append(("deplacer", position_x_deplacement, position_y_boutons, 100, 30))
            self.canevas.dessinerRectangle(position_x_deplacement, position_y_boutons, 100, 30, "light blue")
            self.canevas.afficherTexte("Déplacer", position_x_deplacement + 50, position_y_boutons + 15, "black", 11)

            # Bouton Butiner
            position_x_butinage = position_x_deplacement + 110
            self.boutons.append(("butiner", position_x_butinage, position_y_boutons, 100, 30))
            self.canevas.dessinerRectangle(position_x_butinage, position_y_boutons, 100, 30, "pink")
            self.canevas.afficherTexte("Butiner", position_x_butinage + 50, position_y_boutons + 15, "black", 11)

        elif sous_mode == "deplacement":
            # Mode déplacement : attendre le clic sur la destination
            self.canevas.afficherTexte("DEPLACEMENT - Cliquez sur la destination",
                                       centre_x, position_y_instructions, "light blue", 12)
        else:
            # Mode choix : attendre la sélection d'une abeille
            self.canevas.afficherTexte("ACTION - Cliquez sur une abeille",
                                       centre_x, position_y_instructions, "cyan", 12)

    def afficher_fin_partie(self):
        """
        Affiche le message de fin de partie au centre de la grille.
        """
        # Calcul du centre de la grille
        centre_grille_x = (NCASES * self.taille_case + 2 * self.marge) // 2
        centre_grille_y = (NCASES * self.taille_case + 2 * self.marge) // 2

        # Message en gros et en rouge
        self.canevas.afficherTexte("FIN DE PARTIE", centre_grille_x, centre_grille_y, "red", 40)

    def clic_sur_bouton(self, clic_x, clic_y):
        """
        Vérifie si un clic correspond à un bouton et retourne son nom.

        Args:
            clic_x (int): Coordonnée x du clic
            clic_y (int): Coordonnée y du clic

        Returns:
            str or None: Nom du bouton cliqué, ou None si aucun bouton
        """
        for nom_bouton, position_x, position_y, largeur, hauteur in self.boutons:
            # Test de collision rectangle
            if position_x <= clic_x <= position_x + largeur and position_y <= clic_y <= position_y + hauteur:
                return nom_bouton
        return None

    def attendreClic(self):
        """
        Attend un clic de l'utilisateur sur la fenêtre.

        Returns:
            Event: Événement de clic contenant les coordonnées x et y
        """
        return self.canevas.attendreClic()

    def fermerFenetre(self):
        """
        Ferme la fenêtre graphique et libère les ressources.
        """
        self.canevas.fermerFenetre()