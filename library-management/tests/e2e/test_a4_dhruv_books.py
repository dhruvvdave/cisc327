"""Assignment 4 E2E tests - Dhruv Dave (Member A), book catalogue.

Workflows covered (book catalogue):
  1. Success: a librarian adds a book through the Books page, sees every
     field in the table, then deletes it and the row disappears.
  2. Error / boundary: the Add Book form is submitted with a missing title,
     then with 0 copies (one below the minimum of 1). The browser blocks
     both submissions with a validation message and no book is added. Once
     the input is fixed (1 copy, the smallest allowed value) the book is added.

Run with the app already up on port 5000:
    python -m pytest tests/e2e/test_a4_dhruv_books.py -v --headed
"""

from playwright.sync_api import expect

from e2e_helpers import add_book, book_row


def test_add_book_then_delete_it(page, unique):
    title = f"Refactoring {unique}"
    isbn = f"978-{unique}"
    book_id = add_book(page, title, author="Martin Fowler", isbn=isbn, copies=3)

    row = book_row(page, title)
    expect(row).to_have_count(1)
    expect(row.locator("td")).to_have_text(
        [str(book_id), title, "Martin Fowler", isbn, "3", "3", "Delete"]
    )

    row.get_by_role("button", name="Delete").click()
    expect(page.get_by_role("heading", name="Books")).to_be_visible()
    expect(book_row(page, title)).to_have_count(0)


def test_add_book_with_invalid_input_is_rejected(page, unique):
    author = f"Author {unique}"
    page.goto("/ui/books")
    title_box = page.get_by_label("Title")
    copies_box = page.get_by_label("Total Copies")
    books_with_author = page.locator(f"table tr:has(td:nth-child(3):text-is('{author}'))")

    # 1) Missing title: the required field stops the form from submitting.
    page.get_by_label("Author").fill(author)
    page.get_by_label("ISBN").fill("978-1111111111")
    copies_box.fill("2")
    page.get_by_role("button", name="Add Book").click()
    assert title_box.evaluate("el => el.validity.valueMissing") is True
    assert title_box.evaluate("el => el.validationMessage") != ""
    expect(books_with_author).to_have_count(0)

    # 2) Boundary: 0 copies is one below the minimum (min="1").
    title_box.fill(f"Zero Copies {unique}")
    copies_box.fill("0")
    page.get_by_role("button", name="Add Book").click()
    assert copies_box.evaluate("el => el.validity.rangeUnderflow") is True
    assert copies_box.evaluate("el => el.validationMessage") != ""
    expect(books_with_author).to_have_count(0)

    # 3) Fix the input with the smallest allowed value: now it goes through.
    copies_box.fill("1")
    page.get_by_role("button", name="Add Book").click()
    expect(books_with_author).to_have_count(1)
    expect(book_row(page, f"Zero Copies {unique}").locator("td").nth(4)).to_have_text("1")
