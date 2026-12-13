
import re
from functools import wraps
from datetime import date, datetime

from sqlalchemy import func, or_


import os
import sqlite3
from datetime import datetime
from flask import (
    current_app,
    send_file
)


from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from app import db

from app.models import (
    User,
    Household,
    Resident,
    ActivityLog
)


from app.id_validation import collect_documents, apply_documents
from app.models import ResidentID
from sqlalchemy.exc import IntegrityError
from flask import abort
import io

main = Blueprint("main", __name__)


# ==========================================
# DATA VALIDATION HELPERS
# ==========================================

def clean_text(value):
    return " ".join((value or "").split())


def valid_name(value, max_length=80):
    if not value or len(value) > max_length:
        return False

    return (
        any(char.isalpha() for char in value)
        and all(
            char.isalpha() or char in " -'’."
            for char in value
        )
    )


def valid_household_code(code):
    return bool(
        code
        and len(code) <= 30
        and re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_-]*",
            code
        )
    )


def duplicate_household_code(code, exclude_id=None):
    query = Household.query.filter(
        func.lower(Household.household_code) == code.lower()
    )

    if exclude_id is not None:
        query = query.filter(Household.id != exclude_id)

    return query.first() is not None


def duplicate_resident(
    first_name,
    middle_name,
    last_name,
    birth_date,
    exclude_id=None
):
    query = Resident.query.filter(
        func.lower(Resident.first_name) == first_name.lower(),
        func.lower(
            func.coalesce(Resident.middle_name, "")
        ) == middle_name.lower(),
        func.lower(Resident.last_name) == last_name.lower(),
        Resident.birth_date == birth_date
    )

    if exclude_id is not None:
        query = query.filter(Resident.id != exclude_id)

    return query.first() is not None


def valid_resident_data(
    first_name,
    middle_name,
    last_name,
    sex,
    birth_date_text
):
    if not all([
        first_name,
        last_name,
        sex,
        birth_date_text
    ]):
        return False, "Please complete all required resident fields."

    if not valid_name(first_name):
        return False, "First name contains invalid characters or is too long."

    if middle_name and not valid_name(middle_name):
        return False, "Middle name contains invalid characters or is too long."

    if not valid_name(last_name):
        return False, "Last name contains invalid characters or is too long."

    if sex.lower() not in ("male", "female"):
        return False, "Please select a valid sex."

    try:
        birth_date = date.fromisoformat(birth_date_text)
    except ValueError:
        return False, "Please enter a valid birth date."

    if birth_date > date.today():
        return False, "Birth date cannot be in the future."

    return True, birth_date


# ==========================================
# ACTIVITY LOGGING
# ==========================================

def record_activity(action, description):
    user_id = session.get("user_id")

    if user_id is None:
        return

    user = db.session.get(User, user_id)

    if user is None:
        return

    log = ActivityLog(
        user_id=user.id,
        username=user.username,
        role=user.role,
        action=action,
        description=description
    )

    db.session.add(log)


# ==========================================
# LOGIN AND ROLE DECORATORS
# ==========================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("main.login"))

        return function(*args, **kwargs)

    return wrapper


