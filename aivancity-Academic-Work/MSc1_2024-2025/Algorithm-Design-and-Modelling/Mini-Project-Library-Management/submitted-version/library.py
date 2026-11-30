#Ismail EL KOSTIT

from __future__ import annotations
from random import randint, choice, random

# Limites aléatoires
MIN_PAGE = 100
MAX_PAGE = 1000
MIN_BOOK = 1
MAX_BOOK = 1

# Classe Person

class Person:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age
        self.read_books: list[Book] = []

    def __repr__(self) -> str:
        return f"[{type(self).__name__}] {self.name} ({self.age} years old)"

    def greet(self, friend: Person, __initiator=True) -> None:
        print(f"Hello {friend.name}, I'm {self.name}")
        if __initiator:
            friend.greet(self, False)

    def readBook(self, book: Book) -> None:
        self.read_books.append(book)

    def readTitles(self) -> list[str]:
        return sorted(book.title for book in self.read_books)

    def readGenres(self) -> dict[str, int]:
        dict_genres = {}
        for book in self.read_books:
            for genre in book.genres:
                dict_genres[genre] = dict_genres.get(genre, 0) + 1
        return dict_genres

    def hasRead(self, book: Book) -> bool:
        return book in self.read_books

# Classe Writer

class Writer(Person):
    def __init__(self, name: str, age: int) -> None:
        super().__init__(name, age)
        self.written: list[Book] = []
        self.listeners: list[Library] = []

    def addListener(self, listener: Library) -> None:
        if listener not in self.listeners:
            self.listeners.append(listener)

    # Crée un livre, notifie la bibliothèque
    def write(self, title: str, nb_pages: int = randint(MIN_PAGE, MAX_PAGE), genres=None,
              coauthor: list[Writer] = None) -> Book:
        if genres is None:
            genres = set()
        else:
            genres = set(genres)

        book = Book(title, genres, nb_pages, self)
        self.written.append(book)

        if coauthor:
            for co in coauthor:
                book.addAuthor(co)
                co.written.append(book)

        # On notifie tous les listeners
        for listener in self.listeners:
            listener.notifyBook(book, self)

        return book

# Classe Book

class Book:
    def __init__(self, title: str, genres: set[str], nb_pages: int, author: Writer = None) -> None:
        self.title: str = title
        self.nb_pages: int = nb_pages
        self.genres = genres
        self.authors: set[Writer] = set()
        if author:
            self.authors.add(author)

    def __repr__(self) -> str:
        return f"[{type(self).__name__}] {self.title} ({self.nb_pages} pages), written by {self.getListAuthorsName()}"

    # Vérifie si le livre a un certain titre
    def hasTitle(self, title: str) -> bool:
        return self.title == title

    # Retourne la liste des noms des auteurs
    def getListAuthorsName(self) -> list[str]:
        return [author.name for author in self.authors]

    # Ajoute un auteur à la liste
    def addAuthor(self, author: Writer) -> None:
        self.authors.add(author)

# Classe User

class User(Person):
    def __init__(self, name: str, age: int) -> None:
        super().__init__(name, age)
        self.borrowed: list[Book] = []
        self.max_books = 3  # par défaut

    def getListTitleRead(self) -> list[str]:
        return [book.title for book in self.read_books]

    def getDictGenreRead(self) -> dict[str, int]:
        genre_count = {}
        for book in self.read_books:
            for genre in book.genres:
                genre_count[genre] = genre_count.get(genre, 0) + 1
        return genre_count

    # a. Demande à la bibliothèque les titres disponibles
    def requestTitles(self) -> list[str]:
        return Library("Library of Alexandria").consult(self)

    # b. Choisit un titre au hasard parmi ceux disponibles
    def selectTitle(self, titles: list[str]) -> str | None:
        return choice(titles) if titles else None

    # c. Demande le livre correspondant au titre choisi
    def requestBook(self, title: str) -> None:
        if not title:
            return
        library = Library("Library of Alexandria")
        book = library.borrow(title, self)
        if book:
            self.obtainBook(book)

    # d. Retourne un livre emprunté (par défaut le premier)
    def giveBook(self) -> None:
        if self.borrowed:
            book = self.borrowed.pop(0)
            Library("Library of Alexandria").returnBook(book)
            print(f"{self.name} a rendu le livre : {book.title}")

    # Obtention effective d’un livre
    def obtainBook(self, book: Book) -> None:
        if self.nbBorrowed() >= self.max_books:
            print(f"{self.name} a atteint sa limite d’emprunt ({self.max_books} livres).")
            return
        self.borrowed.append(book)

    def borrowRandomBook(self) -> None:
        library = Library("Library of Alexandria")
        titles = library.consult(self)
        if not titles:
            return
        random_title = choice(titles)
        book = library.borrow(random_title, self)
        if book:
            self.obtainBook(book)

    def returnBook(self, book: Book) -> None:
        if book in self.borrowed:
            self.borrowed.remove(book)
            Library("Library of Alexandria").returnBook(book)

    def nbBorrowed(self) -> int:
        return len(self.borrowed)


