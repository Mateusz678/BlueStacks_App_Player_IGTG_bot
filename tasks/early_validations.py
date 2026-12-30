import time
from config import *
import config_to_images as image_config
from log_output import log
from game import update_game, start_game, close_game, read_sheet_dictionary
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
    while iStop < 10 and (find_screenshot(image_config.SERVER_ISSUE_RESTART_IMAGE, timeout=5) or find_screenshot(image_config.RESTART_IMAGE, timeout=5)):
        close_game()
        log(f"There is a issue, game will be restarted...")
        start_game()
        iStop += 1
        time.sleep(0.2)

    if find_screenshot(image_config.UPDATE_ADDITIONAL_DOWNLOAD_BANNER_IMAGE, timeout=5, waiting_time=0.1) and find_screenshot(image_config.UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE, timeout=10, waiting_time=1):
        click_button(image_config.UPDATE_ADDITIONAL_DOWNLOAD_CONFIRM_IMAGE, timeout=3, waiting_time=1)
        log(f"Game will be updated...")
        time.sleep(120)

    if find_screenshot(image_config.ADVERTISEMENT_LABEL_IMAGE):
        set_bluestacks_window(x=-320, y=0)
        # set_bluestacks_window(x=-879, y=0)
        appArea = (-320, 0, 879, 1032)
    else:
        set_bluestacks_window(x=0, y=0)
        # set_bluestacks_window(x=-320, y=0)
        appArea = (0, 0, 879, 1032)

    iStop = 0
    while iStop < 10 and find_screenshot(image_config.CLOSE_AD_IMAGE, timeout=5, waiting_time=0.5):
        # close add and all messages
        click_button(image_config.CLOSE_AD_IMAGE, waiting_time=3, timeout=1)
        if find_screenshot(image_config.CLOSE_ADD_APPROVE_IMAGE, timeout=5, waiting_time=0.5):
            # click YES, if meet 'Are You sure?' pop-up
            click_button(image_config.CLOSE_ADD_APPROVE_IMAGE, waiting_time=3, timeout=1)
        toRestartInNextRun = 0
        iStop += 1
        time.sleep(0.2)

    return toRestartInNextRun