"""Entry point for ColorMatchLive."""

import sys

from color_match_live.ui.main_window import build_application


def main() -> None:
    app, _window = build_application(sys.argv)
    app.exec()


if __name__ == "__main__":
    main()
