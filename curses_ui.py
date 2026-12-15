'''
curses_ui.PY: curses vartionen av en lager hanterare för en bilhandlare

__author__  = "isak gellerstam"
__version__ = "1.0.0"
__email__   = "lillebrorisakpeter.gellerstam@elev.ga.ntig.se"
'''

import textwrap
import u1
import curses


min_width = 80
min_height = 15

def remove_product(stdscr, inventory, selected):
    product = inventory[selected]

    stdscr.erase()
    safe_addstr(stdscr, 2, 2, "Ta bort den här produkten?", curses.A_BOLD)
    safe_addstr(stdscr, 4, 2, f"ID {product['id']}  {product['name']}")
    safe_addstr(stdscr, 6, 2, "J: ta bort | Övriga tangenter: avbryt")
    stdscr.refresh()

    if stdscr.getch() not in (ord("j"), ord("J")):
        return ""

    updated = inventory.copy()
    updated.pop(selected)

    message = u1.save_products(updated)

    if message.startswith("Kunde inte"):
        return message

    inventory[:] = updated
    return f"Tog bort {product['name']}."

def product_form(stdscr, inventory, index=None):
    if index is None:
        title = "LÄGG TILL PRODUKT"
        next_id = max((item["id"] for item in inventory), default=-1) + 1
        product = {"id": next_id, "name": "", "desc": "", "price": "", "produced": ""}
    else:
        title = "ÄNDRA PRODUKT"
        product = inventory[index].copy()

    fields = (
        ("name", "Namn", str),
        ("desc", "Beskrivning", str),
        ("price", "Pris", float),
        ("produced", "Antal tillverkade", int),
    )

    for field, label, field_type in fields:
        value = product[field]
        error = ""

        while True:
            value = read_field(stdscr, title, label, value, error)
            if value is None:
                return ""

            if field_type is str:
                if field == "name" and not value.strip():
                    error = "Namnet får inte vara tomt."
                    continue
                product[field] = value.strip() if field == "name" else value
            else:
                try:
                    number = field_type(value.replace(" ", "").replace(",", "."))
                except ValueError:
                    error = "Ange ett giltigt tal."
                    continue

                if not 0 <= number < float("inf"):
                    error = "Ange ett ändligt tal som är 0 eller större."
                    continue

                product[field] = number

            break

    updated = inventory.copy()
    if index is None:
        updated.append(product)
    else:
        updated[index] = product

    message = u1.save_products(updated)
    if not message.startswith("Kunde inte"):
        inventory[:] = updated
    return message

def read_field(stdscr, title, label, value, error=""):
    curses.curs_set(1)
    text = str(value)

    while True:
        stdscr.erase()
        height, width = stdscr.getmaxyx()

        field_width = max(1, min(48, width - 3))
        visible_text = text[-field_width:]

        safe_addstr(stdscr, 2, 2, title, curses.A_BOLD)
        safe_addstr(stdscr, 4, 2, label)
        safe_addstr(stdscr, 5, 2, text[-max(1, width - 3):])
        safe_addstr(stdscr, 7, 2, error)
        safe_addstr(stdscr, 9, 2, "Enter sparar fältet | Esc avbryter")

        visible_text = text[-max(1, width - 3):]

        if height > 5 and width > 2:
            stdscr.move(5, min(2 + len(visible_text), width - 1))
        
        stdscr.refresh()

        key = stdscr.get_wch()

        if key in ("\n", "\r", curses.KEY_ENTER):
            curses.curs_set(0)
            return text
        if key == "\x1b":
            curses.curs_set(0)
            return None
        if key in ("\b", "\x7f", curses.KEY_BACKSPACE):
            text = text[:-1]

        elif isinstance(key, str) and key.isprintable():
            text += key

def safe_addstr(window, y, x, text, attr=0):
    height, width = window.getmaxyx()

    if y < 0 or y >= height or x < 0 or x >= width -1:
        return
    try:
        window.addnstr(y, x, str(text), width - x - 1, attr)
    except curses.error:
        pass

