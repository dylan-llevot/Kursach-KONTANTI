import os
import sys
from pathlib import Path
from random import choice, randint


FOLDER = Path(__file__).resolve().parent
MAX_INITIAL_CONTACTS = 30
AUTHOR = "Маляренко Валерія Денисівна"
ALPHABET = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
ALPHABET_CODES = {letter: index + 1 for index, letter in enumerate(ALPHABET)}


class Contact:
    def __init__(self, number, name, operator, prefix, middle=None, end=None):
        self._number = number
        if middle is None:
            middle = f"{randint(0, 999):03d}"
        if end is None:
            end = ""
            for _ in range(4):
                end += str(randint(0, 9))
        self._change(name, operator, prefix, middle, end)

    @classmethod
    def random(cls, number, names, operators):
        operator, prefix = choice(operators)
        return cls(number, choice(names), operator, prefix)

    @property
    def number(self):
        return self._number

    @property
    def name(self):
        return self._name

    @property
    def operator(self):
        return self._operator

    @property
    def middle(self):
        return self._middle

    @property
    def end(self):
        return self._end

    @property
    def phone(self):
        return self._prefix + self._middle + self._end

    @property
    def digit_sum(self):
        total = 0
        for digit in self.phone:
            total += int(digit)
        return total

    @staticmethod
    def valid_digits(value, length):
        return len(value) == length and value.isascii() and value.isdigit()

    def _change(self, name, operator, prefix, middle, end):
        if len(name.split()) != 3:
            raise ValueError("Введіть прізвище, ім’я та по батькові.")
        if not (self.valid_digits(prefix, 3) and self.valid_digits(middle, 3)
                and self.valid_digits(end, 4)):
            raise ValueError("Невірний формат номера.")
        self._name = " ".join(name.split())
        self._operator = operator
        self._prefix = prefix
        self._middle = middle
        self._end = end

    def show(self):
        name = self.name if len(self.name) <= 32 else self.name[:31] + "…"
        operator = self.operator if len(self.operator) <= 12 else self.operator[:11] + "…"
        print(f"│ {self.number:>4} │ {name:<32} │ {operator:<12} │ "
              f"{self.phone:<10} │ {self.digit_sum:>4} │")

    def show_details(self):
        print(f"Запис №{self.number}")
        print(f"ПІБ          {self.name}")
        print(f"Оператор     {self.operator}")
        print(f"Телефон      {self.phone}")
        print(f"Сума цифр    {self.digit_sum}")


class Node:
    def __init__(self, contact):
        self.contact = contact
        self.next = None
        self.previous = None
        self.next_by_name = None


class ContactList:
    def __init__(self):
        self._first = None
        self._last = None
        self._first_by_name = None
        self._count = 0
        self._next_number = 1

    @property
    def count(self):
        return self._count

    @property
    def digit_sum(self):
        total = 0
        current = self._first
        while current is not None:
            total += current.contact.digit_sum
            current = current.next
        return total

    @staticmethod
    def name_key(contact):
        letters = tuple(ALPHABET_CODES.get(letter, ord(letter) + 100)
                        if letter != " " else 0
                        for letter in contact.name.casefold())
        return letters, contact.number

    def _add_by_name(self, node):
        key = self.name_key(node.contact)
        previous = None
        current = self._first_by_name
        while current is not None and self.name_key(current.contact) < key:
            previous = current
            current = current.next_by_name
        node.next_by_name = current
        if previous is None:
            self._first_by_name = node
        else:
            previous.next_by_name = node

    def _remove_by_name(self, node):
        if self._first_by_name is node:
            self._first_by_name = node.next_by_name
        else:
            previous = self._first_by_name
            while previous.next_by_name is not node:
                previous = previous.next_by_name
            previous.next_by_name = node.next_by_name
        node.next_by_name = None

    def add(self, name, operator, prefix, middle=None, end=None):
        self._append(Contact(self._next_number, name, operator, prefix, middle, end))

    def add_random(self, names, operators):
        used_names = set()
        current = self._first
        while current is not None:
            used_names.add(current.contact.name.casefold())
            current = current.next

        available = []
        for name in names:
            if name.casefold() not in used_names:
                available.append(name)
        if not available:
            return False
        self._append(Contact.random(self._next_number, available, operators))
        return True

    def _append(self, contact):
        node = Node(contact)
        node.previous = self._last
        if self._last is None:
            self._first = node
        else:
            self._last.next = node
        self._last = node
        self._add_by_name(node)
        self._count += 1
        self._next_number += 1

    def _find(self, number):
        current = self._first
        while current is not None:
            if current.contact.number == number:
                return current
            current = current.next
        raise KeyError(number)

    def __getitem__(self, number):
        return self._find(number).contact

    def remove(self, number):
        node = self._find(number)
        self._remove_by_name(node)
        if node.previous is None:
            self._first = node.next
        else:
            node.previous.next = node.next
        if node.next is None:
            self._last = node.previous
        else:
            node.next.previous = node.previous
        self._count -= 1

    def change(self, number, name, operator, prefix, middle, end):
        node = self._find(number)
        node.contact._change(name, operator, prefix, middle, end)
        self._remove_by_name(node)
        self._add_by_name(node)

    def show(self, operator=None, surname="", order="normal"):
        current = self._first
        if order == "reverse":
            current = self._last
        elif order == "alphabet":
            current = self._first_by_name

        found = False
        surname = surname.casefold()
        widths = (4, 32, 12, 10, 4)
        lines = ["─" * (width + 2) for width in widths]
        while current is not None:
            contact = current.contact
            if (operator is None or contact.operator == operator) and (
                    surname in contact.name.split()[0].casefold()):
                if not found:
                    print("┌" + "┬".join(lines) + "┐")
                    print(f"│ {'№':>4} │ {'ПІБ':<32} │ {'Оператор':<12} │ "
                          f"{'Телефон':<10} │ {'Сума':>4} │")
                    print("├" + "┼".join(lines) + "┤")
                contact.show()
                found = True
            if order == "reverse":
                current = current.previous
            elif order == "alphabet":
                current = current.next_by_name
            else:
                current = current.next
        if found:
            print("└" + "┴".join(lines) + "┘")
        else:
            print("Контактів немає.")



