import psutil
import subprocess
import time
import io
import requests
import csv
import re
from config import SPREADSHEET_ID, WORKSHEET_GID
import config_to_images as image_config
from vision import find_screenshot, find_coordinates, swipe, click_button
from log_output import log


# =========================
# start GTG app
# =========================
def start_game():
    """
    Sprawdza, czy konkretna instancja BlueStacks z grą jest już uruchomiona.
    Jeśli tak - niczego nie uruchamia.
    Jeśli nie - uruchamia grę.
    """

    # print(f"Unable to find BlueStacks window.")
    # log(f"Unable to find BlueStacks window.")

    for process in psutil.process_iter(["name", "cmdline"]):
        try:
            name = process.info["name"]
            cmdline = process.info["cmdline"]

            if name and name.lower() == "hd-player.exe" and cmdline:

                command = " ".join(cmdline)

                if (
                    "--instance Pie64" in command
                    and "com.ubisoft.invincible.guardians.globe.idle.superhero.rpg.battle.afk"
                    in command
                ):
                    log(f"Game is already working.")
                    return

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    log(f"Starting game via BlueStacks...")

    subprocess.Popen([
        r"C:\Program Files\BlueStacks_nxt\HD-Player.exe",
        "--instance",
        "Pie64",
        "--cmd",
        "launchApp",
        "--package",
        "com.ubisoft.invincible.guardians.globe.idle.superhero.rpg.battle.afk",
        "--source",
        "desktop_shortcut"
    ])

    log(f"Waiting 120 seconds for game to be launched...")
    time.sleep(120)

# =========================
# update GTG app
# =========================
def update_game():
    """
    to be added
    Jeśli tak - niczego nie uruchamia.
    Jeśli nie - uruchamia grę.
    """

    close_game()

    log(f"Starting BlueStacks...")

    subprocess.Popen([
        r"C:\Program Files\BlueStacks_nxt\HD-Player.exe",
        " --instance", "Pie64"
    ])

    log(f"Waiting 60 seconds for BlueStacks to be launched...")
    time.sleep(60)

    if find_screenshot(image_config.UPDATE_GAME_ICON, waiting_time=1):
        (x, y) = find_coordinates(image_config.UPDATE_GAME_ICON, waiting_time=1)
        swipe(x, y, x, y, 2, 2)
        if find_screenshot(image_config.UPDATE_INFORMATION_BUTTON, waiting_time=1):
            click_button(image_config.UPDATE_INFORMATION_BUTTON, waiting_time=2)
            if find_screenshot(image_config.UPDATE_MORE_OPTIONS_BUTTON, waiting_time=1):
                click_button(image_config.UPDATE_MORE_OPTIONS_BUTTON, waiting_time=1)
                if find_screenshot(image_config.UPDATE_APPLICATION_DETAILS_BUTTON, waiting_time=1):
                    click_button(image_config.UPDATE_APPLICATION_DETAILS_BUTTON, waiting_time=3)
                    if find_screenshot(image_config.UPDATE_UPDATE_BUTTON, waiting_time=1):
                        click_button(image_config.UPDATE_UPDATE_BUTTON, waiting_time=180)
                    if find_screenshot(image_config.UPDATE_PLAY_GAME_BUTTON, waiting_time=1):
                        click_button(image_config.UPDATE_PLAY_GAME_BUTTON, waiting_time=15)

# =========================
# close GTG app
# =========================
def close_game(waiting_time=20):
    """
    Zamyka instancję BlueStacks Pie64.
    """

    log(f"Checking if game is running...")

    for process in psutil.process_iter(["name", "cmdline"]):
        try:
            name = process.info["name"]
            cmdline = process.info["cmdline"]

            if name and name.lower() == "hd-player.exe" and cmdline:

                command = " ".join(cmdline)

                if (
                    "--instance Pie64" in command
                    and "com.ubisoft.invincible.guardians.globe.idle.superhero.rpg.battle.afk"
                    in command
                ):
                    log(f"Game found. PID: {process.pid}")
                    log(f"Closing game...")

                    process.terminate()

                    try:
                        process.wait(timeout=5)
                        log(f"Game closed successfully.")

                    except psutil.TimeoutExpired:
                        log(f"Game did not close normally. Killing process...")
                        process.kill()

                    return True

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    log(f"Game is not running.")
    time.sleep(waiting_time)
    return False

# =========================
# CONNECT TO SPREDSEHET TO DONWLOAD VALUE
# =========================
def read_sheet_any_range(cell_range, SPREADSHEET_ID = SPREADSHEET_ID, WORKSHEET_GID = WORKSHEET_GID):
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
def read_sheet_dictionary(cell_range, SPREADSHEET_ID=SPREADSHEET_ID, WORKSHEET_GID=WORKSHEET_GID):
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

