
from flask import Flask, request, redirect, render_template_string
import json
import os
import uuid

app = Flask(__name__)

DATA_FILE = "books.json"


# Load books from JSON file
def load_books():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    return []


# Save books to JSON file
def save_books():
    with open(DATA_FILE, "w") as file:
        json.dump(books, file, indent=4)


books = load_books()


# HTML Template
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Library Book Tracker</title>

    <style>
        body {
            font-family: Arial;
            background: #f1f5f9;
            margin: 0;
            padding: 30px;
        }

        .container {
            max-width: 900px;
            margin: auto;
            background: white;
            padding: 25px;
            border-radius: 12px;
        }

        h1 {
            text-align: center;
            color: #1e3a8a;
        }

        input {
            padding: 10px;
            margin: 5px;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        button {
            padding: 9px 15px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        .return {
            background: #16a34a;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            padding: 12px;
            border: 1px solid #ddd;
            text-align: center;
        }

        th {
            background: #1e3a8a;
            color: white;
        }

        .available {
            color: green;
            font-weight: bold;
        }

        .issued {
            color: red;
            font-weight: bold;
        }

        .search {
            margin-top: 25px;
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Library Book Tracker</h1>
    <p style="text-align:center;">
        Manage your library books easily
    </p>

    <h2>Add New Book</h2>

    <form method="POST" action="/add">
        <input type="text" name="title"
               placeholder="Book Title" required>

        <input type="text" name="author"
               placeholder="Author Name" required>

        <button type="submit">Add Book</button>
    </form>

    <div class="search">
        <h2>Search Books</h2>

        <form method="GET" action="/">
            <input type="text" name="search"
                   placeholder="Search by title or author">

            <button type="submit">Search</button>
            <a href="/">Show All</a>
        </form>
    </div>

    <h2>Book List</h2>

    <p>Total Books: {{ total }}</p>
    <p>Available Books: {{ available }}</p>
    <p>Issued Books: {{ issued }}</p>

    <table>
        <tr>
            <th>Book ID</th>
            <th>Title</th>
            <th>Author</th>
            <th>Status</th>
            <th>Action</th>
        </tr>

        {% for book in books %}
        <tr>
            <td>{{ book.id }}</td>
            <td>{{ book.title }}</td>
            <td>{{ book.author }}</td>

            <td>
                {% if book.issued %}
                    <span class="issued">Issued</span>
                {% else %}
                    <span class="available">Available</span>
                {% endif %}
            </td>

            <td>
                {% if book.issued %}
                    <form method="POST"
                          action="/return/{{ book.id }}">
                        <button class="return">
                            Return
                        </button>
                    </form>
                {% else %}
                    <form method="POST"
                          action="/issue/{{ book.id }}">
                        <button>Issue</button>
                    </form>
                {% endif %}
            </td>
        </tr>
        {% endfor %}

    </table>

    {% if not books %}
        <p style="text-align:center;">
            No books found.
        </p>
    {% endif %}

</div>

</body>
</html>
"""


# Home page and search
@app.route("/")
def home():

    search = request.args.get("search", "").strip().lower()

    filtered_books = [
        book for book in books
        if search in book["title"].lower()
        or search in book["author"].lower()
    ]

    total = len(books)
    available = sum(1 for b in books if not b["issued"])
    issued = sum(1 for b in books if b["issued"])

    return render_template_string(
        HTML,
        books=filtered_books,
        total=total,
        available=available,
        issued=issued
    )


# Add new book
@app.route("/add", methods=["POST"])
def add_book():

    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()

    if title and author:

        new_book = {
            "id": uuid.uuid4().hex[:8],
            "title": title,
            "author": author,
            "issued": False
        }

        books.append(new_book)
        save_books()

    return redirect("/")


# Issue book
@app.route("/issue/<book_id>", methods=["POST"])
def issue_book(book_id):

    for book in books:
        if book["id"] == book_id and not book["issued"]:
            book["issued"] = True
            save_books()
            break

    return redirect("/")


# Return book
@app.route("/return/<book_id>", methods=["POST"])
def return_book(book_id):

    for book in books:
        if book["id"] == book_id and book["issued"]:
            book["issued"] = False
            save_books()
            break

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
