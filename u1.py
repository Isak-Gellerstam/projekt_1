'''
main.PY: en lager hanterare för en bilhandlare

__author__  = "isak gellerstam"
__version__ = "1.0.0"
__email__   = "lillebrorisakpeter.gellerstam@elev.ga.ntig.se"
'''

import csv
import locale


FILENAME = "inventory.csv"


def format_currency(value):
    try:
        return locale.currency(value, grouping=True)
    except ValueError:
        # om svenska inställningar saknas på datorn
        return f"{value:,.2f} kr".replace(",", " ").replace(".", ",")


def truncate(text, length):
    if len(text) > length:
        return text[:length-1] + "…"
    else:
        return text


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
                    produced = int(row['produced'])
                except (ValueError, KeyError, TypeError):
                    continue    # hoppa över felaktiga rader

                products.append(
                    {
                        "id": id,
                        "name": name,
                        "desc": desc,
                        "price": price,
                        "produced": produced
                    }
                )

    except (OSError, csv.Error, UnicodeDecodeError):
        pass    # filen saknas eller går inte att läsa -> börja med tom lista

    return products


def save_products(products):
    # returnerar ett meddelande i stället för att skriva ut det
    try:
        with open(FILENAME, mode='w', newline='', encoding="UTF-8") as file:
            writer = csv.DictWriter(file, fieldnames=["id", "name", "desc", "price", "produced"])
            writer.writeheader()
            writer.writerows(products)
        return "Ändringarna har sparats."
    except OSError as error:
        return f"Kunde inte spara filen: {error}"


try:
    locale.setlocale(locale.LC_ALL, 'sv_SE.UTF-8')
except locale.Error:
    locale.setlocale(locale.LC_ALL, '')

products = load_data(FILENAME)