# SENSOR
**SENSOR** is an ML-enhanced online annotation tool designed to identify privacy-relevant requirements from user reviews of social-media applications.

This repository is provided as a **replication package** to support transparency, verifiability, and reproducibility of the results reported in the associated research paper.

---

## 1. Purpose of this Repository
This repository allows researchers and reviewers to:

- Run the SENSOR tool **locally**, without creating any user account
- Reproduce the classification behavior of the system
- Inspect the ML-based privacy classification pipeline
- Verify intermediate and final outputs reported in the paper

The deployed online version is **not required** for replication.

---

## 2. System Requirements
- Python **3.11**
- Git
- Tested on Windows 11 and Ubuntu 22.04

---

## 3. Clone the Repository
```bash
git clone https://github.com/Abonty18/SENSOR.git
cd SENSOR
4. Environment Configuration
4.1 Create local environment file

The repository includes a template file .env.example.

Create a local .env file:

Linux / macOS
cp .env.example .env
