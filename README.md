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


5. Environment Configuration
5.1 Create local environment file

A template file .env.example is provided.

Linux / macOS

cp .env.example .env


Windows (PowerShell)

Copy-Item .env.example .env

5.2 Variables to review in .env

Open .env and review the following variables.

(A) Required
SECRET_KEY=change-this-to-any-random-string

(B) Database (default – no setup required)
DATABASE_URL=sqlite:///annotations.db


The default SQLite configuration is sufficient for replication.

(C) Email configuration (optional)

Email settings are only required for annotator invitations.
They may be left empty for basic replication and model-based evaluation.

6. Install Dependencies
6.1 Create a virtual environment
python -m venv .venv


Activate it:

Windows

. .venv\Scripts\Activate.ps1


Linux / macOS

source .venv/bin/activate

6.2 Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

7. Run SENSOR Locally

Start the application using:

python -m flask --app app run --debug --host=0.0.0.0 --port=8080


The application will be available at:

http://localhost:8080

System health endpoint:

http://localhost:8080/health

8. Using SENSOR for Replication
8.1 User roles

Register as Developer to upload datasets, run model-based annotation, and download results

Register as Annotator to label assigned review files

For replication purposes, a single Developer account is sufficient.

8.2 Annotation categories

User reviews are classified into:

Privacy-related feature requests

Privacy-related bug reports

Privacy-irrelevant reviews

8.3 Model-based annotation

SENSOR integrates an automated annotation option based on an ML model (GRACE framework).
Developers can:

Run model-based annotation on uploaded datasets

Inspect predicted labels

Download model-annotated CSV files

Provide feedback by marking disagreements

⚠️ Important replication note
The classifier is trained on user reviews.
If all uploaded inputs are classified as non-privacy:

Verify that the uploaded files follow the same format as the datasets used in the paper

Ensure the content consists of user reviews rather than abstract requirement statements

9. Replication Notes (For Reviewers)

No account creation on a hosted system is required

All computation runs locally

Model artifacts used in the evaluation are included

Outputs can be inspected via downloaded CSV files and the local database

10. Limitations

The tool is provided as a research prototype

This repository focuses on replicability rather than production scalability

Results may vary if different datasets are used

11. Contact

For questions related to replication or usage:

Corresponding author: Dr. Kabir


---

## Why this README is now **RE-safe**
- ✔ Explains **what SENSOR does**, not just how to run it  
- ✔ Clarifies **how reviewers should use it correctly**  
- ✔ Explicitly frames the repo as a **replication package**  
- ✔ Addresses the editor’s concern about misuse and non-replicable results  

---

### Strong next step (optional, but highly recommended)
For resubmission, RE will still expect **artifacts**, not just code.  
If you want, I can help you next to:

- Design a **`replication/` folder** (datasets + outputs)
- Write a **Replication Guide (1 page)** for appendix
- Draft a **response-to-editor paragraph** explaining how replicability is now addressed

Just tell me what you want to tackle next.
