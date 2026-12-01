# Student ID - 2423608
#
# Artefact Management System
#
# A menu-driven program for the Local Heritage Community centre.
# Staff can add an artefact, update its condition, view the collection,
# and search by name. Records are stored in a list of dictionaries
# while the program is running. They are not written to a file.

import sys

# The longest piece of text accepted for a name, category, location, or search.
# 60 characters is enough for the examples in the brief, such as
# "handwritten letter from 1940", and it stops an accidental long paste.
MAX_TEXT_LENGTH = 60

# Words the user may type, and the condition that is stored for each one.
# "damage" is the word used in the brief. "damaged" is also accepted because
# that is how a volunteer is likely to describe the same state.
CONDITION_INPUTS = {
    "good": "Good",
    "damage": "Damage",
    "damaged": "Damage",
    "under repair": "Under Repair",
    "repair": "Under Repair",
}

DIVIDER = "=" * 56


def validate_required_text(field_name, raw_value):
    """Check a text field. Return (True, cleaned text) or (False, error).

    Spaces at the ends are removed. An empty value, or a value longer than
    MAX_TEXT_LENGTH, is rejected so a blank or accidental paste is not stored.
    """
    if not isinstance(raw_value, str):
        return False, field_name + " must be text."

    cleaned = raw_value.strip()
    if cleaned == "":
        return False, field_name + " cannot be empty. Please type a value."

    if len(cleaned) > MAX_TEXT_LENGTH:
        message = (
            field_name
            + " is too long ("
            + str(len(cleaned))
            + " characters). Use "
            + str(MAX_TEXT_LENGTH)
            + " characters or fewer."
        )
        return False, message

    return True, cleaned


def validate_condition(raw_value, allow_blank=False):
    """Check a condition. Return (True, stored condition) or (False, error).

    A blank value is allowed only when an artefact is first added. Pressing
    Enter then stores Good, so a new item still has a condition.
    """
    if not isinstance(raw_value, str):
        return False, "Condition must be text."

    # Collapse repeated spaces so "under   repair" is still recognised.
    cleaned = " ".join(raw_value.strip().lower().split())
    if cleaned == "" and allow_blank:
        return True, "Good"

    if cleaned == "":
        return False, "Condition cannot be empty. Enter Good, Damage, or Under Repair."

    if cleaned not in CONDITION_INPUTS:
        return False, "Condition must be Good, Damage, or Under Repair."

    return True, CONDITION_INPUTS[cleaned]


def try_add(collection, next_id, name, category, location, condition):
    """Validate the four fields and, if they pass, append one dictionary.

    Nothing is added if any field fails. next_id increases only after a
    record has been stored, so a rejected attempt does not use up an ID.
    """
    name_ok, name_result = validate_required_text("Artefact name", name)
    if not name_ok:
        return False, name_result, next_id

    category_ok, category_result = validate_required_text("Category", category)
    if not category_ok:
        return False, category_result, next_id

    location_ok, location_result = validate_required_text("Display location", location)
    if not location_ok:
        return False, location_result, next_id

    condition_ok, condition_result = validate_condition(condition, allow_blank=False)
    if not condition_ok:
        return False, condition_result, next_id

    # One dictionary is one artefact. The names of the keys keep each fact
    # separate, so a location cannot be confused with a condition.
    record = {
        "id": next_id,
        "name": name_result,
        "category": category_result,
        "location": location_result,
        "condition": condition_result,
    }
    collection.append(record)
    message = "Artefact " + str(next_id) + " was added."
    return True, message, next_id + 1


def search_by_name(collection, query):
    """Return (True, matches) or (False, error message).

    Matching ignores capital letters and accepts part of a name, so a search
    for "letter" finds "Handwritten letter from 1940".
    """
    query_ok, query_result = validate_required_text("Name to search for", query)
    if not query_ok:
        return False, query_result

    needle = query_result.lower()
    matches = []
    for item in collection:
        if needle in item["name"].lower():
            matches.append(item)
    return True, matches


def find_matches(collection, query):
    """Return artefacts whose name contains query, after query has been checked."""
    found_ok, found_result = search_by_name(collection, query)
    if not found_ok:
        return []
    return found_result


