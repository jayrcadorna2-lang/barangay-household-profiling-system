
from app import db
from datetime import date, datetime


# ==========================================
# USER MODEL
# ==========================================

class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(30),
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ==========================================
# HOUSEHOLD MODEL
# ==========================================

class Household(db.Model):

    __tablename__ = "households"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    household_code = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    purok = db.Column(
        db.String(50),
        nullable=False
    )

    address = db.Column(
        db.String(255),
        nullable=False
    )

    household_head_name = db.Column(
        db.String(150),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    residents = db.relationship(
        "Resident",
        backref="household",
        lazy=True,
        cascade="all, delete-orphan"
    )


# ==========================================
# RESIDENT MODEL
# ==========================================

class Resident(db.Model):

    __tablename__ = "residents"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    household_id = db.Column(
        db.Integer,
        db.ForeignKey("households.id"),
        nullable=False
    )

    first_name = db.Column(
        db.String(80),
        nullable=False
    )

    middle_name = db.Column(
        db.String(80)
    )

    last_name = db.Column(
        db.String(80),
        nullable=False
    )

    sex = db.Column(
        db.String(20),
        nullable=False
    )

    birth_date = db.Column(
        db.Date,
        nullable=False
    )

    relationship_to_head = db.Column(
        db.String(50)
    )

    is_pwd = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    is_solo_parent = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # CALCULATE AGE

    @property
    def age(self):

        today = date.today()

        years = today.year - self.birth_date.year

        if (
            today.month,
            today.day
        ) < (
            self.birth_date.month,
            self.birth_date.day
        ):
            years -= 1

        return years

    # DETERMINE AGE GROUP

    @property
    def age_group(self):

        age = self.age

        if age <= 5:
            return "Early Childhood"

        if age <= 12:
            return "School-age Children"

        if age <= 17:
            return "Adolescents"

        if age <= 59:
            return "Adults"

        return "Senior Citizens"


# ==========================================
# PIPELINE LOG MODEL
# ==========================================

class PipelineLog(db.Model):

    __tablename__ = "pipeline_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    process_name = db.Column(
        db.String(100),
        nullable=False
    )

    records_in = db.Column(
        db.Integer,
        default=0
    )

    records_out = db.Column(
        db.Integer,
        default=0
    )

    status = db.Column(
        db.String(30),
        nullable=False
    )

    run_time_seconds = db.Column(
        db.Float,
        default=0
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ==========================================
# ACTIVITY LOG MODEL
# ==========================================

class ActivityLog(db.Model):

    __tablename__ = "activity_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    username = db.Column(
        db.String(50),
        nullable=False
    )

    role = db.Column(
        db.String(50),
        nullable=False
    )

    action = db.Column(
        db.String(50),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )


class ResidentID(db.Model):
    __tablename__ = 'resident_ids'
    __table_args__ = (db.UniqueConstraint('resident_id', 'category'), db.UniqueConstraint('category', 'normalized_number'))
    id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.id'), nullable=False)
    category = db.Column(db.String(30), nullable=False)
    number = db.Column(db.String(80), nullable=False)
    normalized_number = db.Column(db.String(80), nullable=False)
    image_data = db.deferred(db.Column(db.LargeBinary, nullable=False))
    status = db.Column(db.String(20), nullable=False, default='Pending')
    verified_by = db.Column(db.String(50))
    verified_at = db.Column(db.DateTime)
    resident = db.relationship('Resident', backref=db.backref('id_documents', cascade='all, delete-orphan'))
