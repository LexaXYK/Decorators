import csv
import re
from collections import defaultdict
from datetime import datetime


def logger(path):
    def __logger(old_function):
        def new_function(*args, **kwargs):
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            result = old_function(*args, **kwargs)

            log_message = (
                f"[{timestamp}] Function: {old_function.__name__}\n"
                f"Arguments: args={args}, kwargs={kwargs}\n"
                f"Result: {result}\n"
                f"{'-' * 40}\n"
            )

            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(log_message)

            return result

        return new_function

    return __logger


@logger('phonebook.log')
def read_phonebook(file_path):
    with open(file_path, encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)
    return contacts_list


@logger('phonebook.log')
def write_phonebook(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerows(data)


@logger('phonebook.log')
def process_phonebook(contacts_list):
    for contact in contacts_list[1:]:
        full_name = " ".join(contact[:3]).split()
        contact[0] = full_name[0] if len(full_name) > 0 else ""
        contact[1] = full_name[1] if len(full_name) > 1 else ""
        contact[2] = full_name[2] if len(full_name) > 2 else ""

    phone_pattern = re.compile(
        r"(\+7|8)?\s*\(?(\d{3})\)?[-\s]*(\d{3})[-\s]*(\d{2})[-\s]*(\d{2})(\s*\(?(доб\.?)\s*(\d+)\)?)?")

    def format_phone(phone):
        match = phone_pattern.match(phone)
        if not match:
            return phone
        country_code, area_code, part1, part2, part3, ext, ext_word, ext_num = match.groups()
        formatted_phone = f"+7({area_code}){part1}-{part2}-{part3}"
        if ext:
            formatted_phone += f" доб.{ext_num}"
        return formatted_phone

    for contact in contacts_list[1:]:
        contact[5] = format_phone(contact[5])

    contacts_dict = defaultdict(list)

    for contact in contacts_list[1:]:
        key = (contact[0], contact[1])
        contacts_dict[key].append(contact)

    merged_contacts = []
    for entries in contacts_dict.values():
        merged_entry = [""] * len(contacts_list[0])
        for entry in entries:
            for i, value in enumerate(entry):
                if value and not merged_entry[i]:
                    merged_entry[i] = value
        merged_contacts.append(merged_entry)

    merged_contacts.insert(0, contacts_list[0])
    return merged_contacts


if __name__ == "__main__":
    contacts_list = read_phonebook("phonebook_raw.csv")

    processed_contacts = process_phonebook(contacts_list)

    write_phonebook("phonebook.csv", processed_contacts)