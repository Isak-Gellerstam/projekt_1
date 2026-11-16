
import curses

def main(stdscr):

    # Dölj markören om terminalen stödjer det
    try:
        curses.curs_set(0)
    except curses.error:
        pass

    # Aktivera piltangenter
    stdscr.keypad(True)

    # Skapa färger
    if curses.has_colors():
        curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_BLUE, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    original_hand = [
        ("RED", "5"),
        ("BLUE", "+2"),
        ("GREEN", "SKIP"),
        ("YELLOW", "7")
    ]

    hand = original_hand.copy()

    selected = 0
    message = "Select a card to play"

    color_ids = {
        "RED": 1,
        "BLUE": 2,
        "GREEN": 3,
        "YELLOW": 4
    }

    while True:

        # Rensa skärmen
        stdscr.erase()

        height, width = stdscr.getmaxyx()

        # Kontrollera terminalstorleken
        if height < 15 or width < 40:
            stdscr.addstr(0, 0, "Make terminal larger (Q to quit)")
            stdscr.refresh()

            if stdscr.getch() == ord("q"):
                break
            continue

        # Rita rubrik
        stdscr.addstr(
            1, 2,
            "UNO - TERMINAL DEMO",
            curses.A_BOLD
        )

        stdscr.addstr(3, 2, "YOUR HAND:")

        # Rita korten
        if not hand:
            stdscr.addstr(5, 4, "No cards left")

        for i, (color, value) in enumerate(hand):

            text = f"{i + 1}. {color} {value}"

            attr = curses.A_NORMAL

            if curses.has_colors():
                attr |= curses.color_pair(color_ids[color])

            # Markera det valda kortet
            if i == selected:
                attr |= curses.A_REVERSE | curses.A_BOLD

            stdscr.addstr(5 + i, 4, text, attr)

        # Visa status
        stdscr.addstr(height - 5, 2, message[:width - 4])

        # Instruktioner
        stdscr.addstr(
            height - 3, 2,
            "UP/DOWN or W/S: select | ENTER: play"
        )
        stdscr.addstr(
            height - 2, 2,
            "R: reset | Q: quit"
        )

        stdscr.refresh()

        # Läs en tangent
        key = stdscr.getch()

        # Flytta markeringen uppåt
        if key in (curses.KEY_UP, ord("w")):
            if hand:
                selected = (selected - 1) % len(hand)

        # Flytta markeringen nedåt
        elif key in (curses.KEY_DOWN, ord("s")):
            if hand:
                selected = (selected + 1) % len(hand)

        # Spela ett kort
        elif key in (10, 13, curses.KEY_ENTER):
            if hand:
                color, value = hand.pop(selected)
                message = f"You played: {color} {value}"

                if hand:
                    selected = min(selected, len(hand) - 1)
                else:
                    selected = 0
            else:
                message = "No cards to play"

        # Återställ handen
        elif key == ord("r"):
            hand = original_hand.copy()
            selected = 0
            message = "Hand reset"

        # Avsluta
        elif key == ord("q"):
            break

curses.wrapper(main)