
import pytest
from datetime import date

from app import create_app, db
from app.models import Household, Resident


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret-key"
    })

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def session(app):
    with app.app_context():
        yield db.session


def test_add_household(session):
    household = Household(
        household_code="HH-001",
        purok="Purok 1",
        address="Sample Address",
        household_head_name="Juan Dela Cruz"
    )

    session.add(household)
    session.commit()

    saved = Household.query.filter_by(
        household_code="HH-001"
    ).first()

    assert saved is not None
    assert saved.household_head_name == "Juan Dela Cruz"


def test_duplicate_household_code(session):
    from sqlalchemy.exc import IntegrityError

    first = Household(
        household_code="HH-002",
        purok="Purok 1",
        address="Address 1",
        household_head_name="Juan Dela Cruz"
    )

    second = Household(
        household_code="HH-002",
        purok="Purok 2",
        address="Address 2",
        household_head_name="Maria Santos"
    )

    session.add(first)
    session.commit()

    session.add(second)

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()


def test_add_resident(session):
    household = Household(
        household_code="HH-003",
        purok="Purok 1",
        address="Sample Address",
        household_head_name="Juan Dela Cruz"
    )

    session.add(household)
    session.commit()

    resident = Resident(
        household_id=household.id,
        first_name="Pedro",
        middle_name="Santos",
        last_name="Dela Cruz",
        sex="Male",
        birth_date=date(2000, 1, 1)
    )

    session.add(resident)
    session.commit()

    saved = Resident.query.filter_by(
        first_name="Pedro"
    ).first()

    assert saved is not None
    assert saved.household_id == household.id


def test_resident_age_calculation(session):
    household = Household(
        household_code="HH-004",
        purok="Purok 2",
        address="Sample Address",
        household_head_name="Maria Santos"
    )

    session.add(household)
    session.commit()

    resident = Resident(
        household_id=household.id,
        first_name="Ana",
        last_name="Santos",
        sex="Female",
        birth_date=date(2000, 1, 1)
    )

    session.add(resident)
    session.commit()

    expected_age = (
        date.today().year - 2000
        - (
            (date.today().month, date.today().day)
            < (1, 1)
        )
    )

    assert resident.age == expected_age


def test_resident_age_group(session):
    household = Household(
        household_code="HH-005",
        purok="Purok 3",
        address="Sample Address",
        household_head_name="Pedro Santos"
    )

    session.add(household)
    session.commit()

    resident = Resident(
        household_id=household.id,
        first_name="Jose",
        last_name="Santos",
        sex="Male",
        birth_date=date(2010, 1, 1)
    )

    session.add(resident)
    session.commit()

    assert resident.age_group == "Adolescents"
