import time
from config import *
import config_to_images as image_config
from log_output import log
from vision import find_screenshot, click_button, click_button_with_screenshot

def manage_campaign_page(ParameterDictionary={}, nIteration=1, toRestartInNextRun=1):
    if find_screenshot(image_config.IMAGES['CAMPAIGN_IMAGE'], timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        # go to the main screen
        click_button(image_config.IMAGES['CAMPAIGN_IMAGE'], waiting_time=1, timeout=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        # take reawrds
        if nIteration % int(ParameterDictionary['COLLECT_CAMPING_REWARD_FREQUENCY']) == 0 or nIteration == 1:
            if find_screenshot(image_config.IMAGES['FULL_USER_REWARD_IMAGE'], confidence=0.9, timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                log(f"Collecting campaign rewards...")
                # run if there is possibility
                click_button(image_config.IMAGES['FULL_USER_REWARD_IMAGE'], waiting_time=1, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                click_button(image_config.IMAGES['FULL_USER_REWARD_CLAIM_IMAGE'], waiting_time=1, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                log(f"Campain rewards collected.")
                toRestartInNextRun = 0

    # take free daily/weekly/monthly gems
    if nIteration % int(ParameterDictionary['COLLECT_FREE_GEMS_FREQUENCY']) == 0 or nIteration == 1:
        iStoreToCheck = 1
        if iStoreToCheck == 1 and find_screenshot(image_config.IMAGES['STORE_FREE_INFO_IMAGE'], confidence=0.8, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            iStoreToCheck = 0
            click_button(image_config.IMAGES['STORE_FREE_INFO_IMAGE'], confidence=0.7, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            log(f"Collecting free gems...")
            if find_screenshot(image_config.IMAGES['STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE'], confidence=0.8, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                click_button(image_config.IMAGES['STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE'], confidence=0.7, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                if find_screenshot(image_config.IMAGES['STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE'], confidence=0.8, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE'], confidence=0.7, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    if find_screenshot(image_config.IMAGES['STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE'], confidence=0.8, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button(image_config.IMAGES['STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE'], confidence=0.7, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        click_button_with_screenshot(image_config.IMAGES['STORE_TIME_LIMITED_TAB__DAILY_TAB_TO_CONTINUE_IMAGE'], confidence=0.7, waiting_time=2, directory='CAMPAIN_PAGE_FREE_STAFF', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        log(f"Daily gems has been collected")
            # framgnet to odbioru tygodniowych i miesięcznych
            # if ...

            iStop = 0
            while iStop < 5 and find_screenshot(image_config.IMAGES['STORE_BACK_IMAGE'], waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                click_button(image_config.IMAGES['STORE_BACK_IMAGE'], waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                iStop += 1
                time.sleep(0.2)

    return toRestartInNextRun