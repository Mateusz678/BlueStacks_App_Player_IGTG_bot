import time
from config import *
import config_to_images as image_config
from log_output import log
from vision import find_screenshot, click_button, click_button_with_screenshot

def manage_gda_events(ParameterDictionary={}, toRestartInNextRun=1):
    # open GDA HUB
    if find_screenshot(image_config.IMAGES['GDA_HUB_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['GDA_HUB_IMAGE'], waiting_time=1, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        log(f"Opening GDA HUB...")
    # open GDA OPS list
    if find_screenshot(image_config.IMAGES['GDA_OPS_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['GDA_OPS_IMAGE'], waiting_time=1, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        log(f"Opening GDA OPS list...")
    # go to events tab
    if find_screenshot(image_config.IMAGES['GDA_EVENTS_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['GDA_EVENTS_IMAGE'], waiting_time=1, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        log(f"Going to GDA events tab...")
        if find_screenshot(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            # restart operation
            log(f"Collecting rewards from GDA Event...")
            click_button(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button_with_screenshot(image_config.IMAGES['PLAY_AGAIN_IMAGE'], confidence=0.6, waiting_time=7, directory='GDA_EVENTS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button_with_screenshot(image_config.IMAGES['PLAY_AGAIN_WITH_TICKET_IMAGE'], confidence=0.6, waiting_time=7, directory='GDA_EVENTS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button_with_screenshot(image_config.IMAGES['GDA_EVENT_CLAIM_BUTTON_IMAGE'], confidence=0.8, waiting_time=7, directory='GDA_EVENTS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            log(f"Operation rewards collected from GDA Event.")
            toRestartInNextRun = 0
            if find_screenshot(image_config.IMAGES['GDA_EVENT_RANK_UP_TAB_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                # rank up to higher level
                click_button(image_config.IMAGES['GDA_EVENT_RANK_UP_TAB_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0
                iStop = 0
                while iStop < 7 and find_screenshot(image_config.IMAGES['GDA_EVENT_RANK_UP_BUTTON_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['GDA_EVENT_RANK_UP_BUTTON_IMAGE'], waiting_time=5, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    if iStop == 0:
                        log(f"Rank up to higher level in GDA Event...")
                    iStop += 1
                    time.sleep(0.2)
                click_button(image_config.IMAGES['GDA_EVENT_PREBATTLE_UP_TAB_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                # dopisać w zasadzie feamgnet o tym autofil jeśli jest puste
                if find_screenshot(image_config.IMAGES['GDA_EVENT_INACTIVE_BATTLE_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['GDA_EVENT_AUTOFILL_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Preparing team for GDA Event battle...")
                click_button(image_config.IMAGES['GDA_EVENT_ACTIVE_BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))

            log(f"Starting GDA Event battle ...")
            toRestartInNextRun = 0
            click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        # check if it possible to run any of the other GDA Event operation
        elif int(ParameterDictionary['GDA_OPS_MOD']) == 1 and find_screenshot(image_config.IMAGES['START_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            if find_screenshot(image_config.IMAGES['GDA_EVENT_GDA_BANNER_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])) or find_screenshot(image_config.IMAGES['GDA_EVENT_FWB_BANNER_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])) or find_screenshot(image_config.IMAGES['GDA_EVENT_ED_BANNER_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                # run if there is possibility
                log(f"Searching for GDA Food Event operation ...")
                click_button(image_config.IMAGES['START_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0
                if find_screenshot(image_config.IMAGES['GDA_EVENT_RANK_UP_TAB_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # rank up to higher level
                    click_button(image_config.IMAGES['GDA_EVENT_RANK_UP_TAB_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    iStop = 0
                    while iStop < 7 and find_screenshot(image_config.IMAGES['GDA_EVENT_RANK_UP_BUTTON_IMAGE'], timeout=15, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button(image_config.IMAGES['GDA_EVENT_RANK_UP_BUTTON_IMAGE'], waiting_time=5, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        toRestartInNextRun = 0
                        if iStop == 0:
                            log(f"Rank up to higher level in GDA Event...")
                        iStop += 1
                        time.sleep(0.2)
                    click_button(image_config.IMAGES['GDA_EVENT_PREBATTLE_UP_TAB_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                # dopisać w zasadzie feamgnet o tym autofil jeśli jest puste
                if find_screenshot(image_config.IMAGES['GDA_EVENT_INACTIVE_BATTLE_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['GDA_EVENT_AUTOFILL_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Preparing team for GDA Event battle...")
                click_button(image_config.IMAGES['GDA_EVENT_ACTIVE_BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                log(f"GDA Food Event has been launched.")
                click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0

    iStop = 0
    while iStop < 8 and find_screenshot(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        # go back to main page
        click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=1.5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        iStop += 1
        time.sleep(0.2)

    return toRestartInNextRun