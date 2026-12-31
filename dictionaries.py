import time
import io
import requests
import csv
import re
from log_output import log

# worksheet deatils
SPREADSHEET_ID = '1_of8GVSOMuHlVFxrc4_P5kKljZSS3Oaz7tgfrBA8D3Y' 
WORKSHEET_GID = '1900833982'
BIG_DICT_AREA = "A5:B6"
SAMLL_DICT_AREA = "A7:B22"

# =========================
# CONNECT TO SPREDSEHET TO DONWLOAD VALUE
# =========================
def read_sheet_any_range(cell_range, SPREADSHEET_ID = SPREADSHEET_ID, WORKSHEET_GID = WORKSHEET_GID, technical_logs=1):
    """
    Pobiera wskazany zakres z publicznego arkusza Google Sheets.
    Nie wymaga credentials.json.

    Przykłady:
        read_sheet_range("B2")
        read_sheet_range("A1:D10")
        read_sheet_range("C5:C20")

    Zwraca listę list, np. [['abc', '123']].
    """

    url = (
        f"https://docs.google.com/spreadsheets/d/"
        f"{SPREADSHEET_ID}/export"
    )

    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(
                url,
                params={
                    "format": "csv",
                    "gid": WORKSHEET_GID
                },
                timeout=(120, 180)
            )

            response.raise_for_status()
            break

        except requests.exceptions.RequestException as e:
            log(
                f"Google Sheets request failed "
                f"({attempt}/{max_attempts}): {e}"
            )

            if attempt == max_attempts:
                log("Unable to download Google Sheets data.")
                return None

            time.sleep(3 * attempt)


    # response = requests.get(
    #     url,
    #     params={
    #         "format": "csv",
    #         "gid": WORKSHEET_GID
    #     },
    #     timeout=30
    # )
    # response.raise_for_status()

    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))

    match = re.fullmatch(
        r"\$?([A-Za-z]+)\$?(\d+)"
        r"(?:\s*:\s*\$?([A-Za-z]+)\$?(\d+))?",
        cell_range
    )

    if not match:
        raise ValueError(f"Nieprawidłowy zakres: {cell_range}")

    def col_number(letters):
        result = 0
        for char in letters.upper():
            result = result * 26 + ord(char) - ord("A") + 1
        return result

    start_col = col_number(match.group(1)) - 1
    start_row = int(match.group(2)) - 1

    end_col = (
        col_number(match.group(3)) - 1
        if match.group(3)
        else start_col
    )
    end_row = (
        int(match.group(4)) - 1
        if match.group(4)
        else start_row
    )

    if end_row < start_row or end_col < start_col:
        raise ValueError("Koniec zakresu nie może poprzedzać początku.")

    result = []

    for row_index in range(start_row, end_row + 1):
        row = rows[row_index] if row_index < len(rows) else []
        result.append([
            row[col] if col < len(row) else ""
            for col in range(start_col, end_col + 1)
        ])

    return result

# =========================
# CONNECT TO SPREDSEHET TO DONWLOAD DICTIONARY
# =========================
def read_sheet_dictionary(cell_range, SPREADSHEET_ID=SPREADSHEET_ID, WORKSHEET_GID=WORKSHEET_GID, technical_logs=1):
    """
    Pobiera zakres z publicznego arkusza Google Sheets
    i zwraca słownik utworzony z dwóch kolumn.

    Pierwsza kolumna -> klucze słownika
    Druga kolumna   -> wartości słownika

    Przykład:
        read_sheet_range("A2:B10")

    Zwraca:
        {'PLAYER_1': '123', 'PLAYER_2': '456'}
    """

    url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export"

    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(
                url,
                params={
                    "format": "csv",
                    "gid": WORKSHEET_GID
                },
                timeout=(120, 180)
            )

            response.raise_for_status()
            break

        except requests.exceptions.RequestException as e:
            log(
                f"Google Sheets request failed "
                f"({attempt}/{max_attempts}): {e}"
            )

            if attempt == max_attempts:
                log("Unable to download Google Sheets data.")
                return None

            time.sleep(3 * attempt)


    # response = requests.get(
    #     url,
    #     params={
    #         "format": "csv",
    #         "gid": WORKSHEET_GID
    #     },
    #     timeout=30
    # )
    # response.raise_for_status()

    rows = list(csv.reader(
        io.StringIO(response.content.decode("utf-8-sig"))
    ))

    match = re.fullmatch(
        r"\$?([A-Za-z]+)\$?(\d+)\s*:\s*\$?([A-Za-z]+)\$?(\d+)",
        cell_range
    )

    if not match:
        raise ValueError(
            f"Nieprawidłowy zakres: {cell_range}. "
            "Użyj formatu np. A2:B10."
        )

    def col_number(letters):
        result = 0
        for char in letters.upper():
            result = result * 26 + ord(char) - ord("A") + 1
        return result

    start_col = col_number(match.group(1)) - 1
    start_row = int(match.group(2)) - 1
    end_col = col_number(match.group(3)) - 1
    end_row = int(match.group(4)) - 1

    if end_row < start_row or end_col < start_col:
        raise ValueError("Koniec zakresu nie może poprzedzać początku.")

    if end_col - start_col != 1:
        raise ValueError(
            "Zakres musi obejmować dokładnie dwie kolumny, np. A2:B10."
        )

    result = {}

    for row_index in range(start_row, end_row + 1):
        row = rows[row_index] if row_index < len(rows) else []

        key = row[start_col].strip() if start_col < len(row) else ""
        value = row[end_col].strip() if end_col < len(row) else ""

        # Pomijamy puste rekordy i rekordy bez klucza.
        if not key and not value:
            continue

        if not key:
            continue

        if key:
            result[key] = value

    return result


# ParameterDictionaryBig_GLOBAL = read_sheet_dictionary(BIG_DICT_AREA)
# ParameterDictionarySmall_GLOBAL = read_sheet_dictionary(SAMLL_DICT_AREA)