def update_artefact_condition(collection, artefact_id, new_condition):
    """Change the condition of one artefact. Other fields stay the same.

    The new condition is checked before the dictionary is changed. If the
    condition is not allowed, the stored record is left untouched.
    """
    if isinstance(artefact_id, bool) or not isinstance(artefact_id, int):
        return False, "Artefact ID must be a whole number."

    selected = None
    for item in collection:
        if item["id"] == artefact_id:
            selected = item
            break

    if selected is None:
        return False, "No artefact was found with ID " + str(artefact_id) + "."

    condition_ok, condition_result = validate_condition(new_condition, allow_blank=False)
    if not condition_ok:
        return False, condition_result

    selected["condition"] = condition_result
    message = (
        "Condition for artefact "
        + str(artefact_id)
        + " is now "
        + condition_result
        + "."
    )
    return True, message


def format_artefact(item):
    """Build the block of text used by view, search, and update."""
    lines = [
        "-" * 44,
        "ID:         " + str(item["id"]),
        "Name:       " + item["name"],
        "Category:   " + item["category"],
        "Location:   " + item["location"],
        "Condition:  " + item["condition"],
        "-" * 44,
    ]
    return "\n".join(lines)


def count_label(amount, singular):
    """Return '1 artefact' or '2 artefacts' so the screen reads naturally."""
    if amount == 1:
        return "1 " + singular
    return str(amount) + " " + singular + "s"


def parse_menu_choice(raw_value):
    """Return '1' to '5', or '' when the choice is not a menu number."""
    if not isinstance(raw_value, str):
        return ""
    cleaned = raw_value.strip()
    if cleaned in ("1", "2", "3", "4", "5"):
        return cleaned
    return ""


def parse_yes_no(raw_value):
    """Return True, False, or '' if the answer is not yes or no."""
    if not isinstance(raw_value, str):
        return ""
    cleaned = raw_value.strip().lower()
    if cleaned in ("y", "yes"):
        return True
    if cleaned in ("n", "no"):
        return False
    return ""


def read_line(prompt):
    """Read one line. Return None if the user stops the program.

    On a normal keyboard the terminal already shows what was typed.
    If input is redirected, those characters would otherwise be invisible,
    so they are printed to keep a test run readable.
    """
    try:
        value = input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return None

    if not sys.stdin.isatty():
        print(value)
    return value


def prompt_required(field_name):
    """Keep asking for one text field until it is valid, or the user cancels."""
    while True:
        raw_value = read_line("Enter " + field_name.lower() + " (or type cancel): ")
        if raw_value is None or raw_value.strip().lower() == "cancel":
            return None

        value_ok, value_result = validate_required_text(field_name, raw_value)
        if value_ok:
            return value_result
        print(value_result)


def prompt_condition(allow_blank):
    """Keep asking until the condition is one of the three allowed values."""
    print("Condition must be Good, Damage, or Under Repair.")
    if allow_blank:
        hint = "Press Enter to use Good. "
    else:
        hint = ""

    while True:
        raw_value = read_line(hint + "Enter condition (or type cancel): ")
        if raw_value is None or raw_value.strip().lower() == "cancel":
            return None

        condition_ok, condition_result = validate_condition(raw_value, allow_blank)
        if condition_ok:
            return condition_result
        print(condition_result)


def prompt_yes_no(question):
    """Ask a yes or no question. Return True, False, or None if cancelled."""
    while True:
        raw_value = read_line(question + " (yes/no, or cancel): ")
        if raw_value is None or raw_value.strip().lower() == "cancel":
            return None

        answer = parse_yes_no(raw_value)
        if answer == "":
            print("Please answer yes or no.")
            continue
        return answer


def prompt_id_from(matches):
    """Ask for an ID and accept only an ID that was just displayed."""
    allowed = {}
    for item in matches:
        allowed[item["id"]] = item

    while True:
        raw_value = read_line("Enter the ID (or type cancel): ")
        if raw_value is None or raw_value.strip().lower() == "cancel":
            return None

        text = raw_value.strip()
        if not text.isdigit():
            print("Enter the ID as a whole number, for example 2.")
            continue

        artefact_id = int(text)
        if artefact_id not in allowed:
            print("That ID is not in the list above. Use one of the IDs shown.")
            continue
        return allowed[artefact_id]


def hold_for_menu():
    """Wait so the result stays on screen before the menu is shown again."""
    print()
    response = read_line("Press Enter to return to the menu.")
    return response is not None


def show_welcome():
    """Explain what the program does before the first menu."""
    print(DIVIDER)
    print("  Local Heritage Community")
    print("  Artefact Management System")
    print(DIVIDER)
    print("Use this program to record artefacts held by the centre.")
    print("Records stay in memory until you exit. They are not saved to a file.")
    print("Choose an option by typing its number.")
    print()


