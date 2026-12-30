"""
main.py
Entry point aplikasi CRUD JajanRia.
"""

from __future__ import annotations

from storage_mysql import JajanRiaStorage


def main() -> None:
    storage = JajanRiaStorage()

    try:
        import customtkinter
        from ui_ctk import run_app
    except ImportError:
        from ui_tk import run_app

    run_app(storage)


if __name__ == "__main__":
    main()