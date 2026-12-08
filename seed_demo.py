
from datetime import date

from app import create_app, db
from app.models import Household, Resident


app = create_app()

# Fictional names for testing only
first_names = [
    "Juan", "Maria", "Jose", "Ana", "Pedro",
    "Rosa", "Carlos", "Luz", "Miguel", "Elena",
    "Antonio", "Sofia", "Ramon", "Carmen", "Daniel",
    "Angela", "Gabriel", "Teresa", "Rafael", "Grace"
]

last_names = [
    "Santos", "Reyes", "Cruz", "Garcia", "Mendoza",
    "Bautista", "Ramos", "Aquino", "Castro", "Flores",
    "Rivera", "Gonzales", "Torres", "Villanueva",
    "Fernandez", "Lopez", "Diaz", "Morales",
    "Navarro", "Mercado"
]

# Five different family age patterns
age_patterns = [
    [45, 42, 17, 12, 7],
    [68, 64, 35, 10, 3],
    [59, 55, 28, 16, 8],
    [39, 36, 13, 6, 2],
    [72, 67, 40, 11, 5]
]


def birth_date_from_age(age):
    today = date.today()
    return date(today.year - age, today.month, today.day)


with app.app_context():

    # Remove only previously generated demo households.
    # Their residents are removed through the relationship cascade.
    old_demo_households = Household.query.filter(
        Household.household_code.like("DEMO-HH-%")
    ).all()

    for household in old_demo_households:
        db.session.delete(household)

    db.session.commit()

    resident_count = 0

    for household_number in range(1, 21):

        purok_number = ((household_number - 1) % 5) + 1

        surname = last_names[household_number - 1]

        head_first_name = first_names[
            ((household_number - 1) * 5) % len(first_names)
        ]

        head_name = f"{head_first_name} {surname}"

        household = Household(
            household_code=f"DEMO-HH-{household_number:03d}",
            purok=f"Purok {purok_number}",
            address=f"Sample Street, Purok {purok_number}",
            household_head_name=head_name
        )

        db.session.add(household)
        db.session.flush()

        ages = age_patterns[(household_number - 1) % 5]

        relationships = [
            "Head",
            "Spouse",
            "Child",
            "Child",
            "Child"
        ]

        for member_number in range(5):

            first_name = first_names[
                ((household_number - 1) * 5 + member_number)
                % len(first_names)
            ]

            resident = Resident(
                household_id=household.id,
                first_name=first_name,
                middle_name=None,
                last_name=surname,
                sex="Male" if member_number % 2 == 0 else "Female",
                birth_date=birth_date_from_age(ages[member_number]),
                relationship_to_head=relationships[member_number],

                # Some fictional records for testing special categories
                is_pwd=(resident_count % 17 == 0),
                is_solo_parent=(resident_count % 23 == 0)
            )

            db.session.add(resident)
            resident_count += 1

    db.session.commit()

    print("====================================")
    print("DEMO DATA CREATED SUCCESSFULLY!")
    print("====================================")
    print("Households created: 20")
    print(f"Residents created: {resident_count}")
    print("Puroks: 5")
    print("Residents per household: 5")
    print("====================================")
    print("All records are fictional test data.")
