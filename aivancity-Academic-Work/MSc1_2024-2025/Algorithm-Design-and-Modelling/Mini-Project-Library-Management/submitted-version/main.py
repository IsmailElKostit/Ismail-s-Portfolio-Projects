# Ismail EL KOSTIT
from library import Person, Writer, User, Library, UserWithInterest, WriteListener

etienne = Writer("Etienne", 32)
tanguy = User("Tanguy", 62)
alain = User("Alain", 87)

alain.max_books = 2  # limite stricte pour test

# Line 7 is for the advanced version (no name needed)
# Création de la bibliothèque
alexandria = Library("Library of Alexandria")

# Utilisateur avec intérêt pour les écrivains
marie = UserWithInterest("Marie", 25, p=0.75)
alexandria.register(marie)
etienne.addListener(marie)  # Marie écoute Etienne

print(type(etienne))
print(type(tanguy))
print(type(alain))

print(isinstance(etienne, Writer))
print(isinstance(etienne, User))
print(isinstance(etienne, Person))

print(etienne)

# La bibliothèque suit Etienne
alexandria.follow(etienne)

# Enregistrement des utilisateurs
alexandria.register(tanguy)
alexandria.register(alain)

# Etienne écrit trois livres
skydata = etienne.write("SkyData")
candor = etienne.write("CAnDOR")
mutex = etienne.write("MuTex Failure Detector")

#print(alexandria.consult(alain))

print(f"Alain has {alain.nbBorrowed()} book(s)")
alain.borrowRandomBook()

titles = alain.requestTitles()
title = alain.selectTitle(titles)
alain.requestBook(title)

alain.giveBook()

print(f"Alain has {alain.nbBorrowed()} book(s) after borrowing")
#print(alexandria.consult(alain))

# La bibliothèque ajoute ces livres à son stock
alexandria.addBook(skydata, 2)
alexandria.addBook(candor, 1)
alexandria.addBook(mutex, 1)

# Affichage du stock pour vérifier que les livres ont été automatiquement ajoutés
print("Livres automatiquement ajoutés après écriture :")
print("Livres disponibles après emprunt:", alexandria.consult(alain))

# Vérification du nombre de livres empruntés par Alain
print(f"Alain a {alain.nbBorrowed()} livre(s)")

# Alain emprunte un livre au hasard
alain.borrowRandomBook()

# Affichage mis à jour
print(f"Alain a {alain.nbBorrowed()} livre(s) après emprunt")
print("Livres disponibles après emprunt :", alexandria.consult(alain))

# Alain retourne un livre (le premier emprunté)
if alain.borrowed:
    livre_a_rendre = alain.borrowed[0]
    alain.returnBook(livre_a_rendre)
    print(f"Alain a rendu le livre : {livre_a_rendre.title}")

# Vérification finale
print(f"Alain a {alain.nbBorrowed()} livre(s) après retour")
print("Livres disponibles après retour :", alexandria.consult(alain))