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
IMAGES_PATH = BASE_DIR / 'IMAGES'
RESULTS_PATH = BASE_DIR / 'GDA_OPS_RESULTS'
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
        " --instance", "Pie64"
    ])

    log(f"Waiting 60 seconds for BlueStacks to be launched...")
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

                directory_path = RESULTS_PATH / f"{directory}"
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

    toRestartInNextRun = 1

    # geometry = get_bluestacks_geometry()
    # set_bluestacks_window(x=-320, y=0)
    # print(geometry)
    iStop = 0
    # while iStop < 10 and (find_screenshot(SERVER_ISSUE_RESTART_IMAGE, timeout=5) or find_screenshot(RESTART_IMAGE, timeout=5) or find_screenshot(MAIN_LOADING_SCREEN_IMAGE, timeout=5)):
    while iStop < 10 and (find_screenshot(SERVER_ISSUE_RESTART_IMAGE, timeout=5) or find_screenshot(RESTART_IMAGE, timeout=5)):
        # check if game needs to be restarted
        # click_button(SERVER_ISSUE_RESTART_IMAGE, waiting_time=120, timeout=3)
        # click_button(RESTART_IMAGE, waiting_time=120, timeout=1)
        close_game()
        log(f"There is a issue, game will be restarted...")
        start_game()
        iStop += 1

    if find_screenshot(UPDATE_ADDITIONAL_DOWNLOAD_BANNER_IMAGE, timeout=5, waiting_time=0.1) and find_screenshot(UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE, timeout=10, waiting_time=1):
        click_button(UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE, timeout=3, waiting_time=1)
        log(f"Game will be updated...")
        time.sleep(120)

    if find_screenshot(ADVERTISEMENT_LABEL_IMAGE):
        set_bluestacks_window(x=-320, y=0)
        # set_bluestacks_window(x=-879, y=0)
        appArea = (-320, 0, 879, 1032)
    else:
        set_bluestacks_window(x=0, y=0)
        # set_bluestacks_window(x=-320, y=0)
        appArea = (0, 0, 879, 1032)

    iStop = 0
    while iStop < 10 and find_screenshot(CLOSE_AD_IMAGE, timeout=5, waiting_time=0.5):
        # close add and all messages
        click_button(CLOSE_AD_IMAGE, waiting_time=3, timeout=1)
        if find_screenshot(CLOSE_ADD_APPROVE_IMAGE, timeout=5, waiting_time=0.5):
            # click YES, if meet 'Are You sure?' pop-up
            click_button(CLOSE_ADD_APPROVE_IMAGE, waiting_time=3, timeout=1)
        toRestartInNextRun = 0
        iStop += 1
         
    if find_screenshot(CAMPAIGN_IMAGE, timeout=5):
        # go to the main screen
        click_button(CAMPAIGN_IMAGE, waiting_time=1, timeout=1)
        toRestartInNextRun = 0
        # take reawrds
        if nIteration % int(ParameterDictionary['COLLECT_CAMPING_REWARD_FREQUENCY']) == 0 or nIteration == 1:
            if find_screenshot(FULL_USER_REWARD_IMAGE, confidence=0.9, timeout=5, waiting_time=0.5):
                # run if there is possibility
                click_button(FULL_USER_REWARD_IMAGE, waiting_time=1, timeout=5)
                click_button(FULL_USER_REWARD_CLAIM_IMAGE, waiting_time=1, timeout=5)
                log(f"Campain rewards collected.")
                toRestartInNextRun = 0
        
        # take free daily/weekly/monthly gems
        if nIteration % int(ParameterDictionary['COLLECT_FREE_GEMS_FREQUENCY']) == 0 or nIteration == 1:
            iStoreToCheck = 1
            if iStoreToCheck == 1 and find_screenshot(STORE_FREE_INFO_IMAGE, confidence=0.8, waiting_time=1):
                iStoreToCheck = 0
                click_button(STORE_FREE_INFO_IMAGE, confidence=0.7, waiting_time=2)
                if find_screenshot(STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE, confidence=0.8, waiting_time=1):
                    click_button(STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE, confidence=0.7, waiting_time=2)
                    if find_screenshot(STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE, confidence=0.8, waiting_time=1):
                        click_button(STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE, confidence=0.7, waiting_time=2)
                        if find_screenshot(STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE, confidence=0.8, waiting_time=1):
                            click_button(STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE, confidence=0.7, waiting_time=2)
                            click_button_with_screenshot(STORE_TIME_LIMITED_TAB__DAILY_TAB_TO_CONTINUE_IMAGE, confidence=0.7, waiting_time=2, directory='CAMPAIN_PAGE_FREE_STAFF')
                            log(f"Daily gems has been collected")
                # framgnet to odbioru tygodniowych i miesięcznych
                # if ...

                iStop = 0
                while iStop < 5 and find_screenshot(STORE_BACK_IMAGE, waiting_time=1):
                    click_button(STORE_BACK_IMAGE, waiting_time=1)
                    iStop += 1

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

    
    if int(ParameterDictionary['GDA_EVENT_RUN']) == 1:
        # open GDA HUB
        if find_screenshot(GDA_HUB_IMAGE, timeout=5, waiting_time=0.5):
            click_button(GDA_HUB_IMAGE, waiting_time=1, timeout=3)
            toRestartInNextRun = 0
        # open GDA OPS list
        if find_screenshot(GDA_OPS_IMAGE, timeout=5, waiting_time=0.5):
            click_button(GDA_OPS_IMAGE, waiting_time=1, timeout=3)
            toRestartInNextRun = 0
        # go to events tab
        if find_screenshot(GDA_EVENTS_IMAGE, timeout=5, waiting_time=0.5):
            click_button(GDA_EVENTS_IMAGE, waiting_time=1, timeout=3)
            toRestartInNextRun = 0
            if find_screenshot(SINGLE_CLAIM_IMAGE, timeout=15, waiting_time=1):
                # restart operation
                click_button(SINGLE_CLAIM_IMAGE, waiting_time=7, timeout=5)
                click_button_with_screenshot(PLAY_AGAIN_IMAGE, confidence=0.6, waiting_time=7, directory='GDA_EVENTS')
                click_button_with_screenshot(PLAY_AGAIN_WITH_TICKET_IMAGE, confidence=0.6, waiting_time=7, directory='GDA_EVENTS')
                click_button_with_screenshot(GDA_EVENT_CLAIM_BUTTON_IMAGE, confidence=0.8, waiting_time=7, directory='GDA_EVENTS')
                toRestartInNextRun = 0
                if find_screenshot(GDA_EVENT_RANK_UP_TAB_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                    # rank up to higher level
                    click_button(GDA_EVENT_RANK_UP_TAB_IMAGE, waiting_time=7, timeout=5)
                    toRestartInNextRun = 0
                    iStop = 0
                    while iStop < 7 and find_screenshot(GDA_EVENT_RANK_UP_BUTTON_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                        click_button(GDA_EVENT_RANK_UP_BUTTON_IMAGE, waiting_time=5, timeout=5)
                        toRestartInNextRun = 0
                        iStop += 1
                    click_button(GDA_EVENT_PREBATTLE_UP_TAB_IMAGE, waiting_time=7, timeout=5)
                    # dopisać w zasadzie feamgnet o tym autofil jeśli jest puste
                    if find_screenshot(GDA_EVENT_INACTIVE_BATTLE_IMAGE, timeout=15, waiting_time=1):
                        click_button(GDA_EVENT_AUTOFILL_IMAGE, waiting_time=7, timeout=10)
                        toRestartInNextRun = 0
                    click_button(GDA_EVENT_ACTIVE_BATTLE_IMAGE, waiting_time=7, timeout=10)
                click_button(BATTLE_IMAGE, waiting_time=7)
                log(f"Operation rewards collected from GDA Event.")
                toRestartInNextRun = 0
                click_button(GDA_BACK_IMAGE, waiting_time=3)
            # check if it possible to run any of the other GDA Event operation
            elif int(ParameterDictionary['GDA_OPS_MOD']) == 1 and find_screenshot(START_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                if find_screenshot(GDA_EVENT_GDA_BANNER_IMAGE, timeout=15, confidence=0.95, waiting_time=1) or find_screenshot(GDA_EVENT_FWB_BANNER_IMAGE, timeout=15, confidence=0.95, waiting_time=1) or find_screenshot(GDA_EVENT_ED_BANNER_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                    # run if there is possibility
                    click_button(START_IMAGE, waiting_time=7, timeout=5)
                    toRestartInNextRun = 0
                    if find_screenshot(GDA_EVENT_RANK_UP_TAB_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                        # rank up to higher level
                        click_button(GDA_EVENT_RANK_UP_TAB_IMAGE, waiting_time=7, timeout=5)
                        toRestartInNextRun = 0
                        iStop = 0
                        while iStop < 7 and find_screenshot(GDA_EVENT_RANK_UP_BUTTON_IMAGE, timeout=15, confidence=0.95, waiting_time=1):
                            click_button(GDA_EVENT_RANK_UP_BUTTON_IMAGE, waiting_time=5, timeout=5)
                            toRestartInNextRun = 0
                            iStop += 1
                        click_button(GDA_EVENT_PREBATTLE_UP_TAB_IMAGE, waiting_time=7, timeout=5)
                    # dopisać w zasadzie feamgnet o tym autofil jeśli jest puste
                    if find_screenshot(GDA_EVENT_INACTIVE_BATTLE_IMAGE, timeout=15, waiting_time=1):
                        click_button(GDA_EVENT_AUTOFILL_IMAGE, waiting_time=7, timeout=10)
                        toRestartInNextRun = 0
                    click_button(GDA_EVENT_ACTIVE_BATTLE_IMAGE, waiting_time=7, timeout=10)
                    log(f"GDA Event has been launched.")
                    click_button(GDA_BACK_IMAGE, waiting_time=3, timeout=10)
                    toRestartInNextRun = 0
        

    iStop = 0
    while iStop < 8 and find_screenshot(GDA_BACK_IMAGE, waiting_time=0.5):
        # go back to main page
        click_button(GDA_BACK_IMAGE, waiting_time=1.5, timeout=3)
        toRestartInNextRun = 0
        iStop += 1
    
    # sprawdzenie czy można stoczyć bitwę w alliance - jeśli można to to zrób
    # if nIteration ==  1 or nIteration % 10 == 0:
    ALLIANCE_FREQUENCY = int(ParameterDictionary['ALLIANCE_FREQUENCY'])
    if nIteration == 1 or nIteration % ALLIANCE_FREQUENCY == 0:
        if find_screenshot(SOCIAL_HUB_IMAGE, timeout=15, waiting_time=0.5):
            click_button(SOCIAL_HUB_IMAGE, waiting_time=1.5, timeout=3)
            toRestartInNextRun = 0
            # Boss raid:
            if int(ParameterDictionary['BOSS_RAID_RUN']) == 1 and find_screenshot(BOSS_RAID_IMAGE, timeout=15, waiting_time=1):
                click_button(BOSS_RAID_IMAGE, waiting_time=5, timeout=3)
                toRestartInNextRun = 0
                # claim tokens from other alliance memeber:
                if find_screenshot(BOSS_RAID_OTHER_USERS_REWARDS_IMAGE, timeout=10, waiting_time=1):
                    click_button(BOSS_RAID_OTHER_USERS_REWARDS_IMAGE, waiting_time=5, timeout=3)
                    log(f"BOSS RAID rewards collected.")
                    toRestartInNextRun = 0
                # if it possible then go for a battle:
                iStop = 0
                while iStop < 3 and find_screenshot(BOSS_RAID_BATTLE_FIRST_IMAGE, timeout=10, waiting_time=1):
                    click_button(BOSS_RAID_BATTLE_FIRST_IMAGE, waiting_time=5, timeout=3)
                    # if slots are empty just click autofill:
                    click_button(BOSS_RAID_BATTLE_AUTOFILL_IMAGE, waiting_time=5, timeout=5)
                    click_button(BOSS_RAID_START_BATTLE_IMAGE, waiting_time=60, timeout=5)
                    click_button_with_screenshot(BOSS_RAID_CLAIM_OWN_BATTLE_IMAGE, waiting_time=5, timeout=60, directory='BOSS_RAIDS')
                    log(f"BOSS RAID battle finished succesfully.")
                    toRestartInNextRun = 0
                    iStop += 1
                click_button(BOSS_RAID_BACK_IMAGE, waiting_time=5, timeout=5)
            # alliance - collect reward and go for battle:
            if int(ParameterDictionary['RAGION_RUN']) == 1 and find_screenshot(ALLIANCES_IMAGE, timeout=10):
                click_button(ALLIANCES_IMAGE, waiting_time=10, timeout=3)
                toRestartInNextRun = 0
                # jeśli jest aktualizacja to ją pobierz
                if find_screenshot(ALLIANCE_UPDATE_BUTTON_IMAGE, timeout=10, waiting_time=2):
                    click_button(ALLIANCE_UPDATE_BUTTON_IMAGE, waiting_time=5, timeout=3)
                    log(f"Application needs to be updated.")
                    time.sleep(180)
                # go for alliance battle
                if find_screenshot(ALLIANCES_FIRST_BATTLE_IMAGE, timeout=10):
                    click_button(ALLIANCES_FIRST_BATTLE_IMAGE, waiting_time=5, timeout=3)
                    # if slots are empty just click autofill:
                    click_button(ALLIANCES_LAST_BATTLE_IMAGE, waiting_time=5, timeout=5)
                    find_screenshot(ALLIANCES_CLAIM_BATTLE_IMAGE, timeout=10, waiting_time=3)
                    click_button_with_screenshot(ALLIANCES_CLAIM_BATTLE_IMAGE, waiting_time=120, timeout=5, directory='ALLIANCE_BATTLE')
                    log(f"Alliance battle finished succesfully.")
                    toRestartInNextRun = 0
                # claim alliance reward
                if find_screenshot(ALLIANCES_WAVES_REWARDS_IMAGE, timeout=10):
                    click_button(ALLIANCES_WAVES_REWARDS_IMAGE, waiting_time=3, timeout=3)
                    find_screenshot(ALLIANCES_WAVES_REWARDS_CLAIM_IMAGE, timeout=10, waiting_time=2)
                    click_button_with_screenshot(ALLIANCES_WAVES_REWARDS_CLAIM_IMAGE, waiting_time=4, directory='ALLIANCE_BATTLE')
                    log(f"Alliance rewards has been collected")
                    toRestartInNextRun = 0
                click_button(GDA_BACK_IMAGE, waiting_time=5, timeout=7)
            # FIRNEDS - collect reward 
            if int(ParameterDictionary['FRIENDS_LIST_RUN']) == 1 and find_screenshot(FRIENDS_IMAGE, timeout=10):
                click_button(FRIENDS_IMAGE, waiting_time=10, timeout=3)
                toRestartInNextRun = 0
                # go for alliance battle
                if find_screenshot(FRIENDS_CLAIM_ALL_IMAGE, timeout=10) or find_screenshot(FRIENDS_CLAIM_ALL_2_IMAGE, timeout=10):
                    click_button(FRIENDS_CLAIM_ALL_IMAGE, waiting_time=5, timeout=3)
                    click_button(FRIENDS_CLAIM_ALL_2_IMAGE, waiting_time=5, timeout=3)
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 5 and find_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, timeout=10, confidence=0.5):
                        click_button_with_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, waiting_time=5, timeout=5, directory='FRIENDS_LIST')
                        toRestartInNextRun = 0
                        iStop += 1
                    log(f"Friends gifts collected succesfully.")
                        
                    toRestartInNextRun = 0
                
                if find_screenshot(FRIENDS_CLAIMnSEND_SINGLE_IMAGE, timeout=10):
                    click_button(FRIENDS_CLAIMnSEND_SINGLE_IMAGE, waiting_time=5, timeout=3)
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 2 and find_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, timeout=10, confidence=0.5):
                        click_button_with_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, waiting_time=5, timeout=5, directory='FRIENDS_LIST')
                        toRestartInNextRun = 0
                        iStop += 1
                    log(f"Friend gift collected succesfully.")
                    toRestartInNextRun = 0
                elif find_screenshot(FRIENDS_CLAIM_SINGLE_IMAGE, timeout=10):
                    click_button(FRIENDS_CLAIM_SINGLE_IMAGE, waiting_time=5, timeout=3)
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 2 and find_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, timeout=10, confidence=0.5):
                        click_button_with_screenshot(FRIENDS_TAP_TO_CONTINUE_IMAGE, waiting_time=5, timeout=5, directory='FRIENDS_LIST')
                        toRestartInNextRun = 0
                        iStop += 1
                    log(f"Friend gift collected succesfully.")
                    toRestartInNextRun = 0

                if find_screenshot(FRIENDS_5_NEW_DAYS_REWARD_IMAGE, timeout=10):
                    click_button(FRIENDS_5_NEW_DAYS_REWARD_IMAGE, waiting_time=5, timeout=3)
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 3 and find_screenshot(FRIENDS_5_NEW_DAYS_REWARD_CLOSE_IMAGE, timeout=10, confidence=0.9):
                        click_button_with_screenshot(FRIENDS_5_NEW_DAYS_REWARD_CLOSE_IMAGE, waiting_time=5, timeout=5, directory='FRIENDS_LIST')
                        toRestartInNextRun = 0
                        iStop += 1
                    log(f"New 5 days with friends gift collected succesfully.")
                    toRestartInNextRun = 0
                # add condition for taking rewars for each 5 day
                # if...
                click_button(GDA_BACK_IMAGE, waiting_time=5, timeout=7)
            # ODEBRANIE PREZENTÓW OD ZNAJOMYCH
        
    # dodać obsługe tego tylko raz na X cykli
 
    # resfresh shops
    # dodać obsługe tego tylko raz na X cykli
    iStop = 0
    iEventToCheck = 1
    iEquipmentToCheck = 1
    CHECK_EVENT_SHOPS = int(ParameterDictionary['CHECK_EVENT_SHOPS'])
    while iStop < 6:
        click_button(SHOP_IMAGE, waiting_time=1)
        iStop += 1
        if iEquipmentToCheck == 1 and int(ParameterDictionary['EQUIPMENT_SHOP']) ==1 and find_screenshot(SHOPS_EQUIPMENT_ON_LIST_IMAGE, confidence=0.99, waiting_time=1):
            iEquipmentToCheck = 0
            toRestartInNextRun = 0
            iStop3 = 0
        #     while iStop3 < 6 and find_screenshot(SHOP_EQUIPMENT_BUY_VIA_GOLD_IMAGE, confidence=0.8, waiting_time=1):
        #         iStop3 += 1
        #         click_button(SHOP_EQUIPMENT_BUY_VIA_GOLD_IMAGE, confidence=0.7, waiting_time=2)
        #         log(f"Item has ben purchased in a equipment shop.")
        #         click_button_with_screenshot(SHOPS_EQUIPMENT_TAP_TO_CONTINUE_IMAGE, confidence=0.6, waiting_time=1, directory='EQUIPMENT_SHOP')
        elif CHECK_EVENT_SHOPS == 1:
            # # LLOD event
            # if iEventToCheck == 1 and find_screenshot(LLOD_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
            #     iEventToCheck = 0
            #     toRestartInNextRun = 0
            #     iStop3 = 0
            #     while iStop3 < 3 and find_screenshot(LLOD_EVENT_BUY_ALL_IMAGE, confidence=0.95, waiting_time=1):
            #         iStop3 += 1
            #         click_button(LLOD_EVENT_BUY_ALL_IMAGE, waiting_time=2)
            #         log(f"Heroes has been obtained.")
            #         click_button_with_screenshot(LLOD_EVENT_TAP_TO_CONTINOU_IMAGE, waiting_time=1, directory='EVENTS_SHOP')
            #         if find_screenshot(LLOD_EVENT_CLOSE_SHOP_LVL_IMAGE, confidence=0.9, waiting_time=1):
            #             click_button_with_screenshot(LLOD_EVENT_CLOSE_SHOP_LVL_IMAGE, waiting_time=1, directory='EVENTS_SHOP')
            #             log(f"Shop has been promoted to higher lvl.")
            #         iStop2 = 0
            #         while iStop2 < 4 and find_screenshot(LLOD_EVENT_FREE_FEFRESH_CHECK_IMAGE, confidence=1, waiting_time=1):
            #             iStop2 += 1
            #             click_button(LLOD_EVENT_REFRESH_NOW_IMAGE, waiting_time=2)

            # # BLACK MARKET event
            # if iEventToCheck == 1 and find_screenshot(BLACK_MARKET_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
            #     iEventToCheck = 0
            #     toRestartInNextRun = 0
            #     iStop3 = 0
            #     while iStop3 < 6 and find_screenshot(BLACK_MARKET_THRAGG_WITH_BUTTON_IMAGE, waiting_time=1) != 0:
            #         iStop3 += 1
            #         regionToSearch = get_screenshot_shapes(BLACK_MARKET_THRAGG_WITH_BUTTON_IMAGE)
            #         click_button_in_specific_area(BLACK_MARKET_PURCHASE_BUTTON_IMAGE, area=regionToSearch)
            #         click_button_with_screenshot(BLACK_MARKET_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
            #         log(f"Thragg has been collected in BLACK MARKET event.")
            #     iStop3 = 0
            #     while iStop3 < 6 and find_screenshot(BLACK_MARKET_ANISSA_WITH_BUTTON_IMAGE, waiting_time=1) != 0:
            #         iStop3 += 1
            #         regionToSearch = get_screenshot_shapes(BLACK_MARKET_ANISSA_WITH_BUTTON_IMAGE)
            #         click_button_in_specific_area(BLACK_MARKET_PURCHASE_BUTTON_IMAGE, area=regionToSearch)
            #         click_button_with_screenshot(BLACK_MARKET_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
            #         log(f"Anissa has been collected in BLACK MARKET event.")

            # New hero event
            if iEventToCheck == 1 and int(ParameterDictionary['NEW_HERE_EVENT_SHOP']) ==1 and find_screenshot(NEW_HERO_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
                
                # print('o chuj ci chodzi')
                # iEventToCheck = 0
                toRestartInNextRun = 0
                iStop3 = 0
                # print(find_multiple_screenshot(WAREWOLF_EVENT_BIG_IMAGE, confidence=0.7, waiting_time=1))
                # print(len(find_multiple_screenshot(WAREWOLF_EVENT_BIG_IMAGE, confidence=0.7, waiting_time=1)))

                # print(find_multiple_screenshot(WAREWOLF_EVENT_IMAGE_SMALL, confidence=0.7, waiting_time=1))
                # print(len(find_multiple_screenshot(WAREWOLF_EVENT_IMAGE_SMALL, confidence=0.7, waiting_time=1)))
                while iStop3 < 6 and find_screenshot(NEW_HERO_EVENT_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    # print(find_multiple_screenshot(BATMAN_IMAGE, waiting_time=1))
                    # if len(find_multiple_screenshot(WAREWOLF_EVENT_BIG_IMAGE, waiting_time=1)) > 60:
                    #     click_button_with_screenshot(WAREWOLF_EVENT_PURCHASE_ONE_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    # else:
                    #     click_button_with_screenshot(WAREWOLF_EVENT_PURCHASE_ALL_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    click_button_with_screenshot(NEW_HERO_EVENT_PURCHASE_ONE_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    log(f"Lets try to collect Warewolf...")
                    click_button_with_screenshot(NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    if find_screenshot(NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, waiting_time=1):
                        click_button(NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, waiting_time=1)

            # Wishevent - christmas
            if iEventToCheck == 1 and int(ParameterDictionary['WISH_EVENT_SHOP']) ==1 and find_screenshot(WISH_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
                
                iEventToCheck = 0
                toRestartInNextRun = 0
                # if find_screenshot(WISH_EVENT_PUMPKIN_SMALL_IMAGE, waiting_time=1, confidence=0.6):
                #     click_button_with_screenshot(WISH_EVENT_BUY_ALL_IMAGE, directory='EVENTS_SHOP')
                #     log(f"We have purchuased pumpkin and other stuff!")
                #     click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(WISH_EVENT_5XMAINREWARD_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(WISH_EVENT_5XMAINREWARD_BIG_IMAGE)
                    click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"We have purchuased 5X maine reward of event.")
                    click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(WISH_EVENT_1XMAINREWARD_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(WISH_EVENT_1XMAINREWARD_BIG_IMAGE)
                    click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"We have purchuased 1X maine reward of event.")
                    click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(WISH_EVENT_EQUIPMENT_TICKET_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(WISH_EVENT_EQUIPMENT_TICKET_BIG_IMAGE)
                    click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Equipment ticket has been purchuased.")
                    click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                # iStop3 = 0
                # while iStop3 < 3 and find_screenshot(WISH_EVENT_BURGER_BIG_IMAGE, waiting_time=1, confidence=0.9):
                #     iStop3 += 1
                #     regionToSearch = get_screenshot_shapes(WISH_EVENT_BURGER_BIG_IMAGE)
                #     click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                #     # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                #     log(f"Burger has been purchuased.")
                #     click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(WISH_EVENT_MoMARK_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(WISH_EVENT_MoMARK_BIG_IMAGE)
                    click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Space racer has been purchuased.")
                    click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(WISH_EVENT_DEBBIE_WINE_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(WISH_EVENT_DEBBIE_WINE_BIG_IMAGE)
                    click_button_in_specific_area(WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Space racer has been purchuased.")
                    click_button_with_screenshot(WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')

    log(f"Shops has been refreshed.")
    log(f"Done!")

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