def show_menu():
    """Print the five options. Option 5 is the only way to finish."""
    print(DIVIDER)
    print("Main menu")
    print(DIVIDER)
    print("1. Add new artefact")
    print("2. Update artefact condition")
    print("3. View all artefacts")
    print("4. Search for an artefact")
    print("5. Exit")
    print("-" * 56)


def run_add(collection, next_id):
    """Ask for the fields of a new artefact and store it if they are valid."""
    print()
    print("Add a new artefact")
    print("Type cancel at any prompt to return without saving.")
    print()

    name = prompt_required("Artefact name")
    if name is None:
        print("Add cancelled. No artefact was saved.")
        return next_id

    category = prompt_required("Category")
    if category is None:
        print("Add cancelled. No artefact was saved.")
        return next_id

    location = prompt_required("Display location")
    if location is None:
        print("Add cancelled. No artefact was saved.")
        return next_id

    condition = prompt_condition(allow_blank=True)
    if condition is None:
        print("Add cancelled. No artefact was saved.")
        return next_id

    added, message, next_id = try_add(collection, next_id, name, category, location, condition)
    print(message)
    if added:
        print()
        print(format_artefact(collection[-1]))
    return next_id


def run_update(collection):
    """Find an artefact by name and change only its condition."""
    print()
    print("Update artefact condition")
    if len(collection) == 0:
        print("There are no artefacts to update yet. Add one from the menu first.")
        return

    print("Type part of the artefact name.")
    query = prompt_required("Artefact name to find")
    if query is None:
        print("Update cancelled. The condition was not changed.")
        return

    matches = find_matches(collection, query)
    if len(matches) == 0:
        print('No artefact matched the name "' + query + '".')
        return

    print("Found " + count_label(len(matches), "artefact") + ":")
    print()
    for item in matches:
        print(format_artefact(item))
        print()

    if len(matches) == 1:
        confirm = prompt_yes_no("Update this artefact?")
        if confirm is None or confirm is False:
            print("Update cancelled. The condition was not changed.")
            return
        selected = matches[0]
    else:
        print("More than one artefact matches. Enter the ID of the one to update.")
        selected = prompt_id_from(matches)
        if selected is None:
            print("Update cancelled. The condition was not changed.")
            return

    print("Current condition: " + selected["condition"])
    new_condition = prompt_condition(allow_blank=False)
    if new_condition is None:
        print("Update cancelled. The condition was not changed.")
        return

    updated, message = update_artefact_condition(collection, selected["id"], new_condition)
    print(message)
    if updated:
        print()
        print(format_artefact(selected))


def run_view(collection):
    """List every artefact. Say so clearly when the list is empty."""
    print()
    print("All artefacts")
    if len(collection) == 0:
        print("The collection is empty. Choose option 1 to add an artefact.")
        return

    print(count_label(len(collection), "artefact") + " on record.")
    print()
    for item in collection:
        print(format_artefact(item))
        print()


def run_search(collection):
    """Ask for a name and print every artefact that matches."""
    print()
    print("Search by artefact name")
    print("You can type the full name or part of it. Capital letters do not matter.")
    query = prompt_required("Name to search for")
    if query is None:
        print("Search cancelled.")
        return

    found_ok, found_result = search_by_name(collection, query)
    if not found_ok:
        print(found_result)
        return

    if len(found_result) == 0:
        print('No artefact matched "' + query + '".')
        return

    print("Found " + count_label(len(found_result), "artefact") + ":")
    print()
    for item in found_result:
        print(format_artefact(item))
        print()


def main():
    """Run the menu until the user chooses Exit or stops the input."""
    # The collection starts empty, in the same way as a new page of the book.
    # Each new artefact is one dictionary appended to this list.
    collection = []
    next_id = 1

    show_welcome()
    while True:
        show_menu()
        raw_choice = read_line("Enter your choice (1-5): ")
        if raw_choice is None:
            print("Closing the program.")
            break

        choice = parse_menu_choice(raw_choice)
        if choice == "":
            print("That is not a menu option. Please enter a number from 1 to 5.")
            print()
            continue

        if choice == "5":
            print()
            print("Records from this session have not been saved to a file.")
            print("Thank you for using the Artefact Management System. Goodbye.")
            break

        if choice == "1":
            next_id = run_add(collection, next_id)
        elif choice == "2":
            run_update(collection)
        elif choice == "3":
            run_view(collection)
        elif choice == "4":
            run_search(collection)

        if not hold_for_menu():
            print("Closing the program.")
            break


if __name__ == "__main__":
    main()
