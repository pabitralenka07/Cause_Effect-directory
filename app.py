"""Aesthetic pure-Python CauseEffect desktop app (Tkinter + SQLite)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from db import PersonRepository
from models import Person
from validation import validate_person_form

# Aesthetic SaaS-inspired palette
BG_APP = "#F4F6FB"
BG_CARD = "#FFFFFF"
BG_SIDEBAR = "#FFFFFF"
BG_ROW_HOVER = "#F1F5F9"
BG_ROW_SELECTED = "#EEF2FF"
BG_INFO_TILE = "#F8FAFC"
BG_BADGE = "#E0E7FF"

BORDER_SUBTLE = "#E2E8F0"
BORDER_INPUT = "#CBD5E1"
ACCENT_PRIMARY = "#4F46E5"
ACCENT_TEXT = "#3730A3"
DANGER_COLOR = "#DC2626"

FG_PRIMARY = "#0F172A"
FG_SECONDARY = "#475569"
FG_MUTED = "#94A3B8"

AVATAR_PALETTE = [
    ("#4F46E5", "#EEF2FF"),
    ("#0EA5E9", "#E0F2FE"),
    ("#10B981", "#D1FAE5"),
    ("#F59E0B", "#FEF3C7"),
    ("#EC4899", "#FCE7F3"),
    ("#8B5CF6", "#EDE9FE"),
    ("#14B8A6", "#CCFBF1"),
    ("#F43F5E", "#FFE4E6"),
]

FONT_UI = "Helvetica Neue"
PAGE_SIZE = 8

SORT_OPTIONS = {
    "Name (A–Z)": "name",
    "Name (Z–A)": "-name",
    "Newest first": "-created_at",
    "Oldest first": "created_at",
}


def get_initials(name: str) -> str:
    """Return up to two uppercase initials from a full name."""
    parts = [part for part in name.strip().split() if part]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def format_address(person: Person) -> str:
    """Return a clean multi-line address for a person."""
    return f"{person.street}\n{person.city}, {person.state}\n{person.country}"


def make_button(
    parent: tk.Widget,
    text: str,
    command: Callable[[], None],
    *,
    variant: str = "secondary",
    padx: int = 14,
    pady: int = 7,
    font_size: int = 12,
) -> tk.Label:
    """Create a flat, macOS-friendly button without harsh native black borders."""
    styles = {
        "primary": (ACCENT_PRIMARY, "#4338CA", "#FFFFFF", ACCENT_PRIMARY),
        "danger": (DANGER_COLOR, "#B91C1C", "#FFFFFF", DANGER_COLOR),
        "secondary": (BG_INFO_TILE, BG_ROW_HOVER, FG_PRIMARY, BORDER_INPUT),
        "subtle": (BG_INFO_TILE, BG_ROW_SELECTED, ACCENT_TEXT, BORDER_SUBTLE),
    }
    bg, hover_bg, fg, border = styles[variant]
    btn = tk.Label(
        parent,
        text=text,
        font=(FONT_UI, font_size, "bold" if variant != "secondary" else "normal"),
        bg=bg,
        fg=fg,
        padx=padx,
        pady=pady,
        cursor="hand2",
        highlightbackground=border,
        highlightthickness=1 if variant in ("secondary", "subtle") else 0,
    )
    btn.bind("<Button-1>", lambda _e: command())
    btn.bind("<Enter>", lambda _e: btn.configure(bg=hover_bg))
    btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
    return btn


def make_entry(
    parent: tk.Widget,
    *,
    textvariable: tk.StringVar | None = None,
    width: int = 36,
) -> tuple[tk.Frame, tk.Entry]:
    """Create a soft-bordered entry widget without macOS black 1px borders."""
    wrapper = tk.Frame(
        parent,
        bg=BG_INFO_TILE,
        highlightbackground=BORDER_INPUT,
        highlightcolor=ACCENT_PRIMARY,
        highlightthickness=1,
        padx=10,
        pady=6,
    )
    entry = tk.Entry(
        wrapper,
        textvariable=textvariable,
        font=(FONT_UI, 12),
        bg=BG_INFO_TILE,
        fg=FG_PRIMARY,
        insertbackground=ACCENT_PRIMARY,
        relief=tk.FLAT,
        bd=0,
        highlightthickness=0,
        width=width,
    )
    entry.pack(fill=tk.X, expand=True)
    return wrapper, entry


class PersonRow(tk.Frame):
    """Clickable, hoverable summary row for a person."""

    def __init__(
        self,
        parent: tk.Widget,
        person: Person,
        avatar_colors: tuple[str, str],
        on_select: Callable[[int], None],
        on_hover: Callable[[int, bool], None],
    ) -> None:
        super().__init__(parent, bg=BG_SIDEBAR, cursor="hand2")
        self.person_id = person.id
        self.avatar_fg, self.avatar_bg = avatar_colors

        self.accent_bar = tk.Frame(self, width=4, bg=BG_SIDEBAR)
        self.accent_bar.pack(side=tk.LEFT, fill=tk.Y)

        self.inner = tk.Frame(self, bg=BG_SIDEBAR, padx=12, pady=10)
        self.inner.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.avatar = tk.Canvas(
            self.inner, width=38, height=38, bg=BG_SIDEBAR, highlightthickness=0
        )
        self.avatar.pack(side=tk.LEFT, padx=(0, 12))
        self.avatar.create_oval(2, 2, 36, 36, fill=self.avatar_bg, outline="")
        self.avatar.create_text(
            19,
            19,
            text=get_initials(person.name),
            fill=self.avatar_fg,
            font=(FONT_UI, 12, "bold"),
        )

        self.text_col = tk.Frame(self.inner, bg=BG_SIDEBAR)
        self.text_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.name_label = tk.Label(
            self.text_col,
            text=person.name,
            font=(FONT_UI, 13),
            bg=BG_SIDEBAR,
            fg=FG_PRIMARY,
            anchor="w",
        )
        self.name_label.pack(fill=tk.X)

        self.sub_label = tk.Label(
            self.text_col,
            text=f"{person.city}, {person.country}",
            font=(FONT_UI, 11),
            bg=BG_SIDEBAR,
            fg=FG_MUTED,
            anchor="w",
        )
        self.sub_label.pack(fill=tk.X)

        for widget in (
            self,
            self.accent_bar,
            self.inner,
            self.avatar,
            self.text_col,
            self.name_label,
            self.sub_label,
        ):
            widget.bind("<Button-1>", lambda _e, pid=person.id: on_select(pid))
            widget.bind("<Enter>", lambda _e, pid=person.id: on_hover(pid, True))
            widget.bind("<Leave>", lambda _e, pid=person.id: on_hover(pid, False))

    def set_state(self, selected: bool, hovered: bool) -> None:
        """Apply normal, hover, or selected visual styling."""
        if selected:
            bg = BG_ROW_SELECTED
            accent = ACCENT_PRIMARY
            name_fg = ACCENT_TEXT
            sub_fg = ACCENT_PRIMARY
            font = (FONT_UI, 13, "bold")
        elif hovered:
            bg = BG_ROW_HOVER
            accent = BG_ROW_HOVER
            name_fg = FG_PRIMARY
            sub_fg = FG_SECONDARY
            font = (FONT_UI, 13, "bold")
        else:
            bg = BG_SIDEBAR
            accent = BG_SIDEBAR
            name_fg = FG_PRIMARY
            sub_fg = FG_MUTED
            font = (FONT_UI, 13)

        self.configure(bg=bg)
        self.accent_bar.configure(bg=accent)
        self.inner.configure(bg=bg)
        self.avatar.configure(bg=bg)
        self.text_col.configure(bg=bg)
        self.name_label.configure(bg=bg, fg=name_fg, font=font)
        self.sub_label.configure(bg=bg, fg=sub_fg)


class PersonFormDialog(tk.Toplevel):
    """Modal dialog for adding or editing a person with inline validation."""

    FIELDS = [
        ("name", "Full name"),
        ("street", "Street address"),
        ("city", "City"),
        ("state", "State / Region"),
        ("country", "Country"),
        ("telephone", "Telephone (e.g. +1 555-123-4567)"),
        ("birthday", "Birthday (YYYY-MM-DD)"),
    ]

    def __init__(
        self,
        parent: tk.Tk,
        *,
        person: Person | None,
        on_save: Callable[[dict[str, str], int | None], dict[str, str]],
    ) -> None:
        super().__init__(parent)
        self.person = person
        self.on_save = on_save
        self.entries: dict[str, tk.Entry] = {}
        self.error_labels: dict[str, tk.Label] = {}

        self.title("Edit Person" if person else "Add Person")
        self.configure(bg=BG_CARD)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._build_form()
        self.bind("<Escape>", lambda _e: self.destroy())
        self.entries["name"].focus_set()

    def _build_form(self) -> None:
        container = tk.Frame(self, bg=BG_CARD, padx=24, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            container,
            text="Edit Person" if self.person else "Add New Person",
            font=(FONT_UI, 17, "bold"),
            bg=BG_CARD,
            fg=FG_PRIMARY,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 14))

        for key, label_text in self.FIELDS:
            tk.Label(
                container,
                text=label_text,
                font=(FONT_UI, 11, "bold"),
                bg=BG_CARD,
                fg=FG_SECONDARY,
                anchor="w",
            ).pack(fill=tk.X)

            wrapper, entry = make_entry(container, width=38)
            wrapper.pack(fill=tk.X, pady=(2, 1))

            if self.person is not None:
                val = getattr(self.person, key)
                entry.insert(0, val.isoformat() if key == "birthday" else str(val))

            err_lbl = tk.Label(
                container,
                text="",
                font=(FONT_UI, 10),
                bg=BG_CARD,
                fg=DANGER_COLOR,
                anchor="w",
            )
            err_lbl.pack(fill=tk.X, pady=(0, 6))

            self.entries[key] = entry
            self.error_labels[key] = err_lbl

        btn_row = tk.Frame(container, bg=BG_CARD)
        btn_row.pack(fill=tk.X, pady=(8, 0))

        make_button(
            btn_row,
            "Cancel",
            self.destroy,
            variant="secondary",
            padx=14,
            pady=6,
        ).pack(side=tk.RIGHT, padx=(8, 0))

        make_button(
            btn_row,
            "Save Person",
            self._submit,
            variant="primary",
            padx=16,
            pady=6,
        ).pack(side=tk.RIGHT)

    def _submit(self) -> None:
        raw = {key: entry.get() for key, entry in self.entries.items()}
        errors = self.on_save(raw, self.person.id if self.person else None)
        if not errors:
            self.destroy()
            return

        for key, err_lbl in self.error_labels.items():
            err_lbl.configure(text=errors.get(key, ""))


class CauseEffectApp:
    """Master-detail People Directory powered by Tkinter and SQLite."""

    def __init__(self, root: tk.Tk, repo: PersonRepository | None = None) -> None:
        self.root = root
        self.repo = repo if repo is not None else PersonRepository()
        self.repo.seed_if_empty()

        self.items: list[Person] = []
        self.total: int = 0
        self.selected_id: int | None = None
        self.hovered_id: int | None = None
        self.rows: dict[int, PersonRow] = {}
        self._search_after_id: str | None = None

        self.root.title("CauseEffect — People Directory")
        self.root.geometry("960x600")
        self.root.minsize(740, 480)
        self.root.configure(bg=BG_APP)

        self._build_layout()
        self.reload_people(reset=True)

    def _build_layout(self) -> None:
        shell = tk.Frame(self.root, bg=BG_APP, padx=22, pady=18)
        shell.pack(fill=tk.BOTH, expand=True)

        # Top bar
        topbar = tk.Frame(shell, bg=BG_APP)
        topbar.pack(fill=tk.X, pady=(0, 14))

        tk.Label(
            topbar,
            text="CauseEffect",
            font=(FONT_UI, 20, "bold"),
            bg=BG_APP,
            fg=FG_PRIMARY,
        ).pack(side=tk.LEFT)

        tk.Label(
            topbar,
            text="People Directory",
            font=(FONT_UI, 13),
            bg=BG_APP,
            fg=FG_MUTED,
            padx=10,
        ).pack(side=tk.LEFT, pady=(4, 0))

        self.add_btn = make_button(
            topbar,
            "+ Add person",
            self.open_add_dialog,
            variant="primary",
            padx=14,
            pady=7,
        )
        self.add_btn.pack(side=tk.RIGHT)

        # Two-pane workspace
        workspace = tk.Frame(shell, bg=BG_APP)
        workspace.pack(fill=tk.BOTH, expand=True)
        workspace.columnconfigure(0, weight=0, minsize=310)
        workspace.columnconfigure(1, weight=1, minsize=400)
        workspace.rowconfigure(0, weight=1)

        # Left summary card
        summary_card = tk.Frame(
            workspace,
            bg=BG_SIDEBAR,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        summary_card.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        controls = tk.Frame(summary_card, bg=BG_SIDEBAR, padx=14, pady=12)
        controls.pack(fill=tk.X)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)

        search_wrap, self.search_entry = make_entry(
            controls, textvariable=self.search_var, width=24
        )
        search_wrap.pack(fill=tk.X, pady=(0, 8))

        meta_row = tk.Frame(controls, bg=BG_SIDEBAR)
        meta_row.pack(fill=tk.X)

        self.count_badge = tk.Label(
            meta_row,
            text="0 people",
            font=(FONT_UI, 11, "bold"),
            bg=BG_BADGE,
            fg=ACCENT_TEXT,
            padx=8,
            pady=2,
        )
        self.count_badge.pack(side=tk.LEFT)

        self.sort_var = tk.StringVar(value="Name (A–Z)")
        sort_menu = ttk.Combobox(
            meta_row,
            textvariable=self.sort_var,
            values=list(SORT_OPTIONS.keys()),
            state="readonly",
            width=14,
        )
        sort_menu.pack(side=tk.RIGHT)
        sort_menu.bind("<<ComboboxSelected>>", lambda _e: self.reload_people(reset=True))

        tk.Frame(summary_card, height=1, bg=BORDER_SUBTLE).pack(fill=tk.X)

        # Scrollable list area
        list_container = tk.Frame(summary_card, bg=BG_SIDEBAR)
        list_container.pack(fill=tk.BOTH, expand=True)

        self.list_canvas = tk.Canvas(
            list_container, bg=BG_SIDEBAR, highlightthickness=0, width=300
        )
        scrollbar = ttk.Scrollbar(
            list_container, orient=tk.VERTICAL, command=self.list_canvas.yview
        )
        self.list_inner = tk.Frame(self.list_canvas, bg=BG_SIDEBAR)

        self.list_inner.bind(
            "<Configure>",
            lambda _e: self.list_canvas.configure(
                scrollregion=self.list_canvas.bbox("all")
            ),
        )
        self._canvas_window = self.list_canvas.create_window(
            (0, 0), window=self.list_inner, anchor="nw"
        )
        self.list_canvas.bind(
            "<Configure>",
            lambda e: self.list_canvas.itemconfigure(self._canvas_window, width=e.width),
        )
        self.list_canvas.configure(yscrollcommand=scrollbar.set)

        self.list_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_more_btn = make_button(
            summary_card,
            "Load more",
            lambda: self.reload_people(reset=False),
            variant="subtle",
            padx=12,
            pady=8,
            font_size=11,
        )

        # Right detail card
        self.detail_card = tk.Frame(
            workspace,
            bg=BG_CARD,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            padx=28,
            pady=24,
        )
        self.detail_card.grid(row=0, column=1, sticky="nsew")

        self.placeholder_frame = tk.Frame(self.detail_card, bg=BG_CARD)
        self.placeholder_frame.pack(expand=True)

        tk.Label(
            self.placeholder_frame,
            text="👤",
            font=(FONT_UI, 36),
            bg=BG_CARD,
            fg=FG_MUTED,
        ).pack(pady=(0, 8))

        tk.Label(
            self.placeholder_frame,
            text="Select a person from the directory\nto view, edit, or delete their profile.",
            font=(FONT_UI, 13),
            bg=BG_CARD,
            fg=FG_MUTED,
            justify=tk.CENTER,
        ).pack()

        self.detail_content = tk.Frame(self.detail_card, bg=BG_CARD)

        hero = tk.Frame(self.detail_content, bg=BG_CARD)
        hero.pack(fill=tk.X, pady=(0, 18))

        self.hero_avatar = tk.Canvas(
            hero, width=64, height=64, bg=BG_CARD, highlightthickness=0
        )
        self.hero_avatar.pack(side=tk.LEFT, padx=(0, 16))
        self.hero_circle = self.hero_avatar.create_oval(
            2, 2, 62, 62, fill=BG_BADGE, outline=""
        )
        self.hero_initials = self.hero_avatar.create_text(
            32, 32, text="", fill=ACCENT_TEXT, font=(FONT_UI, 20, "bold")
        )

        hero_text = tk.Frame(hero, bg=BG_CARD)
        hero_text.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.name_label = tk.Label(
            hero_text,
            text="",
            font=(FONT_UI, 22, "bold"),
            bg=BG_CARD,
            fg=FG_PRIMARY,
            anchor="w",
        )
        self.name_label.pack(fill=tk.X)

        self.location_badge = tk.Label(
            hero_text,
            text="",
            font=(FONT_UI, 12),
            bg=BG_CARD,
            fg=FG_SECONDARY,
            anchor="w",
        )
        self.location_badge.pack(fill=tk.X, pady=(2, 0))

        action_box = tk.Frame(hero, bg=BG_CARD)
        action_box.pack(side=tk.RIGHT)

        self.edit_btn = make_button(
            action_box,
            "Edit",
            self.open_edit_dialog,
            variant="secondary",
            padx=12,
            pady=5,
            font_size=11,
        )
        self.edit_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.delete_btn = make_button(
            action_box,
            "Delete",
            self.confirm_delete_selected,
            variant="danger",
            padx=12,
            pady=5,
            font_size=11,
        )
        self.delete_btn.pack(side=tk.LEFT)

        tk.Frame(self.detail_content, height=1, bg=BORDER_SUBTLE).pack(
            fill=tk.X, pady=(0, 16)
        )

        self.address_value = self._add_info_tile("📍  ADDRESS")
        self.telephone_value = self._add_info_tile("📞  TELEPHONE")
        self.birthday_value = self._add_info_tile("🎂  BIRTHDAY")

    def _add_info_tile(self, title: str) -> tk.Label:
        tile = tk.Frame(
            self.detail_content,
            bg=BG_INFO_TILE,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        tile.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            tile,
            text=title,
            font=(FONT_UI, 10, "bold"),
            bg=BG_INFO_TILE,
            fg=FG_MUTED,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 4))

        val = tk.Label(
            tile,
            text="",
            font=(FONT_UI, 13),
            bg=BG_INFO_TILE,
            fg=FG_PRIMARY,
            anchor="w",
            justify=tk.LEFT,
        )
        val.pack(fill=tk.X)
        return val

    def _on_search_change(self, *_args: object) -> None:
        if self._search_after_id is not None:
            self.root.after_cancel(self._search_after_id)
        self._search_after_id = self.root.after(180, lambda: self.reload_people(reset=True))

    def reload_people(self, *, reset: bool) -> None:
        """Fetch people from SQLite and render the summary list."""
        offset = 0 if reset else len(self.items)
        sort_key = SORT_OPTIONS.get(self.sort_var.get(), "name")
        new_items, total = self.repo.list_people(
            q=self.search_var.get(),
            sort=sort_key,
            limit=PAGE_SIZE,
            offset=offset,
        )
        self.items = new_items if reset else [*self.items, *new_items]
        self.total = total
        self._render_list()

    def _render_list(self) -> None:
        for child in self.list_inner.winfo_children():
            child.destroy()
        self.rows.clear()

        label = f"{self.total} {'person' if self.total == 1 else 'people'}"
        self.count_badge.configure(text=label)

        if not self.items:
            tk.Label(
                self.list_inner,
                text="No matching people found.",
                font=(FONT_UI, 12),
                bg=BG_SIDEBAR,
                fg=FG_MUTED,
                pady=28,
            ).pack(fill=tk.X)
        else:
            for idx, person in enumerate(self.items):
                colors = AVATAR_PALETTE[idx % len(AVATAR_PALETTE)]
                row = PersonRow(
                    self.list_inner,
                    person,
                    colors,
                    on_select=self.select_person,
                    on_hover=self.on_hover,
                )
                row.pack(fill=tk.X, pady=1)
                row.set_state(
                    selected=(person.id == self.selected_id),
                    hovered=(person.id == self.hovered_id),
                )
                self.rows[person.id] = row

        if len(self.items) < self.total:
            self.load_more_btn.pack(fill=tk.X, side=tk.BOTTOM)
        else:
            self.load_more_btn.pack_forget()

    def on_hover(self, person_id: int, entering: bool) -> None:
        if entering:
            self.hovered_id = person_id
        elif self.hovered_id == person_id:
            self.hovered_id = None
        if person_id in self.rows:
            self.rows[person_id].set_state(
                selected=(person_id == self.selected_id),
                hovered=(person_id == self.hovered_id),
            )

    def select_person(self, person_id: int) -> None:
        """Select a person by ID and update both summary highlight and detail pane."""
        prev_id = self.selected_id
        self.selected_id = person_id

        if prev_id is not None and prev_id != person_id and prev_id in self.rows:
            self.rows[prev_id].set_state(selected=False, hovered=(prev_id == self.hovered_id))
        if person_id in self.rows:
            self.rows[person_id].set_state(selected=True, hovered=(person_id == self.hovered_id))

        person = self.repo.get_person(person_id)
        if person is None:
            self._show_empty_detail()
            return

        idx = next((i for i, p in enumerate(self.items) if p.id == person_id), 0)
        avatar_fg, avatar_bg = AVATAR_PALETTE[idx % len(AVATAR_PALETTE)]

        self.placeholder_frame.pack_forget()
        self.detail_content.pack(fill=tk.BOTH, expand=True)

        self.hero_avatar.itemconfigure(self.hero_circle, fill=avatar_bg)
        self.hero_avatar.itemconfigure(
            self.hero_initials, text=get_initials(person.name), fill=avatar_fg
        )
        self.name_label.configure(text=person.name)
        self.location_badge.configure(text=f"{person.city}, {person.country}")
        self.address_value.configure(text=format_address(person))
        self.telephone_value.configure(text=person.telephone)
        self.birthday_value.configure(text=person.birthday.strftime("%B %d, %Y"))

    def _show_empty_detail(self) -> None:
        self.detail_content.pack_forget()
        self.placeholder_frame.pack(expand=True)

    def save_person_from_form(
        self, raw: dict[str, str], person_id: int | None
    ) -> dict[str, str]:
        """Validate form payload, persist to SQLite, and refresh UI."""
        validated, errors = validate_person_form(raw)
        if errors or validated is None:
            return errors

        if person_id is None:
            saved = self.repo.create_person(validated)
        else:
            saved = self.repo.update_person(person_id, validated)

        if saved is not None:
            self.selected_id = saved.id
            self.reload_people(reset=True)
            self.select_person(saved.id)
        return {}

    def open_add_dialog(self) -> None:
        PersonFormDialog(self.root, person=None, on_save=self.save_person_from_form)

    def open_edit_dialog(self) -> None:
        if self.selected_id is None:
            return
        person = self.repo.get_person(self.selected_id)
        if person is not None:
            PersonFormDialog(self.root, person=person, on_save=self.save_person_from_form)

    def confirm_delete_selected(self) -> None:
        if self.selected_id is None:
            return
        person = self.repo.get_person(self.selected_id)
        if person is None:
            return
        confirmed = messagebox.askyesno(
            "Delete Person",
            f"Are you sure you want to remove {person.name} from the directory?",
            parent=self.root,
        )
        if confirmed:
            self.delete_selected()

    def delete_selected(self) -> None:
        if self.selected_id is None:
            return
        self.repo.delete_person(self.selected_id)
        self.selected_id = None
        self._show_empty_detail()
        self.reload_people(reset=True)


def main() -> None:
    root = tk.Tk()
    repo = PersonRepository("causeeffect.db")
    CauseEffectApp(root, repo)
    try:
        root.mainloop()
    finally:
        repo.close()


if __name__ == "__main__":
    main()
