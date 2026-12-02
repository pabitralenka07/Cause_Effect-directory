"""Unit tests for the pure-Python CauseEffect Tkinter + SQLite application."""

import tkinter as tk
import unittest
from datetime import date, timedelta

from app import (
    ACCENT_PRIMARY,
    BG_ROW_HOVER,
    BG_ROW_SELECTED,
    BG_SIDEBAR,
    PAGE_SIZE,
    CauseEffectApp,
)
from db import PersonRepository
from validation import validate_person_form


class TestCauseEffectPurePython(unittest.TestCase):
    def setUp(self) -> None:
        self.root = tk.Tk()
        self.root.withdraw()
        self.repo = PersonRepository(":memory:")
        self.app = CauseEffectApp(self.root, self.repo)

    def tearDown(self) -> None:
        self.repo.close()
        self.root.destroy()

    def test_seeded_and_paginated(self) -> None:
        self.assertEqual(self.app.total, 12)
        self.assertEqual(len(self.app.items), PAGE_SIZE)

        # Load more fetches remaining 4
        self.app.reload_people(reset=False)
        self.assertEqual(len(self.app.items), 12)

    def test_select_and_switch_person(self) -> None:
        first = self.app.items[0]
        second = self.app.items[1]

        self.app.select_person(first.id)
        self.assertEqual(self.app.name_label.cget("text"), first.name)
        self.assertEqual(self.app.rows[first.id].cget("bg"), BG_ROW_SELECTED)
        self.assertEqual(self.app.rows[first.id].accent_bar.cget("bg"), ACCENT_PRIMARY)

        self.app.select_person(second.id)
        self.assertEqual(self.app.name_label.cget("text"), second.name)
        self.assertEqual(self.app.rows[first.id].cget("bg"), BG_SIDEBAR)
        self.assertEqual(self.app.rows[second.id].cget("bg"), BG_ROW_SELECTED)

    def test_hover_distinct_from_selection(self) -> None:
        self.assertNotEqual(BG_ROW_HOVER, BG_ROW_SELECTED)
        target = self.app.items[0]

        self.app.on_hover(target.id, True)
        self.assertEqual(self.app.rows[target.id].cget("bg"), BG_ROW_HOVER)

        self.app.on_hover(target.id, False)
        self.assertEqual(self.app.rows[target.id].cget("bg"), BG_SIDEBAR)

        self.app.select_person(target.id)
        self.app.on_hover(target.id, True)
        self.assertEqual(self.app.rows[target.id].cget("bg"), BG_ROW_SELECTED)

    def test_validation_errors(self) -> None:
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        parsed, errors = validate_person_form(
            {
                "name": "   ",
                "street": "1 Main St",
                "city": "NYC",
                "state": "NY",
                "country": "USA",
                "telephone": "abc",
                "birthday": tomorrow,
            }
        )
        self.assertIsNone(parsed)
        self.assertIn("name", errors)
        self.assertIn("telephone", errors)
        self.assertIn("birthday", errors)

    def test_create_edit_and_delete_person(self) -> None:
        errors = self.app.save_person_from_form(
            {
                "name": "Zed Shaw",
                "street": "99 Python Way",
                "city": "Austin",
                "state": "TX",
                "country": "United States",
                "telephone": "+1 512-555-0188",
                "birthday": "1975-04-12",
            },
            person_id=None,
        )
        self.assertEqual(errors, {})
        self.assertEqual(self.app.total, 13)
        self.assertEqual(self.app.name_label.cget("text"), "Zed Shaw")

        created_id = self.app.selected_id
        assert created_id is not None

        # Edit
        edit_errors = self.app.save_person_from_form(
            {
                "name": "Zed A. Shaw",
                "street": "99 Python Way",
                "city": "Denver",
                "state": "CO",
                "country": "United States",
                "telephone": "+1 303-555-0199",
                "birthday": "1975-04-12",
            },
            person_id=created_id,
        )
        self.assertEqual(edit_errors, {})
        self.assertEqual(self.app.name_label.cget("text"), "Zed A. Shaw")
        self.assertEqual(self.app.telephone_value.cget("text"), "+1 303-555-0199")

        # Delete
        self.app.delete_selected()
        self.assertEqual(self.app.total, 12)
        self.assertIsNone(self.app.selected_id)

    def test_search_and_sort(self) -> None:
        self.app.search_var.set("Ada")
        self.app.reload_people(reset=True)
        self.assertEqual(self.app.total, 1)
        self.assertEqual(self.app.items[0].name, "Ada Lovelace")

        self.app.search_var.set("")
        self.app.sort_var.set("Name (Z–A)")
        self.app.reload_people(reset=True)
        self.assertEqual(self.app.items[0].name, "Tim Berners-Lee")


if __name__ == "__main__":
    unittest.main()
