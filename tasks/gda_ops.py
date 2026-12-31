import time
from config import *
import config_to_images as image_config
from log_output import log
from vision import find_screenshot, find_coordinates, click_button, swipe, click_button_with_screenshot

def manage_gda_ops(ParameterDictionary={}, toRestartInNextRun=1):

    vGdaOp_RR_turned_on = 0
    vGdaOp_TiH_turned_on = 0
    vGdaOp_EWA_turned_on = 0
    vGdaOp_WD_turned_on = 0

    # open GDA HUB
    if find_screenshot(image_config.IMAGES['GDA_HUB_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['GDA_HUB_IMAGE'], waiting_time=1, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        log(f"Opening GDA HUB...")
        toRestartInNextRun = 0
    
    # open GDA OPS list
    if find_screenshot(image_config.IMAGES['GDA_OPS_IMAGE'], timeout=5, waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        click_button(image_config.IMAGES['GDA_OPS_IMAGE'], waiting_time=1, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        log(f"Opening GDA OPS...")
        toRestartInNextRun = 0

    if find_screenshot(image_config.IMAGES['GDA_CLAIM_ALL_IMAGE'], timeout=15, waiting_time=2, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        # restart more then one OPS
        click_button(image_config.IMAGES['GDA_CLAIM_ALL_IMAGE'], waiting_time=10, timeout=15, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        find_screenshot(image_config.IMAGES['GDA_RESTART_ALL_IMAGE'], confidence=0.6, waiting_time=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        click_button_with_screenshot(image_config.IMAGES['GDA_RESTART_ALL_IMAGE'], confidence=0.6, waiting_time=5, timeout=60, directory='GDA_OPS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        log(f"Operation rewards collected from multiple GDA Ops.")
        toRestartInNextRun = 0
    else:

        if find_screenshot(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            # restart single OP
            log(f"Collecting rewards from single GDA Op...")
            click_button(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button_with_screenshot(image_config.IMAGES['PLAY_AGAIN_IMAGE'], waiting_time=7, timeout=10, directory='GDA_OPS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            log(f"Operation rewards collected from single GDA Op.")
            toRestartInNextRun = 0

        if int(ParameterDictionary['GDA_OPS_MOD']) == 2 and find_screenshot(image_config.IMAGES['FINISHED_GDA_OP_SCHOOLSOUT_IMAGE'], confidence=0.95, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            # restart single OP
            log(f"Collecting rewards from Schools Out Op...")
            click_button(image_config.IMAGES['FINISHED_GDA_OP_SCHOOLSOUT_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button_with_screenshot(image_config.IMAGES['PLAY_AGAIN_WITH_TICKET_IMAGE'], waiting_time=7, timeout=15, directory='GDA_OPS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            # click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10)
            log(f"Operation rewards collected from Schools Out Op.")
            click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=15, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
            log(f"Schools Out Op started again.")
            toRestartInNextRun = 0

        if int(ParameterDictionary['GDA_OPS_MOD']) == 1 and find_screenshot(image_config.IMAGES['EMPTY_SLOT_GDA_OP_IMAGE'], timeout=15, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
            iStop = 0
            while iStop < 5 and find_screenshot(image_config.IMAGES['START_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                # run if there is not runned OP
                log(f"Starting GDA Op...")
                click_button(image_config.IMAGES['START_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                log(f"GDA Op started.")
                toRestartInNextRun = 0
                iStop += 1
                time.sleep(0.2)
            
            iStop = 0
            if find_screenshot(image_config.IMAGES['TUTH_SCROLL_COORD_IMAGE'], timeout=10, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                (x_s, y_s) = find_coordinates(image_config.IMAGES['TUTH_SCROLL_COORD_IMAGE'])
            else:
                (x_s, y_s) = (392, 262)
            if find_screenshot(image_config.IMAGES['DD_SCROLL_COORD_IMAGE'], timeout=10, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                (x_e, y_e) = find_coordinates(image_config.IMAGES['DD_SCROLL_COORD_IMAGE'])
            else: 
                (x_e, y_e) = (397, 594)
            while iStop < 8 and find_screenshot(image_config.IMAGES['EMPTY_SLOT_GDA_OP_IMAGE'], timeout=15, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                toRestartInNextRun = 0
                swipe(x_e, y_e, x_s, y_s, duration=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                log(f"Scrolling down to find GDA Op...")
                while vGdaOp_RR_turned_on == 0 and find_screenshot(image_config.IMAGES['GDA_OP_RR_BANNER_IMAGE'], timeout=10, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # run if there is not runned OP
                    click_button(image_config.IMAGES['GDA_OP_RR_BANNER_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    vGdaOp_RR_turned_on = 1
                    click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Starting GDA Op: RR...")
                    break

                while vGdaOp_TiH_turned_on == 0 and find_screenshot(image_config.IMAGES['GDA_OP_TIH_BANNER_IMAGE'], timeout=10, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # run if there is not runned OP
                    click_button(image_config.IMAGES['GDA_OP_TIH_BANNER_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    vGdaOp_TiH_turned_on = 1
                    click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Starting GDA Op: TiH...")
                    break

                while vGdaOp_EWA_turned_on == 0 and find_screenshot(image_config.IMAGES['GDA_OP_EWA_BANNER_IMAGE'], timeout=10, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # run if there is not runned OP
                    click_button(image_config.IMAGES['GDA_OP_EWA_BANNER_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    vGdaOp_EWA_turned_on = 1
                    click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Starting GDA Op: EWA...")
                    break

                while vGdaOp_WD_turned_on == 0 and find_screenshot(image_config.IMAGES['GDA_OP_WD_BANNER_IMAGE'], timeout=10, confidence=0.95, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # run if there is not runned OP
                    click_button(image_config.IMAGES['GDA_OP_WD_BANNER_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    vGdaOp_WD_turned_on = 1
                    click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Starting GDA Op: WD...")
                    break

                while find_screenshot(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], timeout=15, waiting_time=1, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
                    # restart single OP
                    click_button(image_config.IMAGES['SINGLE_CLAIM_IMAGE'], waiting_time=7, timeout=5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button_with_screenshot(image_config.IMAGES['PLAY_AGAIN_IMAGE'], waiting_time=7, timeout=10, directory='GDA_OPS', technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['BATTLE_IMAGE'], waiting_time=7, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=3, timeout=10, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
                    toRestartInNextRun = 0
                    log(f"Restarting any other GDA Op")
                    break
                iStop+=1
                time.sleep(0.2)

    iStop = 0
    while iStop < 8 and find_screenshot(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=0.5, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS'])):
        # go back to main page
        click_button(image_config.IMAGES['GDA_BACK_IMAGE'], waiting_time=1.5, timeout=3, technical_logs = int(ParameterDictionary['TECHNICAL_LOGS']))
        toRestartInNextRun = 0
        iStop += 1
        time.sleep(0.2)
        
    return toRestartInNextRun