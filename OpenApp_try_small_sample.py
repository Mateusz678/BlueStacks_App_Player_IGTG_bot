import sys
import os
from datetime import datetime, timedelta
import psutil
import subprocess
import time
import pyautogui
import pygetwindow as gw
from pathlib import Path
import csv
import io
import requests
import re


LOG_FILE = Path(__file__).resolve().parent / "bot_log.txt"
class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()

sys.stdout = Logger(LOG_FILE)
BASE_DIR = Path(__file__).resolve().parent

# =========================
# CONNECT TO SPREDSEHET TO DONWLOAD VALUE
# =========================
def read_sheet_any_range(cell_range, SPREADSHEET_ID = '1_of8GVSOMuHlVFxrc4_P5kKljZSS3Oaz7tgfrBA8D3Y', WORKSHEET_GID = '1900833982'):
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
def read_sheet_dictionary(cell_range, SPREADSHEET_ID='1_of8GVSOMuHlVFxrc4_P5kKljZSS3Oaz7tgfrBA8D3Y', WORKSHEET_GID='1900833982'):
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

# =========================
# URUCHOMIENIE BLUESTACKS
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
# AKTUALIZACJA GRY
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
        " --instance Pie64"
    ])

    log(f"Waiting 120 seconds for BlueStacks to be launched...")
    time.sleep(60)

    if find_screenshot(UPDATE_GAME_ICON, waiting_time=1):
        (x, y) = find_coordinates(UPDATE_GAME_ICON, waiting_time=1)
        swipe(x, y, x, y, 2, 2)
        if find_screenshot(UPDATE_INFORMATION_BUTTON, waiting_time=1):
            click_button(UPDATE_INFORMATION_BUTTON, waiting_time=2)
            if find_screenshot(UPDATE_MORE_OPTIONS_BUTTON, waiting_time=1):
                click_button(UPDATE_MORE_OPTIONS_BUTTON, waiting_time=1)
                if find_screenshot(UPDATE_APPLICATION_DETAILS_BUTTON, waiting_time=1):
                    click_button(UPDATE_APPLICATION_DETAILS_BUTTON, waiting_time=3)
                    if find_screenshot(UPDATE_UPDATE_BUTTON, waiting_time=1):
                        click_button(UPDATE_UPDATE_BUTTON, waiting_time=180)
                    if find_screenshot(UPDATE_PLAY_GAME_BUTTON, waiting_time=1):
                        click_button(UPDATE_PLAY_GAME_BUTTON, waiting_time=15)

# =========================
# ZNAJDŹ ROZMIAR OKNA
# =========================
def get_bluestacks_geometry():
    windows = gw.getWindowsWithTitle("BlueStacks App Player")

    if not windows:
        log(f"Nie znaleziono okna BlueStacks.")
        return None

    window = windows[0]

    return {
        "left": window.left,
        "top": window.top,
        "width": window.width,
        "height": window.height
    }

# =========================
# ZMIEŃ ROZDZIELCZOŚC OKNA
# =========================
def set_bluestacks_window(x=0, y=0, width=879, height=1032):
    """
    Ustawia pozycję i rozmiar okna BlueStacks.

    x, y      - pozycja lewego górnego rogu okna
    width     - szerokość okna
    height    - wysokość okna
    """

    windows = gw.getWindowsWithTitle("BlueStacks App Player")

    if not windows:
        log(f"Nie znaleziono okna BlueStacks.")
        return False

    window = windows[0]

    # Ustawienie pozycji
    window.moveTo(x, y)

    # Ustawienie rozmiaru
    # window.resizeTo(width, height)

    # print(
    #     f"BlueStacks ustawiony: "
    #     f"pozycja=({x}, {y}), "
    #     f"rozmiar={width}x{height}"
    # )

    return True

# =========================
# ZAMYKANIE BLUESTACKS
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
# SPRAWDZANIE CZY DANY OBRAZ ISTNIEJE
# =========================
def find_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=1):
    """
    Szuka podanego przycisku na ekranie.

    image_path  - ścieżka do obrazka przycisku
    timeout     - maksymalny czas oczekiwania w sekundach
    confidence  - próg podobieństwa obrazu (0.0 - 1.0)

    Zwraca:
        True  - znaleziono i zwrócono 1
        False - nie znaleziono przycisku w określonym czasie i zwrócono 0
    """

    # log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:
                time.sleep(waiting_time)
                return 1
        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    log(f"Unable to find: {image_path}")
    time.sleep(waiting_time)
    return 0

