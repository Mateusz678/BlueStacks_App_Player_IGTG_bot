import time
from config import *
import config_to_images as image_config
from log_output import log
from vision import find_screenshot, click_button, click_button_with_screenshot

def manage_campaign_page(ParameterDictionary={}, nIteration=1, toRestartInNextRun=1):
    if find_screenshot(image_config.CAMPAIGN_IMAGE, timeout=5):
        # go to the main screen
        click_button(image_config.CAMPAIGN_IMAGE, waiting_time=1, timeout=1)
        toRestartInNextRun = 0
        # take reawrds
        if nIteration % int(ParameterDictionary['COLLECT_CAMPING_REWARD_FREQUENCY']) == 0 or nIteration == 1:
            if find_screenshot(image_config.FULL_USER_REWARD_IMAGE, confidence=0.9, timeout=5, waiting_time=0.5):
                # run if there is possibility
                click_button(image_config.FULL_USER_REWARD_IMAGE, waiting_time=1, timeout=5)
                click_button(image_config.FULL_USER_REWARD_CLAIM_IMAGE, waiting_time=1, timeout=5)
                log(f"Campain rewards collected.")
                toRestartInNextRun = 0

    # take free daily/weekly/monthly gems
    if nIteration % int(ParameterDictionary['COLLECT_FREE_GEMS_FREQUENCY']) == 0 or nIteration == 1:
        iStoreToCheck = 1
        if iStoreToCheck == 1 and find_screenshot(image_config.STORE_FREE_INFO_IMAGE, confidence=0.8, waiting_time=1):
            iStoreToCheck = 0
            click_button(image_config.STORE_FREE_INFO_IMAGE, confidence=0.7, waiting_time=2)
            if find_screenshot(image_config.STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE, confidence=0.8, waiting_time=1):
                click_button(image_config.STORE_TIME_LIMITED_TAB_WITH_FREE_STAFF_IMAGE, confidence=0.7, waiting_time=2)
                if find_screenshot(image_config.STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE, confidence=0.8, waiting_time=1):
                    click_button(image_config.STORE_TIME_LIMITED_TAB__DAILY_WITH_FREE_STAFF_IMAGE, confidence=0.7, waiting_time=2)
                    if find_screenshot(image_config.STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE, confidence=0.8, waiting_time=1):
                        click_button(image_config.STORE_TIME_LIMITED_TAB_DAILY_FREE_GEMS_IMAGE, confidence=0.7, waiting_time=2)
                        click_button_with_screenshot(image_config.STORE_TIME_LIMITED_TAB__DAILY_TAB_TO_CONTINUE_IMAGE, confidence=0.7, waiting_time=2, directory='CAMPAIN_PAGE_FREE_STAFF')
                        log(f"Daily gems has been collected")
            # framgnet to odbioru tygodniowych i miesięcznych
            # if ...

            iStop = 0
            while iStop < 5 and find_screenshot(image_config.STORE_BACK_IMAGE, waiting_time=1):
                click_button(image_config.STORE_BACK_IMAGE, waiting_time=1)
                iStop += 1
                time.sleep(0.2)

    return toRestartInNextRun