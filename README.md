# Terminal Ping Pong (Better than Sudoku)

A Python-based terminal ping pong game/application.

## Features

- Terminal-based interface
- Easy setup with virtual environment
- Simple `.bat` launcher for Windows

## Requirements

- Python 3.10+ (tested on 3.12 and 3.13)
- On Windows `windows-curses` is installed from `requirements.txt` (on Linux/macOS curses is built in)

Check your Python version:

```bash
python --version
```

## Installation

### 1. Clone the repository

### 2. Create a virtual environment

#### Windows

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

#### Windows (CMD / PowerShell)

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Project

### Option 1: Using the batch file (Windows)

Simply run (it creates `.venv` and installs the dependencies if needed):

```bash
start.bat
```

### Option 2: Run manually

```bash
python main.py
```

## Project Structure

```txt
project-folder/
│── main.py            # Main application entry point
│── requirements.txt   # Python dependencies
│── start.bat          # Windows launcher
│── README.md
```

## Notes

- Install dependencies using `requirements.txt`.
- If you encounter issues, ensure Python is added to PATH.

## License

MIT