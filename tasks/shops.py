import time
from config import *
import config_to_images as image_config
from vision import find_screenshot, click_button, click_button_with_screenshot, get_screenshot_shapes, click_button_in_specific_area
from log_output import log

def manage_shops(ParameterDictionary = {}, toRestartInNextRun=1):
    iStop = 0
    iEventToCheck = 1
    iEquipmentToCheck = 1
    CHECK_EVENT_SHOPS = int(ParameterDictionary['CHECK_EVENT_SHOPS'])
    while iStop < 6:
        click_button(image_config.SHOP_IMAGE, waiting_time=1)
        iStop += 1
        if CHECK_EVENT_SHOPS == 1:
            
            # New hero event
            if iEventToCheck == 1 and int(ParameterDictionary['NEW_HERE_EVENT_SHOP']) ==1 and find_screenshot(image_config.NEW_HERO_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
                
                iEventToCheck = 0
                toRestartInNextRun = 0
                iStop3 = 0
                while iStop3 < 6 and find_screenshot(image_config.NEW_HERO_EVENT_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    click_button_with_screenshot(image_config.NEW_HERO_EVENT_PURCHASE_ONE_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    log(f"Lets try to collect Warewolf...")
                    click_button_with_screenshot(image_config.NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, directory='EVENTS_SHOP')
                    if find_screenshot(image_config.NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, waiting_time=1):
                        click_button(image_config.NEW_HERO_EVENT_TAP_TO_CONTINOU_BUTTON_IMAGE, waiting_time=1)
                    time.sleep(0.2)

            # Wishevent - christmas
            if iEventToCheck == 1 and int(ParameterDictionary['WISH_EVENT_SHOP']) ==1 and find_screenshot(image_config.WISH_EVENT_BANNER_IMAGE, confidence=0.9, waiting_time=1):
                
                iEventToCheck = 0
                toRestartInNextRun = 0

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(image_config.WISH_EVENT_5XMAINREWARD_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(image_config.WISH_EVENT_5XMAINREWARD_BIG_IMAGE)
                    click_button_in_specific_area(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"We have purchuased 5X maine reward of event.")
                    click_button_with_screenshot(image_config.WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
                    time.sleep(0.2)

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(image_config.WISH_EVENT_1XMAINREWARD_BIG_IMAGE, waiting_time=1):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(image_config.WISH_EVENT_1XMAINREWARD_BIG_IMAGE)
                    click_button_in_specific_area(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"We have purchuased 1X maine reward of event.")
                    click_button_with_screenshot(image_config.WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
                    time.sleep(0.2)

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(image_config.WISH_EVENT_EQUIPMENT_TICKET_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(image_config.WISH_EVENT_EQUIPMENT_TICKET_BIG_IMAGE)
                    click_button_in_specific_area(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Equipment ticket has been purchuased.")
                    click_button_with_screenshot(image_config.WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
                    time.sleep(0.2)

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(image_config.WISH_EVENT_MoMARK_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(image_config.WISH_EVENT_MoMARK_BIG_IMAGE)
                    click_button_in_specific_area(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Space racer has been purchuased.")
                    click_button_with_screenshot(image_config.WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
                    time.sleep(0.2)

                iStop3 = 0
                while iStop3 < 3 and find_screenshot(image_config.WISH_EVENT_DEBBIE_WINE_BIG_IMAGE, waiting_time=1, confidence=0.9):
                    iStop3 += 1
                    regionToSearch = get_screenshot_shapes(image_config.WISH_EVENT_DEBBIE_WINE_BIG_IMAGE)
                    click_button_in_specific_area(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, area=regionToSearch)
                    # click_button_with_screenshot(image_config.WISH_EVENT_BUY_SINGLE_IMAGE, directory='EVENTS_SHOP')
                    log(f"Space racer has been purchuased.")
                    click_button_with_screenshot(image_config.WISH_EVENT_TAP_TO_CONTINUE_IMAGE, directory='EVENTS_SHOP')
                    time.sleep(0.2)

    log(f"Shops has been refreshed.")
    return toRestartInNextRun