import sys
from datetime import datetime, timedelta
import time
from vision import get_bluestacks_geometry
from dictionaries import read_sheet_dictionary, BIG_DICT_AREA, SAMLL_DICT_AREA  
import config_to_images as image_config
from log_output import log, Logger
from game import update_game, start_game
from config import LOG_FILE
from tasks.shops import manage_shops
from tasks.alliances import manage_alliances
from tasks.gda_ops import manage_gda_ops
from tasks.gda_events import manage_gda_events
from tasks.campaign import manage_campaign_page
from tasks.early_validations import manage_eraly_validation
sys.stdout = Logger(LOG_FILE)

# =========================
# GŁÓWNY PROGRAM
# =========================
def main(nIteration=1, toRestart =0, InitialParameterDictionary={}):

    toRestartInNextRun = toRestart

    iStoreToCheck = 1  
                     
    # if (1==0):
    #     open the game
    ParameterDictionary = InitialParameterDictionary
    
    if int(ParameterDictionary['UPDATE_GAME']) == 1:
        update_game()
    
    start_game()

    log(f"Starting early validation and checks...")
    toRestartInNextRun = manage_eraly_validation(ParameterDictionary=ParameterDictionary, toRestartInNextRun=toRestartInNextRun, nIteration=nIteration)

    log(f"Starting campaign page management...")
    toRestartInNextRun = manage_campaign_page(ParameterDictionary=ParameterDictionary, toRestartInNextRun=toRestartInNextRun, nIteration=nIteration)

    if int(ParameterDictionary['GDA_OPS_RUN']) == 1:
        log(f"Starting GDA ops management...")
        toRestartInNextRun = manage_gda_ops(ParameterDictionary=ParameterDictionary, toRestartInNextRun=toRestartInNextRun)

    
    if int(ParameterDictionary['GDA_EVENT_RUN']) == 1:
        log(f"Starting GDA events management...")
        toRestartInNextRun = manage_gda_events(ParameterDictionary=ParameterDictionary, toRestartInNextRun=toRestartInNextRun)
        
    log(f"Starting alliance management...")
    manage_alliances(ParameterDictionary=ParameterDictionary, nIteration=nIteration)
        
    # dodać obsługe tego tylko raz na X cykli
 
    # resfresh shops
    # dodać obsługe tego tylko raz na X cykli
    
    log(f"Starting shop management...")
    toRestartInNextRun = manage_shops(ParameterDictionary=ParameterDictionary, toRestartInNextRun=toRestartInNextRun)
    log(f"Done!")

    return toRestartInNextRun

# =========================
# KONFIGURACJA
# =========================
if __name__ == "__main__":

    # ParameterDictionary = read_sheet_dictionary("A5:B6")
    # INTERVAL = int(ParameterDictionary['WAITING_TIME']) * 60
    ITERATION = 1
    PREVIOUS_ITERATION = 0

    ParameterDictionaryBig_default = read_sheet_dictionary(BIG_DICT_AREA)
    ParameterDictionarySmall_default = read_sheet_dictionary(SAMLL_DICT_AREA)
    WINDOW_HEIGHT = None

    while True:

        cycle_start = time.time()

        print("\n==============================")
        log(f"STARTING NEW CYCLE #{ITERATION}")
        print("==============================\n")
        start_game()
        current_window_height = get_bluestacks_geometry()["height"]

        if current_window_height != WINDOW_HEIGHT:
            # image_config.load_images()
            image_config.load_images_dict()
            WINDOW_HEIGHT = current_window_height

        ParameterDictionaryBig = read_sheet_dictionary(BIG_DICT_AREA)
        if ParameterDictionaryBig is None:
            log("Unable to load parameters. Get dictionary from backup.")
            ParameterDictionaryBig = ParameterDictionaryBig_default
        else:
            log("Dictionary [big] has been extracted succesfully.")

        ParameterDictionarySmall = read_sheet_dictionary(SAMLL_DICT_AREA)
        if ParameterDictionarySmall is None:
            log("Unable to load parameters. Get dictionary from backup.")
            ParameterDictionarySmall = ParameterDictionarySmall_default
        else:
            log("Dictionary [small] has been extracted succesfully.")
        
        INTERVAL = int(ParameterDictionaryBig['WAITING_TIME']) * 60

        try:
            if int(ParameterDictionaryBig['ACTIVE']) == 1:
                PREVIOUS_ITERATION = main(nIteration=ITERATION, toRestart=PREVIOUS_ITERATION, InitialParameterDictionary=ParameterDictionarySmall)
            else:
                PREVIOUS_ITERATION = 1
                log(f"For cycle #{ITERATION} there wont be any actions performed. Check configuration parameters in spredsheet...")
        except Exception as e:
            log(f"Issue occurs: {e}")

        elapsed = time.time() - cycle_start

        log(f"Cycle #{ITERATION} took {elapsed:.1f} seconds.")

        ITERATION += 1

        # Obliczenie godziny kolejnego cyklu
        next_run = datetime.now() + timedelta(seconds=INTERVAL)

        log(f"Next cycle starts #{ITERATION} at {next_run.strftime('%H:%M:%S')}")

        time.sleep(INTERVAL)