def load_data():
    names = []
    seen_names = set()
    with open(FOLDER / "names.txt", encoding="utf-8-sig") as file:
        for line in file:
            name = " ".join(line.split())
            if name:
                if len(name.split()) != 3:
                    raise ValueError(f"У names.txt очікується повне ПІБ: {name}")
                if name.casefold() not in seen_names:
                    names.append(name)
                    seen_names.add(name.casefold())

    operators = []
    with open(FOLDER / "operators.txt", encoding="utf-8-sig") as file:
        for line in file:
            if not line.strip():
                continue
            name, _, prefix = line.partition(";")
            name = name.strip()
            prefix = prefix.strip()
            if not name or not Contact.valid_digits(prefix, 3):
                raise ValueError("У файлі operators.txt потрібен формат Оператор;000.")
            operators.append((name, prefix))

    if not names or not operators:
        raise ValueError("У файлах мають бути імена й оператори.")
    return names, operators


MAIN_MENU = (
    ("1", "Переглянути список"),
    ("2", "Знайти за номером запису"),
    ("3", "Фільтр за оператором"),
    ("4", "Переглянути у зворотному порядку"),
    ("5", "Переглянути за алфавітом"),
    ("6", "Знайти за прізвищем"),
    ("7", "Додати випадковий контакт"),
    ("8", "Додати контакт вручну"),
    ("9", "Редагувати контакт"),
    ("10", "Видалити контакт"),
    ("11", "Статистика"),
    ("12", "Про автора"),
    ("0", "Вийти"),
)


def interactive_console():
    return os.name == "nt" and sys.stdin.isatty() and sys.stdout.isatty()


def screen(title):
    if interactive_console():
        sys.stdout.flush()
        os.system("cls")
    print("═" * 54)
    print("  КОНТАКТИ  │  Телефонний довідник")
    print("═" * 54)
    print(f"  {title}\n")


def choose_menu(title, options, selected=0):
    if not interactive_console():
        screen(title)
        for code, label in options:
            print(f"  {code:>2}. {label}")
        while True:
            value = input("Виберіть пункт: ").strip()
            for index, (code, _) in enumerate(options):
                if value == code:
                    return index
            print("Такого пункту немає.")

    from msvcrt import getwch

    while True:
        screen(title)
        for index, (_, label) in enumerate(options):
            pointer = "▶" if index == selected else " "
            print(f"  {pointer}  {label}")
        print("\n  ↑ ↓  Вибір    Enter  Підтвердити    Esc  Назад / вихід", flush=True)

        while True:
            key = getwch()
            if key in ("\x00", "\xe0"):
                arrow = getwch()
                if arrow == "H":
                    selected = (selected - 1) % len(options)
                    break
                if arrow == "P":
                    selected = (selected + 1) % len(options)
                    break
            elif key == "\r":
                return selected
            elif key == "\x1b":
                return len(options) - 1
            elif key == "\x03":
                raise KeyboardInterrupt