# Interface WriteListener

class WriteListener:
    def notifyBook(self, book: Book, writer: Writer) -> None:
        raise NotImplementedError("Must be implemented by subclass")


# Classe UserWithInterest

class UserWithInterest(User, WriteListener):
    def __init__(self, name: str, age: int, p: float = 0.5) -> None:
        super().__init__(name, age)
        self.p = p  # probabilité d’emprunt après une notification

    def notifyBook(self, book: Book, writer: Writer) -> None:
        print(f"[INFO] {self.name} a été notifié d’un nouveau livre : '{book.title}' de {writer.name}")
        if random() < self.p:
            print(f"{self.name} a décidé d'emprunter le livre '{book.title}' après écoute.")
            self.requestBook(book.title)

# Classe Library

class Library(WriteListener):
    def __init__(self, name: str) -> None:
        self.name = name
        self.registered: set[User] = set()
        self.available: dict[Book, int] = {}
        self.followed: set[Writer] = set()
        self.reservations: dict[str, list[User]] = {}

    def __repr__(self):
        return f"[{type(self).__name__}] {self.name}, {len(self.registered)} registered and {self.totalStock()} books available."

    def totalStock(self) -> int:
        return sum(self.available.values())

    def addBook(self, book: Book, qty: int = 1) -> None:
        self.available[book] = self.available.get(book, 0) + qty

    def removeBook(self, book: Book) -> None:
        if book in self.available and self.available[book] > 0:
            self.available[book] -= 1
            if self.available[book] < 1:
                del self.available[book]

    def register(self, user: User) -> None:
        self.registered.add(user)

    def unregister(self, user: User) -> None:
        self.registered.discard(user)

    def follow(self, writer: Writer) -> None:
        self.followed.add(writer)
        writer.addListener(self)

    # Notification d’un nouveau livre
    def notice(self, book: Book, writer: Writer) -> None:
        if writer in self.followed:
            qty = randint(MIN_BOOK, MAX_BOOK)
            self.addBook(book, qty)
        self.notifyBook(book, writer)

    def notifyBook(self, book: Book, writer: Writer) -> None:
        pass  # Pour l’instant, la bibliothèque n’agit pas ici

    def consult(self, user: User) -> list[str]:
        if user in self.registered:
            return [book.title for book in self.available]
        return []

    def borrow(self, title: str, user: User) -> Book | None:
        if user not in self.registered:
            return None
        for book in self.available:
            if book.hasTitle(title):
                self.removeBook(book)
                return book
        # Réserver le livre si indisponible
        if title not in self.reservations:
            self.reservations[title] = []
        if user not in self.reservations[title]:
            self.reservations[title].append(user)
        print(f"{user.name} a réservé le livre '{title}'")
        return None

    def returnBook(self, book: Book) -> None:
        self.addBook(book, 1)
        title = book.title
        if title in self.reservations and self.reservations[title]:
            notified_user = self.reservations[title].pop(0)
            print(f"[ALERTE] Livre '{title}' maintenant disponible pour {notified_user.name}")
