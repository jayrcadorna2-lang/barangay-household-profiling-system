from app import create_app, db
from app.models import Household

app = create_app()

with app.app_context():
    households = Household.query.filter_by(purok="Purok2").all()

    for household in households:
        household.purok = "Purok 2"

    db.session.commit()

    print(f"Successfully updated {len(households)} household records.")