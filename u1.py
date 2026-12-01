'''
main.PY: en lager hanterare för en bilhandlare

__author__  = "isak gellerstam"
__version__ = "1.0.0"
__email__   = "lillebrorisakpeter.gellerstam@elev.ga.ntig.se"
'''

import csv
import subprocess
import locale
import curses


# Färger ANSI-koder
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
GRAY = "\033[90m"


def clear_screen():
    subprocess.run('cls', shell=True)


def format_currency(value):
    return locale.currency(value, grouping=True)

def truncate(text,length):
    if len(text) > length:
        return text[:length-3] + "..."
    else:
        return text


def ask_number(prompt, type_=float):
    while True:
        try:
            return type_(input(prompt))
        except ValueError:
            print(f"{RED}Ogiltigt värde, försök igen.{RESET}")


def quantity_color(quantity):
    if quantity == 0:
        return RED
    elif quantity < 10:
        return YELLOW
    else:
        return GREEN


def list_products(products):

    name_length = 20
    desc_length = 40

    print(f"{BOLD}{CYAN}{'#':>3} {'NAMN':<{name_length}}  {'BESKRIVNING':<{desc_length}} {'PRIS':>15}  {'ANTAL':<5}{RESET}")
    print("-" * 90)

    if not products:
        print(f"{GRAY}Inga produkter.{RESET}")

    for idx, product in enumerate(products, start=1):
        name = truncate(product['name'], name_length)
        desc = truncate(product['desc'], desc_length)
        price = format_currency(product['price'])
        quantity = product['quantity']

        print(f"{GRAY}{idx:>2}){RESET} {BOLD}{name:<{name_length}}{RESET}  {desc:<{desc_length}} {BLUE}{price:>15}{RESET}  {quantity_color(quantity)}{quantity:<5}{RESET}")


def view_product(idx, products):
    clear_screen()

    product = products[idx]

    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")
    print(f"{BOLD}{CYAN}  {product['name']}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")

    print(f"{GRAY}{'ID:':<14}{RESET}{product['id']}")
    print(f"{GRAY}{'Namn:':<14}{RESET}{BOLD}{product['name']}{RESET}")
    print(f"{GRAY}{'Beskrivning:':<14}{RESET}{product['desc']}")
    print(f"{GRAY}{'Pris:':<14}{RESET}{BLUE}{format_currency(product['price'])}{RESET}")
    print(f"{GRAY}{'Antal:':<14}{RESET}{quantity_color(product['quantity'])}{product['quantity']} st{RESET}")

    print(f"{BOLD}{CYAN}{'=' * 50}{RESET}")


def load_data(filename):
    products = []

    try:
        with open(filename, 'r', encoding="UTF-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    id = int(row['id'])
                    name = row['name']
                    desc = row['desc']
                    price = float(row['price'])
                    quantity = int(row['quantity'])
                except (ValueError, KeyError, TypeError):
                    print(f"{YELLOW}Hoppar över felaktig rad: {row}{RESET}")
                    continue

                products.append(
                    {
                        "id": id,
                        "name": name,
                        "desc": desc,
                        "price": price,
                        "quantity": quantity
                    }
                )

    except FileNotFoundError:
        print(f"{YELLOW}Filen {filename} hittades inte, startar med tom lista.{RESET}")
    except (OSError, csv.Error, UnicodeDecodeError) as error:
        print(f"{RED}Kunde inte läsa {filename}: {error}{RESET}")

    return products


def add_product():
    print("Ny Produkt:")

    id = max((product['id'] for product in products), default=-1) + 1

    name = input("Namn: ")
    desc = input("Beskrivning: ")
    price = ask_number("Pris: ", float)
    quantity = ask_number("Antal: ", int)

    products.append(
        {
            "id": id,
            "name": name,
            "desc": desc,
            "price": price,
            "quantity": quantity
        }
    )

    save_products(products)
    print(f"{GREEN}Produkten har lagts till.{RESET}")
    input("Tryck Enter för att fortsätta...")


def save_products(products):
    csv_file_path = "inventory.CSV"

    try:
        with open(csv_file_path, mode='w', newline='', encoding="UTF-8") as file:
            writer = csv.DictWriter(file, fieldnames=["id", "name", "desc", "price", "quantity"])
            writer.writeheader()
            writer.writerows(products)
        return "Ändringarna har sparats."
    except OSError as error:
        return f"Kunde inte spara filen: {error}"



def remove_product():
    idx = ask_number("Vilken produkt vill du ta bort: ", int)

    if 0 < idx <= len(products):
        removed_product = products.pop(idx - 1)
        save_products(products)

        print(f"{GREEN}Tog bort: {removed_product['name']}{RESET}")
        print(f"Produkt-id: {removed_product['id']}")

        input("Tryck Enter för att fortsätta...")

    else:
        print(f"{RED}Produkten finns inte.{RESET}")
        input("Tryck Enter för att fortsätta...")


def edit_product():
    idx = ask_number("Vilken produkt vill du ändra: ", int)

    if 0 < idx <= len(products):

        product = products[idx - 1]

        print()
        print("Nuvarande produkt:")
        print(f"name: {product['name']}")
        print(f"desc: {product['desc']}")
        print(f"price: {product['price']}")
        print(f"quantity: {product['quantity']}")
        print()

        option = input(
            "Vad vill du ändra?\nN = namn | D = desc | P = pris | M = mängd | E = ändra allt | Q = avsluta: ").upper()

        if option == "N":
            product['name'] = input("Nytt namn: ")

        elif option == "D":
            product['desc'] = input("Ny beskrivning: ")

        elif option == "P":
            product['price'] = ask_number("Nytt pris: ", float)

        elif option == "M":
            product['quantity'] = ask_number("Nytt antal: ", int)

        elif option == "E":
            product['name'] = input("Nytt namn: ")
            product['desc'] = input("Ny beskrivning: ")
            product['price'] = ask_number("Nytt pris: ", float)
            product['quantity'] = ask_number("Nytt antal: ", int)

        elif option == "Q":
            return

        else:
            print(f"{RED}Felaktigt val.{RESET}")
            input("Tryck Enter för att fortsätta...")
            return

        print()
        save_products(products)
        print(f"{GREEN}Produkten har ändrats.{RESET}")
        input("Tryck Enter för att fortsätta...")

    else:
        print(f"{RED}Produkten finns inte.{RESET}")
        input("Tryck Enter för att fortsätta...")



locale.setlocale(locale.LC_ALL, 'sv_SE.UTF-8')


products = load_data('inventory.csv')
if not products:
    input("Tryck Enter för att starta...")


# while True:

#     clear_screen()

#     list_products(products)

#     print("-" * 100)

#     option = input("Vad vill du göra?\n# = visa produkt | L = lägg till | T = ta bort | E = ändra | Q = avsluta: ").upper()


#     if option.isdigit():

#         idx = int(option)

#         if 0 < idx <= len(products):
#             view_product(idx - 1, products)

#             input("\nTryck Enter för att fortsätta...")

#         else:
#             print(f"{RED}Produkten finns inte.{RESET}")

#             input("Tryck Enter för att fortsätta...")

#     else:
#         if option == "Q":
#             exit()

#         elif option == "T":
#             clear_screen()

#             list_products(products)

#             print("-" * 100)

#             remove_product()

#         elif option == "E":
#             clear_screen()

#             list_products(products)

#             print("-" * 100)

#             edit_product()

#         elif option == "L":
#             clear_screen()

#             list_products(products)

#             print("-" * 100)

#             add_product()

#         else:
#             print(f"{RED}Felaktigt val.{RESET}")

#             input("Tryck Enter för att fortsätta...")


