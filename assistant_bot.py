from collections import UserDict
from datetime import datetime, timedelta
from functools import wraps


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits."
            )
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(
                value, "%d.%m.%Y"
            ).date()
        except ValueError:
            raise ValueError(
                "Invalid date format. Use DD.MM.YYYY"
            )

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def __str__(self):
        phones = "; ".join(
            phone.value for phone in self.phones
        )

        if self.birthday:
            return (
                f"Contact name: {self.name.value}, "
                f"phones: {phones}, "
                f"birthday: {self.birthday}"
            )

        return (
            f"Contact name: {self.name.value}, "
            f"phones: {phones}"
        )

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                self.phones.remove(p)
                return

        raise ValueError("Phone number not found.")

    def edit_phone(self, old_phone, new_phone):
        for i, phone in enumerate(self.phones):
            if phone.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return

        raise ValueError("Old phone number not found.")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p

        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)


class AddressBook(UserDict):

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError("Contact not found.")

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        end_date = today + timedelta(days=7)

        result = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday = record.birthday.value

            try:
                birthday_this_year = birthday.replace(
                    year=today.year
                )
            except ValueError:
                # Для 29 лютого
                birthday_this_year = birthday.replace(
                    year=today.year,
                    day=28
                )

            if birthday_this_year < today:
                try:
                    birthday_this_year = birthday.replace(
                        year=today.year + 1
                    )
                except ValueError:
                    birthday_this_year = birthday.replace(
                        year=today.year + 1,
                        day=28
                    )

            if today <= birthday_this_year <= end_date:
                congratulation_date = birthday_this_year

                # Якщо день народження припадає на суботу
                if congratulation_date.weekday() == 5:
                    congratulation_date += timedelta(days=2)

                # Якщо день народження припадає на неділю
                elif congratulation_date.weekday() == 6:
                    congratulation_date += timedelta(days=1)

                result.append({
                    "name": record.name.value,
                    "congratulation_date": (
                        congratulation_date.strftime("%d.%m.%Y")
                    )
                })

        return result


def input_error(func):
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)

        except KeyError:
            return "Contact not found."

        except ValueError as error:
            return str(error)

        except IndexError:
            return "Please provide all required arguments."

    return inner


@input_error
def add_contact(args, book):
    name, phone, *_ = args

    record = book.find(name)

    message = "Contact updated."

    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."

    if phone:
        record.add_phone(phone)

    return message


@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args

    record = book.find(name)

    if record is None:
        raise KeyError

    record.edit_phone(old_phone, new_phone)

    return "Contact updated."


@input_error
def delete_contact(args, book):
    name = args[0]

    book.delete(name)

    return "Contact deleted."


@input_error
def show_phone(args, book):
    name = args[0]

    record = book.find(name)

    if record is None:
        raise KeyError

    if not record.phones:
        return "This contact has no phone numbers."

    phones = "; ".join(
        phone.value for phone in record.phones
    )

    return f"{name}: {phones}"


@input_error
def show_all(book):
    if not book.data:
        return "Address book is empty."

    return "\n".join(
        str(record) for record in book.data.values()
    )


@input_error
def add_birthday(args, book):
    name, birthday = args

    record = book.find(name)

    if record is None:
        raise KeyError

    record.add_birthday(birthday)

    return "Birthday added."


@input_error
def show_birthday(args, book):
    name = args[0]

    record = book.find(name)

    if record is None:
        raise KeyError

    if record.birthday is None:
        return "Birthday is not set."

    return f"{name}'s birthday: {record.birthday}"


@input_error
def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()

    if not upcoming:
        return "No birthdays in the next week."

    result = []

    for birthday in upcoming:
        result.append(
            f"{birthday['name']}: "
            f"{birthday['congratulation_date']}"
        )

    return "\n".join(result)


def parse_input(user_input):
    parts = user_input.strip().split()

    if not parts:
        return "", []

    command = parts[0].lower()
    args = parts[1:]

    return command, args


def main():
    book = AddressBook()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "delete":
            print(delete_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()