import time
from config import *
import config_to_images as image_config
from vision import find_screenshot, click_button,click_button_with_screenshot
from log_output import log

def manage_alliances(ParameterDictionary = {}, nIteration = 1):
    # sprawdzenie czy można stoczyć bitwę w alliance - jeśli można to to zrób
    # if nIteration ==  1 or nIteration % 10 == 0:
    ALLIANCE_FREQUENCY = int(ParameterDictionary['ALLIANCE_FREQUENCY'])
    if nIteration == 1 or nIteration % ALLIANCE_FREQUENCY == 0:
        if find_screenshot(image_config.IMAGES['SOCIAL_HUB_IMAGE'], timeout=15, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            log(f"Going to social hub...")
            click_button(image_config.IMAGES['SOCIAL_HUB_IMAGE'], waiting_time=1.5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            toRestartInNextRun = 0
            # Boss raid:
            if int(ParameterDictionary['BOSS_RAID_RUN']) == 1 and find_screenshot(image_config.IMAGES['BossRaidImage'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                log(f"Going to BOSS RAID...")
                click_button(image_config.IMAGES['BossRaidImage'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0
                # claim tokens from other alliance memeber:
                if find_screenshot(image_config.IMAGES['BOSS_RAID_OTHER_USERS_REWARDS_IMAGE'], timeout=10, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['BOSS_RAID_OTHER_USERS_REWARDS_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    log(f"BOSS RAID rewards collected.")
                    toRestartInNextRun = 0
                # if it possible then go for a battle:
                iStop = 0
                while iStop < 3 and find_screenshot(image_config.IMAGES['BOSS_RAID_BATTLE_FIRST_IMAGE'], timeout=10, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['BOSS_RAID_BATTLE_FIRST_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # if slots are empty just click autofill:
                    click_button(image_config.IMAGES['BOSS_RAID_BATTLE_AUTOFILL_IMAGE'], waiting_time=5, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BOSS_RAID_START_BATTLE_IMAGE'], waiting_time=60, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button_with_screenshot(image_config.IMAGES['BOSS_RAID_CLAIM_OWN_BATTLE_IMAGE'], waiting_time=5, timeout=60, directory='BOSS_RAIDS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    log(f"BOSS RAID battle finished succesfully.")
                    toRestartInNextRun = 0
                    iStop += 1
                    time.sleep(0.2)
                click_button(image_config.IMAGES['BOSS_RAID_BACK_IMAGE'], waiting_time=5, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            # alliance - collect reward and go for battle:
            if int(ParameterDictionary['RAGION_RUN']) == 1 and find_screenshot(image_config.IMAGES['ALLIANCES_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                log(f"Going to alliances...")
                click_button(image_config.IMAGES['ALLIANCES_IMAGE'], waiting_time=10, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0
                # jeśli jest aktualizacja to ją pobierz
                if find_screenshot(image_config.IMAGES['ALLIANCE_UPDATE_BUTTON_IMAGE'], timeout=10, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    click_button(image_config.IMAGES['ALLIANCE_UPDATE_BUTTON_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    log(f"Application needs to be updated.")
                    time.sleep(180)
                # go for alliance battle
                if find_screenshot(image_config.IMAGES['ALLIANCES_FIRST_BATTLE_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Preparing for alliance battle...")
                    click_button(image_config.IMAGES['ALLIANCES_FIRST_BATTLE_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # if slots are empty just click autofill:
                    click_button(image_config.IMAGES['ALLIANCES_LAST_BATTLE_IMAGE'], waiting_time=5, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    find_screenshot(image_config.IMAGES['ALLIANCES_CLAIM_BATTLE_IMAGE'], timeout=10, waiting_time=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button_with_screenshot(image_config.IMAGES['ALLIANCES_CLAIM_BATTLE_IMAGE'], waiting_time=120, timeout=5, directory='ALLIANCE_BATTLE', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    log(f"Alliance battle finished succesfully.")
                    toRestartInNextRun = 0
                # claim alliance reward
                if find_screenshot(image_config.IMAGES['ALLIANCES_WAVES_REWARDS_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Claiming alliance rewards...")
                    click_button(image_config.IMAGES['ALLIANCES_WAVES_REWARDS_IMAGE'], waiting_time=3, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    find_screenshot(image_config.IMAGES['ALLIANCES_WAVES_REWARDS_CLAIM_IMAGE'], timeout=10, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button_with_screenshot(image_config.IMAGES['ALLIANCES_WAVES_REWARDS_CLAIM_IMAGE'], waiting_time=4, directory='ALLIANCE_BATTLE', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    log(f"Alliance rewards has been collected")
                    toRestartInNextRun = 0
                click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=5, timeout=7, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            # FIRNEDS - collect reward 
            if int(ParameterDictionary['FRIENDS_LIST_RUN']) == 1 and find_screenshot(image_config.IMAGES['FRIENDS_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                log(f"Going to friends list...")
                click_button(image_config.IMAGES['FRIENDS_IMAGE'], waiting_time=10, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                toRestartInNextRun = 0
                # go for alliance battle
                if find_screenshot(image_config.IMAGES['FRIENDS_CLAIM_ALL_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])) or find_screenshot(image_config.IMAGES['FRIENDS_CLAIM_ALL_2_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Claiming friends rewards...")
                    click_button(image_config.IMAGES['FRIENDS_CLAIM_ALL_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['FRIENDS_CLAIM_ALL_2_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 5 and find_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], timeout=10, confidence=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button_with_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], waiting_time=5, timeout=5, directory='FRIENDS_LIST', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        toRestartInNextRun = 0
                        iStop += 1
                        time.sleep(0.2)
                    log(f"Friends gifts collected succesfully.")
                        
                    toRestartInNextRun = 0
                
                if find_screenshot(image_config.IMAGES['FRIENDS_CLAIMnSEND_SINGLE_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Claiming single friend reward...")
                    click_button(image_config.IMAGES['FRIENDS_CLAIMnSEND_SINGLE_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 2 and find_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], timeout=10, confidence=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button_with_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], waiting_time=5, timeout=5, directory='FRIENDS_LIST', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        toRestartInNextRun = 0
                        iStop += 1
                        time.sleep(0.2)
                    log(f"Friend gift collected succesfully.")
                    toRestartInNextRun = 0
                elif find_screenshot(image_config.IMAGES['FRIENDS_CLAIM_SINGLE_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Claiming single friend reward...")
                    click_button(image_config.IMAGES['FRIENDS_CLAIM_SINGLE_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 2 and find_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], timeout=10, confidence=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button_with_screenshot(image_config.IMAGES['FRIENDS_TAP_TO_CONTINUE_IMAGE'], waiting_time=5, timeout=5, directory='FRIENDS_LIST', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        toRestartInNextRun = 0
                        iStop += 1
                        time.sleep(0.2)
                    log(f"Friend gift collected succesfully.")
                    toRestartInNextRun = 0

                if find_screenshot(image_config.IMAGES['FRIENDS_5_NEW_DAYS_REWARD_IMAGE'], timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    log(f"Claiming 5-day friend reward...")
                    click_button(image_config.IMAGES['FRIENDS_5_NEW_DAYS_REWARD_IMAGE'], waiting_time=5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    # add mayby while loop for tap_To_continue, cuz there can be also second screen (for new level of friendship)
                    iStop = 0
                    while iStop < 3 and find_screenshot(image_config.IMAGES['FRIENDS_5_NEW_DAYS_REWARD_CLOSE_IMAGE'], timeout=10, confidence=0.9, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                        click_button_with_screenshot(image_config.IMAGES['FRIENDS_5_NEW_DAYS_REWARD_CLOSE_IMAGE'], waiting_time=5, timeout=5, directory='FRIENDS_LIST', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                        toRestartInNextRun = 0
                        iStop += 1
                        time.sleep(0.2)
                    log(f"New 5 days with friends gift collected succesfully.")
                    toRestartInNextRun = 0
                # add condition for taking rewars for each 5 day
                # if...
                click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=5, timeout=7, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            # ODEBRANIE PREZENTÓW OD ZNAJOMYCH