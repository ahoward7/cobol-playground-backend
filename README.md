# COBOL Service Setup

This Django service provides API endpoints for compiling and executing COBOL programs using GnuCOBOL.

## Prerequisites

1. **Python 3.8+**
2. **Poetry** - Install using:
   ```bash
   # macOS/Linux
   curl -sSL https://install.python-poetry.org | python3 -
   
   # Windows (PowerShell)
   (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
   
   # Or via pip
   pip install poetry
   ```
3. **GnuCOBOL compiler** - Install using:
   ```bash
   # macOS
   brew install gnu-cobol
   
   # Ubuntu/Debian
   sudo apt-get install gnucobol
   
   # Windows (using MSYS2)
   pacman -S mingw-w64-x86_64-gnucobol
   ```

## Setup Instructions

1. **Navigate to project directory:**
   ```bash
   cd cobol-service
   ```

2. **Install dependencies using Poetry:**
   ```bash
   poetry install
   ```

3. **Activate the virtual environment:**
   ```bash
   poetry shell
   ```

4. **Run migrations:**
   ```bash
   poetry run python manage.py migrate
   ```

5. **Start the service:**
   ```bash
   poetry run python manage.py runserver 8000
   ```

## API Endpoints

### 1. Compile and Run COBOL (Recommended)
- **URL:** `POST /api/cobol/compile-and-run/`
- **Description:** Compiles and immediately executes COBOL source code
- **Request Body:**
  ```json
  {
    "source_code": "IDENTIFICATION DIVISION.\nPROGRAM-ID. HELLO.\nPROCEDURE DIVISION.\nDISPLAY 'Hello, World!'.\nSTOP RUN.",
    "program_name": "hello_world",
    "input_data": "optional input"
  }
  ```

### 2. Compile Only
- **URL:** `POST /api/cobol/compile/`
- **Description:** Compiles COBOL source code only
- **Request Body:**
  ```json
  {
    "source_code": "COBOL source code here",
    "program_name": "optional_name"
  }
  ```

### 3. Execute Only
- **URL:** `POST /api/cobol/execute/`
- **Description:** Executes a previously compiled program
- **Request Body:**
  ```json
  {
    "executable_path": "/path/to/executable",
    "input_data": "optional input"
  }
  ```

## Environment Variables

Create a `.env` file in the cobol-service directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
COBOL_COMPILER_PATH=cobc
DJANGO_SERVICE_URL=http://localhost:8000
```

## Example COBOL Programs

### Hello World
```cobol
IDENTIFICATION DIVISION.
PROGRAM-ID. HELLO.

PROCEDURE DIVISION.
DISPLAY 'Hello, World!'.
STOP RUN.
```

### Simple Calculator
```cobol
IDENTIFICATION DIVISION.
PROGRAM-ID. CALCULATOR.

DATA DIVISION.
WORKING-STORAGE SECTION.
01 NUM1 PIC 9(3).
01 NUM2 PIC 9(3).
01 RESULT PIC 9(4).

PROCEDURE DIVISION.
MOVE 10 TO NUM1.
MOVE 20 TO NUM2.
ADD NUM1 TO NUM2 GIVING RESULT.
DISPLAY 'Result: ' RESULT.
STOP RUN.
```

## Testing the Service

You can test the service using curl:

```bash
curl -X POST http://localhost:8000/api/cobol/compile-and-run/ \
  -H "Content-Type: application/json" \
  -d '{
    "source_code": "IDENTIFICATION DIVISION.\nPROGRAM-ID. HELLO.\nPROCEDURE DIVISION.\nDISPLAY \"Hello, World!\".\nSTOP RUN."
  }'
```

## Integration with Nuxt

The Nuxt application can call the COBOL service through the `/api/cobol` endpoint:

```javascript
// Example from frontend
const response = await $fetch('/api/cobol', {
  method: 'POST',
  body: {
    source_code: 'your COBOL code here',
    program_name: 'my_program'
  }
})
```