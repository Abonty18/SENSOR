# SENSOR
**SENSOR (SENtinel SORt)** is a machine learning–enhanced online annotation tool designed to identify and classify privacy-related concerns in user-generated reviews of smartphone applications.

This repository is provided as a **replication package** to support transparency, verifiability, and reproducibility of the results reported in the associated research paper.

---

## 1. Purpose of this Repository
This repository enables reviewers and researchers to:

- Run the SENSOR tool **locally**, without relying on the deployed online system
- Inspect the end-to-end annotation and classification workflow
- Reproduce the behavior of the automated privacy classifier
- Verify annotation outputs and intermediate results

The deployed (hosted) version of SENSOR is **not required** for replication.

---

## 2. Overview of SENSOR
SENSOR supports two user roles:

- **Developer**: manages datasets, assigns annotators, runs model-based annotation, monitors progress, and downloads results
- **Annotator**: labels user reviews according to predefined privacy categories

The tool supports:
- User authentication and role-based dashboards
- Review acquisition and CSV-based annotation workflows
- Human annotation and ML-assisted annotation
- Progress monitoring, agreement measurement, and feedback on model predictions

---

## 3. System Requirements
- Python **3.11**
- Git
- Tested on Windows 11 and Ubuntu 22.04

---

## 4. Clone the Repository
```bash
git clone https://github.com/Abonty18/SENSOR.git
cd SENSOR
```
## 5. Environment Configuration
### 5.1 Create local environment file
A template file .env.example is provided.

Linux / macOS
```bash
cp .env.example .env
```
Windows (PowerShell)
```bash
Copy-Item .env.example .env
```

### 5.2 Variables to review in .env
Open .env and review the following variables.

#### (A) Required

SECRET_KEY=change-this-to-any-random-string

Generate one with `python -c "import secrets; print(secrets.token_hex(32))"`.
The app refuses to start without it unless `REPLICATION_MODE=true` or `FLASK_DEBUG=true`.
Do not run with `FLASK_DEBUG=true` on a server others can reach: the debugger can run code.

#### (B) Database (default – no setup required)
DATABASE_URL=sqlite:///annotations.db

The default SQLite configuration is sufficient for replication.

#### (C) Email configuration (optional)
Email settings are only required for annotator invitations.
They may be left empty for basic replication and model-based evaluation.

## 6. Install Dependencies
### 6.1 Create a virtual environment
```bash
python -m venv .venv
```
Activate it:
#### Windows (PowerShell)

```
. .venv\Scripts\Activate.ps1
```
### Linux / macOS
```
source .venv/bin/activate
```
### 6.2 Install Python dependencies
```
pip install --upgrade pip
pip install -r requirements.txt
```
## 7. Run SENSOR Locally
Start the application using:
```
python -m flask --app app db upgrade
python -m flask --app app run --host=127.0.0.1 --port=8080
```
The application will be available at:

http://localhost:8080

System health endpoint:

http://localhost:8080/health

## 8. Using SENSOR for Replication
### 8.1 User roles
- Register as Developer to upload datasets, run model-based annotation, and download results
- Register as Annotator to label assigned review files


### 8.2 Annotation categories
User reviews are classified into:

- Privacy-related feature requests
- Privacy-related bug reports
- Privacy-irrelevant reviews

### 8.3 Model-based annotation
SENSOR annotates reviews with a scikit-learn model stored in `models/`
(by default the linear SVM, `SVM_noSVD_8651_121374.dill`). Before prediction,
each review goes through `text_preprocessing.py`, the same preprocessing that
built the training data, so the tool gives the paper's results:

```bash
python scripts/evaluate_model.py path/to/test_1594.csv   # prints accuracy and macro-F1
```

To use another model, set `MODEL_PATH` (and `MODEL_NAME`, the name shown to users,
and `MODEL_NOTE`, the accuracy note shown after model annotation).

**How far to trust the labels.** About a quarter of the training data, and three
quarters of its feature requests, are written feedback rather than Google Play
reviews. On the 1,194 Google Play reviews of the test set the default SVM reaches
0.733 macro-F1, and only 0.475 F1 on privacy feature requests (0.854 and 0.842 on
the whole test set). The tool shows this note after each model run, and
developers should check model-labelled feature requests by hand.
Developers can:
- Run model-based annotation on uploaded datasets
- Inspect predicted labels
- Download model-annotated CSV files
- Provide feedback by marking disagreements

## 9 Important replication note

### Fix “no such table: user” (SQLite)

If you see this error during login/register:

> sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: user

it means the database tables were not created yet *or* the app is using a different SQLite file than the one you migrated.

#### ✅ Step 1 — Run migrations (creates tables)
Stop the server if it is running (*CTRL + C*), then run:

```bash
python -m flask --app app db upgrade
```

#### ✅ Step 2 — Restart the server
```
python -m flask --app app run --host=127.0.0.1 --port=8080
```

#### ✅ Step 3 — If the error still happens: ensure your app uses the same SQLite file

Open your .env and set an explicit database file path (recommended on Windows):

DATABASE_URL=sqlite:////absolute/path/to/SENSOR/annotations.db  (Windows: sqlite:///C:/path/to/SENSOR/annotations.db)


Then run again:
```
python -m flask --app app db upgrade
python -m flask --app app run --host=127.0.0.1 --port=8080
```

After this, login/register should work normally.
### Input File Format (Required)

SENSOR is trained for **user-generated app store reviews**. Upload data as **`.csv`** or **`.xlsx`** with **one review per row**.

#### Accepted formats
- **Preferred:** a column named **`content`** containing the review text  
- **Fallback:** if `content` is missing, SENSOR uses the **3rd column** (only if the file has **≥ 3 columns**)


---

### Review Scraping (Built-in)

Developers can **scrape Google Play reviews directly inside SENSOR** by providing:
- **App ID**
- **Start date** and **end date**
- **Max reviews** (1 to 5,000; default 1,000). Newest reviews come first, so a
  narrow date range with many reviews returns only the most recent ones.

SENSOR downloads the reviews as a CSV, which you can then upload for **human annotation** or **model-based annotation**.

### Demo accounts

`flask --app app seed-demo` creates one Developer and two Annotators with a
file of 20 sample reviews, so the whole workflow can be tried without
registering. Set `DEMO_PASSWORD` first (at least 8 characters).

| Role | Email |
|---|---|
| Developer | demo-developer@example.com |
| Annotator | demo-annotator1@example.com |
| Annotator | demo-annotator2@example.com |

`flask --app app seed-demo --reset` removes everything visitors did with these
accounts and restores the sample file.

### Hosting on Hugging Face Spaces

1. Create a Space with the **Docker** SDK.
2. Push this repository to the Space, replacing its `README.md` with
   `deploy/huggingface/README.md` (the Space reads its settings from it).
3. In the Space's **Settings → Variables and secrets**, add the secrets
   `SECRET_KEY`, `DATABASE_URL` (a Postgres database, for example Neon),
   `DEMO_PASSWORD` and, for email invitations and sign-up codes,
   `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER`.

On start, the container applies database migrations, creates the demo
accounts (if `DEMO_PASSWORD` is set) and serves the app on port 8080.

## 10. Running the tests
```bash
pip install -r requirements-dev.txt
python -m pytest
```
The tests cover Cohen's kappa, file access rules, the model-feedback download, OTP sign-up, review preprocessing, the scraper limit and the demo accounts.

A sample input file is in `examples/sample_reviews.csv`.

## 11. Limitations
The tool is provided as a research prototype

This repository focuses on replicability rather than production scalability

Results may vary if different datasets are used