def choose_operator(operators, back="Назад"):
    options = [(str(index), f"{operator} ({prefix})")
               for index, (operator, prefix) in enumerate(operators, 1)]
    options.append(("0", back))
    selected = choose_menu("Вибір оператора", options)
    if selected == len(operators):
        return None
    return operators[selected]


def read_number(prompt="Порядковий номер контакту: "):
    try:
        return int(input(prompt))
    except ValueError:
        raise ValueError("Введіть ціле число.") from None



def add_manual(contacts, operators):
    selected = choose_operator(operators)
    if selected is None:
        return
    screen("Новий контакт")
    operator, prefix = selected
    name = input("ПІБ (спочатку прізвище): ").strip()
    middle = input("Наступні 3 цифри (Enter — випадкові): ").strip()
    end = input("Останні 4 цифри (Enter — випадові): ").strip()
    contacts.add(name, operator, prefix, middle or None, end or None)
    print("Контакт додано.")


def edit_contact(contacts, operators, number):
    contact = contacts[number]
    selected = choose_operator(operators, "Залишити поточного оператора")
    if selected is None:
        selected = (contact.operator, contact.phone[:3])
    screen("Редагування контакту")
    contact.show_details()
    name = input("Нове ПІБ (Enter — залишити): ").strip() or contact.name
    operator, prefix = selected
    middle = input("Нові 3 цифри після коду (Enter — залишити): ").strip()
    end = input("Нові останні 4 цифри (Enter — залишити): ").strip()
    contacts.change(number, name, operator, prefix,
                    middle or contact.middle, end or contact.end)
    print("Контакт змінено.")
    contact.show_details()


def main():
    names, operators = load_data()
    contacts = ContactList()
    screen("Початок роботи")
    max_amount = min(MAX_INITIAL_CONTACTS, len(names))
    while True:
        try:
            amount = read_number(f"Скільки створити контактів (0–{max_amount})? ")
            if 0 <= amount <= max_amount:
                break
        except ValueError:
            pass
        print(f"Введіть число від 0 до {max_amount}.")

    for _ in range(amount):
        contacts.add_random(names, operators)

    selected = 0
    while True:
        selected = choose_menu(f"Головне меню  •  Записів: {contacts.count}", MAIN_MENU, selected)
        action, title = MAIN_MENU[selected]
        screen(title)
        if action == "0":
            print("До побачення!")
            break

        try:
            if action == "1":
                contacts.show()
            elif action == "2":
                contacts[read_number()].show_details()
            elif action == "3":
                operator = choose_operator(operators)
                if operator is None:
                    continue
                screen(f"Оператор: {operator[0]}")
                contacts.show(operator=operator[0])
            elif action == "4":
                contacts.show(order="reverse")
            elif action == "5":
                contacts.show(order="alphabet")
            elif action == "6":
                surname = input("Прізвище або його частна: ").strip()
                if surname:
                    contacts.show(surname=surname)
                else:
                    print("Введіть хоча б одну літеру.")
            elif action == "7":
                if contacts.add_random(names, operators):
                    print("Контакт додано.")
                else:
                    print("У списку імен більше немає контактів для додавання.")
            elif action == "8":
                add_manual(contacts, operators)
            elif action == "9":
                edit_contact(contacts, operators, read_number())
            elif action == "10":
                number = read_number()
                contact = contacts[number]
                answer = choose_menu(f"Видалити №{number}  •  {contact.name}?", (
                    ("1", "Видалити"),
                    ("0", "Скасувати"),
                ), selected=1)
                screen(title)
                if answer == 0:
                    contacts.remove(number)
                    print("Контакт видалено.")
                else:
                    print("Видалення скасовано.")
            elif action == "11":
                print(f"Кількість контактів: {contacts.count}")
                print(f"Загальна сума цифр: {contacts.digit_sum}")
            elif action == "12":
                print(f"Автор програми: {AUTHOR}")
        except KeyError:
            print("Контакт із таким номером не знайдено.")
        except ValueError as error:
            print(error)

        if interactive_console():
            input("\nНатисніть Enter, щоб повернутися до меню…")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"Помилка: {error}")
    except (EOFError, KeyboardInterrupt):
        print("\nПрограму завершено.")
