from book import Book
from person import Person
from library import Library

def print_menu():
    print("\n--- Library Menu ---")
    print("1. Register user")
    print("2. Add book")
    print("3. Borrow book")
    print("4. Return book")
    print("5. List books")
    print("6. Exit")

def main():
    library = Library()
    users = {}
    books = {}

    while True:
        print_menu()
        choice = input("Choose an option (1-6): ")

        if choice == '1':
            name = input("Enter user name: ")
            if name not in users:
                person = Person(name)
                users[name] = person
                library.register_user(person)
            else:
                print("User already exists.")

        elif choice == '2':
            title = input("Enter book title: ")
            author = input("Enter author: ")
            isbn = input("Enter ISBN: ")
            if isbn not in books:
                book = Book(title, author, isbn)
                books[isbn] = book
                library.add_book(book)
            else:
                print("Book already added.")

        elif choice == '3':
            name = input("Enter your name: ")
            isbn = input("Enter book ISBN to borrow: ")
            person = users.get(name)
            book = books.get(isbn)
            if person and book:
                library.borrow_book(person, book)
            else:
                print("Invalid user or book.")

        elif choice == '4':
            name = input("Enter your name: ")
            isbn = input("Enter book ISBN to return: ")
            person = users.get(name)
            book = books.get(isbn)
            if person and book:
                library.return_book(person, book)
            else:
                print("Invalid user or book.")

        elif choice == '5':
            print("\nAvailable books in library:")
            for book in library.books:
                print(f"- {book}")

        elif choice == '6':
            print("Exiting... Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()