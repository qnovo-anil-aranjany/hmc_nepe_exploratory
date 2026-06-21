"""Test Module Description:
    This test do AFC - CTE call. Test input generates index increment.
    For each test cycle, NVM is saved at the end of cycle and loaded at the begininning of next cycle.
    This test help to detect CTE issues if any with varying NVM data.

Requirements:
    - [JIRA ticket or requirement reference]
    - Python version >= 3.10.4
    - Pytest version >= 7.4.3
"""

import os
import yaml
from .__main__ import *

SKIP_TEST = False

ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE = 15
if not SKIP_TEST:
    _INPUT_DIR = "test_data/time_based/input_data"

    input_files_1 = [
        "260420_AFC+CTE_MP1.3.2.0.0_3646_50kW_m30t_soc9to90.csv",
        "251216_AFC+CTE_3646_MP1.1.7.1.0_DC_50kW_coolent30_tempsensorX_25t.csv",
        "251219_AFC+CTE_3646_MP1.1.7.1.0_DC_50kW_coolent30_amb_-7t.csv",
        "251224_AFC+CTE_1889_MP1.1.7.1.0_DC_50kW_coolent30_amb_+45t.csv",
        "260107_AFC+CTE_3646_MP1.1.7.1.0_DC_50kW_soc15to81real_road.csv",
        "260113_AFC+CTE_3646_MP1.1.7.4.0_400kW_coolent30_25t.csv",
        "260113_AFC+CTE_7784_MP1.1.7.4.0_400kW_coolent30_-7t.csv",
        "260121_AFC+CTE_3646_MP1.1.8.0.0_DC_400kW_after_realroad_dsoc7_100_amb_4t.csv",
        "260122_AFC+CTE_3646_MP1.1.8.0.0_Dsoc9to100_400kW_coolent30_-30t.csv",
        "260122_AFC+CTE_7784_MP1.1.8.0.0_Dsoc9to100_400kW_coolent30_45t.csv",
        "260204_AFC+CTE_3646_MP1.1.8.0.0_AC_charger01.csv",
        "260410_AFC+CTE_MP1.3.2.0.0_3646_400kW_45t_soc10to100.csv",
    ]

    input_files = ["260605_AFC+CTE_MP1.3.4.0.0_70944_400kw_soc5to90_chg1.csv"]
    #input_files = ["251216_AFC+CTE_3646_MP1.1.7.1.0_DC_50kW_coolent30_tempsensorX_25t.csv"]
    # LOG_FILE = _FILENAME.split(".")[0] + "_Log.txt"

    module_path = abspath(__file__)
    _OUTPUT = "test_data/time_based/output_data"
    output_path = join(dirname(module_path), _OUTPUT)

    _MODULE_PATH = Path(__file__).parent
    _BASE_DIR = _MODULE_PATH / "test_data" / "time_based_data"
    _DIR_PATH_OUTPUT_DATA = _BASE_DIR / "output_data"
    _NVM_FILENAME = "NVMRegion"
    _INPUT_FILENAME = "InputFile"
    _FULL_NVM_FILENAME = f"{_NVM_FILENAME}_file"

    """
    log_file = join(output_path, f"Log_{LOG_FILE}")
    if os.path.exists(log_file):
        os.remove(log_file)
    """
    """
    Write logs to a file for later debugging.
    """


    def SaveNVM(data_list, directory, filename, backup_suffix):
        """Save a list to a YAML file and create a backup copy.

        Args:
            data_list: The list to save
            directory: Directory path where to save the file
            filename: Name of the YAML file (with or without .yaml extension)
            backup_suffix: Suffix to add to backup filename (e.g., "backup" -> "filename_backup.yaml")
        """
        # Ensure directory exists
        os.makedirs(directory, exist_ok=True)

        # Add .yaml extension if not present
        if not filename.endswith('.yaml'):
            filename += '.yaml'

        # Create main file path
        file_path = os.path.join(directory, filename)

        # Create backup filename
        base_name = filename.replace('.yaml', '')
        backup_filename = f"{base_name}_{backup_suffix}.yaml"
        backup_file_path = os.path.join(directory, backup_filename)

        # Save list to main YAML file
        with open(file_path, 'w') as file:
            yaml.dump(data_list, file, default_flow_style=False)

        # Save list to backup YAML file
        with open(backup_file_path, 'w') as file:
            yaml.dump(data_list, file, default_flow_style=False)

        print(f"List saved to {file_path}")
        print(f"Backup saved to {backup_file_path}")


    def LoadNVM(directory, filename, nvm_size=1):
        """Load a list from a YAML file.

        Args:
            directory: Directory path where the file is located
            filename: Name of the YAML file (with or without .yaml extension)
            nvm_size: Size of NVM array

        Returns:
            list: The loaded list, or empty list if file doesn't exist
        """
        # Add .yaml extension if not present
        if not filename.endswith('.yaml'):
            filename += '.yaml'

        # Create full file path
        file_path = os.path.join(directory, filename)

        # Check if file exists
        if not os.path.exists(file_path):
            print(f"File {file_path} doesn't exist. Returning empty list.")
            return [0] * nvm_size

        # Load list from YAML file
        with open(file_path, 'r') as file:
            data = yaml.safe_load(file)

        # Ensure we return a list even if file contains other data types
        if isinstance(data, list):
            print(f"NVM loaded from {file_path}")
            return data
        else:
            print(f"Warning: File contains {type(data)}, not a list. Returning empty list.")
            return []

    def write_to_log(log_file, data):
        with open(log_file, "a") as file:
            file.write(data)
            file.write("\n")

    """
    fund error rate between two numbers
    """

    def find_error_rate(observed, actual):
        return (abs(observed - actual) / actual) * 100

    """
    Parse data from csv file and populate Input structure
    """

    def parse_AFC_HMC_Data(input_file):
        input_path = join(dirname(module_path), _INPUT_DIR)
        csv_path = join(input_path, input_file)
        test_cases = []

        # Open the CSV file
        # Iterate over each row in the CSV
        for row in iter_file(csv_path):
            # Get inputs
            #print(row.keys())
            test_filename = "AFC_CTE_Behavioural_Test.csv"
            Time = int(ast.literal_eval(row["Time"]))
            StartSOC = round(float(row["cte_input_params.soc_start"]))
            EndSOC = round(float(row["cte_input_params.soc_end"]))
            CTE_Mah = round(float(row["cte_input_params.battcap_mah"]))
            CTE_Amb = round(round(float(row["cte_input_params.ambient_temp"])))
            CTE_PowChg = round(float(row["cte_input_params.pwr_chg"]))

            battery_state = round(float(row["cte_input_params.charging_now"]))
            EVSEChgStatus = round(float(row["cte_input_params.charging_now"]))
            battery_state = 1
            EVSEChgStatus = 1
            cte_tbmin = round(float(row["cte_input_params.tb_min"]))
            cte_tbmax = round(float(row["cte_input_params.tb_max"]))
            cte_charging_80_input = int(float(row["cte_result.charging.time_80"]))

            PackSOC = round(float(row["real_SOC"])) * 10
            PackSOC_DR = 1
            PackCurr = -int(float(row["current"])) * 100
            PackCurr_DR = 1
            CellVolts = [round(float(row[f"cell_{i}"])) for i in range(1, 193)]
            CellVolts_DR = [1] * 192
            TempSnsrs = [round(float(row[f"Temp_{i}_"])) for i in range(0, 18)]
            TempSnsrs_DR = [1] * 18
            MinTempSnsr = round(min(TempSnsrs))
            MinTempSnsr_DR = 1

            MaxTempSnsr = round(max(TempSnsrs))
            MaxTempSnsr_DR = 1
            ChgPackCapcty = 150000
            ChgPackCapcty_DR = 1

            # Format data for parametrized test
            test_case = {
                "Inputs": {
                    "filename": test_filename,
                    "Time": Time,
                    "StartSOC": StartSOC,
                    "EndSOC": EndSOC,
                    "CTE_Mah": CTE_Mah,
                    "CTE_Amb": CTE_Amb,
                    "CTE_PowChg": CTE_PowChg,
                    "battery_state": battery_state,
                    "EVSEChgStatus": EVSEChgStatus,
                    "cte_tbmin": cte_tbmin,
                    "cte_tbmax": cte_tbmax,
                    "input_charge_time_80": cte_charging_80_input,
                    "PackSOC": PackSOC,
                    "PackSOC_DR": PackSOC_DR,
                    "PackCurr": PackCurr,
                    "PackCurr_DR": PackCurr_DR,
                    "CellVolts": CellVolts,
                    "CellVolts_DR": CellVolts_DR,
                    "TempSnsrs": TempSnsrs,
                    "TempSnsrs_DR": TempSnsrs_DR,
                    "MinTempSnsr": MinTempSnsr,
                    "MinTempSnsr_DR": MinTempSnsr_DR,
                    "MaxTempSnsr": MaxTempSnsr,
                    "MaxTempSnsr_DR": MaxTempSnsr_DR,
                    "ChgPackCapcty": ChgPackCapcty,
                    "ChgPackCapcty_DR": ChgPackCapcty_DR,
                },
                "Expected": {},
            }
            test_cases.append(test_case)
        return test_cases

    """
    Test case: time based test
    Read csv file, get parsed data in Input structure.
    Call AFC for each line from Input structure, populate AFC_CTE info structure.
    After each AFC call, call CTE for 10 times (each 100 ms)
    Receive CTE estimates and validate.
    """


    @allure.feature(
        """
            JIRA-ID: CTE-83, QAFC-110

            Steps:\
            Step1: Have the source files ready for generating binary for swc_fast_charge.,\
            Step2: Generate binary (shared dll using cmake) using cmake, \
            Step3: Invoke AFC api call,\
            Step4: Invoke CTE api call, \
            Step5: Measure estimated and actual charge time , compare and fcalculate error rate\
            Step6: Error rate should be within KPI limit for over estimation, CTE should not under estimate.

            Source_File_In_Test: qnovo_afc_api.c, qnovo_cte.c
            Method_In_Test: Qnovo_AFC, Qnovo_CTE

            parent_suite: customer_hmc_nepe_suite
            suite: afc_system_test
            sub_suite: afc_cte_integration
        """
    )
    @pytest.mark.parametrize("input_file", input_files)
    def test_hmc_afc_cte_behavioural(lib, input_file):
        """
        AFC + CTE integration test
        """
        all_time_steps = parse_AFC_HMC_Data(input_file)

        LOG_FILE = input_file.split(".cav")[0] + "_Log.txt"
        log_file = join(output_path, f"Log_{LOG_FILE}")
        if os.path.exists(log_file):
            os.remove(log_file)
        output_result_path = join(output_path, f"processed_CTE_{input_file}")

        lib.VaAPI_Cmp_NVMRegion = LoadNVM(directory=str(_DIR_PATH_OUTPUT_DATA), filename=_FULL_NVM_FILENAME,
                                          nvm_size=size(lib.VaAPI_Cmp_NVMRegion))
        # Initialize results
        results = {
            "Filename": [],
            "Time": [],
            "EndSOC": [],
            "Battery_State": [],
            "EVSEChgStatus": [],
            " ": [],
            "ErrorFlags (dec)": [],
            "ErrorFlags (bin)": [],
            "ChgCompletionFlag": [],
            "AFC_CTE_HighestIndex": [],
            "NVM_HighestIndex": [],
            "NVM_HighestIndex2": [],
            "ChgPackCurr": [],
            "PackSOC": [],
            "Mintemp": [],
            "MaxTemp": [],
            "AFC_Slicing_Status": [],
        }
        cte_first_execution = True
        charging_started = False

        ele_addr = ffi.addressof(lib, "cte_status")
        status_ptr = ffi.cast("uint32_t*", ele_addr)
        lib.Qnovo_AFC_Init()
        test_i = 0
        test_failed = False
        for each_time_step in all_time_steps:
            #print(each_time_step)
            test_i += 1
            print(f"Current row : {test_i}")
            #if test_i == 100:
            #    break
            # Initialize lib values before AFC call.
            test_filename = each_time_step["Inputs"]["filename"]
            input_time = each_time_step["Inputs"]["Time"]
            input_time_80 = each_time_step["Inputs"]["input_charge_time_80"]
            battery_state = each_time_step["Inputs"]["battery_state"]
            lib.VeAPI_b_EVSEChgStatus = each_time_step["Inputs"]["EVSEChgStatus"]
            lib.VeAPI_I_PackCurr = each_time_step["Inputs"]["PackCurr"]
            lib.VeAPI_b_PackCurr_DR = each_time_step["Inputs"]["PackCurr_DR"]
            lib.VaAPI_U_CellVolts = each_time_step["Inputs"]["CellVolts"]
            lib.VaAPI_b_CellVolts_DR = each_time_step["Inputs"]["CellVolts_DR"]
            lib.VaAPI_T_TempSnsrs = each_time_step["Inputs"]["TempSnsrs"]
            lib.VaAPI_b_TempSnsrs_DR = each_time_step["Inputs"]["TempSnsrs_DR"]
            lib.VeAPI_T_MinTempSnsr = each_time_step["Inputs"]["MinTempSnsr"]
            lib.VeAPI_b_MinTempSnsr_DR = each_time_step["Inputs"]["MinTempSnsr_DR"]
            lib.VeAPI_T_MaxTempSnsr = each_time_step["Inputs"]["MaxTempSnsr"]
            lib.VeAPI_b_MaxTempSnsr_DR = each_time_step["Inputs"]["MaxTempSnsr_DR"]
            lib.VeAPI_Cap_ChgPackCapcty = each_time_step["Inputs"]["ChgPackCapcty"]
            lib.VeAPI_b_ChgPackCapcty_DR = each_time_step["Inputs"]["ChgPackCapcty_DR"]
            lib.VeAPI_Pct_PackSOC = each_time_step["Inputs"]["PackSOC"]
            lib.VeAPI_b_PackSOC_DR = each_time_step["Inputs"]["PackSOC_DR"]

            # lib.afc_cte_info.magic = 0x6C47;
            # lib.afc_cte_info.data = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]

            # Call AFC
            while True:
                # Run Function
                # ------------------------------------------------
                lib.Qnovo_AFC(
                    lib.VaAPI_Cmp_NVMRegion,
                    lib.VaAPI_Cmp_NVMLoggingRegion,
                    lib.VeAPI_I_PackCurr,
                    lib.VeAPI_b_PackCurr_DR,
                    lib.VaAPI_U_CellVolts,
                    lib.VaAPI_b_CellVolts_DR,
                    lib.VaAPI_T_TempSnsrs,
                    lib.VaAPI_b_TempSnsrs_DR,
                    lib.VeAPI_T_MinTempSnsr,
                    lib.VeAPI_b_MinTempSnsr_DR,
                    lib.VeAPI_T_MaxTempSnsr,
                    lib.VeAPI_b_MaxTempSnsr_DR,
                    lib.VeAPI_Cap_ChgPackCapcty,
                    lib.VeAPI_b_ChgPackCapcty_DR,
                    lib.VeAPI_Pct_PackSOC,
                    lib.VeAPI_b_PackSOC_DR,
                    lib.VeAPI_b_EVSEChgStatus,
                    lib.VeAPI_e_EVSEChgLevel,
                    ffi.addressof(lib, "VaAFC_Cmp_CTE_Info"),
                    ffi.addressof(lib, "Output_SlicingStatus"),
                    ffi.addressof(lib, "VeAFC_e_ErrorFlags"),
                    ffi.addressof(lib, "VeAFC_I_ChgPackCurr"),
                    ffi.addressof(lib, "VeAFC_I_MaxReferenceCurr"),
                    ffi.addressof(lib, "VeAFC_I_MitigatedCurr"),
                    ffi.addressof(lib, "VeAFC_U_ChgPackVolt"),
                    ffi.addressof(lib, "VeAFC_b_ChgCompletionFlag"),
                    ffi.addressof(lib, "VeAFC_b_ExtremeAgingFlag"),
                    ffi.addressof(lib, "VeAFC_b_AbnormalAgingFlag"),
                    ffi.addressof(lib, "VeAFC_b_EarlyWarningAgingFlag"),
                    ffi.addressof(lib, "VeAFC_b_EOLFlag"),
                    ffi.addressof(lib, "VeAFC_b_SOCImbalanceFlag"),
                )

                # print(f"\n CTE status : {lib.cte_status}")
                # Record results
                results["Filename"].append(test_filename)
                results["Time"].append(input_time)
                results["EndSOC"].append(each_time_step["Inputs"]["EndSOC"])
                results["Battery_State"].append(battery_state)
                results["EVSEChgStatus"].append(lib.VeAPI_b_EVSEChgStatus)
                results[" "].append("")  # Divider between input and output
                results["ErrorFlags (dec)"].append(lib.VeAFC_e_ErrorFlags)
                results["ErrorFlags (bin)"].append(
                    format(lib.VeAFC_e_ErrorFlags, "032b")
                )
                results["ChgCompletionFlag"].append(lib.VeAFC_b_ChgCompletionFlag)
                results["ChgPackCurr"].append(lib.VeAFC_I_ChgPackCurr)
                results["Mintemp"].append(lib.VeAPI_T_MinTempSnsr)
                results["MaxTemp"].append(lib.VeAPI_T_MaxTempSnsr)
                results["PackSOC"].append(lib.VeAPI_Pct_PackSOC)

                results["AFC_CTE_HighestIndex"].append(lib_array_to_list(lib.s_AFC_CTE_Data.VaAFC_Cnt_CPVCorrIdxCte))

                max_indices = [max(lib.s_AFC_Track.NtAFC_Cnt_CPVCorrIdx[i][j] for i in range(192)) for j in range(15)]
                results["NVM_HighestIndex"].append(max_indices)

                results["NVM_HighestIndex2"].append(lib_array_to_list(lib.s_AFC_Track.NaAFC_Cnt_HighestCPVCorrIdx))

                lib.qnovo_cte(
                    each_time_step["Inputs"]["StartSOC"],
                    each_time_step["Inputs"]["EndSOC"],
                    each_time_step["Inputs"]["cte_tbmin"],
                    each_time_step["Inputs"]["cte_tbmax"],
                    each_time_step["Inputs"]["CTE_Amb"],
                    each_time_step["Inputs"]["CTE_PowChg"],
                    each_time_step["Inputs"]["CTE_Mah"],
                    lib.VeAPI_b_EVSEChgStatus,
                    lib.VaAFC_Cmp_CTE_Info,
                    ffi.addressof(lib, "cte_estimates"),
                    status_ptr,
                )
                if lib.cte_status & 0x01 == 0:
                    print("\nCTE status is 0")
                # Store previous cte estimates for first time CTE call.
                if lib.Output_SlicingStatus == 0:
                    results["AFC_Slicing_Status"].append(0)
                    print("\n AFC slicing status 0")
                    break
                else:
                        results["AFC_Slicing_Status"].append(1)

            # charging is done and now next charge cycle.
            if battery_state == 0 and charging_started is True:
                write_to_log(log_file, "Resetting after a cycle")
                charging_started = False

        # Write results into csv
        write_output_to_excel(results, output_result_path)
        SaveNVM(data_list=list(lib.VaAPI_Cmp_NVMRegion), directory=str(_DIR_PATH_OUTPUT_DATA),
                filename=_FULL_NVM_FILENAME, backup_suffix=_INPUT_FILENAME)

        if test_failed:
            pytest.fail("Deviation current charger Failed")
