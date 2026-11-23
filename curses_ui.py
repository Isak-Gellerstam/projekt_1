import u1
import curses

def Show_product(stdscr, product):
    stdscr.erase()

    stdscr.addstr(2, 2, "PRODUKTDETALJER", curses.A_BOLD)

    stdscr.addstr(4, 4, f"ID: {product['id']}")
    stdscr.addstr(5, 4, f"Namn: {product['name']}")
    stdscr.addstr(6, 4, f"Beskrivning: {product['desc']}")
    stdscr.addstr(7, 4, f"Pris: {u1.format_currency(product['price'])}")
    stdscr.addstr(8, 4, f"Antal: {product['quantity']}")

    stdscr.addstr(12, 4, "Tryck på valfri tangent för att gå tillbaka")

    stdscr.refresh()
    stdscr.getch()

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

    selected = 1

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
        desc_length = max(20, min(40, width - 51))
            
        text = f"{'#':>3} {'NAMN':<{name_length}}  {'BESKRIVNING':<{desc_length}} {'PRIS':>15}  {'ANTAL':<5}"

        stdscr.addstr(1, 2, text[:width-3], curses.A_BOLD | curses.color_pair(3))
        stdscr.addstr(2, 2, ("-" * len(text))[:width-3], curses.A_BOLD | curses.color_pair(3))

        

        if not inventory:
             stdscr.addstr(2,4, "no inventory")

        else:
            for idx, product in enumerate(inventory, start=1):
                row = 4 + idx

                if row >= height - 4:
                    break

                name = u1.truncate(product['name'], name_length)
                desc = u1.truncate(product['desc'], desc_length)
                price = u1.format_currency(product['price'])
                quantity = product['quantity']

                if idx == selected:
                    attr = curses.A_REVERSE | curses.A_BOLD
                elif quantity == 0:
                    attr = curses.color_pair(3)
                elif quantity <= 2:
                    attr = curses.color_pair(2)
                else:
                    attr = curses.color_pair(4)


                line = f"{idx:>2}) {name:<{name_length}} {desc:<{desc_length}} {price:>15} {quantity:<5}"

                stdscr.addnstr(row, 2, line, width-3, attr)

            

        # Instruktioner
        stdscr.addstr(height - 3, 2, "UP/DOWN or W/S: move | ENTER: select")
        stdscr.addstr(height - 2, 2, "Q: quit")

        stdscr.refresh()


        key = stdscr.getch()

        if key in (curses.KEY_UP, ord("w")):
            if inventory:
                selected = (selected - 1) % len(inventory)

        elif key in (curses.KEY_DOWN, ord("s")):
            if inventory:
                selected = (selected + 1) % len(inventory)

        elif key in (10, 13, curses.KEY_ENTER):
            pass

       
        elif key == ord("q"):
            break

curses.wrapper(main)