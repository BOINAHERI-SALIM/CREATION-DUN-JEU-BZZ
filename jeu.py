from graphique import InterfaceGraphique
from classes import *


class JeuBzzzGraphique:
    """
    Classe principale du jeu gérant la logique et les règles.
    """

    def __init__(self):
        """Initialise une nouvelle partie du jeu."""
        self.marge = 40
        self.hauteur_zone_infos = 200
        self.interface = InterfaceGraphique(NCASES, self.marge, self.hauteur_zone_infos)

        self.grille_fleurs = {}
        self.abeilles = []
        self.stocks_ruches = {1: NECTAR_INITIAL, 2: NECTAR_INITIAL, 3: NECTAR_INITIAL, 4: NECTAR_INITIAL}
        self.ruches_pos = {1: (0, 0), 2: (NCASES - 1, 0), 3: (0, NCASES - 1), 4: (NCASES - 1, NCASES - 1)}
        self.couleurs_joueurs = {1: "blue", 2: "red", 3: "yellow", 4: "orange"}

        if NOMBRE_JOUEURS == 1:
            self.joueurs_actifs = [1]
        elif NOMBRE_JOUEURS == 2:
            self.joueurs_actifs = [1, 2]
        else:
            self.joueurs_actifs = [1, 2, 3, 4]

        self.joueur_actuel = 1
        self.tour_global = 0
        self.abeille_selectionnee = None
        self.mode = "ponte"
        self.sous_mode = None
        self.nectar_total_initial = 0

        self.initialiser_fleurs()

    def initialiser_fleurs(self):
        """
            Place les fleurs de manière symétrique sur la grille.

            Les fleurs sont placées dans le quart supérieur gauche de la grille,
            puis dupliquées symétriquement dans les trois autres quarts. Chaque
            fleur reçoit une quantité aléatoire de nectar et est placée en évitant
            les zones d'exclusion autour des ruches. Calcule également le nectar
            total initial pour la condition de victoire blitzkrieg.
            """
        nombre_fleurs_placees = 0
        moitie_grille = NCASES // 2

        while nombre_fleurs_placees < NFLEURS:
            x = random.randint(0, moitie_grille - 1)
            y = random.randint(0, moitie_grille - 1)

            positions = [
                (x, y),
                (NCASES - 1 - x, y),  # symetrie horizentale
                (x, NCASES - 1 - y),  # symetrie verticale
                (NCASES - 1 - x, NCASES - 1 - y)
            ]

            valides = True
            for p in positions:
                if est_zone_exclusion(p[0], p[1], 0):
                    valides = False
                    break

            if valides and positions[0] not in self.grille_fleurs:
                nectar = random.randint(1, MAX_NECTAR)
                for pos in positions:
                    self.grille_fleurs[pos] = Fleur(nectar)
                self.nectar_total_initial += nectar * 4
                nombre_fleurs_placees += 1

    def joueur_suivant(self):
        """
           Passe au joueur actif suivant.

           Incrémente le compteur de tour global lorsque tous les joueurs
           actifs ont joué leur tour. Le joueur suivant est déterminé de
           manière cyclique dans la liste des joueurs actifs.
           """
        index_actuel = self.joueurs_actifs.index(self.joueur_actuel)
        index_suivant = (index_actuel + 1) % len(self.joueurs_actifs)

        if index_suivant == 0:
            self.tour_global += 1

        self.joueur_actuel = self.joueurs_actifs[index_suivant]

    def verifier_fin_partie(self):
        """
        Vérifie si une condition de fin de partie est remplie.

        Les conditions de fin sont :
        - Timeout : le nombre de tours globaux atteint ou dépasse TIME_OUT
        - Victoire blitzkrieg : un joueur possède strictement plus de la moitié
          du nectar total initial dans sa ruche
        - Nectar épuisé : il n'y a plus aucun point de nectar disponible dans
          les fleurs et sur les abeilles

        Returns:
            tuple: (bool, str) - (True si partie terminée, raison de fin) ou
                   (False, "") si la partie continue
        """
        # Condition 1 : Timeout
        if self.tour_global >= TIME_OUT:
            return True, "Timeout"

        # Condition 2 : Victoire blitzkrieg
        seuil_blitzkrieg = self.nectar_total_initial / 2
        for id_joueur in self.joueurs_actifs:
            if self.stocks_ruches[id_joueur] > seuil_blitzkrieg:
                return True, f"Blitzkrieg joueur {id_joueur}"

        # Condition 3 : Plus de nectar disponible
        nectar_fleurs = sum(fleur.nectar for fleur in self.grille_fleurs.values())
        nectar_abeilles = sum(abeille.nectar for abeille in self.abeilles)

        if nectar_fleurs == 0 and nectar_abeilles == 0:
            return True, "Nectar épuisé"

        return False, ""

    def jouer(self):
        """
           Boucle principale du jeu.

           Gère l'affichage de l'interface, la détection des clics de souris,
           et le traitement des actions des joueurs. La partie se termine lorsque
           une des conditions de fin est remplie : timeout (TIME_OUT tours),
           victoire blitzkrieg (un joueur possède plus de 50% du nectar initial),
           ou épuisement total du nectar (fleurs et abeilles).
           """
        partie_en_cours = True

        while partie_en_cours:
            self.interface.dessiner_interface(
                self.grille_fleurs, self.abeilles, self.stocks_ruches,
                self.ruches_pos, self.couleurs_joueurs, self.joueur_actuel,
                self.tour_global, self.mode, self.sous_mode, self.abeille_selectionnee
            )

            evenement_clic = self.interface.attendreClic()
            nom_bouton = self.interface.clic_sur_bouton(evenement_clic.x, evenement_clic.y)

            if nom_bouton:
                self._traiter_bouton_clique(nom_bouton)
            else:
                case_x = (evenement_clic.x - self.marge) // self.interface.taille_case
                case_y = (evenement_clic.y - self.marge) // self.interface.taille_case
                if 0 <= case_x < NCASES and 0 <= case_y < NCASES:
                    self.gerer_clic(case_x, case_y)

            partie_terminee, raison = self.verifier_fin_partie()
            if partie_terminee:
                partie_en_cours = False

        self._afficher_fin_partie()

    def _traiter_bouton_clique(self, nom_bouton):
        """
    Traite l'action d'un bouton cliqué.

    Args:
        nom_bouton (str): Nom du bouton cliqué ("ouvriere", "bourdon",
            "eclaireuse", "passer_ponte", "deplacer", "butiner", "terminer_tour")

    Exécute l'action correspondante au bouton : ponte d'abeille, passage
    de phase, sélection de mode d'action, butinage ou fin de tour.
    """
        if nom_bouton in ["ouvriere", "bourdon", "eclaireuse"]:
            self.pondre_abeille(nom_bouton)
        elif nom_bouton == "passer_ponte":
            self.mode = "action"
            self.sous_mode = "choix"
        elif nom_bouton == "deplacer":
            self.sous_mode = "deplacement"
        elif nom_bouton == "butiner":
            self.butiner_abeille(self.abeille_selectionnee)
            self.abeille_selectionnee = None
            self.sous_mode = "choix"
        elif nom_bouton == "terminer_tour":
            self._terminer_tour()

    def _terminer_tour(self):
        """
    Termine le tour du joueur actuel.

    Déclenche la phase d'escarmouches (combats), le dépôt de nectar dans
    les ruches, passe au joueur suivant, gère les abeilles KO, et réinitialise
    le mode de jeu à la phase de ponte.
    """
        self.phase_escarmouches(self.joueur_actuel)
        self.deposer_nectar_ruche(self.joueur_actuel)
        self.joueur_suivant()
        self.gerer_abeilles_ko()
        self.mode = "ponte"
        self.sous_mode = None
        self.abeille_selectionnee = None

    def _afficher_fin_partie(self):
        """
    Affiche l'écran de fin de partie.

    Dessine l'interface finale avec les scores et résultats, affiche
    un message de fin de partie, attend un clic de l'utilisateur,
    puis ferme la fenêtre graphique.
    """
        self.interface.dessiner_interface(
            self.grille_fleurs, self.abeilles, self.stocks_ruches,
            self.ruches_pos, self.couleurs_joueurs, self.joueur_actuel,
            self.tour_global, self.mode, self.sous_mode, self.abeille_selectionnee
        )
        self.interface.afficher_fin_partie()
        self.interface.attendreClic()
        self.interface.fermerFenetre()

    def gerer_abeilles_ko(self):
        """
           Gère la récupération des abeilles KO.

           Pour chaque abeille du joueur actuel en état KO, décrémente le compteur
           de tours restants en KO. Si ce compteur atteint zéro, l'abeille revient
           en état OK. Réinitialise également le statut d'action de toutes les
           abeilles du joueur actuel.
           """
        for abeille in self.abeilles:
            if abeille.id_joueur == self.joueur_actuel and abeille.etat == "KO":
                abeille.tours_ko_restants -= 1
                if abeille.tours_ko_restants <= 0:
                    abeille.etat = "OK"
                    abeille.tours_ko_restants = 0

            if abeille.id_joueur == self.joueur_actuel:
                abeille.a_agi_ce_tour = False

    def pondre_abeille(self, type_variete):
        """
    Crée une nouvelle abeille sur la ruche.

    Args:
        type_variete (str): Type de l'abeille à créer ("ouvriere", "bourdon", "eclaireuse")

    Vérifie que le joueur a suffisamment de nectar et que la case de la
    ruche est libre. Si c'est le cas, crée une nouvelle abeille du type
    spécifié et déduit le coût de ponte du stock de nectar du joueur.
    """
        if self.stocks_ruches[self.joueur_actuel] < COUT_PONTE:
            return

        position_ruche = self.ruches_pos[self.joueur_actuel]

        for abeille in self.abeilles:
            if abeille.position == list(position_ruche):
                return

        nouvelle_abeille = Abeille(
            self.joueur_actuel, type_variete,
            position_ruche[0], position_ruche[1]
        )
        self.abeilles.append(nouvelle_abeille)
        self.stocks_ruches[self.joueur_actuel] -= COUT_PONTE

    def gerer_clic(self, case_x, case_y):
        """
    Gère les clics sur la grille.

    Args:
        case_x (int): Coordonnée x de la case cliquée
        case_y (int): Coordonnée y de la case cliquée

    En mode action, permet soit de sélectionner une abeille (sous-mode "choix"),
    soit de déplacer l'abeille sélectionnée (sous-mode "deplacement").
    """
        if self.mode != "action":
            return

        if self.sous_mode == "choix":
            self._selectionner_abeille(case_x, case_y)
        elif self.sous_mode == "deplacement" and self.abeille_selectionnee:
            self._deplacer_abeille_selectionnee(case_x, case_y)

    def _selectionner_abeille(self, case_x, case_y):
        """
    Sélectionne une abeille à la position donnée.

    Args:
        case_x (int): Coordonnée x de la case
        case_y (int): Coordonnée y de la case

    Sélectionne l'abeille du joueur actuel qui se trouve à la position
    spécifiée, si elle est en état OK et n'a pas encore agi ce tour.
    """
        for abeille in self.abeilles:
            if (abeille.id_joueur == self.joueur_actuel and
                    abeille.etat == "OK" and
                    not abeille.a_agi_ce_tour and
                    abeille.position == [case_x, case_y]):
                self.abeille_selectionnee = abeille
                break

    def _deplacer_abeille_selectionnee(self, case_x, case_y):
        """
    Déplace l'abeille sélectionnée vers la case cliquée.

    Args:
        case_x (int): Coordonnée x de destination
        case_y (int): Coordonnée y de destination

    Vérifie que le déplacement est valide (case libre, pas de zone d'exclusion,
    distance appropriée selon le type d'abeille). Si le déplacement est valide,
    déplace l'abeille et marque qu'elle a agi. Réinitialise ensuite la sélection.
    """
        abeille = self.abeille_selectionnee

        for autre in self.abeilles:
            if autre.position == [case_x, case_y]:
                self.abeille_selectionnee = None
                self.sous_mode = "choix"
                return

        if est_zone_exclusion(case_x, case_y, self.joueur_actuel):
            self.abeille_selectionnee = None
            self.sous_mode = "choix"
            return

        dx = abs(case_x - abeille.position[0])
        dy = abs(case_y - abeille.position[1])

        valide = (max(dx, dy) == 1) if abeille.peut_diag else (dx + dy == 1)

        if valide:
            abeille.position = [case_x, case_y]
            abeille.a_agi_ce_tour = True

        self.abeille_selectionnee = None
        self.sous_mode = "choix"

    def butiner_abeille(self, abeille):
        """
    Fait butiner une abeille sur une fleur adjacente.

    Args:
        abeille (Abeille): L'abeille qui butine

    Recherche les fleurs adjacentes contenant du nectar. Si une fleur
    est trouvée, transfère du nectar vers l'abeille selon la richesse
    de la fleur (1 à 3 unités), limité par la capacité de stockage
    de l'abeille. Marque l'abeille comme ayant agi.
    """
        if not abeille or abeille.etat != "OK":
            return

        fleurs_disponibles = [
            pos for pos in self.grille_fleurs
            if obtenir_distance(abeille.position, pos, True) and self.grille_fleurs[pos].nectar > 0
        ]

        if not fleurs_disponibles:
            return

        pos_fleur = fleurs_disponibles[0]
        fleur = self.grille_fleurs[pos_fleur]

        if fleur.nectar >= (2 / 3) * MAX_NECTAR:
            gain = 3
        elif fleur.nectar >= (1 / 3) * MAX_NECTAR:
            gain = 2
        else:
            gain = 1

        espace = abeille.stock_max - abeille.nectar
        transfere = min(gain, espace)

        fleur.nectar -= gain
        abeille.nectar += transfere
        abeille.a_agi_ce_tour = True

    def deposer_nectar_ruche(self, id_joueur):
        """
    Dépose le nectar des abeilles dans leur ruche.

    Args:
        id_joueur (int): Identifiant du joueur (1 à 4)

    Pour toutes les abeilles du joueur qui se trouvent dans une zone
    de 4x4 cases autour de la ruche, transfère leur nectar dans le
    stock de la ruche et vide leur stockage personnel.
    """
        position_ruche = self.ruches_pos[id_joueur]

        for abeille in self.abeilles:
            if abeille.id_joueur == id_joueur and abeille.etat == "OK":
                dx = abs(abeille.position[0] - position_ruche[0])
                dy = abs(abeille.position[1] - position_ruche[1])

                if dx < 4 and dy < 4:
                    self.stocks_ruches[id_joueur] += abeille.nectar
                    abeille.nectar = 0

    def phase_escarmouches(self, id_joueur):
        """
           Gère les combats entre abeilles.

           Args:
               id_joueur (int): Identifiant du joueur dont les abeilles participent aux combats

           Identifie les abeilles du joueur en contact avec des ennemis, calcule
           les forces effectives de chaque camp, détermine probabilistiquement
           les perdantes, et applique l'état KO aux abeilles défaites.
           """
        combats = self._identifier_combats(id_joueur)
        forces = self._calculer_forces_effectives(combats)
        perdantes = self._determiner_perdantes(combats, forces)
        self._appliquer_ko(perdantes)

    def _identifier_combats(self, id_joueur):
        """
           Identifie les abeilles en combat.

           Args:
               id_joueur (int): Identifiant du joueur

           Returns:
               list: Liste de tuples (abeille, ennemis) où chaque tuple contient
                   une abeille du joueur et la liste de ses ennemis adjacents

           Parcourt les abeilles du joueur et identifie celles qui sont adjacentes
           à au moins une abeille ennemie en état OK.
           """
        combats = []
        for abeille in self.abeilles:
            if abeille.id_joueur == id_joueur and abeille.etat == "OK":
                ennemis = [
                    autre for autre in self.abeilles
                    if autre.id_joueur != abeille.id_joueur and
                       autre.etat == "OK" and
                       obtenir_distance(abeille.position, autre.position, True)
                ]
                if ennemis:
                    combats.append((abeille, ennemis))
        return combats

    def _calculer_forces_effectives(self, combats):
        """
    Calcule les forces effectives des abeilles en combat.

    Args:
        combats (list): Liste de tuples (abeille, ennemis)

    Returns:
        dict: Dictionnaire associant l'id de chaque abeille à sa force effective

    La force effective d'une abeille est sa force de base divisée par le
    nombre d'opposants qu'elle affronte. Calcule les forces pour toutes
    les abeilles impliquées dans les combats (alliées et ennemies).
    """
        forces = {}

        # Forces des abeilles du joueur actuel
        for abeille, ennemis in combats:
            forces[id(abeille)] = abeille.force / len(ennemis)

        # force effective des abeilles ennemies
        for abeille, ennemis in combats:
            for ennemi in ennemis:
                if id(ennemi) not in forces:  # Pour ne pas recalculer
                    # Compter combien d'opposants a cet ennemi
                    opposants_ennemi = [
                        autre for autre in self.abeilles
                        if autre.id_joueur != ennemi.id_joueur and
                           autre.etat == "OK" and
                           obtenir_distance(autre.position, ennemi.position, True)
                    ]
                    if opposants_ennemi:
                        forces[id(ennemi)] = ennemi.force / len(opposants_ennemi)

        return forces

    def _determiner_perdantes(self, combats, forces):
        """
           Détermine les abeilles perdantes dans les combats.

           Args:
               combats (list): Liste de tuples (abeille, ennemis)
               forces (dict): Dictionnaire des forces effectives

           Returns:
               list: Liste des abeilles qui ont perdu leur combat

           Pour chaque combat, calcule la probabilité de victoire de l'abeille
           en fonction de sa force effective et de la somme des forces ennemies.
           Détermine aléatoirement si l'abeille perd le combat selon cette probabilité.
           """
        perdantes = []
        for abeille, ennemis in combats:
            somme_forces = sum(forces.get(id(e), 0) for e in ennemis)
            proba = abeille.force / (abeille.force + somme_forces)
            if random.random() > proba:
                perdantes.append(abeille)
        return perdantes

    def _appliquer_ko(self, perdantes):
        """
    Applique l'état KO aux abeilles perdantes.

    Args:
        perdantes (list): Liste des abeilles qui ont perdu leur combat

    Met l'état des abeilles perdantes à "KO", vide leur stock de nectar,
    et initialise leur compteur de tours KO restants à la durée définie
    par la constante TIME_KO.
    """
        for abeille in perdantes:
            abeille.etat = "KO"
            abeille.nectar = 0
            abeille.tours_ko_restants = TIME_KO


if __name__ == "__main__":
    jeu = JeuBzzzGraphique()
    jeu.jouer()