'''
terminal_ui.py: den enkla terminalversionen av lagerhanteraren (print och input).
Samma data som curses_ui.py, båda använder u1.py för att läsa och spara inventory.csv.

Starta med:  python terminal_ui.py
'''

import os
import u1


# Färger ANSI-koder
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
GRAY = "\033[90m"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("Tryck Enter för att fortsätta...")


def price_color(price):
    # samma prisklasser som i curses-versionen
    if price < 30_000_000:
        return GREEN
    elif price < 50_000_000:
        return YELLOW
    elif price < 100_000_000:
        return MAGENTA
    else:
        return RED


def ask_number(prompt, type_=float):
    # frågar tills man skriver ett giltigt tal. "52 000 000,5" fungerar också
    while True:
        try:
            number = type_(input(prompt).replace(",", ".").replace(" ", ""))
            if number < 0:
                raise ValueError
            return number
        except ValueError:
            print(f"{RED}Ogiltigt värde, försök igen.{RESET}")


def ask_name(prompt):
    # namnet får inte vara tomt
    while True:
        name = input(prompt).strip()
        if name:
            return name
        print(f"{RED}Namnet får inte vara tomt.{RESET}")


def list_products(products):
    name_length = 24
    desc_length = 40
    line = "-" * 103

    print(f"{BOLD}{CYAN}{'#':>3}  {'NAMN':<{name_length}}  {'BESKRIVNING':<{desc_length}}  {'PRIS':>17}  {'TILLVERKADE':>11}{RESET}")
    print(line)

    if not products:
        print(f"{GRAY}Inga produkter.{RESET}")

    for idx, product in enumerate(products, start=1):
        name = u1.truncate(product['name'], name_length)
        desc = u1.truncate(product['desc'], desc_length)
        price = u1.format_currency(product['price'])
        produced = product['produced']

        print(f"{GRAY}{idx:>2}){RESET}  {BOLD}{name:<{name_length}}{RESET}  {desc:<{desc_length}}  "
              f"{price_color(product['price'])}{price:>17}{RESET}  {produced:>11}")

    print(line)


def view_product(product):
    clear_screen()

    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")
    print(f"{BOLD}{CYAN}  {product['name']}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")

    print(f"{GRAY}{'ID:':<14}{RESET}{product['id']}")
    print(f"{GRAY}{'Namn:':<14}{RESET}{BOLD}{product['name']}{RESET}")
    print(f"{GRAY}{'Beskrivning:':<14}{RESET}{product['desc']}")
    print(f"{GRAY}{'Pris:':<14}{RESET}{price_color(product['price'])}{u1.format_currency(product['price'])}{RESET}")
    print(f"{GRAY}{'Tillverkade:':<14}{RESET}{product['produced']} st")

    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")


def print_saved(message):
    # save_products returnerar ett meddelande, grönt om det gick bra och rött annars
    if message.startswith("Kunde inte"):
        print(f"{RED}{message}{RESET}")
    else:
        print(f"{GREEN}{message}{RESET}")


def add_product(products):
    print("Ny produkt:")

    id = max((product['id'] for product in products), default=-1) + 1

    name = ask_name("Namn: ")
    desc = input("Beskrivning: ")
    price = ask_number("Pris: ", float)
    produced = ask_number("Tillverkade: ", int)

    products.append(
        {
            "id": id,
            "name": name,
            "desc": desc,
            "price": price,
            "produced": produced
        }
    )

    print_saved(u1.save_products(products))
    pause()


def remove_product(products):
    idx = ask_number("Vilken produkt vill du ta bort: ", int)

    if 0 < idx <= len(products):
        removed_product = products.pop(idx - 1)

        print(f"{GREEN}Tog bort: {removed_product['name']}{RESET}")
        print(f"Produkt-id: {removed_product['id']}")
        print_saved(u1.save_products(products))

    else:
        print(f"{RED}Produkten finns inte.{RESET}")

    pause()


def edit_product(products):
    idx = ask_number("Vilken produkt vill du ändra: ", int)

    if not 0 < idx <= len(products):
        print(f"{RED}Produkten finns inte.{RESET}")
        pause()
        return

    product = products[idx - 1]

    print()
    print("Nuvarande produkt:")
    print(f"Namn:        {product['name']}")
    print(f"Beskrivning: {product['desc']}")
    print(f"Pris:        {u1.format_currency(product['price'])}")
    print(f"Tillverkade: {product['produced']}")
    print()

    option = input(
        "Vad vill du ändra?\nN = namn | D = beskrivning | P = pris | T = tillverkade | E = ändra allt | Q = avbryt: ").upper()

    if option == "N":
        product['name'] = ask_name("Nytt namn: ")

    elif option == "D":
        product['desc'] = input("Ny beskrivning: ")

    elif option == "P":
        product['price'] = ask_number("Nytt pris: ", float)

    elif option == "T":
        product['produced'] = ask_number("Nytt antal tillverkade: ", int)

    elif option == "E":
        product['name'] = ask_name("Nytt namn: ")
        product['desc'] = input("Ny beskrivning: ")
        product['price'] = ask_number("Nytt pris: ", float)
        product['produced'] = ask_number("Nytt antal tillverkade: ", int)

    elif option == "Q":
        return

    else:
        print(f"{RED}Felaktigt val.{RESET}")
        pause()
        return

    print()
    print_saved(u1.save_products(products))
    pause()


def main():
    os.system("")       # slår på ANSI-färger i den vanliga Windows-terminalen

    products = u1.products

    while True:
        clear_screen()
        list_products(products)

        option = input("Vad vill du göra?\n# = visa produkt | L = lägg till | T = ta bort | E = ändra | Q = avsluta: ").strip().upper()

        if option.isdigit():
            idx = int(option)

            if 0 < idx <= len(products):
                view_product(products[idx - 1])
                print()
                pause()
            else:
                print(f"{RED}Produkten finns inte.{RESET}")
                pause()

        elif option == "Q":
            break

        elif option == "L":
            add_product(products)

        elif option == "T":
            remove_product(products)

        elif option == "E":
            edit_product(products)

        else:
            print(f"{RED}Felaktigt val.{RESET}")
            pause()


if __name__ == "__main__":
    main()
