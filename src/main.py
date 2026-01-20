"""Entry point for ColorMatchLive."""

from color_match_live.ui.main_window import build_application


def main() -> None:
    app = build_application()
    app.exec()


if __name__ == "__main__":
    main()
