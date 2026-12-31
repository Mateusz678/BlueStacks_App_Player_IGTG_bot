import os
from datetime import datetime
import time
import pyautogui
import pygetwindow as gw
from log_output import log
from config import RESULTS_PATH

# =========================
# check for image
# =========================
def find_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=1, technical_logs=1):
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

        time.sleep(0.2)

        
    if technical_logs == 1:
        log(f"Unable to find: {image_path}")
    
    time.sleep(waiting_time)
    return 0

def find_multiple_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=1, technical_logs=1):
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


    if technical_logs == 1:
        log(f"Unable to find: {image_path}")
    time.sleep(waiting_time)
    return 0

# =========================
# POBIERANIE LOKALIZACJI DANEJ IKONY
# =========================
def get_screenshot_shapes(image_path, timeout=10, confidence=0.8, waiting_time=1, technical_logs=1):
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

        

    if technical_logs == 1:
        log(f"Unable to find: {image_path}")
    time.sleep(waiting_time)
    return 0

# =========================
# KLIKANIE PRZYCISKU ZE SCREENA
# =========================
def click_button(image_path, timeout=10, confidence=0.8, waiting_time=0.5, technical_logs=1):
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
                if technical_logs == 1:
                    log(f"Clicking {image_path}... ")

                pyautogui.click(x, y)
                time.sleep(waiting_time)
                return True

        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        time.sleep(0.2)

    if technical_logs == 1:
        log(f"Unable to find image: {image_path}")

    return False

# =========================
# KLIKANIE PRZYCISKU ZE SCREENA W KONKRETNYM OBSZARZE
# =========================
def click_button_in_specific_area(image_path, timeout=10, confidence=0.8, waiting_time=0.5, area = (0, 0, 0, 0), technical_logs=1):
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
                if technical_logs == 1:
                    log(f"Clicking {image_path}... ")

                pyautogui.click(x, y)
                time.sleep(waiting_time)
                return True

        except pyautogui.ImageNotFoundException:
            # Obraz nie został znaleziony.
            # Czekamy i próbujemy ponownie.
            pass

        

    if technical_logs == 1:log(f"Unable to find image: {image_path}")

    return False

# =========================
# KLIKANIE I ROBIENIE BACKUPU - SCREENA
# =========================
def click_button_with_screenshot(image_path, timeout=10, confidence=0.8, waiting_time=0.5, directory='', technical_logs=1):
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

    if technical_logs == 1:log(f"Searching for image: {image_path}")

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
                    if technical_logs == 1:log(f"Unable to find BlueStacks window.") 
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
                if technical_logs == 1:
                    log(f"Screenshot saved: {screenshot_path}")
                
                time.sleep(2)
                
                if technical_logs == 1:
                    log(f"Clicking {image_path}... ")
                pyautogui.click(x, y)
                

                time.sleep(waiting_time)

                return True

        except pyautogui.ImageNotFoundException:
            pass

        

    if technical_logs == 1:
        log(f"Unable to found: {image_path}")

    return False

# =========================
# KLIKANIE
# =========================
def click(x, y, delay=1, technical_logs=1):
    #if technical_logs == 1: log(f"Clicking: X={x}, Y={y}")
    pyautogui.click(x, y)
    time.sleep(delay)

# =========================
# SZUKANIE WSPÓŁRZĘDNYCH ZDJĘCIA
# =========================
def find_coordinates(image_path, timeout=10, confidence=0.8, waiting_time=0.5, technical_logs=1):
    """
    Szuka podanego przycisku na ekranie.

    Po znalezieniu:
    1. pobiera współrzędne punktu.

    Zwraca:
        (x, y)  - współrzędne punktu
        False - nie znaleziono przycisku w określonym czasie
    """

    if technical_logs == 1:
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
                    if technical_logs == 1:log(f"Unable to find BlueStacks window.") 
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

        

    if technical_logs == 1:
        log(f"Unable to found: {image_path}")

    return False

# =========================
# SWIPOWANIE
# =========================
def swipe(start_x, start_y, end_x, end_y, duration=0.5, waiting_time=5, technical_logs=1):
    """
    Symuluje przeciągnięcie palcem.

    start_x, start_y - punkt rozpoczęcia
    end_x, end_y     - punkt zakończenia
    duration         - czas trwania gestu w sekundach
    """

    if technical_logs == 1:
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

# =========================
# ZNAJDŹ ROZMIAR OKNA
# =========================
def get_bluestacks_geometry(technical_logs=1):
    windows = gw.getWindowsWithTitle("BlueStacks App Player")

    if not windows:
        if technical_logs == 1:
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
def set_bluestacks_window(x=0, y=0, width=879, height=1032, technical_logs=1):
    """
    Ustawia pozycję i rozmiar okna BlueStacks.

    x, y      - pozycja lewego górnego rogu okna
    width     - szerokość okna
    height    - wysokość okna
    """

    windows = gw.getWindowsWithTitle("BlueStacks App Player")

    if not windows:
        if technical_logs == 1:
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

