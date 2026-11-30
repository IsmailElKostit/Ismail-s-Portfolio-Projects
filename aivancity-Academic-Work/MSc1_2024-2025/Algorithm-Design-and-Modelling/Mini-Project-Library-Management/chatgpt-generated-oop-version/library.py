from book import Book
from person import Person

class Library:
    def __init__(self):
        self.books = []
        self.registered_users = []

    def register_user(self, person):
        if person not in self.registered_users:
            self.registered_users.append(person)
            print(f"{person.name} registered.")
        else:
            print(f"{person.name} is already registered.")

    def unregister_user(self, person):
        if person in self.registered_users:
            self.registered_users.remove(person)
            print(f"{person.name} unregistered.")
        else:
            print(f"{person.name} is not registered.")

    def add_book(self, book):
        self.books.append(book)
        print(f"Book added: {book.title}")

    def borrow_book(self, person, book):
        if person not in self.registered_users:
            print(f"{person.name} is not registered.")
            return
        if book not in self.books:
            print("Book not found in library.")
            return
        if not book.is_available():
            print("Book is already borrowed.")
            return
        book.borrowed_by = person
        person.borrowed_books.append(book)
        print(f"{person.name} borrowed {book.title}")

    def return_book(self, person, book):
        if book in person.borrowed_books:
            book.borrowed_by = None
            person.borrowed_books.remove(book)
            print(f"{person.name} returned {book.title}")
        else:
            print(f"{person.name} did not borrow this book.")