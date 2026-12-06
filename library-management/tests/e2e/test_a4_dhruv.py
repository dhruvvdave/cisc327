"""Assignment 4 E2E tests - Dhruv Dave (Member A).

Workflows covered (loans):
  1. Success: check a book out to a member and return it. The loan shows up
     with the right due date, the available-copy count drops by one, and
     returning the book records today's date and gives the copy back.
  2. Boundary: a book with one copy is checked out, so a second member's
     check-out must be refused. No loan is created for them and the
     available count stays at 0 (it never goes negative).

Run with the app already up on port 5000:
    python -m pytest tests/e2e/test_a4_dhruv.py -v --headed
"""

import re
from datetime import date, timedelta

from playwright.sync_api import expect

from e2e_helpers import add_book, add_member, available_copies, check_out, loan_rows

LOAN_PERIOD_DAYS = 14


def test_checkout_and_return_book(page, unique):
    title = f"Dune {unique}"
    book_id = add_book(page, title, author="Frank Herbert", copies=2)
    member_id = add_member(page, f"Ada {unique}", f"ada.{unique}@example.com")
    assert available_copies(page, title) == 2

    # Check the book out from the Loans page.
    check_out(page, book_id, member_id)
    expect(page).to_have_url(re.compile(r"/ui/loans$"))
    loan = loan_rows(page, book_id, member_id)
    expect(loan).to_have_count(1)
    cells = loan.locator("td")
    today = date.today()
    expect(cells.nth(3)).to_have_text(today.isoformat())  # Loan Date
    expect(cells.nth(4)).to_have_text((today + timedelta(days=LOAN_PERIOD_DAYS)).isoformat())  # Due Date
    expect(cells.nth(5)).to_have_text("-")  # not returned yet
    assert available_copies(page, title) == 1

    # Return it from the same row.
    page.goto("/ui/loans")
    loan.get_by_role("button", name="Return").click()
    expect(cells.nth(5)).to_have_text(today.isoformat())  # Return Date filled in
    expect(loan.get_by_role("button", name="Return")).to_have_count(0)
    assert available_copies(page, title) == 2


def test_checkout_refused_when_no_copies_left(page, unique):
    title = f"Only Copy {unique}"
    book_id = add_book(page, title, copies=1)
    first = add_member(page, f"First {unique}", f"first.{unique}@example.com")
    second = add_member(page, f"Second {unique}", f"second.{unique}@example.com")

    # The first member takes the only copy.
    check_out(page, book_id, first)
    expect(loan_rows(page, book_id, first)).to_have_count(1)
    assert available_copies(page, title) == 0

    # The second member tries to check out the same book: it must be refused.
    check_out(page, book_id, second)
    expect(page.get_by_role("heading", name="Loans")).to_be_visible()
    expect(loan_rows(page, book_id, second)).to_have_count(0)
    expect(loan_rows(page, book_id, first)).to_have_count(1)
    assert available_copies(page, title) == 0