def find_multiple_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=1):
    """
    Szuka podanego przycisku na ekranie.

    image_path  - ścieżka do obrazka przycisku
    timeout     - maksymalny czas oczekiwania w sekundach
    confidence  - próg podobieństwa obrazu (0.0 - 1.0)

    Zwraca:
        True  - znaleziono i zwrócono 1
        False - nie znaleziono przycisku w określonym czasie i zwrócono 0
    """

    # log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateAllOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:
                time.sleep(waiting_time)
                # numb = 0
                # for pos in location:
                #     numb += 1
                return list(location)
        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    log(f"Unable to find: {image_path}")
    time.sleep(waiting_time)
    return 0

# =========================
# POBIERANIE LOKALIZACJI DANEJ IKONY
# =========================
def get_screenshot_shapes(image_path, timeout=10, confidence=0.8, waiting_time=1):
    """
    Szuka podanego przycisku na ekranie.

    image_path  - ścieżka do obrazka przycisku
    timeout     - maksymalny czas oczekiwania w sekundach
    confidence  - próg podobieństwa obrazu (0.0 - 1.0)

    Zwraca:
        True  - znaleziono i zwrócono 1
        False - nie znaleziono przycisku w określonym czasie i zwrócono 0
    """

    # log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:
                time.sleep(waiting_time)
                return (location[0].item(), location[1].item(), location[2], location[3])
        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    log(f"Unable to find: {image_path}")
    time.sleep(waiting_time)
    return 0

# =========================
# KLIKANIE PRZYCISKU ZE SCREENA
# =========================
def click_button(image_path, timeout=10, confidence=0.8, waiting_time=0.5):
    """
    Szuka podanego przycisku na ekranie i klika jego środek.

    image_path  - ścieżka do obrazka przycisku
    timeout     - maksymalny czas oczekiwania w sekundach
    confidence  - próg podobieństwa obrazu (0.0 - 1.0)

    Zwraca:
        True  - znaleziono i kliknięto przycisk
        False - nie znaleziono przycisku w określonym czasie
    """

    # log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:
                x, y = location

                # print(f"Found image {image_path}: ({x}, {y})")
                log(f"Clicking {image_path}... ")

                pyautogui.click(x, y)
                time.sleep(waiting_time)
                return True

        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    log(f"Unable to find image: {image_path}")

    return False

# =========================
# KLIKANIE PRZYCISKU ZE SCREENA W KONKRETNYM OBSZARZE
# =========================
def click_button_in_specific_area(image_path, timeout=10, confidence=0.8, waiting_time=0.5, area = (0, 0, 0, 0)):
    """
    Szuka podanego przycisku na ekranie i klika jego środek.

    image_path  - ścieżka do obrazka przycisku
    timeout     - maksymalny czas oczekiwania w sekundach
    confidence  - próg podobieństwa obrazu (0.0 - 1.0)

    Zwraca:
        True  - znaleziono i kliknięto przycisk
        False - nie znaleziono przycisku w określonym czasie
    """

    # log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence,
                region=area
            )

            if location is not None:
                x, y = location

                # print(f"Found image {image_path}: ({x}, {y})")
                log(f"Clicking {image_path}... ")

                pyautogui.click(x, y)
                time.sleep(waiting_time)
                return True

        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    log(f"Unable to find image: {image_path}")

    return False

# =========================
# KLIKANIE I ROBIENIE BACKUPU - SCREENA
# =========================
def click_button_with_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=0.5, directory=''):
    """
    Szuka podanego przycisku na ekranie.

    Po znalezieniu:
    1. wykonuje screenshot,
    2. zapisuje go w folderze SCREENSHOTS,
    3. klika środek przycisku.

    Zwraca:
        True  - znaleziono i kliknięto przycisk
        False - nie znaleziono przycisku w określonym czasie
    """

    log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:

                x, y = location

                # ========================= # ZNALEZIENIE OKNA BLUESTACKS # ========================= 
                windows = gw.getWindowsWithTitle("BlueStacks App Player") 
                
                if not windows: 
                    log(f"Unable to find BlueStacks window.") 
                    return False 
                
                window = windows[0] 
                # Pozycja i rozmiar okna 
                left = window.left 
                top = window.top 
                width = window.width 
                height = window.height 
                # ========================= # SCREENSHOT TYLKO BLUESTACKS # =========================

                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

                directory_path = rf"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\GDA_OPS_RESULTS\{directory}"
                os.makedirs(directory_path, exist_ok=True)
                screenshot_path = os.path.join(directory_path, f"screenshot_{timestamp}.png")
                pyautogui.screenshot( screenshot_path, region=( left, top, width, height ) )
                log(f"Screenshot saved: {screenshot_path}")
                
                time.sleep(2)
                
                log(f"Clicking {image_path}... ")
                pyautogui.click(x, y)
                

                time.sleep(waiting_time)

                return True

        except pyautogui.ImageNotFoundException:
            pass

        

    log(f"Unable to found: {image_path}")

    return False