def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        @login_required
        def wrapper(*args, **kwargs):

            user = db.session.get(
                User,
                session["user_id"]
            )

            if user is None or not user.is_active:
                session.clear()

                flash(
                    "Your account is inactive or unavailable. Please contact the administrator.",
                    "danger"
                )

                return redirect(url_for("main.login"))

            if user.role not in allowed_roles:
                flash(
                    "You are not authorized to access this page.",
                    "danger"
                )

                return redirect(url_for("main.dashboard"))

            return function(*args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# LOGIN
# ==========================================

@main.route("/", methods=["GET", "POST"])
@main.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        user = User.query.filter(
            func.lower(User.username) == username.lower()
        ).first()

        if (
            user
            and user.is_active
            and check_password_hash(user.password_hash, password)
        ):

            session.clear()

            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role

            record_activity(
                "LOGIN",
                f"{user.username} successfully logged in."
            )

            db.session.commit()

            flash("Login successful!", "success")

            return redirect(url_for("main.dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# ==========================================
# DASHBOARD
# ==========================================

@main.route("/dashboard")
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def dashboard():

    user = db.session.get(
        User,
        session["user_id"]
    )

    return render_template(
        "dashboard.html",
        user=user
    )


# ==========================================
# ADMINISTRATOR PAGE
# ==========================================

@main.route("/admin")
@role_required("Administrator")
def admin():

    return (
        "<h1>Administrator Area</h1>"
        "<p>Only administrators can access this page.</p>"
    )


# ==========================================
# HOUSEHOLD MANAGEMENT
# ==========================================

# VIEW, SEARCH AND FILTER HOUSEHOLDS

@main.route("/households")
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def households():

    search = request.args.get("search", "").strip()
    selected_purok = request.args.get("purok", "").strip()

    query = Household.query

    if search:
        search_term = f"%{search}%"

        query = query.filter(
            or_(
                Household.household_code.ilike(search_term),
                Household.household_head_name.ilike(search_term),
                Household.address.ilike(search_term)
            )
        )

    if selected_purok:
        query = query.filter(
            Household.purok == selected_purok
        )

    all_households = query.order_by(
        Household.household_code.asc()
    ).all()

    puroks = [
        row[0]
        for row in db.session.query(
            Household.purok
        ).distinct().order_by(
            Household.purok.asc()
        ).all()
        if row[0]
    ]

    return render_template(
        "households.html",
        households=all_households,
        puroks=puroks,
        search=search,
        selected_purok=selected_purok
    )


# ADD HOUSEHOLD

@main.route("/households/add", methods=["GET", "POST"])
@role_required("Administrator", "Barangay Secretary")
def add_household():

    if request.method == "POST":

        household_code = clean_text(
            request.form.get("household_code")
        )

        purok = clean_text(
            request.form.get("purok")
        )

        address = clean_text(
            request.form.get("address")
        )

        household_head_name = clean_text(
            request.form.get("household_head_name")
        )

        if not all([
            household_code,
            purok,
            address,
            household_head_name
        ]):
            flash(
                "Please complete all household fields.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        if not valid_household_code(household_code):
            flash(
                "Invalid household code. Use letters, numbers, hyphens or underscores.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        if len(purok) > 50:
            flash(
                "Purok must not exceed 50 characters.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        if len(address) > 255:
            flash(
                "Address must not exceed 255 characters.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        if not valid_name(household_head_name, 150):
            flash(
                "Please enter a valid household head name.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        if duplicate_household_code(household_code):
            flash(
                "Household code already exists.",
                "danger"
            )

            return redirect(url_for("main.add_household"))

        new_household = Household(
            household_code=household_code,
            purok=purok,
            address=address,
            household_head_name=household_head_name
        )

        db.session.add(new_household)

        record_activity(
            "ADD HOUSEHOLD",
            f"Added household {household_code} - {household_head_name}"
        )

        db.session.commit()

        flash(
            "Household registered successfully!",
            "success"
        )

        return redirect(url_for("main.households"))

    return render_template(
        "household_form.html",
        household=None
    )


# EDIT HOUSEHOLD

@main.route("/households/edit/<int:id>", methods=["GET", "POST"])
@role_required("Administrator", "Barangay Secretary")
def edit_household(id):

    household = db.get_or_404(
        Household,
        id
    )

    if request.method == "POST":

        household_code = clean_text(
            request.form.get("household_code")
        )

        purok = clean_text(
            request.form.get("purok")
        )

        address = clean_text(
            request.form.get("address")
        )

        household_head_name = clean_text(
            request.form.get("household_head_name")
        )

        if not all([
            household_code,
            purok,
            address,
            household_head_name
        ]):
            flash(
                "Please complete all household fields.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        if not valid_household_code(household_code):
            flash(
                "Invalid household code.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        if len(purok) > 50:
            flash(
                "Purok must not exceed 50 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        if len(address) > 255:
            flash(
                "Address must not exceed 255 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        if not valid_name(household_head_name, 150):
            flash(
                "Please enter a valid household head name.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        if duplicate_household_code(household_code, exclude_id=id):
            flash(
                "Household code is already used.",
                "danger"
            )

            return redirect(url_for("main.edit_household", id=id))

        household.household_code = household_code
        household.purok = purok
        household.address = address
        household.household_head_name = household_head_name

        record_activity(
            "EDIT HOUSEHOLD",
            f"Updated household {household_code} - {household_head_name}"
        )

        db.session.commit()

        flash(
            "Household updated successfully!",
            "success"
        )

        return redirect(url_for("main.households"))

    return render_template(
        "household_form.html",
        household=household
    )


# DELETE HOUSEHOLD

@main.route("/households/delete/<int:id>", methods=["POST"])
@role_required("Administrator", "Barangay Secretary")
def delete_household(id):

    household = db.get_or_404(
        Household,
        id
    )

    if household.residents:
        flash(
            "Cannot delete a household with registered residents.",
            "danger"
        )

        return redirect(url_for("main.households"))

    household_details = (
        f"{household.household_code} - "
        f"{household.household_head_name}"
    )

    record_activity(
        "DELETE HOUSEHOLD",
        f"Deleted household {household_details}"
    )

    db.session.delete(household)
    db.session.commit()

    flash(
        "Household deleted successfully!",
        "success"
    )

    return redirect(url_for("main.households"))


# ==========================================
# RESIDENT MANAGEMENT
# ==========================================

AGE_GROUPS = [
    "Early Childhood",
    "School-age Children",
    "Adolescents",
    "Adults",
    "Senior Citizens"
]


# VIEW, SEARCH AND FILTER RESIDENTS

@main.route("/residents")
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def residents():

    search = request.args.get("search", "").strip()
    selected_purok = request.args.get("purok", "").strip()
    selected_age_group = request.args.get("age_group", "").strip()
    selected_household = request.args.get("household_id", "").strip()

    query = Resident.query.join(Household)

    # Search resident names and household code
    if search:

        search_term = f"%{search}%"

        query = query.filter(
            or_(
                Resident.first_name.ilike(search_term),
                Resident.middle_name.ilike(search_term),
                Resident.last_name.ilike(search_term),
                Household.household_code.ilike(search_term)
            )
        )

    # Filter by Purok
    if selected_purok:
        query = query.filter(
            Household.purok == selected_purok
        )

    # Filter by household
    if selected_household:

        try:
            household_id = int(selected_household)

            if household_id > 0:
                query = query.filter(
                    Resident.household_id == household_id
                )
            else:
                selected_household = ""

        except ValueError:
            selected_household = ""

    all_residents = query.order_by(
        Resident.last_name.asc(),
        Resident.first_name.asc()
    ).all()

    # Filter by age group
    if selected_age_group in AGE_GROUPS:

        all_residents = [
            resident
            for resident in all_residents
            if resident.age_group == selected_age_group
        ]

    elif selected_age_group:
        selected_age_group = ""

    # Dropdown data
    households = Household.query.order_by(
        Household.household_code.asc()
    ).all()

    puroks = [
        row[0]
        for row in db.session.query(
            Household.purok
        ).distinct().order_by(
            Household.purok.asc()
        ).all()
        if row[0]
    ]

    return render_template(
        "residents.html",
        residents=all_residents,
        households=households,
        puroks=puroks,
        age_groups=AGE_GROUPS,
        search=search,
        selected_purok=selected_purok,
        selected_age_group=selected_age_group,
        selected_household=selected_household
    )


# ADD RESIDENT

@main.route("/residents/add", methods=["GET", "POST"])
@role_required("Administrator", "Barangay Secretary")
def add_resident():

    households = Household.query.order_by(
        Household.household_code.asc()
    ).all()

    if request.method == "POST":

        household_id_text = request.form.get(
            "household_id", ""
        ).strip()

        first_name = clean_text(
            request.form.get("first_name")
        )

        middle_name = clean_text(
            request.form.get("middle_name")
        )

        last_name = clean_text(
            request.form.get("last_name")
        )

        sex = request.form.get(
            "sex", ""
        ).strip()

        birth_date_text = request.form.get(
            "birth_date", ""
        ).strip()

        relationship = clean_text(
            request.form.get("relationship_to_head")
        )

        try:
            household_id = int(household_id_text)

            if household_id <= 0:
                raise ValueError

        except ValueError:
            flash(
                "Please select a valid household.",
                "danger"
            )

            return redirect(url_for("main.add_resident"))

        household = db.session.get(
            Household,
            household_id
        )

        if household is None:
            flash(
                "Selected household does not exist.",
                "danger"
            )

            return redirect(url_for("main.add_resident"))

        if len(middle_name) > 80:
            flash(
                "Middle name must not exceed 80 characters.",
                "danger"
            )

            return redirect(url_for("main.add_resident"))

        if len(relationship) > 50:
            flash(
                "Relationship must not exceed 50 characters.",
                "danger"
            )

            return redirect(url_for("main.add_resident"))

        valid, result = valid_resident_data(
            first_name,
            middle_name,
            last_name,
            sex,
            birth_date_text
        )

        if not valid:
            flash(result, "danger")
            return redirect(url_for("main.add_resident"))

        birth_date = result

        if duplicate_resident(
            first_name,
            middle_name,
            last_name,
            birth_date
        ):
            flash(
                "This resident is already registered.",
                "danger"
            )

            return redirect(url_for("main.add_resident"))

        try:
            documents = collect_documents(None, birth_date)
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("main.add_resident"))

        new_resident = Resident(
            household_id=household_id,
            first_name=first_name,
            middle_name=middle_name or None,
            last_name=last_name,
            sex=sex.title(),
            birth_date=birth_date,
            relationship_to_head=relationship or None,
            is_pwd=request.form.get("is_pwd") == "on",
            is_solo_parent=request.form.get("is_solo_parent") == "on"
        )

        apply_documents(new_resident, documents)
        db.session.add(new_resident)

        record_activity(
            "ADD RESIDENT",
            f"Added resident {first_name} {last_name} to household {household.household_code}"
        )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Duplicate ID or conflicting record.", "danger")
            return redirect(url_for("main.add_resident"))

        flash(
            "Resident registered successfully!",
            "success"
        )

        return redirect(url_for("main.residents"))

    return render_template(
        "resident_form.html",
        resident=None,
        households=households
    )


# EDIT RESIDENT

@main.route("/residents/edit/<int:id>", methods=["GET", "POST"])
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def edit_resident(id):

    resident = db.get_or_404(
        Resident,
        id
    )

    households = Household.query.order_by(
        Household.household_code.asc()
    ).all()

    if request.method == "POST":

        household_id_text = request.form.get(
            "household_id", ""
        ).strip()

        first_name = clean_text(
            request.form.get("first_name")
        )

        middle_name = clean_text(
            request.form.get("middle_name")
        )

        last_name = clean_text(
            request.form.get("last_name")
        )

        sex = request.form.get(
            "sex", ""
        ).strip()

        birth_date_text = request.form.get(
            "birth_date", ""
        ).strip()

        relationship = clean_text(
            request.form.get("relationship_to_head")
        )

        try:
            household_id = int(household_id_text)

            if household_id <= 0:
                raise ValueError

        except ValueError:
            flash(
                "Please select a valid household.",
                "danger"
            )

            return redirect(url_for("main.edit_resident", id=id))

        household = db.session.get(
            Household,
            household_id
        )

        if household is None:
            flash(
                "Selected household does not exist.",
                "danger"
            )

            return redirect(url_for("main.edit_resident", id=id))

        if len(middle_name) > 80:
            flash(
                "Middle name must not exceed 80 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_resident", id=id))

        if len(relationship) > 50:
            flash(
                "Relationship must not exceed 50 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_resident", id=id))

        valid, result = valid_resident_data(
            first_name,
            middle_name,
            last_name,
            sex,
            birth_date_text
        )

        if not valid:
            flash(result, "danger")
            return redirect(url_for("main.edit_resident", id=id))

        birth_date = result

        if duplicate_resident(
            first_name,
            middle_name,
            last_name,
            birth_date,
            exclude_id=id
        ):
            flash(
                "Another resident with these details already exists.",
                "danger"
            )

            return redirect(url_for("main.edit_resident", id=id))

        try:
            documents = collect_documents(resident, birth_date)
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("main.edit_resident", id=id))
        apply_documents(resident, documents)
        resident.household_id = household_id
        resident.first_name = first_name
        resident.middle_name = middle_name or None
        resident.last_name = last_name
        resident.sex = sex.title()
        resident.birth_date = birth_date
        resident.relationship_to_head = relationship or None
        resident.is_pwd = request.form.get("is_pwd") == "on"
        resident.is_solo_parent = request.form.get("is_solo_parent") == "on"

        record_activity(
            "EDIT RESIDENT",
            f"Updated resident information for {first_name} {last_name}"
        )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Duplicate ID or conflicting record.", "danger")
            return redirect(url_for("main.edit_resident", id=id))

        flash(
            "Resident information updated successfully!",
            "success"
        )

        return redirect(url_for("main.residents"))

    import secrets
    session.setdefault("id_review_token", secrets.token_urlsafe(32))
    return render_template(
        "resident_form.html",
        resident=resident,
        households=households
    )


# DELETE RESIDENT

@main.route("/residents/delete/<int:id>", methods=["POST"])
@role_required("Administrator", "Barangay Secretary")
def delete_resident(id):

    resident = db.get_or_404(
        Resident,
        id
    )

    resident_name = (
        f"{resident.first_name} "
        f"{resident.last_name}"
    )

    record_activity(
        "DELETE RESIDENT",
        f"Deleted resident {resident_name}"
    )

    db.session.delete(resident)
    db.session.commit()

    flash(
        "Resident deleted successfully!",
        "success"
    )

    return redirect(url_for("main.residents"))


# ==========================================
# DEMOGRAPHIC REPORTS
# ==========================================



# ==========================================
# DEMOGRAPHIC REPORTS
# ==========================================

@main.route("/reports")
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def reports():

    # Retrieve all household and resident records
    households = Household.query.order_by(
        Household.household_code.asc()
    ).all()

    residents = Resident.query.join(
        Household
    ).order_by(
        Resident.last_name.asc(),
        Resident.first_name.asc()
    ).all()

    # ======================================
    # GENERAL TOTALS
    # ======================================

    total_households = len(households)
    total_residents = len(residents)

    # ======================================
    # POPULATION BY SEX
    # ======================================

    total_male = sum(
        1 for resident in residents
        if (resident.sex or "").lower() == "male"
    )

    total_female = sum(
        1 for resident in residents
        if (resident.sex or "").lower() == "female"
    )

    # ======================================
    # SPECIAL POPULATION GROUPS
    # ======================================

    total_pwd = sum(
        1 for resident in residents
        if resident.is_pwd
    )

    total_solo_parents = sum(
        1 for resident in residents
        if resident.is_solo_parent
    )

    total_seniors = sum(
        1 for resident in residents
        if resident.age >= 60
    )

    total_school_age = sum(
        1 for resident in residents
        if 6 <= resident.age <= 12
    )

    # ======================================
    # AGE GROUP SUMMARY
    # ======================================

    age_groups = {
        "Early Childhood": 0,
        "School-age Children": 0,
        "Adolescents": 0,
        "Adults": 0,
        "Senior Citizens": 0
    }

    for resident in residents:

        group = resident.age_group

        if group in age_groups:
            age_groups[group] += 1

    # ======================================
    # PUROK SUMMARY
    # ======================================

    purok_summary = {}

    for household in households:

        purok = household.purok or "Unspecified"

        if purok not in purok_summary:
            purok_summary[purok] = {
                "households": 0,
                "residents": 0
            }

        purok_summary[purok]["households"] += 1

    for resident in residents:

        if resident.household:

            purok = (
                resident.household.purok
                or "Unspecified"
            )

            if purok not in purok_summary:
                purok_summary[purok] = {
                    "households": 0,
                    "residents": 0
                }

            purok_summary[purok]["residents"] += 1

    # Sort Purok names
    purok_summary = dict(
        sorted(purok_summary.items())
    )

    purok_labels = list(
        purok_summary.keys()
    )

    purok_values = [
        data["residents"]
        for data in purok_summary.values()
    ]

    # ======================================
    # REPORT GENERATION DATE
    # ======================================

    generated_at = datetime.now()

    # ======================================
    # SEND DATA TO HTML TEMPLATE
    # ======================================

    return render_template(
        "reports.html",

        # General totals
        total_households=total_households,
        total_residents=total_residents,

        # Population statistics
        total_male=total_male,
        total_female=total_female,

        # Special population groups
        total_pwd=total_pwd,
        total_solo_parents=total_solo_parents,
        total_seniors=total_seniors,
        total_school_age=total_school_age,

        # Chart and demographic data
        age_groups=age_groups,
        purok_summary=purok_summary,
        purok_labels=purok_labels,
        purok_values=purok_values,

        # IMPORTANT:
        # These two variables allow your HTML
        # template to display all households
        # and all registered residents.
        households=households,
        residents=residents,

        # Report date
        generated_at=generated_at
    )




# ==========================================
# USER MANAGEMENT
# ==========================================

ALLOWED_ROLES = [
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
]


def active_administrator_count():

    return User.query.filter_by(
        role="Administrator",
        is_active=True
    ).count()


# VIEW USERS

@main.route("/users")
@role_required("Administrator")
def users():

    all_users = User.query.order_by(
        User.username.asc()
    ).all()

    return render_template(
        "users.html",
        users=all_users,
        current_user_id=session["user_id"]
    )


# ADD USER

@main.route("/users/add", methods=["GET", "POST"])
@role_required("Administrator")
def add_user():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        role = request.form.get(
            "role", ""
        ).strip()

        if not username or not password or not role:
            flash(
                "Please complete all required fields.",
                "danger"
            )

            return redirect(url_for("main.add_user"))

        if len(username) < 3 or len(username) > 50:
            flash(
                "Username must contain 3 to 50 characters.",
                "danger"
            )

            return redirect(url_for("main.add_user"))

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "danger"
            )

            return redirect(url_for("main.add_user"))

        if role not in ALLOWED_ROLES:
            flash(
                "Please select a valid staff role.",
                "danger"
            )

            return redirect(url_for("main.add_user"))

        existing_user = User.query.filter(
            func.lower(User.username) == username.lower()
        ).first()

        if existing_user:
            flash(
                "Username already exists.",
                "danger"
            )

            return redirect(url_for("main.add_user"))

        new_user = User(
            username=username,
            password_hash=generate_password_hash(password),
            role=role,
            is_active=True
        )

        db.session.add(new_user)

        record_activity(
            "ADD USER",
            f"Created staff account: {username} with role {role}"
        )

        db.session.commit()

        flash(
            "Staff account created successfully!",
            "success"
        )

        return redirect(url_for("main.users"))

    return render_template(
        "user_form.html",
        staff_user=None,
        roles=ALLOWED_ROLES
    )


# EDIT USER

@main.route("/users/edit/<int:id>", methods=["GET", "POST"])
@role_required("Administrator")
def edit_user(id):

    staff_user = db.get_or_404(
        User,
        id
    )

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        role = request.form.get(
            "role", ""
        ).strip()

        new_password = request.form.get(
            "password", ""
        )

        if not username or not role:
            flash(
                "Username and role are required.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        if len(username) < 3 or len(username) > 50:
            flash(
                "Username must contain 3 to 50 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        if role not in ALLOWED_ROLES:
            flash(
                "Please select a valid staff role.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        duplicate = User.query.filter(
            func.lower(User.username) == username.lower(),
            User.id != id
        ).first()

        if duplicate:
            flash(
                "Username is already being used.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        removing_admin = (
            staff_user.is_active
            and staff_user.role == "Administrator"
            and role != "Administrator"
        )

        if (
            removing_admin
            and active_administrator_count() <= 1
        ):
            flash(
                "You cannot change the role of the last active administrator.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        if new_password and len(new_password) < 8:
            flash(
                "New password must contain at least 8 characters.",
                "danger"
            )

            return redirect(url_for("main.edit_user", id=id))

        staff_user.username = username
        staff_user.role = role

        if new_password:
            staff_user.password_hash = generate_password_hash(
                new_password
            )

        record_activity(
            "EDIT USER",
            f"Updated staff account: {username}"
        )

        db.session.commit()

        if staff_user.id == session["user_id"]:
            session["username"] = staff_user.username
            session["role"] = staff_user.role

        flash(
            "Staff account updated successfully!",
            "success"
        )

        return redirect(url_for("main.users"))

    return render_template(
        "user_form.html",
        staff_user=staff_user,
        roles=ALLOWED_ROLES
    )


# ACTIVATE OR DEACTIVATE USER

@main.route("/users/toggle/<int:id>", methods=["POST"])
@role_required("Administrator")
def toggle_user(id):

    staff_user = db.get_or_404(
        User,
        id
    )

    if staff_user.id == session["user_id"]:
        flash(
            "You cannot deactivate your own account.",
            "danger"
        )

        return redirect(url_for("main.users"))

    if staff_user.is_active:

        if (
            staff_user.role == "Administrator"
            and active_administrator_count() <= 1
        ):
            flash(
                "You cannot deactivate the last active administrator.",
                "danger"
            )

            return redirect(url_for("main.users"))

        staff_user.is_active = False
        message = "Staff account deactivated successfully."

    else:
        staff_user.is_active = True
        message = "Staff account activated successfully."

    record_activity(
        "USER STATUS",
        f"{staff_user.username}: {message}"
    )

    db.session.commit()

    flash(message, "success")

    return redirect(url_for("main.users"))


# ==========================================
# ACTIVITY LOGS
# ==========================================

@main.route("/activity-logs")
@role_required("Administrator")
def activity_logs():

    logs = ActivityLog.query.order_by(
        ActivityLog.created_at.desc()
    ).all()

    return render_template(
        "activity_logs.html",
        logs=logs
    )


# ==========================================
# DATABASE BACKUP AND RESTORE
# ==========================================

import tempfile
from contextlib import closing
from uuid import uuid4
from pathlib import Path
from werkzeug.utils import secure_filename


BACKUP_FOLDER_NAME = "backups"

REQUIRED_TABLES = {
    "users",
    "households",
    "residents",
    "activity_logs",
    "pipeline_logs"
}


def get_database_path():

    database_name = db.engine.url.database

    if not database_name:
        raise RuntimeError("Database path is unavailable.")

    if os.path.isabs(database_name):
        return database_name

    return os.path.join(
        current_app.instance_path,
        database_name
    )


def get_backup_folder():

    backup_folder = os.path.join(
        current_app.instance_path,
        BACKUP_FOLDER_NAME
    )

    os.makedirs(
        backup_folder,
        exist_ok=True
    )

    return backup_folder


def create_database_backup():
    database_path = get_database_path()
    if not os.path.isfile(database_path):
        raise FileNotFoundError("Current database not found.")
    filename = f"barangay_backup_{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:8]}.db"
    backup_path = os.path.join(get_backup_folder(), filename)
    with closing(sqlite3.connect(database_path, timeout=10)) as source:
        with closing(sqlite3.connect(backup_path, timeout=10)) as destination:
            source.backup(destination)
    return backup_path


def validate_backup_database(database_path):
    from sqlalchemy.schema import CreateTable
    try:
        with closing(sqlite3.connect(database_path)) as connection:
            connection.execute("PRAGMA trusted_schema=OFF")
            if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                return False, "Database integrity check failed."
            tables = {row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            missing = REQUIRED_TABLES - tables
            if missing:
                return False, "Missing tables: " + ", ".join(sorted(missing))
            columns = {row[1] for row in connection.execute("PRAGMA table_info(residents)")}
            if "created_at" not in columns:
                connection.execute("ALTER TABLE residents ADD COLUMN created_at DATETIME")
            if "resident_ids" not in tables:
                connection.execute(str(CreateTable(ResidentID.__table__).compile(dialect=db.engine.dialect)))
            for table in db.metadata.sorted_tables:
                columns = {row[1] for row in connection.execute(f'PRAGMA table_info("{table.name}")')}
                missing = {column.name for column in table.columns} - columns
                if missing:
                    return False, f"Missing columns in {table.name}: " + ", ".join(sorted(missing))
            if not connection.execute("SELECT id FROM users WHERE role='Administrator' AND is_active=1 LIMIT 1").fetchone():
                return False, "Backup has no active administrator."
            if connection.execute("PRAGMA foreign_key_check").fetchone():
                return False, "Backup contains invalid record relationships."
            connection.commit()
        return True, "Database backup is valid."
    except sqlite3.Error:
        current_app.logger.exception("Database validation failed.")
        return False, "Invalid or incompatible database file."


# ==========================================
# DATABASE BACKUP PAGE
# ==========================================

@main.route("/database-backup")
@role_required("Administrator")
def database_backup():

    backup_folder = get_backup_folder()

    backups = []

    for filename in os.listdir(backup_folder):

        if not filename.endswith(".db"):
            continue

        backup_path = os.path.join(
            backup_folder,
            filename
        )

        if os.path.isfile(backup_path):

            file_stats = os.stat(backup_path)

            backups.append({
                "filename": filename,
                "size": round(
                    file_stats.st_size / 1024,
                    2
                ),
                "created": datetime.fromtimestamp(
                    file_stats.st_mtime
                )
            })

    backups.sort(
        key=lambda item: item["created"],
        reverse=True
    )

    return render_template(
        "database_backup.html",
        backups=backups
    )


# ==========================================
# CREATE AND DOWNLOAD BACKUP
# ==========================================

@main.route("/database-backup/create", methods=["POST"])
@role_required("Administrator")
def create_backup():

    try:

        backup_path = create_database_backup()

        record_activity(
            "DATABASE BACKUP",
            f"Created database backup: {os.path.basename(backup_path)}"
        )

        db.session.commit()

        flash(
            "Database backup created successfully!",
            "success"
        )

        return send_file(
            backup_path,
            as_attachment=True,
            download_name=os.path.basename(backup_path),
            mimetype="application/x-sqlite3"
        )

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Database backup failed."
        )

        flash(
            "Unable to create database backup.",
            "danger"
        )

        return redirect(
            url_for("main.database_backup")
        )


# ==========================================
# DOWNLOAD PREVIOUS BACKUP
# ==========================================

@main.route("/database-backup/download/<filename>")
@role_required("Administrator")
def download_backup(filename):

    safe_filename = secure_filename(filename)

    backup_folder = get_backup_folder()

    backup_path = os.path.join(
        backup_folder,
        safe_filename
    )

    if (
        not safe_filename.endswith(".db")
        or not os.path.isfile(backup_path)
    ):
        flash(
            "Backup file not found.",
            "danger"
        )

        return redirect(
            url_for("main.database_backup")
        )

    return send_file(
        backup_path,
        as_attachment=True,
        download_name=safe_filename,
        mimetype="application/x-sqlite3"
    )


# ==========================================
# RESTORE DATABASE
# ==========================================

@main.route("/database-backup/restore", methods=["POST"])
@role_required("Administrator")
def restore_database():

    uploaded_file = request.files.get("backup_file")

    confirmation = request.form.get(
        "confirmation", ""
    ).strip()

    if confirmation != "RESTORE DATABASE":
        flash(
            "Please enter the correct restoration confirmation.",
            "danger"
        )

        return redirect(
            url_for("main.database_backup")
        )

    if not uploaded_file or not uploaded_file.filename:

        flash(
            "Please select a database backup file.",
            "danger"
        )

        return redirect(
            url_for("main.database_backup")
        )

    original_filename = secure_filename(
        uploaded_file.filename
    )

    if not original_filename.lower().endswith(
        (".db", ".sqlite", ".sqlite3")
    ):

        flash(
            "Invalid file type. Please upload a SQLite database backup.",
            "danger"
        )

        return redirect(
            url_for("main.database_backup")
        )

    temporary_path = None
    restored = False
    try:
        database_path = get_database_path()
        with tempfile.NamedTemporaryFile(suffix=".db", dir=current_app.instance_path, delete=False) as temporary_file:
            temporary_path = temporary_file.name
            uploaded_file.save(temporary_file)
        valid, message = validate_backup_database(temporary_path)
        if not valid:
            flash(message, "danger")
            return redirect(url_for("main.database_backup"))

        restored_by = session.get("username", "Administrator")
        previous_admin = db.session.get(User, session["user_id"])
        previous_password_hash = previous_admin.password_hash
        db.session.remove()
        db.engine.dispose()
        safety_backup_path = create_database_backup()

        # Bound retries if SQLite is busy.
        import time
        deadline = time.monotonic() + 15
        def check_progress(status, remaining, total):
            if time.monotonic() > deadline and remaining:
                raise TimeoutError("Database restore timed out.")

        with closing(sqlite3.connect(temporary_path, timeout=5)) as source:
            with closing(sqlite3.connect(database_path, timeout=5)) as destination:
                source.backup(destination, pages=128, progress=check_progress, sleep=0.1)
        restored = True
        session.clear()
        db.engine.dispose()
        try:
            db.session.add(ActivityLog(
                user_id=None, username=restored_by, role="Administrator",
                action="DATABASE RESTORE",
                description=f"Restored {original_filename}. Safety backup: {os.path.basename(safety_backup_path)}"
            ))
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Database restored but activity logging failed.")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Database restoration failed.")
        flash("Database restoration failed. Check application logs.", "danger")
    finally:
        db.session.remove()
        if temporary_path:
            try:
                os.remove(temporary_path)
            except OSError:
                current_app.logger.exception("Temporary database cleanup failed.")
    if restored:
        administrator = User.query.filter_by(
            username=restored_by,
            role="Administrator",
            is_active=True
        ).first()

        if administrator and administrator.password_hash == previous_password_hash:
            session["user_id"] = administrator.id
            session["username"] = administrator.username
            session["role"] = administrator.role
            flash("Database restored successfully! Previous database backed up.", "success")
            return redirect(url_for("main.database_backup"))

        flash("Database restored successfully. Your account has changed; please log in again.", "success")
        return redirect(url_for("main.login"))
    return redirect(url_for("main.database_backup"))


# ==========================================
# REST API
# ==========================================

from flask import jsonify
from sqlalchemy.orm import selectinload


# Prevent caching of confidential API responses
@main.after_request
def protect_api_response(response):

    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"

    return response


# ==========================================
# API AUTHENTICATION AND AUTHORIZATION
# ==========================================

def api_role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            user_id = session.get("user_id")

            if not user_id:
                return jsonify({
                    "status": "error",
                    "message": "Authentication required"
                }), 401

            user = db.session.get(User, user_id)

            if user is None or not user.is_active:

                session.clear()

                return jsonify({
                    "status": "error",
                    "message": "Account inactive or unavailable"
                }), 401

            if user.role not in allowed_roles:

                return jsonify({
                    "status": "error",
                    "message": "Access denied"
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# API HEALTH CHECK
# ==========================================

@main.route("/api/health", methods=["GET"])
def api_health():

    return jsonify({
        "status": "success",
        "message": "Barangay Profiling API is running"
    }), 200


# ==========================================
# API LOGIN
# ==========================================

@main.route("/api/login", methods=["POST"])
def api_login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "JSON body is required"
        }), 400

    username = data.get("username", "")
    password = data.get("password", "")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Invalid input"
        }), 400

    username = username.strip()

    if not username or not password:

        return jsonify({
            "status": "error",
            "message": "Username and password are required"
        }), 400

    user = User.query.filter(
        func.lower(User.username) == username.lower()
    ).first()

    if (
        not user
        or not user.is_active
        or not check_password_hash(
            user.password_hash, password
        )
    ):

        return jsonify({
            "status": "error",
            "message": "Invalid username or password"
        }), 401

    session.clear()

    session["user_id"] = user.id
    session["username"] = user.username
    session["role"] = user.role

    record_activity(
        "API LOGIN",
        f"{user.username} logged in through the API."
    )

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200


# ==========================================
# HOUSEHOLD DATA SERIALIZER
# ==========================================

def serialize_household(household):

    return {
        "id": household.id,
        "household_code": household.household_code,
        "household_head_name": household.household_head_name,
        "purok": household.purok,
        "address": household.address,
        "total_residents": len(household.residents)
    }


# ==========================================
# RESIDENT DATA SERIALIZER
# ==========================================

def serialize_resident(resident):

    return {
        "id": resident.id,
        "household_id": resident.household_id,

        "household_code": (
            resident.household.household_code
            if resident.household else None
        ),

        "purok": (
            resident.household.purok
            if resident.household else None
        ),

        "first_name": resident.first_name,
        "middle_name": resident.middle_name,
        "last_name": resident.last_name,
        "sex": resident.sex,

        "birth_date": (
            resident.birth_date.isoformat()
            if resident.birth_date else None
        ),

        "age": resident.age if resident.birth_date else None,
        "age_group": resident.age_group if resident.birth_date else None,
        "relationship_to_head": resident.relationship_to_head,
        "is_pwd": resident.is_pwd,
        "is_solo_parent": resident.is_solo_parent
    }


# ==========================================
# GET ALL HOUSEHOLDS
# ==========================================

@main.route("/api/households", methods=["GET"])
@api_role_required(
    "Administrator",
    "Barangay Secretary"
)
def api_households():

    households = Household.query.options(
        selectinload(Household.residents)
    ).order_by(
        Household.household_code.asc()
    ).all()

    data = [
        serialize_household(household)
        for household in households
    ]

    record_activity(
        "API READ",
        "Retrieved all household records."
    )

    db.session.commit()

    return jsonify({
        "status": "success",
        "total_households": len(data),
        "data": data
    }), 200


# ==========================================
# GET ALL RESIDENTS
# ==========================================

@main.route("/api/residents", methods=["GET"])
@api_role_required(
    "Administrator",
    "Barangay Secretary"
)
def api_residents():

    residents = Resident.query.options(
        selectinload(Resident.household)
    ).order_by(
        Resident.last_name.asc(),
        Resident.first_name.asc()
    ).all()

    data = [
        serialize_resident(resident)
        for resident in residents
    ]

    record_activity(
        "API READ",
        "Retrieved all resident records."
    )

    db.session.commit()

    return jsonify({
        "status": "success",
        "total_residents": len(data),
        "data": data
    }), 200


# ==========================================
# GET ALL HOUSEHOLD AND RESIDENT RECORDS
# ==========================================

@main.route("/api/records", methods=["GET"])
@api_role_required(
    "Administrator",
    "Barangay Secretary"
)
def api_all_records():

    households = Household.query.options(
        selectinload(Household.residents)
    ).order_by(
        Household.household_code.asc()
    ).all()

    residents = Resident.query.options(
        selectinload(Resident.household)
    ).order_by(
        Resident.last_name.asc(),
        Resident.first_name.asc()
    ).all()

    household_data = [
        serialize_household(household)
        for household in households
    ]

    resident_data = [
        serialize_resident(resident)
        for resident in residents
    ]

    record_activity(
        "API READ",
        "Retrieved all household and resident records."
    )

    db.session.commit()

    return jsonify({
        "status": "success",
        "total_households": len(household_data),
        "total_residents": len(resident_data),
        "households": household_data,
        "residents": resident_data
    }), 200


# ==========================================
# GET DEMOGRAPHIC STATISTICS
# ==========================================

@main.route("/api/demographics", methods=["GET"])
@api_role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def api_demographics():

    households = Household.query.all()
    residents = Resident.query.options(
        selectinload(Resident.household)
    ).all()

    age_groups = {
        group: 0 for group in AGE_GROUPS
    }

    purok_summary = {}

    for household in households:

        purok = household.purok or "Unspecified"

        if purok not in purok_summary:

            purok_summary[purok] = {
                "households": 0,
                "residents": 0
            }

        purok_summary[purok]["households"] += 1

    for resident in residents:

        if resident.birth_date:
            if resident.age_group in age_groups:
                age_groups[resident.age_group] += 1

        if resident.household:

            purok = (
                resident.household.purok
                or "Unspecified"
            )

            if purok not in purok_summary:

                purok_summary[purok] = {
                    "households": 0,
                    "residents": 0
                }

            purok_summary[purok]["residents"] += 1

    return jsonify({
        "status": "success",

        "total_households": len(households),

        "total_residents": len(residents),

        "total_male": sum(
            1 for r in residents
            if (r.sex or "").lower() == "male"
        ),

        "total_female": sum(
            1 for r in residents
            if (r.sex or "").lower() == "female"
        ),

        "total_seniors": sum(
            1 for r in residents
            if r.birth_date and r.age >= 60
        ),

        "total_school_age": sum(
            1 for r in residents
            if r.birth_date and 6 <= r.age <= 12
        ),

        "total_pwd": sum(
            1 for r in residents
            if r.is_pwd
        ),

        "total_solo_parents": sum(
            1 for r in residents
            if r.is_solo_parent
        ),

        "age_groups": age_groups,

        "purok_summary": purok_summary,

        "generated_at": datetime.now().isoformat()

    }), 200


# ==========================================
# API LOGOUT
# ==========================================

@main.route("/api/logout", methods=["POST"])
@api_role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def api_logout():

    record_activity(
        "API LOGOUT",
        f"{session.get('username')} logged out through the API."
    )

    db.session.commit()

    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logout successful"
    }), 200


# ==========================================
# LOGOUT
# ==========================================

@main.route("/logout", methods=["POST"])
@login_required
def logout():

    record_activity(
        "LOGOUT",
        f"{session.get('username')} logged out."
    )

    db.session.commit()

    session.clear()

    flash(
        "You have successfully logged out.",
        "success"
    )

    return redirect(url_for("main.login"))


@main.route('/resident-ids/<int:document_id>')
@role_required('Administrator', 'Barangay Secretary', 'Barangay Health Worker')
def view_resident_id(document_id):
    doc = db.get_or_404(ResidentID, document_id)
    response = send_file(io.BytesIO(doc.image_data), mimetype='image/jpeg', max_age=0)
    response.headers['Cache-Control'] = 'private, no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

@main.route('/resident-ids/<int:document_id>/review', methods=['POST'])
@role_required('Administrator', 'Barangay Secretary')
def review_resident_id(document_id):
    import secrets
    token = session.get('id_review_token')
    if not token or not secrets.compare_digest(token, request.form.get('review_token', '')):
        abort(403)
    doc = db.get_or_404(ResidentID, document_id)
    status = request.form.get('status')
    if status not in ('Verified', 'Rejected', 'Pending'):
        abort(400)
    doc.status = status
    doc.verified_by = session.get('username')
    doc.verified_at = datetime.utcnow()
    record_activity('ID REVIEW', f'Reviewed {doc.category} document for resident {doc.resident_id}: {status}')
    db.session.commit()
    return redirect(url_for('main.edit_resident', id=doc.resident_id))

# ==========================================
# SYSTEM ARCHITECTURE
# ==========================================

@main.route("/architecture")
@role_required(
    "Administrator",
    "Barangay Secretary",
    "Barangay Health Worker"
)
def architecture():

    user = db.session.get(
        User,
        session["user_id"]
    )

    return render_template(
        "architecture.html",
        user=user
    )