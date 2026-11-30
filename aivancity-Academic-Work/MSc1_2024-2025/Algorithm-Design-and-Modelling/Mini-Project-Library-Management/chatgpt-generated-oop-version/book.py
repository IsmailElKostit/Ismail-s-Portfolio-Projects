class Book:
    def __init__(self, title, author, isbn):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.borrowed_by = None

    def is_available(self):
        return self.borrowed_by is None

    def __str__(self):
        status = "Available" if self.is_available() else f"Borrowed by {self.borrowed_by.name}"
        return f"{self.title} by {self.author} (ISBN: {self.isbn}) - {status}"