# =========================
# KLIKANIE
# =========================
def click(x, y, delay=1):
    # log(f"Clicking: X={x}, Y={y}")
    pyautogui.click(x, y)
    time.sleep(delay)

# =========================
# SZUKANIE WSPÓŁRZĘDNYCH ZDJĘCIA
# =========================
def find_coordinates(image_path, timeout=10, confidence=0.8, waiting_time=0.5):
    """
    Szuka podanego przycisku na ekranie.

    Po znalezieniu:
    1. pobiera współrzędne punktu.

    Zwraca:
        (x, y)  - współrzędne punktu
        False - nie znaleziono przycisku w określonym czasie
    """

    log(f"Searching for image: {image_path}")

    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=confidence
            )

            if location is not None:

                x, y = location

                # ========================= # ZNALEZIENIE OKNA BLUESTACKS # ========================= 
                windows = gw.getWindowsWithTitle("BlueStacks App Player") 
                
                if not windows: 
                    log(f"Unable to find BlueStacks window.") 
                    return False 
                
                window = windows[0] 
                # Pozycja i rozmiar okna 
                left = window.left 
                top = window.top 
                width = window.width 
                height = window.height 
                # ========================= # SCREENSHOT TYLKO BLUESTACKS # =========================

                os.makedirs("GDA_OPS_RESULTS", exist_ok=True)

                timestamp = datetime.now().strftime(
                    "%Y-%m-%d_%H-%M-%S"
                )

                return (x, y)

        except pyautogui.ImageNotFoundException:
            pass

        

    log(f"Unable to found: {image_path}")

    return False

# =========================
# SWIPOWANIE
# =========================
def swipe(start_x, start_y, end_x, end_y, duration=0.5, waiting_time=5):
    """
    Symuluje przeciągnięcie palcem.

    start_x, start_y - punkt rozpoczęcia
    end_x, end_y     - punkt zakończenia
    duration         - czas trwania gestu w sekundach
    """

    log(f"Swipe: ({start_x}, {start_y}) -> "
        f"({end_x}, {end_y})")

    pyautogui.moveTo(start_x, start_y, duration=0.1)

    pyautogui.dragTo(
        end_x,
        end_y,
        duration=duration,
        button="left"
    )

    time.sleep(waiting_time)

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(timestamp, "|", message)

# =========================
# GŁÓWNY PROGRAM
# =========================

