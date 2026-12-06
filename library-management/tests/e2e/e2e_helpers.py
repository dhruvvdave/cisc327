"""Browser helpers shared by the Assignment 4 E2E tests.

Each helper performs one user workflow through the web UI (open a page, fill
the form, click the button) and, where useful, reads back the id the app
assigned from the table the user sees. Tests never hard-code ids because the
in-memory store keeps counting up for as long as the server runs.
"""


def add_book(page, title, author="E2E Author", isbn="978-0000000000", copies=1):
    page.goto("/ui/books")
    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill(author)
    page.get_by_label("ISBN").fill(isbn)
    page.get_by_label("Total Copies").fill(str(copies))
    page.get_by_role("button", name="Add Book").click()
    row = book_row(page, title)
    return int(row.locator("td").nth(0).inner_text())


def add_member(page, name, email):
    page.goto("/ui/members")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Member").click()
    row = member_row(page, email)
    return int(row.locator("td").nth(0).inner_text())


def check_out(page, book_id, member_id):
    page.goto("/ui/loans")
    page.get_by_label("Book ID").fill(str(book_id))
    page.get_by_label("Member ID").fill(str(member_id))
    page.get_by_role("button", name="Check Out").click()


def book_row(page, title):
    """The Books table row whose Title cell is exactly `title`."""
    return page.locator(f"table tr:has(td:nth-child(2):text-is('{title}'))")


def member_row(page, email):
    """The Members table row whose Email cell is exactly `email`."""
    return page.locator(f"table tr:has(td:nth-child(3):text-is('{email}'))")


def loan_rows(page, book_id, member_id):
    """Loans table rows for this book and member (Book ID / Member ID cells)."""
    return page.locator(
        "table tr"
        f":has(td:nth-child(2):text-is('{book_id}'))"
        f":has(td:nth-child(3):text-is('{member_id}'))"
    )


def available_copies(page, title):
    page.goto("/ui/books")
    return int(book_row(page, title).locator("td").nth(5).inner_text())
