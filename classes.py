import random

# --- Paramètres ---
NCASES = 16
NFLEURS = 4
NECTAR_INITIAL = 10
MAX_NECTAR = 45
TIME_OUT =300
COUT_PONTE = 5
TIME_KO = 5

# NOUVEAU : Nombre de joueurs actifs (1, 2 ou 4)
NOMBRE_JOUEURS = 4  # Modifier cette valeur pour les tests

VARIETES = {
    "ouvriere": {"force": 1, "stock_max": 12, "diag": False},
    "bourdon": {"force": 5, "stock_max": 1, "diag": False},
    "eclaireuse": {"force": 1, "stock_max": 3, "diag": True}
}


# --- Fonctions utilitaires ---
def est_zone_exclusion(x, y, mon_id):
    """
    Vérifie si une position (x,y) se trouve dans la zone d'exclusion d'une ruche adverse.

    Args:
        x (int): Coordonnée x de la position à vérifier
        y (int): Coordonnée y de la position à vérifier
        mon_id (int): Identifiant du joueur dont on vérifie la position

    Returns:
        bool: True si la position est dans une zone d'exclusion adverse, False sinon
    """
    # Définition des positions des quatre coins de la grille
    coin_haut_gauche = (0, 0)
    coin_haut_droit = (NCASES - 1, 0)
    coin_bas_gauche = (0, NCASES - 1)
    coin_bas_droit = (NCASES - 1, NCASES - 1)

    # Association de chaque joueur à sa position de ruche
    ruches = {
        1: coin_haut_gauche,
        2: coin_haut_droit,
        3: coin_bas_gauche,
        4: coin_bas_droit
    }

    # Taille de la zone protégée autour de chaque ruche
    taille_zone_ruche = 4

    # Vérification pour chaque ruche adverse
    for id_joueur in ruches:
        if id_joueur != mon_id:
            position_ruche = ruches[id_joueur]
            # Calcul de la distance entre la position testée et la ruche
            distance_x = abs(x - position_ruche[0])
            distance_y = abs(y - position_ruche[1])
            # Test si la position est dans la zone d'exclusion
            if distance_x < taille_zone_ruche and distance_y < taille_zone_ruche:
                return True
    return False


def obtenir_distance(position1, position2, diagonales_autorisees=True):
    """
    Détermine si deux positions sont adjacentes selon le type de déplacement autorisé.

    Args:
        position1 (tuple): Première position (x, y)
        position2 (tuple): Deuxième position (x, y)
        diagonales_autorisees (bool): True si les diagonales sont autorisées, False sinon

    Returns:
        bool: True si les positions sont adjacentes, False sinon
    """
    # Calcul des distances sur chaque axe
    distance_x = abs(position1[0] - position2[0])
    distance_y = abs(position1[1] - position2[1])

    # Test d'adjacence selon le type de déplacement
    if diagonales_autorisees:
        # Distance de Chebyshev (mouvement roi aux échecs)
        return max(distance_x, distance_y) <= 1
    else:
        # Distance de Manhattan (mouvement orthogonal uniquement)
        return (distance_x + distance_y) <= 1


# --- Classes ---
class Abeille:
    """
    Représente une abeille dans le jeu.

    Attributes:
        id_joueur (int): Identifiant du joueur propriétaire
        variete (str): Type d'abeille (ouvriere, bourdon, eclaireuse)
        force (int): Force de combat de l'abeille
        stock_max (int): Capacité maximale de stockage de nectar
        peut_diag (bool): Capacité à se déplacer en diagonale
        position (list): Position actuelle [x, y]
        nectar (int): Quantité de nectar transportée
        etat (str): État de l'abeille ("OK" ou "KO")
        tours_ko_restants (int): Nombre de tours restants en état KO
        a_agi_ce_tour (bool): Indicateur d'action lors du tour (déplacement OU butinage)
    """

    def __init__(self, id_joueur, variete, x, y):
        """
        Initialise une nouvelle abeille.

        Args:
            id_joueur (int): Identifiant du joueur propriétaire
            variete (str): Type d'abeille
            x (int): Position x initiale
            y (int): Position y initiale
        """
        # Identification et type
        self.id_joueur = id_joueur
        self.variete = variete

        # Récupération des caractéristiques depuis le dictionnaire VARIETES
        self.force = VARIETES[variete]["force"]
        self.stock_max = VARIETES[variete]["stock_max"]
        self.peut_diag = VARIETES[variete]["diag"]

        # Position et ressources
        self.position = [x, y]
        self.nectar = 0

        # État et gestion des tours
        self.etat = "OK"
        self.tours_ko_restants = 0
        self.a_agi_ce_tour = False  # MODIFIÉ : remplace a_bouge_ce_tour


class Fleur:
    """
    Représente une fleur source de nectar.

    Attributes:
        nectar (int): Quantité de nectar disponible dans la fleur
    """

    def __init__(self, nectar):
        """
        Initialise une nouvelle fleur.

        Args:
            nectar (int): Quantité initiale de nectar
        """
        self.nectar = nectar


class Ruche:
    """
    Représente la ruche d'un joueur.

    Attributes:
        quantite_nectar (int): Quantité de nectar stockée dans la ruche
        position (tuple): Position de la ruche (x, y)
    """

    def __init__(self, x, y):
        """
        Initialise une nouvelle ruche.

        Args:
            x (int): Position x de la ruche
            y (int): Position y de la ruche
        """
        # Initialisation du stock de nectar
        self.quantite_nectar = NECTAR_INITIAL
        # Enregistrement de la position
        self.position = (x, y)