def main(nIteration=1, toRestart =0, InitialParameterDictionary={}):

    # if (nIteration == 1):
    toRestartInNextRun = toRestart
    vGdaOp_Tuth_turned_on = 0
    vGdaOp_TaG_turned_on = 0
    vGdaOp_DD_turned_on = 0
    vGdaOp_Gotg_turned_on = 0
    vGdaOp_RR_turned_on = 0
    vGdaOp_TiH_turned_on = 0
    vGdaOp_EWA_turned_on = 0
    vGdaOp_WD_turned_on = 0
    iStoreToCheck = 1  
                     
    # if (1==0):
    #     open the game
    ParameterDictionary = InitialParameterDictionary
    
    if int(ParameterDictionary['UPDATE_GAME']) == 1:
        update_game()
    
    start_game()

    if nIteration % int(ParameterDictionary['RESTART_GAME_FREQUENCY']) == 0 or toRestartInNextRun == 1:
        close_game()
        if nIteration % int(ParameterDictionary['RESTART_GAME_FREQUENCY']) == 0:
            log(f"Restart game each 10 iteration...")
        else:
            log(f"There were no matching search in previous iteration. Game will be restarted...")
        start_game()

    if int(ParameterDictionary['GDA_OPS_RUN']) == 1:
        # open GDA HUB
        if find_screenshot(GDA_HUB_IMAGE, timeout=5, waiting_time=0.5):
            click_button(GDA_HUB_IMAGE, waiting_time=1, timeout=3)
            toRestartInNextRun = 0
        
        # open GDA OPS list
        if find_screenshot(GDA_OPS_IMAGE, timeout=5, waiting_time=0.5):
            click_button(GDA_OPS_IMAGE, waiting_time=1, timeout=3)
            toRestartInNextRun = 0

        if find_screenshot(GDA_CLAIM_ALL_IMAGE, timeout=15, waiting_time=2):
            # restart more then one OPS
            click_button(GDA_CLAIM_ALL_IMAGE, waiting_time=10, timeout=15)
            find_screenshot(GDA_RESTART_ALL_IMAGE, confidence=0.6, waiting_time=10)
            click_button_with_screenshot(GDA_RESTART_ALL_IMAGE, confidence=0.6, waiting_time=5, timeout=60, directory='GDA_OPS')
            log(f"Operation rewards collected from multiple GDA Ops.")
            toRestartInNextRun = 0
        else:

            if find_screenshot(SINGLE_CLAIM_IMAGE, timeout=15, waiting_time=1):
                # restart single OP
                click_button(SINGLE_CLAIM_IMAGE, waiting_time=7, timeout=5)
                click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=10, directory='GDA_OPS')
                click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
                click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
                toRestartInNextRun = 0

            # chcemy to zamienić na obsługe tych ikon na górnej belce, kiedy mają już złota obwódkę
            # if find_screenshot(FINISHED_GDA_OP_GOLD_IMAGE, confidence=0.99, timeout=10):
            #     # restart single OP - Turning up the heat
            #     click_button(FINISHED_GDA_OP_GOLD_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from TuTh Op.")
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)

            # if find_screenshot(FINISHED_GDA_OP_RR_IMAGE, confidence=0.95, timeout=10):
            #     # restart single OP
            #     click_button(FINISHED_GDA_OP_RR_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from WD Op.")
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)

            # ad same thig fot TiH
            # ...

            if int(ParameterDictionary['GDA_OPS_MOD']) == 2 and find_screenshot(FINISHED_GDA_OP_SCHOOLSOUT_IMAGE, confidence=0.95, timeout=10):
                # restart single OP
                click_button(FINISHED_GDA_OP_SCHOOLSOUT_IMAGE, waiting_time=7, timeout=5)
                click_button_with_screenshot(PLAY_AGAIN_WITH_TICKET_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
                # click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
                log(f"Operation rewards collected from Schools Out Op.")
                click_button(BATTLE_IMAGE, waiting_time=3, timeout=10)
                click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=15)
                toRestartInNextRun = 0
                
            # if vGdaOp_WD_turned_on == 0 and find_screenshot(FINISHED_GDA_OP_WD_IMAGE, confidence=0.95, timeout=10):
            #     # restart single OP
            #     click_button(FINISHED_GDA_OP_WD_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from WD Op.")
            #     vGdaOp_WD_turned_on = 1
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
            #     toRestartInNextRun = 0
            
            # if vGdaOp_TiH_turned_on == 0 and find_screenshot(FINISHED_GDA_OP_TIH_IMAGE, confidence=0.95, timeout=10):
            #     # restart single OP
            #     click_button(FINISHED_GDA_OP_TIH_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from GOTG Op.")
            #     vGdaOp_TiH_turned_on = 1
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
            #     toRestartInNextRun = 0

            # if vGdaOp_Gotg_turned_on == 0 and find_screenshot(FINISHED_GDA_OP_GOTG_IMAGE, confidence=0.95, timeout=10):
            #     # restart single OP
            #     click_button(FINISHED_GDA_OP_GOTG_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from GOTG Op.")
            #     vGdaOp_Gotg_turned_on = 1
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
            #     toRestartInNextRun = 0

            # if vGdaOp_EWA_turned_on == 0 and find_screenshot(FINISHED_GDA_OP_EWA_IMAGE, confidence=0.95, timeout=10):
            #     # restart single OP
            #     click_button(FINISHED_GDA_OP_EWA_IMAGE, waiting_time=7, timeout=5)
            #     click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=15, directory='GDA_OPS')
            #     click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
            #     log(f"Operation rewards collected from EWA Op.")
            #     vGdaOp_EWA_turned_on = 1
            #     click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
            #     toRestartInNextRun = 0

            

            # if find_screenshot(GDA_CLAIM_ALL_IMAGE, timeout=15):
            #     # restart more then one OPS
            #     click_button(GDA_CLAIM_ALL_IMAGE, waiting_time=10, timeout=15)
            #     click_button_with_screenshot(GDA_RESTART_ALL_IMAGE, confidence=0.6, waiting_time=5, timeout=60, directory='GDA_OPS')
            #     log(f"Operation rewards collected from multiple GDA Ops.")
            #     toRestartInNextRun = 0

            if int(ParameterDictionary['GDA_OPS_MOD']) == 1 and find_screenshot(EMPTY_SLOT_GDA_OP_IMAGE, timeout=15):
                iStop = 0
                while iStop < 5 and find_screenshot(START_IMAGE, timeout=15, waiting_time=1):
                    # run if there is not runned OP
                    click_button(START_IMAGE, waiting_time=7, timeout=5)
                    click_button(BATTLE_IMAGE, waiting_time=7)
                    click_button(GDA_BACK_IMAGE, waiting_time=3)
                    toRestartInNextRun = 0
                    iStop += 1
                
                iStop = 0
                if find_screenshot(TUTH_SCROLL_COORD_IMAGE, timeout=10, waiting_time=1):
                    (x_s, y_s) = find_coordinates(TUTH_SCROLL_COORD_IMAGE)
                else:
                    (x_s, y_s) = (392, 262)
                if find_screenshot(DD_SCROLL_COORD_IMAGE, timeout=10, waiting_time=1):
                    (x_e, y_e) = find_coordinates(DD_SCROLL_COORD_IMAGE)
                else: 
                    (x_e, y_e) = (397, 594)
                while iStop < 8 and find_screenshot(EMPTY_SLOT_GDA_OP_IMAGE, timeout=15):
                    toRestartInNextRun = 0
                    swipe(x_e, y_e, x_s, y_s, duration=0.5)

                    while vGdaOp_RR_turned_on == 0 and find_screenshot(GDA_OP_RR_BANNER_IMAGE, timeout=10, confidence=0.95, waiting_time=1):
                        # run if there is not runned OP
                        click_button(GDA_OP_RR_BANNER_IMAGE, waiting_time=7, timeout=5)
                        click_button(BATTLE_IMAGE, waiting_time=7)
                        vGdaOp_RR_turned_on = 1
                        click_button(GDA_BACK_IMAGE, waiting_time=3)
                        toRestartInNextRun = 0
                        break

                    while vGdaOp_TiH_turned_on == 0 and find_screenshot(GDA_OP_TIH_BANNER_IMAGE, timeout=10, confidence=0.95, waiting_time=1):
                        # run if there is not runned OP
                        click_button(GDA_OP_TIH_BANNER_IMAGE, waiting_time=7, timeout=5)
                        click_button(BATTLE_IMAGE, waiting_time=7)
                        vGdaOp_TiH_turned_on = 1
                        click_button(GDA_BACK_IMAGE, waiting_time=3)
                        toRestartInNextRun = 0
                        break

                    while vGdaOp_EWA_turned_on == 0 and find_screenshot(GDA_OP_EWA_BANNER_IMAGE, timeout=10, confidence=0.95, waiting_time=1):
                        # run if there is not runned OP
                        click_button(GDA_OP_EWA_BANNER_IMAGE, waiting_time=7, timeout=5)
                        click_button(BATTLE_IMAGE, waiting_time=7)
                        vGdaOp_EWA_turned_on = 1
                        click_button(GDA_BACK_IMAGE, waiting_time=3)
                        toRestartInNextRun = 0
                        break

                    while vGdaOp_WD_turned_on == 0 and find_screenshot(GDA_OP_WD_BANNER_IMAGE, timeout=10, confidence=0.95, waiting_time=1):
                        # run if there is not runned OP
                        click_button(GDA_OP_WD_BANNER_IMAGE, waiting_time=7, timeout=5)
                        click_button(BATTLE_IMAGE, waiting_time=7)
                        vGdaOp_WD_turned_on = 1
                        click_button(GDA_BACK_IMAGE, waiting_time=3)
                        toRestartInNextRun = 0
                        break

                    while find_screenshot(SINGLE_CLAIM_IMAGE, timeout=15, waiting_time=1):
                        # restart single OP
                        click_button(SINGLE_CLAIM_IMAGE, waiting_time=7, timeout=5)
                        click_button_with_screenshot(PLAY_AGAIN_IMAGE, waiting_time=7, timeout=10, directory='GDA_OPS')
                        click_button(BATTLE_IMAGE, waiting_time=7, timeout=10)
                        click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
                        toRestartInNextRun = 0
                        break
                    iStop+=1

    

    return toRestartInNextRun

