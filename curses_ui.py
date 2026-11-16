import u1
import curses

def main(stdscr):

    try:
        curses.curs_set(0)
    except curses.error:
        pass

    stdscr.keypad(True)

    if curses.has_colors():
            curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
            curses.init_pair(2, curses.COLOR_BLUE, curses.COLOR_BLACK)
            curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)
            curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
            curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_BLACK)
            curses.init_pair(6, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    inventory = u1.products

    selected = 0
    message = "Select a product"


    while True:

        stdscr.erase()

        height, width = stdscr.getmaxyx()

        if height < 15 or width < 90:
            stdscr.addstr(0, 0, f"Make terminal larger: {width}x{height} (need 90x15, Q to quit)")
            stdscr.refresh()
            if stdscr.getch() == ord("q"):
                break
            continue

        name_length = 20
        desc_length = 40
            
        text = f"{'#':>3} {'NAMN':<{name_length}}  {'BESKRIVNING':<{desc_length}} {'PRIS':>15}  {'ANTAL':<5}"

        title = f"{text}\n  {'-'*len(text)}"
        
        stdscr.addstr(
            1, 2, 
            title,
            curses.A_BOLD | curses.color_pair(1)
            )

        if not inventory:
             stdscr.addstr(2,4, "no inventory")

        for idx, product in enumerate(inventory, start=1):
            name = u1.truncate(product['name'], name_length)
            desc = u1.truncate(product['desc'], desc_length)
            price = u1.format_currency(product['price'])
            quantity = product['quantity']

            products = f"{idx:>2}){name:<{name_length}}{desc:<{desc_length}}{price:>15}{quantity:<5}"

            attr = curses.color_pair(5)

            if idx == selected:
                attr |= curses.A_REVERSE | curses.A_BOLD

            stdscr.addstr(1 + idx ,4, products, attr)

        # Instruktioner
        stdscr.addstr(
            height - 3, 2,
            "UP/DOWN or W/S: move | ENTER: select"
        )
        stdscr.addstr(
            height - 2, 2,
            "R: refresh | Q: quit"
        )

        stdscr.refresh()


        key = stdscr.getch()

        if key in (curses.KEY_UP, ord("w")):
            if inventory:
                selected = (selected - 1) % len(inventory)

        elif key in (curses.KEY_DOWN, ord("s")):
            if inventory:
                selected = (selected + 1) % len(inventory)

        # elif key in (10, 13, curses.KEY_ENTER):
        #     pass

        elif key == ord("r"):
            stdscr.refresh

        # Avsluta
        elif key == ord("q"):
            break

curses.wrapper(main)