
# 📁 Smart Folder Organizer & Duplicate File Guard

<p align="center">
  A Python-powered file management tool that automatically organizes files, detects duplicates, and monitors folders in real time.
</p>

<p align="center">
  ![Python](https://img.shields.io/badge/Python-3.10.11-blue?logo=python)
  ![Standard Library](https://img.shields.io/badge/Dependencies-Zero-success)
  ![OOP](https://img.shields.io/badge/Design-OOP-orange)
  ![Platform](https://img.shields.io/badge/Platform-Cross--Platform-lightgrey)
</p>

---

## 🚀 Overview

Smart Folder Organizer & Duplicate File Guard is a Python-based automation tool designed to simplify file management and eliminate unnecessary duplicate files.

It automatically categorizes files based on their extensions, detects exact duplicates using SHA-256 content hashing, and continuously monitors directories for newly added files.

The application also includes dry-run previews, collision-safe filename handling, JSON-based session history, and an undo mechanism to restore previously moved files.

**Built entirely using Python's standard library — no external dependencies required.**

---

## ✨ Features

- 📂 **Automatic File Organization** – Categorizes files into eight predefined categories.
- 🔍 **SHA-256 Duplicate Detection** – Identifies identical files even when their filenames differ.
- ⚡ **Real-Time Monitoring** – Automatically detects and processes newly added files.
- ↩️ **Undo Functionality** – Restores files moved during the last recorded session.
- 👁️ **Dry-Run Mode** – Previews operations without modifying the filesystem.
- 🛡️ **Collision Handling** – Prevents accidental file overwriting using unique filenames.
- ⏳ **Incomplete Download Filtering** – Ignores `.crdownload`, `.part`, and `.tmp` files.
- 📝 **Activity Logging** – Maintains timestamped logs of file operations.
- 💾 **JSON Session History** – Tracks file movements for recovery.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10.11 | Core Development |
| pathlib | File System Navigation |
| shutil | File Movement |
| hashlib | SHA-256 Hashing |
| json | Session History |
| argparse | CLI Argument Parsing |
| datetime | Timestamp Logging |
| time | Folder Monitoring |

**Architecture:** Object-Oriented Programming (OOP)

**Dependencies:** Python Standard Library Only.

---

## 📂 File Categories

| Category | Supported File Types |
|---|---|
| Images | JPG, JPEG, PNG, GIF, BMP, WEBP, SVG |
| Documents | PDF, DOC, DOCX, TXT, PPT, PPTX |
| Data_Sheets | CSV, XLSX, XLS, JSON, XML |
| Code | PY, JAVA, CPP, C, JS, HTML, CSS |
| Archives | ZIP, RAR, 7Z, TAR, GZ |
| Installers | EXE, MSI, APK, DMG |
| Media | MP3, MP4, WAV, AVI, MKV, MOV |
| Others | All remaining file types |

---

## 📁 Project Structure

```text
smart-folder-organizer/
│
├── smart_organizer.py
├── README.md
├── .gitignore
│
└── demo_files/
    ├── photo.jpg
    ├── photo_copy.jpg
    ├── document.pdf
    ├── data.csv
    ├── script.py
    ├── video.mp4
    └── archive.zip
```

*Category folders, Duplicates, logs, and history files are generated automatically during execution.*

---

## ⚙️ Installation

**1. Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/smart-folder-organizer.git
```

**2. Navigate to the project directory**

```bash
cd smart-folder-organizer
```

**3. Verify Python installation**

```bash
python --version
```

**4. Run the application**

No pip installations or third-party dependencies are required.

---

## ▶️ Usage

### 1. Single Cleanup Mode

Organizes all eligible files in the selected directory.

```bash
python smart_organizer.py --folder demo_files --mode once
```

### 2. Dry-Run Mode

Previews file movements without modifying the filesystem.

```bash
python smart_organizer.py --folder demo_files --mode once --dry-run
```

### 3. Real-Time Watch Mode

Continuously monitors the selected directory for newly added files.

```bash
python smart_organizer.py --folder demo_files --mode watch
```

Press `CTRL + C` to stop monitoring.

### 4. Undo Mode

Restores files moved during the most recent recorded session.

```bash
python smart_organizer.py --folder demo_files --mode undo
```

---

## 🔬 How Duplicate Detection Works

The application uses the SHA-256 cryptographic hashing algorithm to identify files with identical contents.

Instead of comparing filenames, it calculates a content-based hash for each file.

**Example:**

```text
photo.jpg
photo_copy.jpg
photo_backup.jpg
```

If all three files contain identical data, their SHA-256 hashes will match.

The application retains the first encountered copy and moves subsequent matching files into the `Duplicates/` directory.

File contents are processed in 64 KB chunks to reduce memory consumption.

---

## 🛡️ Safety Mechanisms

- Prevents intentional overwriting of existing destination files.
- Ignores incomplete downloads and temporary files.
- Records successful file movements in JSON history.
- Restores files in reverse operation order.
- Supports dry-run previews before actual execution.
- Maintains timestamped application logs.

---

## 📸 Demo

Example execution output:

```text
Starting cleanup. Files found: 7

MOVED: archive.zip
MOVED: data.csv
MOVED: document.pdf
MOVED: photo.jpg

DUPLICATE FOUND: photo_copy.jpg
(matches photo.jpg)

MOVED: script.py
MOVED: video.mp4

Cleanup completed.
```

---

## 🚧 Future Enhancements

- Recursive directory organization.
- SQLite-based transaction history.
- GUI-based file management dashboard.
- Advanced file integrity verification.
- Configurable file categorization rules.
- Storage usage analytics.
- Native filesystem event monitoring.

---

## 🎯 Learning Outcomes

- Object-Oriented Programming in Python.
- Filesystem automation and management.
- Cryptographic hashing and duplicate detection.
- Command-line application development.
- JSON-based state management.
- Exception handling and logging.
- Real-time polling and automation.
- File recovery and collision handling.

---

## 👨‍💻 Author

**Anurag Dash**

MCA Graduate | Generative AI Specialization

Interested in Python Development, AI Engineering, Automation, and Software Development.

---

<p align="center">
  ⭐ If you find this project useful, consider giving it a star!
</p>

<p align="center">
  Built with Python 🐍
</p>