# =========================
# KONFIGURACJA
# =========================
if 1==1:
    BLUESTACKS_PATH = r"C:\Program Files\BlueStacks_nxt\HD-Player.exe"
    MAIN_LOADING_SCREEN_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\MAIN_LOADING_SCREEN.png"
    CLOSE_AD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\CLOSE_ADD_X_BUTTON.png"
    CLOSE_ADD_APPROVE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\CLOSE_ADD_X_BUTTON_APPROVE.png"
    ADVERTISEMENT_LABEL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ADVERTISEMENT_CHECK.png"
    GDA_BACK_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BACK_BUTTON.png"
    BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\BATTLE_BUTTON.png"
    SHOP_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SHOP_BUTTON.png"
    START_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\START_BUTTON.png"
    RESTART_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\RESTART_BUTTON.png"
    SERVER_ISSUE_RESTART_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SERVER_ISSUE_RESTART.png"
    CAMPAIGN_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\CAMPAIGN_BUTTON.png"
    FULL_USER_REWARD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FULL_USER_REWARDS.png"
    FULL_USER_REWARD_CLAIM_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FULL_USER_REWARDS_CLAIM_BUTTON.png"
    SOCIAL_HUB_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SOCIAL_HUB_BUTTON.png"

    GDA_HUB_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_HUB_BUTTON.png"
    GDA_OPS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OPS_BUTTON.png"
    GDA_CLAIM_ALL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\CLAIM_ALL_BUTTON.png"
    GDA_RESTART_ALL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\RESTART_ALL_BUTTON.png"
    FINISHED_GDA_OP_GOLD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GFA_OP_GOLD_ICON.png"
    FINISHED_GDA_OP_RR_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GDA_OP_RR_ICON.png"
    FINISHED_GDA_OP_EWA_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GDA_OP_EWA_ICON.png"
    FINISHED_GDA_OP_WD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GDA_OP_WD_ICON.png"
    FINISHED_GDA_OP_GOTG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GFA_OP_GOTG_ICON.png"
    FINISHED_GDA_OP_TIH_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GFA_OP_TIH_ICON.png"
    FINISHED_GDA_OP_SCHOOLSOUT_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\FINISHED_GFA_OP_SCHOOLSOUT_ICON.png"
    EMPTY_SLOT_GDA_OP_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\EMPTY_SLOT_FOR_GDA_OP_ICON.png"
    TUTH_SCROLL_COORD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_TUTH_FOR_SCROLL.png"
    THOTG_SCROLL_COORD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_THOTG_FOR_SCROLL.png"
    DD_SCROLL_COORD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_DD_FOR_SCROLL.png"
    GDA_OP_RR_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_RR_WITH_START.png"
    GDA_OP_TIH_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_TIH_WITH_START.png"
    GDA_OP_EWA_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_EWA_WITH_START.png.png"
    GDA_OP_WD_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_OP_BANNER_WD_WITH_START.png.png"
    GDA_EVENTS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENTS_BUTTON.png"
    GDA_EVENT_GDA_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_GDA_BANNER.png"
    GDA_EVENT_FWB_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_FWB_BANNER.png"
    GDA_EVENT_ED_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_ED_BANNER.png"
    GDA_EVENT_RANK_UP_TAB_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_RAUNK_UP_TAB.png"
    GDA_EVENT_RANK_UP_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_RAUNK_UP_BUTTON.png"
    GDA_EVENT_PREBATTLE_UP_TAB_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_PREBATTLE_TAB.png"
    GDA_EVENT_ACTIVE_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_ACTIVE_BATTLE_BUTTON.png"
    GDA_EVENT_AUTOFILL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_AUTOFILL_BUTTON.png"
    GDA_EVENT_INACTIVE_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_INACTIVE_BATTLE_BUTTON.png"
    GDA_EVENT_CLAIM_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\GDA_EVENT_CLAIM_BUTTON.png"
    SINGLE_CLAIM_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\SINGLE_CLAIM_BUTTON.png"
    PLAY_AGAIN_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\PLAY_AGAIN_BUTTON.png"
    PLAY_AGAIN_WITH_TICKET_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GDA_EVENT\PLAY_AGAIN_BUTTON_WITH_TICKET.png"
            
    BOSS_RAID_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_BUTTON.png"
    BOSS_RAID_OTHER_USERS_REWARDS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_OTHER_USERS_REWARDS_BUTTON.png"
    BOSS_RAID_BATTLE_FIRST_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_BATTTLE_FIRST_BUTTON.png"
    BOSS_RAID_BATTLE_AUTOFILL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_BATTLE_AUTOFILL_BUTTON.png"
    BOSS_RAID_START_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_START_BATTLE_BUTTON.png"
    BOSS_RAID_CLAIM_OWN_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_CLAIM_OWN_BATTLE_BUTTON.png"
    BOSS_RAID_BACK_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BOSS_RAID\BOSS_RAID_BACK_BUTTON.png"

    ALLIANCES_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCES_BUTTON.png"
    ALLIANCE_UPDATE_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCE_UPDATE_BANNER.png"
    ALLIANCE_UPDATE_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCE_UPDATE_BUTTON.png"
    ALLIANCES_BACK_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCES_BACK_BUTTON.png"
    ALLIANCES_FIRST_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCE_FIRST_BATTLE_BUTTON.png"
    ALLIANCES_LAST_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCE_LAST_BATTLE_BUTTON.png"
    ALLIANCES_CLAIM_BATTLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCE_CLAIM_BATTLE_BUTTON.png"
    ALLIANCES_WAVES_REWARDS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCES_WAVES_REWARDS.png"
    ALLIANCES_WAVES_REWARDS_CLAIM_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\ALLIANCE\ALLIANCES_WAVES_REWARDS_CLAIM.png"

    FRIENDS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_BUTTON.png"
    FRIENDS_CLAIM_ALL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_CLAIM_ALL_BUTTON.png"
    FRIENDS_CLAIM_ALL_2_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_CLAIM_ALL_2_BUTTON.png"
    FRIENDS_CLAIM_SINGLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_CLAIM_SINGLE_BUTTON.png"
    FRIENDS_CLAIMnSEND_SINGLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_CLAIM&SEND_SINGLE_BUTTON.png"
    FRIENDS_TAP_TO_CONTINUE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_TAP_TO_CONTINUE_BUTTON.png"
    FRIENDS_5_NEW_DAYS_REWARD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_5_NEW_DAYS_REWARD_BUTTON.png"
    FRIENDS_5_NEW_DAYS_REWARD_CLOSE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\FRIENDS\FRIENDS_5_NEW_DAYS_REWARD_CLOSE_BUTTON.png"

    STORE_WITH_FREE_STAFF_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_WITH_FREE_STAFF.png"
    STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF.png"
    STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF.png"
    STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_TIME_LIMITED_TAB__DAILY_FREE_GEMS.png"
    STORE_TIME_LIMITED_TAB__DAILY_TAB_TO_CONTINUE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_TIME_LIMITED_TAB__DAILY_TAB_TO_CONTINUE.png"
    STORE_FREE_INFO_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_FREE_INFO.png"
    STORE_BACK_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\GEMS_REWARDS\STORE_BACK.png"

    SHOPS_EQUIPMENT_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SHOPS\SHOPS_EQUIPMENT_BANNER.png"
    SHOPS_EQUIPMENT_ON_LIST_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SHOPS\SHOPS_EQUIPMENT_ON_LIST.png"
    SHOP_EQUIPMENT_BUY_VIA_GOLD_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SHOPS\SHOP_EQUIPMENT_BUY_VIA_GOLD_BUTTON.png"
    SHOPS_EQUIPMENT_TAP_TO_CONTINUE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\SHOPS\SHOPS_EQUIPMENT_TAP_TO_CONTINUE.png"

    LLOD_EVENT_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_BANNER.png"
    LLOD_EVENT_BUY_ALL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_FREE_BUTTON.png"
    LLOD_EVENT_REFRESH_NOW_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_REFRESH_NOW_BUTTON.png"
    LLOD_EVENT_TAP_TO_CONTINOU_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_TAP_TO_CONTINUE_BUTTON.png"
    LLOD_EVENT_CLOSE_SHOP_LVL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_CLOSE_SHOP_LVL.png"
    LLOD_EVENT_FREE_FEFRESH_CHECK_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\LLOD_EVENT\LLOD_EVENT_FREE_RESFRESH_CHECK.png"

    BLACK_MARKET_EVENT_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\EVENT_BANNER.png"
    BLACK_MARKET_THRAGG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\THRAGG_ICON.png"
    BLACK_MARKET_THRAGG_WITH_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\THRAGG_WITH_PURCHASE_BUTTON.png"
    BLACK_MARKET_ANISSA_WITH_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\ANISSA_WITH_PURCHASE_BUTTON.png"
    BLACK_MARKET_PURCHASE_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\PURCHASE_BUTTON.png"
    BLACK_MARKET_TAP_TO_CONTINUE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\BLACK_MARKET_SHOP\TAP_TO_CONTINUE.png"

    NEW_HERO_EVENT_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\MOHAWEMARK\NEW_HERO_EVENT_BANNER.png"
    NEW_HERO_EVENT_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\MOHAWEMARK\NEW_HERO_IMAGE_BIG.png"
    NEW_HERO_EVENT_IMAGE_SMALL = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\MOHAWEMARK\NEW_HERO_IMAGE_SMALL.png"
    NEW_HERO_EVENT_PURCHASE_ALL_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\PURCHASE_ALL_BUTTON.png"
    NEW_HERO_EVENT_PURCHASE_ONE_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\PURCHASE_ONE_BUTTON.png"
    NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\EVENT_NEW_HERO_EVENT\TAP_TO_CONTINOU_BUTTON.png"
    
    WISH_EVENT_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\CHRISTMAS\BANNER.png"
    WISH_EVENT_5XMAINREWARD_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\CHRISTMAS\5XMAINREWARD.png"
    WISH_EVENT_1XMAINREWARD_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\CHRISTMAS\1XMAINREWARD.png"
    WISH_EVENT_EQUIPMENT_TICKET_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\EQUIPMENT_TICKET_BIG.png"
    WISH_EVENT_BURGER_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\BURGER_BIG.png"
    WISH_EVENT_DEBBIE_WINE_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\DEBBIE_WINE_BIG.png"
    WISH_EVENT_SR_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\SR_BIG.png"
    WISH_EVENT_MoMARK_BIG_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\MoMARK_BIG.png"
    WISH_EVENT_BUY_SINGLE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\BUY_SINGLE.png"
    WISH_EVENT_BUY_ALL_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\BUY_ALL.png"
    WISH_EVENT_TAP_TO_CONTINUE_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\WISH_EVENT\TAP_TO_CONTINUE.png"

    UPDATE_GAME_ICON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\GAME_ICON_INBLUESTACK_APP.png"
    UPDATE_INFORMATION_BUTTON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\ICON_INFORMATION_BUTTON.png"
    UPDATE_MORE_OPTIONS_BUTTON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\MORE_OPTIONS_BUTTON.png"
    UPDATE_APPLICATION_DETAILS_BUTTON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\APPLICATION_DETAILS_BUTTON.png"
    UPDATE_UPDATE_BUTTON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\UPDATE_BUTTON.png"
    UPDATE_PLAY_GAME_BUTTON = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\UPDATE\PLAY_GAME_BUTTON.png"
    UPDATE_ADDITIONAL_DOWNLOAD_BANNER_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\ADDITIONAL_DOWNLOAD_BANNER.png"
    UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE = r"C:\Users\mateu\OneDrive\Pulpit\Resources\Python\InvincibleGTG_bot\IMAGES\UPDATE\ADDITIONAL_DOWNLOAD_CONFIRM_BUTTON.png"

