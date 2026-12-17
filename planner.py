import json
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from tempfile import NamedTemporaryFile

file = Path(__file__).with_name("meals.json")
slots = ["Breakfast", "Lunch", "Dinner"]


def check(data):
    book = data["recipes"]
    plan = data["plan"]

    for name, x in book.items():
        if not name.strip() or not isinstance(x["steps"], str):
            return False

        items = x["items"]

        if not isinstance(items, list) or not items:
            return False

        for item in items:
            if not isinstance(item, list):
                return False

            food, n, unit = item

            if not food.strip() or not unit.strip():
                return False

            if "e" in n.lower() or Fraction(n) <= 0:
                return False

    for day, meals in plan.items():
        if date.fromisoformat(day).isoformat() != day:
            return False

        for slot, name in meals.items():
            if slot not in slots or name not in book:
                return False

    return True


def load():
    if not file.exists():
        return {"recipes": {}, "plan": {}}

    with file.open(encoding="utf-8") as f:
        data = json.load(f)

    try:
        if check(data):
            return data
    except (KeyError, TypeError, AttributeError, ValueError, ArithmeticError):
        pass

    raise ValueError("Invalid recipe or meal data. Check meals.json.")


def save(data):
    f = NamedTemporaryFile("w", dir=file.parent, encoding="utf-8", delete=False)
    temp = Path(f.name)

    try:
        with f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        temp.replace(file)
    finally:
        temp.unlink(missing_ok=True)


def ask(msg):
    while True:
        x = " ".join(input(msg).split())

        if x:
            return x

        print("Enter a value.")


def qty():
    while True:
        try:
            x = input("Amount (e.g. 2, 0.5 or 1/3): ").strip()

            if len(x) > 100 or "e" in x.lower():
                print("Use up to 100 characters without exponents.")
                continue

            n = Fraction(x)

            if n > 0:
                return str(n)

        except (ValueError, ZeroDivisionError):
            pass

        print("Enter a positive number or fraction.")


def pick(items):
    for i, x in enumerate(items, 1):
        print(f"{i}. {x}")

    while True:
        try:
            n = int(input("Choose a number (0 to cancel): "))

            if n == 0:
                return None

            if 1 <= n <= len(items):
                return items[n - 1]

        except ValueError:
            pass

        print("Choose a number from the list.")


def add(book):
    name = ask("Recipe name: ")

    for x in book:
        if x.casefold() == name.casefold():
            print("That recipe already exists.")
            return

    items = []

    while True:
        food = ask("Ingredient: ").lower()
        n = qty()
        unit = ask("Unit (e.g. g, cup or piece): ").lower()

        items.append([food, n, unit])

        ch = input("Add another ingredient? (y/n): ").strip().lower()

        if ch != "y":
            break

    steps = input("Cooking instructions (optional): ").strip()
    book[name] = {"items": items, "steps": steps}

    return True


def show(book, plan):
    name = pick(sorted(book))

    if not name:
        return

    print(name)

    for food, n, unit in book[name]["items"]:
        print(f"  {food}: {n} {unit}")

    print(book[name]["steps"])

    ch = input("Delete recipe and all its planned meals? (y/n): ").strip().lower()

    if ch == "y":
        del book[name]

        for day in list(plan):
            meals = plan[day]

            for slot in slots:
                if meals.get(slot) == name:
                    del meals[slot]

            if not meals:
                del plan[day]

        return True


def week(start):
    days = []

    for i in range(7):
        day = start + timedelta(days=i)
        days.append(day.isoformat())

    return days


def cal(plan, days):
    print(f"\nWeek of {days[0]} to {days[-1]}")

    for i, day in enumerate(days, 1):
        meals = plan.get(day, {})
        name = date.fromisoformat(day).strftime("%a %d %b")

        print(f"{i}. {name}", end="")

        for slot in slots:
            print(f"  |  {slot}: {meals.get(slot, '-')}", end="")

        print()


def edit(book, plan, days):
    day = pick(days)

    if not day:
        return

    slot = pick(slots)

    if not slot:
        return

    meals = plan.get(day, {})

    if slot in meals:
        print(f"Planned: {meals[slot]}")

        ch = input("Clear this meal? (y/n): ").strip().lower()

        if ch == "y":
            del meals[slot]

            if not meals:
                del plan[day]

            return True

    print("Choose a recipe")
    name = pick(sorted(book))

    if name and name != meals.get(slot):
        meals[slot] = name
        plan[day] = meals
        return True


def calc(book, plan, days):
    total = {}

    for day in days:
        meals = plan.get(day, {})

        for name in meals.values():
            for food, n, unit in book[name]["items"]:
                k = (food, unit)
                total[k] = total.get(k, 0) + Fraction(n)

    return total


def shop(book, plan, days):
    total = calc(book, plan, days)

    print(f"\nShopping list for {days[0]} to {days[-1]}")

    if not total:
        print("No meals planned for this week.")

    for food, unit in sorted(total):
        print(f"{food}: {total[food, unit]} {unit}")


def main():
    data = load()
    book = data["recipes"]
    plan = data["plan"]

    today = date.today()
    start = today - timedelta(days=today.weekday())

    print("Personal Recipe and Meal Planner")

    while True:
        days = week(start)
        cal(plan, days)

        print("\n1. Add recipe    2. View or delete recipe    3. Set or clear meal")
        print("4. Shopping list 5. Previous week            6. Next week    0. Quit")

        ch = input("Choice: ").strip()

        if ch == "0":
            break

        if ch in ("2", "3") and not book:
            print("Add a recipe first.")
            continue

        done = False

        if ch == "1":
            done = add(book)
        elif ch == "2":
            done = show(book, plan)
        elif ch == "3":
            done = edit(book, plan, days)
        elif ch == "4":
            shop(book, plan, days)
        elif ch == "5":
            start -= timedelta(days=7)
        elif ch == "6":
            start += timedelta(days=7)
        else:
            print("Choose a menu option.")

        if done:
            save(data)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye.")
    except (OSError, ValueError) as e:
        raise SystemExit(f"Could not read or save meals.json: {e}")
