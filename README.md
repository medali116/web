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

## Back-Office (Django Admin)

| Admin | Configuration |
|---|---|
| `CustomUserAdmin` | hérite de `UserAdmin` ; `add_fieldsets` ajoute prénom, nom et e-mail au formulaire de création |
| `SpecialtyAdmin` | `list_display`, `search_fields`, `ordering` par nom |
| `DoctorAdmin` | `fieldsets` « Compte » / « Médecin », `list_filter` par spécialité, `filter_horizontal`, colonne « Confirmés aujourd'hui (min) » |
| `PatientAdmin` | `fieldsets` « Compte » / « Patient », `inlines = [AppointmentInline]` (historique des rendez-vous) |
| `AppointmentAdmin` | `fieldsets` Participants / Planification / Dossier / Suivi, `list_filter` statut + médecin + `DateRangeFilter` (Aujourd'hui, Cette semaine, À venir), recherche sur nom/CIN du patient et nom/numéro du médecin, `ordering = ('-appointment_date',)`, actions « Confirmer » et « Annuler », `autocomplete_fields` |

`license_number` et `national_id` passent en lecture seule après la création (`get_readonly_fields`).
Le mot de passe d'un médecin ou d'un patient ne se saisit pas dans sa fiche : il se définit depuis « Utilisateurs » ou avec `python manage.py changepassword <username>`.

### Données de démonstration

```
uv run python manage.py peupler_cabinet
```

Crée 5 spécialités, 5 médecins, 5 patients et 10 rendez-vous (passés, du jour et à venir), le groupe « Secrétaires » (view/add/change sur Appointment, view sur Doctor, Patient et Specialty) et le compte staff `secretaire1` (mot de passe par défaut `Secretaire2026!`, modifiable avec `--password-secretaire`). Relancer la commande ne crée pas de doublons.

## Installation

Avec uv (crée `.venv` en Python 3.12) :

```
uv sync
cd GestionCabinetMedical
uv run python manage.py makemigrations AccountApp AppointmentApp
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py peupler_cabinet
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
