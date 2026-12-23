
from flask import Flask, request, redirect

app = Flask(__name__)

books = []
book_id = 1

@app.route("/")
def home():
    search = request.args.get("search", "").lower()

    filtered = [
        b for b in books
        if search in b["title"].lower()
        or search in b["author"].lower()
    ]

    html = """
    <html>
    <head>
    <title>Library Book Tracker</title>
    <style>
    body {
        font-family: Arial;
        background: #eef2ff;
        padding: 30px;
    }
    .container {
        background: white;
        padding: 25px;
        max-width: 850px;
        margin: auto;
        border-radius: 12px;
    }
    h1 { color: #1e3a8a; }
    input { padding: 10px; margin: 5px; }
    button {
        padding: 9px;
        background: #2563eb;
        color: white;
        border: none;
        cursor: pointer;
    }
    table {
        width: 100%;
        margin-top: 20px;
        border-collapse: collapse;
    }
    td, th {
        border: 1px solid #ddd;
        padding: 12px;
        text-align: center;
    }
    th { background: #1e3a8a; color: white; }
    </style>
    </head>
    <body>
    <div class="container">

    <h1>Library Book Tracker</h1>
    <h3>Add New Book</h3>

    <form action="/add" method="POST">
        <input name="title" placeholder="Book Title" required>
        <input name="author" placeholder="Author Name" required>
        <button>Add Book</button>
    </form>

    <h3>Search Book</h3>

    <form action="/" method="GET">
        <input name="search" placeholder="Search title or author">
        <button>Search</button>
        <a href="/">Show All</a>
    </form>

    <h3>Book Details</h3>

    <p>Total Books: {{ total }}</p>
    <p>Available: {{ available }}</p>
    <p>Issued: {{ issued }}</p>

    <table>
    <tr>
        <th>ID</th>
        <th>Title</th>
        <th>Author</th>
        <th>Status</th>
        <th>Action</th>
    </tr>
    """

    for b in filtered:
        status = "Issued" if b["issued"] else "Available"

        html += f"""
        <tr>
        <td>{b['id']}</td>
        <td>{b['title']}</td>
        <td>{b['author']}</td>
        <td>{status}</td>
        <td>
        """

        if b["issued"]:
            html += f"""
            <form action="/return/{b['id']}" method="POST">
                <button>Return</button>
            </form>
            """
        else:
            html += f"""
            <form action="/issue/{b['id']}" method="POST">
                <button>Issue</button>
            </form>
            """

        html += "</td></tr>"

    html += """
    </table>
    </div>
    </body>
    </html>
    """

    return html.replace("{{ total }}", str(len(books))) \
        .replace("{{ available }}", str(sum(not b["issued"] for b in books))) \
        .replace("{{ issued }}", str(sum(b["issued"] for b in books)))


@app.route("/add", methods=["POST"])
def add_book():
    global book_id

    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()

    if title and author:
        books.append({
            "id": book_id,
            "title": title,
            "author": author,
            "issued": False
        })
        book_id += 1

    return redirect("/")


@app.route("/issue/<int:id>", methods=["POST"])
def issue_book(id):
    for b in books:
        if b["id"] == id and not b["issued"]:
            b["issued"] = True
            break
    return redirect("/")


@app.route("/return/<int:id>", methods=["POST"])
def return_book(id):
    for b in books:
        if b["id"] == id and b["issued"]:
            b["issued"] = False
            break
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


