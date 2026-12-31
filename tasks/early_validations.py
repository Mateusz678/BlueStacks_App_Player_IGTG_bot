import time
from config import *
import config_to_images as image_config
from log_output import log
from game import update_game, start_game, close_game
from dictionaries import read_sheet_dictionary
from vision import find_screenshot, find_coordinates, click_button, swipe, set_bluestacks_window, click_button_with_screenshot, get_screenshot_shapes, click_button_in_specific_area

 
def manage_eraly_validation(ParameterDictionary={}, nIteration=1, toRestartInNextRun=1):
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
    while iStop < 10 and (find_screenshot(image_config.IMAGES['SERVER_ISSUE_RESTART_IMAGE'], timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])) or find_screenshot(image_config.IMAGES['RESTART_IMAGE'], timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))):
        close_game()
        log(f"There is a issue, game will be restarted...")
        start_game()
        iStop += 1
        time.sleep(0.2)

    if find_screenshot(image_config.IMAGES['UPDATE_ADDITIONAL_DOWNLOAD_BANNER_IMAGE'], timeout=5, waiting_time=0.1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])) and find_screenshot(image_config.IMAGES['UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE'], timeout=10, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE'], timeout=3, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        log(f"Game will be updated...")
        time.sleep(120)

    log(f"Setting up game area...")
    if find_screenshot(image_config.IMAGES['ADVERTISEMENT_LABEL_IMAGE'], technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        set_bluestacks_window(x=-320, y=0, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        # set_bluestacks_window(x=-879, y=0)
        appArea = (-320, 0, 879, 1032)
    else:
        set_bluestacks_window(x=0, y=0, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        # set_bluestacks_window(x=-320, y=0)
        appArea = (0, 0, 879, 1032)

    iStop = 0
    while iStop < 10 and find_screenshot(image_config.IMAGES['CLOSE_AD_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        # close add and all messages
        log(f"Closing advertisement...")
        click_button(image_config.IMAGES['CLOSE_AD_IMAGE'], waiting_time=3, timeout=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        if find_screenshot(image_config.IMAGES['CLOSE_ADD_APPROVE_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            # click YES, if meet 'Are You sure?' pop-up
            click_button(image_config.IMAGES['CLOSE_ADD_APPROVE_IMAGE'], waiting_time=3, timeout=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        iStop += 1
        time.sleep(0.2)

    return toRestartInNextRun