# if __name__ == "__main__":
#     main()

if __name__ == "__main__":

    # ParameterDictionary = read_sheet_dictionary("A5:B6")
    # INTERVAL = int(ParameterDictionary['WAITING_TIME']) * 60
    ITERATION = 1
    PREVIOUS_ITERATION = 0
    # ParameterDictionaryBig_default = {'ACTIVE': 1,
    #                                   'WAITING_TIME': 8}
    ParameterDictionaryBig_default = read_sheet_dictionary("A5:B6")
    ParameterDictionarySmall_default = read_sheet_dictionary("A7:B21")
    # print(ParameterDictionarySmall_default)
    # ParameterDictionarySmall =  {'RESTART_GAME_FREQUENCY': 15,
    #                             'COLLECT_CAMPING_REWARD_FREQUENCY': 20,
    #                             'COLLECT_FREE_GEMS_FREQUENCY':25,
    #                             'ALLIANCE_FREQUENCY': 10,
    #                             'CHECK_EVENT_SHOPS': 0,
    #                             'UPDATE_GAME': 0}  

    while True:

        cycle_start = time.time()

        print("\n==============================")
        log(f"STARTING NEW CYCLE #{ITERATION}")
        print("==============================\n")

        ParameterDictionaryBig = read_sheet_dictionary("A5:B6")
        if ParameterDictionaryBig is None:
            log("Unable to load parameters. Get dictionary from backup.")
            ParameterDictionaryBig = ParameterDictionaryBig_default
        else:
            log("Dictionary [big] has been extracted succesfully.")

        ParameterDictionarySmall = read_sheet_dictionary("A7:B21")
        if ParameterDictionarySmall is None:
            log("Unable to load parameters. Get dictionary from backup.")
            ParameterDictionarySmall = ParameterDictionarySmall_default
        else:
            log("Dictionary [small] has been extracted succesfully.")
        
        INTERVAL = int(ParameterDictionaryBig['WAITING_TIME']) * 60

        try:
            if int(ParameterDictionaryBig['ACTIVE']) == 1:
                PREVIOUS_ITERATION = main(nIteration=ITERATION, toRestart=PREVIOUS_ITERATION, InitialParameterDictionary=ParameterDictionarySmall)
            else:
                PREVIOUS_ITERATION = 1
                log(f"For cycle #{ITERATION} there wont be any actions performed. Check configuration parameters in spredsheet...")
        except Exception as e:
            log(f"Issue occurs: {e}")

        elapsed = time.time() - cycle_start

        log(f"Cycle #{ITERATION} took {elapsed:.1f} seconds.")

        ITERATION += 1

        # Obliczenie godziny kolejnego cyklu
        next_run = datetime.now() + timedelta(seconds=INTERVAL)

        log(f"Next cycle starts #{ITERATION} at {next_run.strftime('%H:%M:%S')}")

        time.sleep(INTERVAL)