def color(number):
    if curses.has_colors():
        curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_BLUE, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(6, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        return curses.color_pair(number)
    return curses.A_NORMAL


def draw_inventory(stdscr, inventory, selected, top, page_size, message=""):
    height, width = stdscr.getmaxyx()

    name_length = 20
    desc_width = max(20, min(40, width - 51))

    titel = "LAGERHANTERING"
    
    safe_addstr(stdscr, 1, width // 2 - len(titel)//2, titel, curses.A_BOLD | color(3))

    header = f"{'#':>4} {'NAMN':<20} {'BESKRIVNING':<{desc_width}} {'PRIS':>14} {'ANTAL':>6}"
    
    safe_addstr(stdscr, 3, 2, header, curses.A_BOLD | color(3))
    safe_addstr(stdscr, 4, 2, "-" * len(header), color(3))


    if not inventory:
        status = "Inga produkter att visa"
    else:
        visible = inventory[top:top + page_size]
        for i, product in enumerate(visible):
            idx = top + i
            row = 5 + i

            name = u1.truncate(product['name'], name_length)
            description = u1.truncate(product['desc'], desc_width)
            price = u1.truncate(str(u1.format_currency(product['price'])),14)
            quantity = u1.truncate(str(product['produced']),6)


            line = f"{idx+1:>3}) {name:<{name_length}} {description:<{desc_width}} {price:>14} {quantity:>6}"


            if idx == selected:
                attr = curses.A_REVERSE | curses.A_BOLD
           
            elif product["price"] >= 100_000_000:
                attr = color(4)
            elif product["price"] <= 30_000_000:
                attr = color(2)
            else:
                attr = color(5)

            safe_addstr(stdscr, row, 2, line, attr)

        first = top + 1
        last = min(top + page_size, len(inventory))
        status = f"Visar {first}-{last} av {len(inventory)} | Markerad: {selected + 1}"

    safe_addstr(stdscr, height - 4, 2, "-" * len(header), color(3))
    safe_addstr(stdscr, height - 3, 2, message or status, color(1))
    safe_addstr(stdscr, height - 2, 2, "↑/↓ eller W/S: flytta | PgUp/PgDn: sida")
    safe_addstr(stdscr, height - 1, 2, "Enter: visa | L: lägg till | E: ändra | T: ta bort| Q: avsluta")

def show_product(stdscr, product):
    while True:
        stdscr.erase()
        height, width = stdscr.getmaxyx()

        if height < min_height or width < min_width:
            safe_addstr(stdscr, 0, 0, f"Gör terminalen minst {min_width}x{min_height}.")
            safe_addstr(stdscr, 1, 0, " ESC: tillbaka")

        else:
            safe_addstr(stdscr, 2, 2, "PRODUKTDETALJER", curses.A_BOLD | color(3))
            safe_addstr(stdscr, 4, 4, f"ID:       {product.get('id', '-')}")
            safe_addstr(stdscr, 5, 4, f"Namn:     {product['name']}")
            safe_addstr(stdscr, 6, 4, f"Pris:     {u1.format_currency(product['price'])}")
            safe_addstr(stdscr, 7, 4, f"Antal:    {product['produced']}")
            safe_addstr(stdscr, 9, 4, "Beskrivning:", curses.A_BOLD)


            lines = textwrap.wrap(str(product["desc"]), width=max(10, width - 9))
            for i, line in enumerate(lines):
                if 11 + i >= height - 3:
                    break
                safe_addstr(stdscr, 11 + i, 4, line)

            safe_addstr(stdscr, height - 2, 2, "B eller ESC: tillbaka", color(1))

        stdscr.refresh()
        key = stdscr.getch()
        if key in (27, ord("b"), ord("B"), curses.KEY_BACKSPACE):
            return


def main(stdscr):

    try:
        curses.curs_set(0)
    except curses.error:
        pass

    stdscr.keypad(True)

    inventory = u1.products

    selected = 0

    top = 0
    message = ""

    while True:

        stdscr.erase()
        height, width = stdscr.getmaxyx()

        if height < min_height or width < min_width:
            safe_addstr(stdscr, 0, 0, f"Terminalen är {width}x{height}. Minst {min_width}x{min_height} krävs.")
            safe_addstr(stdscr, 1, 0, "Q: avsluta")
            stdscr.refresh()
            if stdscr.getch() in (ord("q"), ord("Q")):
                break
            continue
        
        page_size = height - 9
        if inventory:
            selected = max(0, min(selected, len(inventory) - 1))
            if selected < top:
                top = selected
            elif selected >= top + page_size:
                top = selected - page_size + 1
            top = min(top, max(0, len(inventory) - page_size))
        else:
            selected = 0
            top = 0


        draw_inventory(stdscr, inventory, selected, top, page_size, message)
        stdscr.refresh()
        key = stdscr.getch()
        message = ""

        if key in (ord("q"), ord("Q")):
            break

        if key in (ord("l"), ord("n")):
            message = product_form(stdscr, inventory)
            continue

        if not inventory:
            continue

        if key in (ord("e"), ord("E")):
            message = product_form(stdscr, inventory, selected)
            continue

        if key in (ord("t"), ord("T")):
            message = remove_product(stdscr, inventory, selected)
            continue

        if key in (curses.KEY_UP, ord("w"), ord("W")):
            selected = (selected - 1) % len(inventory)
        elif key in (curses.KEY_DOWN, ord("s"), ord("S")):
            selected = (selected + 1) % len(inventory)
        elif key == curses.KEY_PPAGE:
            selected = max(0, selected - page_size)
        elif key == curses.KEY_NPAGE:
            selected = min(len(inventory) - 1, selected + page_size)
        elif key in (10, 13, curses.KEY_ENTER):
            show_product(stdscr, inventory[selected])

if __name__ == "__main__":
    curses.wrapper(main)
