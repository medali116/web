# Gestion des rendez-vous d'un cabinet médical

Atelier Django 5.2 (LTS) — Python 3.12 — AU 2026-2027.

## Structure

```
GestionCabinetMedical/          projet Django
├── GestionCabinetMedical/      settings, urls
├── AccountApp/                 User, Doctor, Patient, Specialty
└── AppointmentApp/             Appointment
```

| Modèle | Points clés |
|---|---|
| `User` | hérite de `AbstractUser`, aucun champ ajouté (`AUTH_USER_MODEL = 'AccountApp.User'`) |
| `Doctor` | hérite de `User` (multi-tables) ; `license_number` unique, 6 caractères ; `phone` 8 chiffres ; `specialties` ManyToMany vers `Specialty` |
| `Patient` | hérite de `User` (multi-tables) ; `national_id` unique, 8 chiffres ; `phone` 8 chiffres ; `birth_date` antérieure à aujourd'hui (`validate_past_date`) |
| `Specialty` | un seul champ `name` |
| `Appointment` | FK `doctor` et FK `patient` ; `status` (`TextChoices`, défaut `PENDING`) ; `prescription` PDF facultatif dans `media/prescriptions/` ; `appointment_date` future (vérifiée dans `clean()`) ; `UniqueConstraint(doctor, appointment_date)` ; tri par `appointment_date` |

Dans l'admin, `license_number` et `national_id` passent en lecture seule après la création.

## Installation

Avec uv (crée `.venv` en Python 3.12) :

```
uv sync
cd GestionCabinetMedical
uv run python manage.py makemigrations AccountApp AppointmentApp
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Ou avec l'environnement virtuel `env` demandé dans l'énoncé : lancer `creer_env.bat`, puis

```
env\Scripts\activate
cd GestionCabinetMedical
python manage.py migrate
python manage.py runserver
```

Admin : http://127.0.0.1:8000/admin/

## Base de données

SQLite, nommée d'après la classe : `NOM_CLASSE` dans `GestionCabinetMedical/settings.py` donne le fichier `<NOM_CLASSE>.sqlite3`.

## Tests

```
uv run python manage.py test
```
