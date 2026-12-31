import psutil
import subprocess
import time
import config_to_images as image_config
from vision import find_screenshot, find_coordinates, swipe, click_button
from log_output import log


# =========================
# start GTG app
# =========================
def start_game(technical_logs=1):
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
def update_game(technical_logs=1):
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
def close_game(waiting_time=20, technical_logs=1):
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
