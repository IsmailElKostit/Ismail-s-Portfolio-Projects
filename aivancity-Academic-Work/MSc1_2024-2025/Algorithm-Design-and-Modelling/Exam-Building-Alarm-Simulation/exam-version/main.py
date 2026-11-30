# main.py
"""
Point d'entrée principal du programme de simulation du système d'alarme.
Ce script exécute tous les scénarios de test demandés dans l'examen.
"""
# Importations des classes nécessaires depuis les modules locaux
from anomalies import Incendie, FuiteDeGaz, SouciRefroidissement
from monitors import MoniteurA, MoniteurB
from building import Batiment


def test_moniteurs_isoles():
    """Fonction pour le test de la Question 2b."""
    print("=" * 20 + " Test Question 2b: Moniteurs isolés " + "=" * 20)
    monitor_a = MoniteurA()
    monitor_b = MoniteurB()

    ano1 = Incendie(source=99)
    ano2 = FuiteDeGaz(source=98)

    print("\nTraitement par Moniteur A:")
    monitor_a.traiter(ano1)
    monitor_a.traiter(ano2)

    print("\nTraitement par Moniteur B:")
    monitor_b.traiter(ano1)
    monitor_b.traiter(ano2)
    monitor_b.afficher_historique()


def test_singleton():
    """Fonction pour le test de la Question 3c."""
    print("\n" + "=" * 20 + " Test Question 3c: Singleton " + "=" * 20)
    m1 = MoniteurA()
    m2 = MoniteurA()
    print(f"MoniteurA - ID de m1: {id(m1)}")
    print(f"MoniteurA - ID de m2: {id(m2)}")
    print(f"--> m1 et m2 sont-ils la même instance ? {'Oui' if id(m1) == id(m2) else 'Non'}")


def simulation_principale():
    """Fonction pour le test des Questions 1 et 3."""
    print("\n" + "=" * 20 + " Test Questions 1 & 3: Programme principal " + "=" * 20)

    # Instanciation des moniteurs (le Singleton garantit leur unicité)
    monitorA = MoniteurA()
    monitorB = MoniteurB()

    # Le bâtiment est créé avec les moniteurs
    bat = Batiment(monitorA, monitorB)

    # Scénario demandé
    bat.create_random_event(0)
    bat.create_random_event(2)
    bat.create_random_event(4)  # Salle inexistante
    bat.create_random_event(3)

    # Affichage final de l'historique du moniteur B
    monitorB.afficher_historique()


if __name__ == "__main__":
    test_moniteurs_isoles()
    test_singleton()
    simulation_principale()