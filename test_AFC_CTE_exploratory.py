"""Test Module Description:
   This test generate and use random input data for AFC and AFC call CTE with randon
   input data for AFC-CTE info and CTE params. Test to see if there is any crash or infinite loop.
Requirements:
    - [JIRA ticket or requirement reference]
    - Python version >= 3.10.4
    - Pytest version >= 7.4.3
"""

import os

from .__main__ import *

SKIP_TEST = False

ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE = 15
if not SKIP_TEST:
    _INPUT_DIR = "test_data/time_based/input_data"
    _FILENAME = (
        "1_HMC__260122_AFC+CTE_7784_MP1.1.8.0.0_Dsoc9to100_400kW_coolent30_45t.csv"
    )

    input_files = [
        "260410_AFC+CTE_MP1.3.2.0.0_3646_400kW_45t_soc10to100.csv"
    ]


    # LOG_FILE = _FILENAME.split(".")[0] + "_Log.txt"

    module_path = abspath(__file__)
    _OUTPUT = "test_data/time_based/output_data"
    output_path = join(dirname(module_path), _OUTPUT)
    """
    log_file = join(output_path, f"Log_{LOG_FILE}")
    if os.path.exists(log_file):
        os.remove(log_file)
    """
    """
    Write logs to a file for later debugging.
    """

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
            # print(row.keys())
            test_filename = "AFC_CTE_Behavioural_Test.csv"
            Time = int(ast.literal_eval(row["Time"]))
            StartSOC = random.randint(0, 1000)
            EndSOC = random.randint(0, 1000)
            CTE_Mah = round(float(row["cte_input_params.battcap_mah"]))
            CTE_Amb = random.randint(-250, 1000)
            CTE_PowChg = random.randint(0, 573760)

            battery_state = 1 #random.randint(0, 1)
            EVSEChgStatus = 1 #random.randint(0, 1)
            cte_tbmin = random.randint(-250, 1000)
            cte_tbmax = random.randint(-250, 1000)
            cte_charging_80_input = int(float(row["cte_result.charging.time_80"]))

            PackSOC = random.randint(0, 1000) * 10
            PackSOC_DR = 1
            PackCurr = -random.randint(0, 200) * 100
            PackCurr_DR = 1
            CellVolts = [random.randint(0, 4500) for i in range(1, 193)]
            CellVolts_DR = [1] * 192
            TempSnsrs = [random.randint(-250, 1000) for i in range(0, 18)]
            TempSnsrs_DR = [1] * 18
            MinTempSnsr = random.randint(-250,0)
            MinTempSnsr_DR = 1

            MaxTempSnsr = random.randint(0,1000)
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

        # Initialize results
        results = {
            "Filename": [],
            "Time": [],
            "StartSOC": [],
            "EndSOC": [],
            "Battery_State": [],
            "EVSEChgStatus": [],
            " ": [],
            "ErrorFlags (dec)": [],
            "ErrorFlags (bin)": [],
            "ChgCompletionFlag": [],
            "CTE_Status": [],
            "charger_2_45_kw.time_80": [],
            "charger_2_45_kw.time_end_soc": [],
            "charger_2_64_kw.time_80": [],
            "charger_2_64_kw.time_end_soc": [],
            "charger_2_76_kw.time_80": [],
            "charger_2_76_kw.time_end_soc": [],
            "charger_2_88_kw.time_80": [],
            "charger_2_88_kw.time_end_soc": [],
            "charger_3_2_kw.time_80": [],
            "charger_3_2_kw.time_end_soc": [],
            "charger_10_9_kw.time_80": [],
            "charger_10_9_kw.time_end_soc": [],
            "charger_10_kw.time_80": [],
            "charger_10_kw.time_end_soc": [],
            "charger_50_kw.time_80": [],
            "charger_50_kw.time_end_soc": [],
            "charger_350_kw.time_80": [],
            "charger_350_kw.time_end_soc": [],
            "charging.time_80": [],
            "charging.time_end_soc": [],
        }
        cte_first_execution = True
        charging_started = False

        # For current charger
        soc_start_time_80 = 0
        soc_start_time_100 = 0
        expected_charge_time_80 = 0
        charging_80_completed = False
        charging_100_completed = False

        # for 350 kw
        soc_start_time_350_80 = 0
        soc_start_time_350_100 = 0
        expected_charge_time_350_80 = 0
        charging_350_80_completed = False
        charging_350_100_completed = False

        # For 50kw charger
        soc_start_time_50_80 = 0
        soc_start_time_50_100 = 0
        expected_charge_time_50_80 = 0
        charging_50_80_completed = False
        charging_50_100_completed = False

        # For 10_9kw charger
        soc_start_time_10_9_80 = 0
        soc_start_time_10_9_100 = 0
        expected_charge_time_10_9_80 = 0
        charging_10_9_80_completed = False
        charging_10_9_100_completed = False

        # For 10kw charger
        soc_start_time_10_80 = 0
        soc_start_time_10_100 = 0
        expected_charge_time_10_80 = 0
        charging_10_80_completed = False
        charging_10_100_completed = False

        # For 2_45kw charger
        soc_start_time_2_45_80 = 0
        soc_start_time_2_45_100 = 0
        expected_charge_time_2_45_80 = 0
        charging_2_45_80_completed = False
        charging_2_45_100_completed = False

        # For 3_2kw charger
        soc_start_time_3_2_80 = 0
        soc_start_time_3_2_100 = 0
        expected_charge_time_3_2_80 = 0
        charging_3_2_80_completed = False
        charging_3_2_100_completed = False

        # For 2_88kw charger
        soc_start_time_2_88_80 = 0
        soc_start_time_2_88_100 = 0
        expected_charge_time_2_88_80 = 0
        charging_2_88_80_completed = False
        charging_2_88_100_completed = False

        # For 2_64kw charger
        soc_start_time_2_64_80 = 0
        soc_start_time_2_64_100 = 0
        expected_charge_time_2_64_80 = 0
        charging_2_64_80_completed = False
        charging_2_64_100_completed = False

        # For 2_76kw charger
        soc_start_time_2_76_80 = 0
        soc_start_time_2_76_100 = 0
        expected_charge_time_2_76_80 = 0
        charging_2_76_80_completed = False
        charging_2_76_100_completed = False

        # previous CTE estimates (for comparing with current estimate)
        previous_charger_350_kw_time_end_soc = 0
        previous_charger_350_kw_time_80 = 0
        previous_charger_50_kw_time_end_soc = 0
        previous_charger_50_kw_time_80 = 0
        previous_charger_10_9_kw_time_end_soc = 0
        previous_charger_10_9_kw_time_80 = 0
        previous_charger_10_kw_time_end_soc = 0
        previous_charger_10_kw_time_80 = 0
        previous_charger_2_45_kw_time_end_soc = 0
        previous_charger_2_45_kw_time_80 = 0
        previous_charger_3_2_kw_time_end_soc = 0
        previous_charger_3_2_kw_time_80 = 0
        previous_charger_2_88_kw_time_end_soc = 0
        previous_charger_2_88_kw_time_80 = 0
        previous_charger_2_64_kw_time_end_soc = 0
        previous_charger_2_64_kw_time_80 = 0
        previous_charger_2_76_kw_time_end_soc = 0
        previous_charger_2_76_kw_time_80 = 0
        previous_charger_time_end_soc = 0
        previous_charger_time_80 = 0

        expected_charge_time_80 = 0
        expected_charge_time_350_80 = 0
        expected_charge_time_50_80 = 0
        expected_charge_time_10_9_80 = 0
        expected_charge_time_10_80 = 0
        expected_charge_time_2_45_80 = 0
        expected_charge_time_3_2_80 = 0
        expected_charge_time_2_88_80 = 0
        expected_charge_time_2_64_80 = 0
        expected_charge_time_2_76_80 = 0
        expected_charge_time_100 = 0
        expected_charge_time_350_100 = 0
        expected_charge_time_50_100 = 0
        expected_charge_time_10_9_100 = 0
        expected_charge_time_10_100 = 0
        expected_charge_time_2_45_100 = 0
        expected_charge_time_3_2_100 = 0
        expected_charge_time_2_88_100 = 0
        expected_charge_time_2_64_100 = 0
        expected_charge_time_2_76_100 = 0

        ele_addr = ffi.addressof(lib, "cte_status")
        status_ptr = ffi.cast("uint32_t*", ele_addr)
        lib.Qnovo_AFC_Init()
        test_i = 0
        test_failed = False
        for each_time_step in all_time_steps:
            #print(each_time_step)
            #test_i += 1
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

            lib.afc_cte_info.magic = 0x6C47;
            #lib.afc_cte_info.data = [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
            lib.afc_cte_info.data = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,1]


            # Call AFC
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
            write_to_log(log_file, f"New Data started: {each_time_step["Inputs"]["StartSOC"]}, {each_time_step["Inputs"]["EndSOC"]},"
                                   f"{each_time_step["Inputs"]["cte_tbmin"]}, {each_time_step["Inputs"]["cte_tbmax"]},"
                                   f"{each_time_step["Inputs"]["CTE_Amb"]}, {each_time_step["Inputs"]["CTE_PowChg"]},"
                                   f"{each_time_step["Inputs"]["CTE_Mah"]}, {lib.VeAPI_b_EVSEChgStatus}, {lib.VaAFC_Cmp_CTE_Info}")
            while True:
                '''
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
                '''
                lib.qnovo_cte(
                    132,
                    970,
                    -96,
                    -86,
                    875,
                    0,
                    125800,
                    0,
                    ffi.addressof(lib, "afc_cte_info"),
                    ffi.addressof(lib, "cte_estimates"),
                    status_ptr,
                )
                # print(f"\n CTE status : {lib.cte_status}")
                if lib.cte_status & 0x01 == 0:
                    print(f"CTE status: {lib.cte_status & 0x01}")
                    write_to_log(log_file, f"CTE status : {lib.cte_status & 0xFF}")
                    # Record results
                    results["Filename"].append(test_filename)
                    results["Time"].append(input_time)
                    results["StartSOC"].append(each_time_step["Inputs"]["StartSOC"])
                    results["EndSOC"].append(each_time_step["Inputs"]["EndSOC"])
                    results["Battery_State"].append(battery_state)
                    results["EVSEChgStatus"].append(lib.VeAPI_b_EVSEChgStatus)
                    results[" "].append("")  # Divider between input and output
                    results["ErrorFlags (dec)"].append(lib.VeAFC_e_ErrorFlags)
                    results["ErrorFlags (bin)"].append(
                        format(lib.VeAFC_e_ErrorFlags, "032b")
                    )
                    results["ChgCompletionFlag"].append(lib.VeAFC_b_ChgCompletionFlag)

                    results["CTE_Status"].append(lib.cte_status)
                    results["charging.time_end_soc"].append(
                        lib.cte_estimates.charging.time_end_soc
                    )
                    results["charging.time_80"].append(
                        lib.cte_estimates.charging.time_80
                    )

                    results["charger_350_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_350_kw.time_end_soc
                    )
                    results["charger_350_kw.time_80"].append(
                        lib.cte_estimates.charger_350_kw.time_80
                    )
                    results["charger_50_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_50_kw.time_end_soc
                    )
                    results["charger_50_kw.time_80"].append(
                        lib.cte_estimates.charger_50_kw.time_80
                    )
                    results["charger_10_9_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_10_9_kw.time_end_soc
                    )
                    results["charger_10_9_kw.time_80"].append(
                        lib.cte_estimates.charger_10_9_kw.time_80
                    )
                    results["charger_10_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_10_kw.time_end_soc
                    )
                    results["charger_10_kw.time_80"].append(
                        lib.cte_estimates.charger_10_kw.time_80
                    )
                    results["charger_2_45_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_2_45_kw.time_end_soc
                    )
                    results["charger_2_45_kw.time_80"].append(
                        lib.cte_estimates.charger_2_45_kw.time_80
                    )
                    results["charger_3_2_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_3_2_kw.time_end_soc
                    )
                    results["charger_3_2_kw.time_80"].append(
                        lib.cte_estimates.charger_3_2_kw.time_80
                    )
                    results["charger_2_88_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_2_88_kw.time_end_soc
                    )
                    results["charger_2_88_kw.time_80"].append(
                        lib.cte_estimates.charger_2_88_kw.time_80
                    )
                    results["charger_2_64_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_2_64_kw.time_end_soc
                    )
                    results["charger_2_64_kw.time_80"].append(
                        lib.cte_estimates.charger_2_64_kw.time_80
                    )
                    results["charger_2_76_kw.time_end_soc"].append(
                        lib.cte_estimates.charger_2_76_kw.time_end_soc
                    )
                    results["charger_2_76_kw.time_80"].append(
                        lib.cte_estimates.charger_2_76_kw.time_80
                    )
                    # Store previous cte estimates for first time CTE call.
                    if cte_first_execution:
                        write_to_log(
                            log_file,
                            f"CTE First execution, charging started : {charging_started}, battery_state : {battery_state}",
                        )
                        cte_first_execution = False
                        previous_charger_350_kw_time_end_soc = 0
                        previous_charger_350_kw_time_80 = 0
                        previous_charger_50_kw_time_end_soc = 0
                        previous_charger_50_kw_time_80 = 0
                        previous_charger_10_9_kw_time_end_soc = 0
                        previous_charger_10_9_kw_time_80 = 0
                        previous_charger_10_kw_time_end_soc = 0
                        previous_charger_10_kw_time_80 = 0
                        previous_charger_2_45_kw_time_end_soc = 0
                        previous_charger_2_45_kw_time_80 = 0
                        previous_charger_3_2_kw_time_end_soc = 0
                        previous_charger_3_2_kw_time_80 = 0
                        previous_charger_2_88_kw_time_end_soc = 0
                        previous_charger_2_88_kw_time_80 = 0
                        previous_charger_2_64_kw_time_end_soc = 0
                        previous_charger_2_64_kw_time_80 = 0
                        previous_charger_2_76_kw_time_end_soc = 0
                        previous_charger_2_76_kw_time_80 = 0
                        previous_charger_time_end_soc = 0
                        previous_charger_time_80 = 0
                    else:
                        # Second CTE call onwards , compare CTE estimates
                        if previous_charger_time_80 > 0:
                            if (
                                lib.cte_estimates.charging.time_end_soc
                                > previous_charger_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_100: against input time : : {input_time}, "
                                    f"current est : {lib.cte_estimates.charging.time_end_soc},"
                                    f"previous est: {previous_charger_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charging.time_end_soc
                                    - previous_charger_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_100: against input time : : {input_time}, "
                                    f"current est : {lib.cte_estimates.charging.time_end_soc},"
                                    f"previous est: {previous_charger_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charging.time_80
                                > previous_charger_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charging.time_80},"
                                    f"previous est: {previous_charger_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charging.time_80
                                    - previous_charger_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5 , check output file "
                                    f"Current Charger_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charging.time_80},"
                                    f"previous est: {previous_charger_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_350_kw.time_end_soc
                                > previous_charger_350_kw_time_end_soc
                            ):
                                write_to_log(
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_350_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_350_kw.time_end_soc},"
                                    f"previous est: {previous_charger_350_kw_time_end_soc}"
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_350_kw.time_end_soc
                                    - previous_charger_350_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_350_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_350_kw.time_end_soc},"
                                    f"previous est: {previous_charger_350_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_350_kw.time_80
                                > previous_charger_350_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_350_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_350_kw.time_80},"
                                    f"previous est: {previous_charger_350_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_350_kw.time_80
                                    - previous_charger_350_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_350_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_350_kw.time_80},"
                                    f"previous est: {previous_charger_350_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_50_kw.time_end_soc
                                > previous_charger_50_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_50_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_50_kw.time_end_soc},"
                                    f"previous est: {previous_charger_50_kw_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_50_kw.time_end_soc
                                    - previous_charger_50_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_50_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_50_kw.time_end_soc},"
                                    f"previous est: {previous_charger_50_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_50_kw.time_80
                                > previous_charger_50_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_50_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_50_kw.time_80},"
                                    f"previous est: {previous_charger_50_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_50_kw.time_80
                                    - previous_charger_50_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_50_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_50_kw.time_80},"
                                    f"previous est: {previous_charger_50_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_10_9_kw.time_end_soc
                                > previous_charger_10_9_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_9_kw.time_end_soc},"
                                    f"previous est: {previous_charger_10_9_kw_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_10_9_kw.time_end_soc
                                    - previous_charger_10_9_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_9_kw.time_end_soc},"
                                    f"previous est: {previous_charger_10_9_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_10_9_kw.time_80
                                > previous_charger_10_9_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_9_kw.time_80},"
                                    f"previous est: {previous_charger_10_9_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_10_9_kw.time_80
                                    - previous_charger_10_9_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_9_kw.time_80},"
                                    f"previous est: {previous_charger_10_9_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_10_kw.time_end_soc
                                > previous_charger_10_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output  "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_kw.time_end_soc},"
                                    f"previous est: {previous_charger_10_kw_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_10_kw.time_end_soc
                                    - previous_charger_10_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output  "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_kw.time_end_soc},"
                                    f"previous est: {previous_charger_10_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_10_kw.time_80
                                > previous_charger_10_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_kw.time_80},"
                                    f"previous est: {previous_charger_10_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_10_kw.time_80
                                    - previous_charger_10_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_10_kw.time_80},"
                                    f"previous est: {previous_charger_10_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_2_45_kw.time_end_soc
                                > previous_charger_2_45_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_45_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_45_kw_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_45_kw.time_end_soc
                                    - previous_charger_2_45_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_45_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_45_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_2_45_kw.time_80
                                > previous_charger_2_45_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_2_45_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_45_kw.time_80},"
                                    f"previous est: {previous_charger_2_45_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_45_kw.time_80
                                    - previous_charger_2_45_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_2_45_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_45_kw.time_80},"
                                    f"previous est: {previous_charger_2_45_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_3_2_kw.time_end_soc
                                > previous_charger_3_2_kw_time_end_soc
                            ):
                                write_to_log(
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_3_2_kw.time_end_soc},"
                                    f"previous est: {previous_charger_3_2_kw_time_end_soc}"
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_3_2_kw.time_end_soc
                                    - previous_charger_3_2_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_3_2_kw.time_end_soc},"
                                    f"previous est: {previous_charger_3_2_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_3_2_kw.time_80
                                > previous_charger_3_2_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_3_2_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_3_2_kw.time_80},"
                                    f"previous est: {previous_charger_3_2_kw_time_80} ",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_3_2_kw.time_80
                                    - previous_charger_3_2_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_3_2_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_3_2_kw.time_80},"
                                    f"previous est: {previous_charger_3_2_kw_time_80} ",
                                )

                            if (
                                lib.cte_estimates.charger_2_88_kw.time_end_soc
                                > previous_charger_2_88_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_88_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_88_kw_time_end_soc} ",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_88_kw.time_end_soc
                                    - previous_charger_2_88_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_88_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_88_kw_time_end_soc} ",
                                )

                            if (
                                lib.cte_estimates.charger_2_88_kw.time_80
                                > previous_charger_2_88_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_2_88_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_88_kw.time_80},"
                                    f"previous est: {previous_charger_2_88_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_88_kw.time_80
                                    - previous_charger_2_88_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_2_88_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_88_kw.time_80},"
                                    f"previous est: {previous_charger_2_88_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_2_64_kw.time_end_soc
                                > previous_charger_2_64_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_64_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_64_kw_time_end_soc}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_64_kw.time_end_soc
                                    - previous_charger_2_64_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_64_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_64_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_2_64_kw.time_80
                                > previous_charger_2_64_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_2_64_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_64_kw.time_80},"
                                    f"previous est: {previous_charger_2_64_kw_time_80}",
                                )

                            if (
                                abs(
                                    lib.cte_estimates.charger_2_64_kw.time_80
                                    - previous_charger_2_64_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_2_64_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_64_kw.time_80},"
                                    f"previous est: {previous_charger_2_64_kw_time_80}",
                                )

                            if (
                                lib.cte_estimates.charger_2_76_kw.time_end_soc
                                > previous_charger_2_76_kw_time_end_soc
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_76_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_76_kw_time_end_soc}",
                                )

                            if (
                                abs(
                                    lib.cte_estimates.charger_2_76_kw.time_end_soc
                                    - previous_charger_2_76_kw_time_end_soc
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_10_9_100: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_76_kw.time_end_soc},"
                                    f"previous est: {previous_charger_2_76_kw_time_end_soc}",
                                )

                            if (
                                lib.cte_estimates.charger_2_76_kw.time_80
                                > previous_charger_2_76_kw_time_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than previous estimate, check output file "
                                    f"Current Charger_2_76_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_76_kw.time_80},"
                                    f"previous est: {previous_charger_2_76_kw_time_80}",
                                )
                            if (
                                abs(
                                    lib.cte_estimates.charger_2_76_kw.time_80
                                    - previous_charger_2_76_kw_time_80
                                )
                                > 5
                            ):
                                write_to_log(
                                    log_file,
                                    f"Current CTE estimate is greater than 5, check output file "
                                    f"Current Charger_2_76_80: against input time : {input_time},"
                                    f"current est : {lib.cte_estimates.charger_2_76_kw.time_80},"
                                    f"previous est: {previous_charger_2_76_kw_time_80}",
                                )

                            # Store current value as previous value
                            previous_charger_time_end_soc = (
                                lib.cte_estimates.charging.time_end_soc
                            )
                            previous_charger_time_80 = (
                                lib.cte_estimates.charging.time_80
                            )
                            previous_charger_350_kw_time_end_soc = (
                                lib.cte_estimates.charger_350_kw.time_end_soc
                            )
                            previous_charger_350_kw_time_80 = (
                                lib.cte_estimates.charger_350_kw.time_80
                            )
                            previous_charger_50_kw_time_end_soc = (
                                lib.cte_estimates.charger_50_kw.time_end_soc
                            )
                            previous_charger_50_kw_time_80 = (
                                lib.cte_estimates.charger_50_kw.time_80
                            )
                            previous_charger_10_9_kw_time_end_soc = (
                                lib.cte_estimates.charger_10_9_kw.time_end_soc
                            )
                            previous_charger_10_9_kw_time_80 = (
                                lib.cte_estimates.charger_10_9_kw.time_80
                            )
                            previous_charger_10_kw_time_end_soc = (
                                lib.cte_estimates.charger_10_kw.time_end_soc
                            )
                            previous_charger_10_kw_time_80 = (
                                lib.cte_estimates.charger_10_kw.time_80
                            )
                            previous_charger_2_45_kw_time_end_soc = (
                                lib.cte_estimates.charger_2_45_kw.time_end_soc
                            )
                            previous_charger_2_45_kw_time_80 = (
                                lib.cte_estimates.charger_2_45_kw.time_80
                            )
                            previous_charger_3_2_kw_time_end_soc = (
                                lib.cte_estimates.charger_3_2_kw.time_end_soc
                            )
                            previous_charger_3_2_kw_time_80 = (
                                lib.cte_estimates.charger_3_2_kw.time_80
                            )
                            previous_charger_2_88_kw_time_end_soc = (
                                lib.cte_estimates.charger_2_88_kw.time_end_soc
                            )
                            previous_charger_2_88_kw_time_80 = (
                                lib.cte_estimates.charger_2_88_kw.time_80
                            )
                            previous_charger_2_64_kw_time_end_soc = (
                                lib.cte_estimates.charger_2_64_kw.time_end_soc
                            )
                            previous_charger_2_64_kw_time_80 = (
                                lib.cte_estimates.charger_2_64_kw.time_80
                            )
                            previous_charger_2_76_kw_time_end_soc = (
                                lib.cte_estimates.charger_2_76_kw.time_end_soc
                            )
                            previous_charger_2_76_kw_time_80 = (
                                lib.cte_estimates.charger_2_76_kw.time_80
                            )

                    # Charging started (Charging state was unplugged)
                    if (
                        battery_state == 1
                        and charging_started is False
                        and input_time_80 > 0
                        and each_time_step["Inputs"]["StartSOC"] > 138
                    ):
                        write_to_log(
                            log_file, f"Charging started: input time : {input_time}"
                        )
                        # Store input time from csv data as charging start time
                        soc_start_time_80 = input_time
                        soc_start_time_100 = input_time
                        soc_start_time_350_80 = input_time
                        soc_start_time_350_100 = input_time
                        soc_start_time_50_80 = input_time
                        soc_start_time_50_100 = input_time
                        soc_start_time_10_9_80 = input_time
                        soc_start_time_10_9_100 = input_time
                        soc_start_time_10_80 = input_time
                        soc_start_time_10_100 = input_time
                        soc_start_time_2_45_80 = input_time
                        soc_start_time_2_45_100 = input_time
                        soc_start_time_3_2_80 = input_time
                        soc_start_time_3_2_100 = input_time
                        soc_start_time_2_88_80 = input_time
                        soc_start_time_2_88_100 = input_time
                        soc_start_time_2_64_80 = input_time
                        soc_start_time_2_64_100 = input_time
                        soc_start_time_2_76_80 = input_time
                        soc_start_time_2_76_100 = input_time

                        expected_charge_time_80 = lib.cte_estimates.charging.time_80
                        expected_charge_time_350_80 = (
                            lib.cte_estimates.charger_350_kw.time_80
                        )
                        expected_charge_time_50_80 = (
                            lib.cte_estimates.charger_50_kw.time_80
                        )
                        expected_charge_time_10_9_80 = (
                            lib.cte_estimates.charger_10_9_kw.time_80
                        )
                        expected_charge_time_10_80 = (
                            lib.cte_estimates.charger_10_kw.time_80
                        )
                        expected_charge_time_2_45_80 = (
                            lib.cte_estimates.charger_2_45_kw.time_80
                        )
                        expected_charge_time_3_2_80 = (
                            lib.cte_estimates.charger_3_2_kw.time_80
                        )
                        expected_charge_time_2_88_80 = (
                            lib.cte_estimates.charger_2_88_kw.time_80
                        )
                        expected_charge_time_2_64_80 = (
                            lib.cte_estimates.charger_2_64_kw.time_80
                        )
                        expected_charge_time_2_76_80 = (
                            lib.cte_estimates.charger_2_76_kw.time_80
                        )
                        expected_charge_time_100 = (
                            lib.cte_estimates.charging.time_end_soc
                        )
                        expected_charge_time_350_100 = (
                            lib.cte_estimates.charger_350_kw.time_end_soc
                        )
                        expected_charge_time_50_100 = (
                            lib.cte_estimates.charger_50_kw.time_end_soc
                        )
                        expected_charge_time_10_9_100 = (
                            lib.cte_estimates.charger_10_9_kw.time_end_soc
                        )
                        expected_charge_time_10_100 = (
                            lib.cte_estimates.charger_10_kw.time_end_soc
                        )
                        expected_charge_time_2_45_100 = (
                            lib.cte_estimates.charger_2_45_kw.time_end_soc
                        )
                        expected_charge_time_3_2_100 = (
                            lib.cte_estimates.charger_3_2_kw.time_end_soc
                        )
                        expected_charge_time_2_88_100 = (
                            lib.cte_estimates.charger_2_88_kw.time_end_soc
                        )
                        expected_charge_time_2_64_100 = (
                            lib.cte_estimates.charger_2_64_kw.time_end_soc
                        )
                        expected_charge_time_2_76_100 = (
                            lib.cte_estimates.charger_2_76_kw.time_end_soc
                        )
                        write_to_log(
                            log_file,
                            f"Expected expected_charge_time_80 : {expected_charge_time_80}",
                        )
                        write_to_log(
                            log_file,
                            f"Expected expected_charge_time_350_80 : {expected_charge_time_350_80}",
                        )
                        charging_started = True

                    if charging_started:
                        # Charging started and 80% charging completed now. Current Charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charging.time_80 == 0
                            and charging_80_completed is False
                        ):
                            write_to_log(
                                log_file,
                                f"Charger 80 reached, input time : {input_time}",
                            )
                            soc_end_time_80 = input_time
                            charging_80_completed = True
                            actual_charge_time_80 = soc_end_time_80 - soc_start_time_80
                            write_to_log(
                                log_file,
                                f"Estimated charge time (Current_Charger): {expected_charge_time_80}, actual : {actual_charge_time_80}",
                            )
                            if expected_charge_time_80 and actual_charge_time_80:
                                write_to_log(
                                    log_file,
                                    f"Estimated ChargeTime (Current_Charger): {expected_charge_time_80} and Actual ChargeTime: {actual_charge_time_80}",
                                )
                                deviation_80 = find_error_rate(
                                    expected_charge_time_80, actual_charge_time_80
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity current charger: {deviation_80}",
                                )
                                if (
                                    deviation_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for current charger 80% capacity is above KPI: {deviation_80}",
                                    )
                                    write_output_to_excel(results, output_result_path)
                                    if expected_charge_time_80 < actual_charge_time_80:
                                        write_to_log(log_file, "Under Estimation\n")
                                    else:
                                        write_to_log(log_file, "Over Estimation\n")
                                    test_failed = True
                                    # pytest.fail("Deviation current charger  for 80% Failed")

                        # Charging started and 80% charging completed now. 350kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_350_kw.time_80 == 0
                            and charging_350_80_completed is False
                        ):
                            soc_end_time_350_80 = input_time
                            charging_350_80_completed = True
                            actual_charge_time_350_80 = (
                                soc_end_time_350_80 - soc_start_time_350_80
                            )
                            if (
                                expected_charge_time_350_80
                                and actual_charge_time_350_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (350KW): {expected_charge_time_350_80} and Actual ChargeTime: {actual_charge_time_350_80}",
                                )
                                deviation_350_80 = find_error_rate(
                                    expected_charge_time_350_80,
                                    actual_charge_time_350_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_350_kw 80% capacity: {deviation_350_80}",
                                )
                                if (
                                    deviation_350_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 350kw  80% capacity is above KPI: {deviation_350_80}",
                                    )

                        # Charging started and 80% charging completed now. 50kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_50_kw.time_80 == 0
                            and charging_50_80_completed is False
                        ):
                            soc_end_time_50_80 = input_time
                            charging_50_80_completed = True
                            actual_charge_time_50_80 = (
                                soc_end_time_50_80 - soc_start_time_50_80
                            )
                            if expected_charge_time_50_80 and actual_charge_time_50_80:
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (50KW): {expected_charge_time_50_80} and Actual ChargeTime: {actual_charge_time_50_80}",
                                )
                                deviation_50_80 = find_error_rate(
                                    expected_charge_time_50_80, actual_charge_time_50_80
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_50_kw 80% capacity 50_80: {deviation_50_80}",
                                )
                                if (
                                    deviation_50_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 50kw capacity is above KPI: {deviation_50_80}",
                                    )

                        # Charging started and 80% charging completed now. 10_9kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_10_9_kw.time_80 == 0
                            and charging_10_9_80_completed is False
                        ):
                            soc_end_time_10_9_80 = input_time
                            charging_10_9_80_completed = True
                            actual_charge_time_10_9_80 = (
                                soc_end_time_10_9_80 - soc_start_time_10_9_80
                            )
                            if (
                                expected_charge_time_10_9_80
                                and actual_charge_time_10_9_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (10_9KW): {expected_charge_time_10_9_80} and Actual ChargeTime: {actual_charge_time_10_9_80}",
                                )
                                deviation_10_9_80 = find_error_rate(
                                    expected_charge_time_10_9_80,
                                    actual_charge_time_10_9_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_10_9_kw 80% capacity 10_9_80: {deviation_10_9_80}",
                                )
                                if (
                                    deviation_10_9_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 10_9kw capacity is above KPI: {deviation_10_9_80}",
                                    )

                        # Charging started and 80% charging completed now. 10kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_10_kw.time_80 == 0
                            and charging_10_80_completed is False
                        ):
                            soc_end_time_10_80 = input_time
                            charging_10_80_completed = True
                            actual_charge_time_10_80 = (
                                soc_end_time_10_80 - soc_start_time_10_80
                            )
                            if expected_charge_time_10_80 and actual_charge_time_10_80:
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (10KW): {expected_charge_time_10_80} and Actual ChargeTime: {actual_charge_time_10_80}",
                                )
                                deviation_10_80 = find_error_rate(
                                    expected_charge_time_10_80, actual_charge_time_10_80
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_10_kw 80% capacity 10_80: {deviation_10_80}",
                                )
                                if (
                                    deviation_10_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 10kw capacity is above KPI: {deviation_10_80}",
                                    )

                        # Charging started and 80% charging completed now. 2_45kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_45_kw.time_80 == 0
                            and charging_2_45_80_completed is False
                        ):
                            soc_end_time_2_45_80 = input_time
                            charging_2_45_80_completed = True
                            actual_charge_time_2_45_80 = (
                                soc_end_time_2_45_80 - soc_start_time_2_45_80
                            )
                            if (
                                expected_charge_time_2_45_80
                                and actual_charge_time_2_45_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_45KW): {expected_charge_time_2_45_80} and Actual ChargeTime: {actual_charge_time_2_45_80}",
                                )
                                deviation_2_45_80 = find_error_rate(
                                    expected_charge_time_2_45_80,
                                    actual_charge_time_2_45_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_2_45_kw 80% capacity 2_45_80: {deviation_2_45_80}",
                                )
                                if (
                                    deviation_2_45_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 2_45kw capacity is above KPI: {deviation_2_45_80}",
                                    )

                        # Charging started and 80% charging completed now. 3_2kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_3_2_kw.time_80 == 0
                            and charging_3_2_80_completed is False
                        ):
                            soc_end_time_3_2_80 = input_time
                            charging_3_2_80_completed = True
                            actual_charge_time_3_2_80 = (
                                soc_end_time_3_2_80 - soc_start_time_3_2_80
                            )
                            if (
                                expected_charge_time_3_2_80
                                and actual_charge_time_3_2_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (3_2KW): {expected_charge_time_3_2_80} and Actual ChargeTime: {actual_charge_time_3_2_80}",
                                )
                                deviation_3_2_80 = find_error_rate(
                                    expected_charge_time_3_2_80,
                                    actual_charge_time_3_2_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_3_2_kw 80% capacity 3_2_80: {deviation_3_2_80}",
                                )
                                if (
                                    deviation_3_2_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 3_2kw capacity is above KPI: {deviation_3_2_80}",
                                    )

                        # Charging started and 80% charging completed now. 2_88kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_88_kw.time_80 == 0
                            and charging_2_88_80_completed is False
                        ):
                            soc_end_time_2_88_80 = input_time
                            charging_2_88_80_completed = True
                            actual_charge_time_2_88_80 = (
                                soc_end_time_2_88_80 - soc_start_time_2_88_80
                            )
                            if (
                                expected_charge_time_2_88_80
                                and actual_charge_time_2_88_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_**kw): {expected_charge_time_2_88_80} and Actual ChargeTime: {actual_charge_time_2_88_80}",
                                )
                                deviation_2_88_80 = find_error_rate(
                                    expected_charge_time_2_88_80,
                                    actual_charge_time_2_88_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_2_88_kw 80% capacity 2_88_80: {deviation_2_88_80}",
                                )
                                if (
                                    deviation_2_88_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 2_88kw capacity is above KPI: {deviation_2_88_80}",
                                    )

                        # Charging started and 80% charging completed now. 2_64kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_64_kw.time_80 == 0
                            and charging_2_64_80_completed is False
                        ):
                            soc_end_time_2_64_80 = input_time
                            charging_2_64_80_completed = True
                            actual_charge_time_2_64_80 = (
                                soc_end_time_2_64_80 - soc_start_time_2_64_80
                            )
                            if (
                                expected_charge_time_2_64_80
                                and actual_charge_time_2_64_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_64KW): {expected_charge_time_2_64_80} and Actual ChargeTime: {actual_charge_time_2_64_80}",
                                )
                                deviation_2_64_80 = find_error_rate(
                                    expected_charge_time_2_64_80,
                                    actual_charge_time_2_64_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_2_64_kw 80% capacity 2_64_80: {deviation_2_64_80}",
                                )
                                if (
                                    deviation_2_64_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 2_64kw capacity is above KPI: {deviation_2_64_80}",
                                    )

                        # Charging started and 80% charging completed now. 2_76kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_76_kw.time_80 == 0
                            and charging_2_76_80_completed is False
                        ):
                            soc_end_time_2_76_80 = input_time
                            charging_2_76_80_completed = True
                            actual_charge_time_2_76_80 = (
                                soc_end_time_2_76_80 - soc_start_time_2_76_80
                            )
                            if (
                                expected_charge_time_2_76_80
                                and actual_charge_time_2_76_80
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_76KW): {expected_charge_time_2_76_80} and Actual ChargeTime: {actual_charge_time_2_76_80}",
                                )
                                deviation_2_76_80 = find_error_rate(
                                    expected_charge_time_2_76_80,
                                    actual_charge_time_2_76_80,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for charger_2_76_kw 80% capacity 2_76_80: {deviation_2_76_80}",
                                )
                                if (
                                    deviation_2_76_80
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% for 2_76kw capacity is above KPI: {deviation_2_76_80}",
                                    )

                        # Charging started and 100% charging completed now. Current Charger.
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charging.time_end_soc == 0
                            and charging_100_completed is False
                        ):
                            soc_end_time_100 = input_time
                            charging_100_completed = True
                            actual_charge_time_100 = (
                                soc_end_time_100 - soc_start_time_100
                            )
                            if expected_charge_time_100 and actual_charge_time_100:
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (Current_Charger) End SOC: {expected_charge_time_100} and Actual ChargeTime: {actual_charge_time_100}",
                                )
                                deviation_100 = find_error_rate(
                                    expected_charge_time_100, actual_charge_time_100
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity current charger End SOC: {deviation_100}",
                                )
                                if (
                                    deviation_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for current charger End SOC is above KPI: {deviation_100}",
                                    )
                                    write_output_to_excel(results, output_result_path)
                                    test_failed = True
                                    if (
                                        expected_charge_time_100
                                        < actual_charge_time_100
                                    ):
                                        write_to_log(
                                            log_file, "Under Estimation End SOC\n"
                                        )
                                    else:
                                        write_to_log(
                                            log_file, "Over Estimation End SOC\n"
                                        )
                                    # pytest.fail("Deviation current charger End SOC for 100% Failed")

                        # Charging started and 100% charging completed now. 350kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_350_kw.time_end_soc == 0
                            and charging_350_100_completed is False
                        ):
                            soc_end_time_350_100 = input_time
                            charging_350_100_completed = True
                            actual_charge_time_350_100 = (
                                soc_end_time_350_100 - soc_start_time_350_100
                            )
                            if (
                                expected_charge_time_350_100
                                and actual_charge_time_350_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (350KW) End SOC: {expected_charge_time_350_100} and Actual ChargeTime: {actual_charge_time_350_100}",
                                )
                                deviation_350_100 = find_error_rate(
                                    expected_charge_time_350_100,
                                    actual_charge_time_350_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 350kw: {deviation_350_100}",
                                )
                                if (
                                    deviation_350_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 350kw is above KPI: {deviation_350_100}",
                                    )

                        # Charging started and 100% charging completed now. 50kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_50_kw.time_end_soc == 0
                            and charging_50_100_completed is False
                        ):
                            soc_end_time_50_100 = input_time
                            charging_50_100_completed = True
                            actual_charge_time_50_100 = (
                                soc_end_time_50_100 - soc_start_time_50_100
                            )
                            if (
                                expected_charge_time_50_100
                                and actual_charge_time_50_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (50KW End SOC): {expected_charge_time_50_100} and Actual ChargeTime: {actual_charge_time_50_100}",
                                )
                                deviation_50_100 = find_error_rate(
                                    expected_charge_time_50_100,
                                    actual_charge_time_50_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 50kw: {deviation_50_100}",
                                )
                                if (
                                    deviation_50_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 50kw is above KPI: {deviation_50_100}",
                                    )

                        # Charging started and 100% charging completed now. 10_9kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_10_9_kw.time_end_soc == 0
                            and charging_10_9_100_completed is False
                        ):
                            soc_end_time_10_9_100 = input_time
                            charging_10_9_100_completed = True
                            actual_charge_time_10_9_100 = (
                                soc_end_time_10_9_100 - soc_start_time_10_9_100
                            )
                            if (
                                expected_charge_time_10_9_100
                                and actual_charge_time_10_9_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (10_9KW End SOC): {expected_charge_time_10_9_100} and Actual ChargeTime: {actual_charge_time_10_9_100}",
                                )
                                deviation_10_9_100 = find_error_rate(
                                    expected_charge_time_10_9_100,
                                    actual_charge_time_10_9_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 10_9kw: {deviation_10_9_100}",
                                )
                                if (
                                    deviation_10_9_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 10_9kw is above KPI: {deviation_10_9_100}",
                                    )

                        # Charging started and 100% charging completed now. 10kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_10_kw.time_end_soc == 0
                            and charging_10_100_completed is False
                        ):
                            soc_end_time_10_100 = input_time
                            charging_10_100_completed = True
                            actual_charge_time_10_100 = (
                                soc_end_time_10_100 - soc_start_time_10_100
                            )
                            if (
                                expected_charge_time_10_100
                                and actual_charge_time_10_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (10KW End SOC): {expected_charge_time_10_100} and Actual ChargeTime: {actual_charge_time_10_100}",
                                )
                                deviation_10_100 = find_error_rate(
                                    expected_charge_time_10_100,
                                    actual_charge_time_10_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 10kw: {deviation_10_100}",
                                )
                                if (
                                    deviation_10_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 10kw is above KPI: {deviation_10_100}",
                                    )

                        # Charging started and 100% charging completed now. 2_45kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_45_kw.time_end_soc == 0
                            and charging_2_45_100_completed is False
                        ):
                            soc_end_time_2_45_100 = input_time
                            charging_2_45_100_completed = True
                            actual_charge_time_2_45_100 = (
                                soc_end_time_2_45_100 - soc_start_time_2_45_100
                            )
                            if (
                                expected_charge_time_2_45_100
                                and actual_charge_time_2_45_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_45KW End Soc): {expected_charge_time_2_45_100} and Actual ChargeTime: {actual_charge_time_2_45_100}",
                                )
                                deviation_2_45_100 = find_error_rate(
                                    expected_charge_time_2_45_100,
                                    actual_charge_time_2_45_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 2_45kw: {deviation_2_45_100}",
                                )
                                if (
                                    deviation_2_45_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 2_45kw is above KPI: {deviation_2_45_100}",
                                    )

                        # Charging started and 100% charging completed now. 3_2kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_3_2_kw.time_end_soc == 0
                            and charging_3_2_100_completed is False
                        ):
                            soc_end_time_3_2_100 = input_time
                            charging_3_2_100_completed = True
                            actual_charge_time_3_2_100 = (
                                soc_end_time_3_2_100 - soc_start_time_3_2_100
                            )
                            if (
                                expected_charge_time_3_2_100
                                and actual_charge_time_3_2_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (3_2KW End SOC): {expected_charge_time_3_2_100} and Actual ChargeTime: {actual_charge_time_3_2_100}",
                                )
                                deviation_3_2_100 = find_error_rate(
                                    expected_charge_time_3_2_100,
                                    actual_charge_time_3_2_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 3_2kw: {deviation_3_2_100}",
                                )
                                if (
                                    deviation_3_2_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 3_2kw is above KPI: {deviation_3_2_100}",
                                    )

                        # Charging started and 100% charging completed now. 2_88kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_88_kw.time_end_soc == 0
                            and charging_2_88_100_completed is False
                        ):
                            soc_end_time_2_88_100 = input_time
                            charging_2_88_100_completed = True
                            actual_charge_time_2_88_100 = (
                                soc_end_time_2_88_100 - soc_start_time_2_88_100
                            )
                            if (
                                expected_charge_time_2_88_100
                                and actual_charge_time_2_88_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_88KW End SOC): {expected_charge_time_2_88_100} and Actual ChargeTime: {actual_charge_time_2_88_100}",
                                )
                                deviation_2_88_100 = find_error_rate(
                                    expected_charge_time_2_88_100,
                                    actual_charge_time_2_88_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 2_88kw: {deviation_2_88_100}",
                                )
                                if (
                                    deviation_2_88_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 2_88kw is above KPI: {deviation_2_88_100}",
                                    )

                        # Charging started and 100% charging completed now. 2_64kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_64_kw.time_end_soc == 0
                            and charging_2_64_100_completed is False
                        ):
                            soc_end_time_2_64_100 = input_time
                            charging_2_64_100_completed = True
                            actual_charge_time_2_64_100 = (
                                soc_end_time_2_64_100 - soc_start_time_2_64_100
                            )
                            if (
                                expected_charge_time_2_64_100
                                and expected_charge_time_2_64_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_64 End SOC): {expected_charge_time_2_64_100} and Actual ChargeTime: {expected_charge_time_2_64_100}",
                                )
                                deviation_2_64_100 = find_error_rate(
                                    expected_charge_time_2_64_100,
                                    actual_charge_time_2_64_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 2_64kw: {deviation_2_64_100}",
                                )
                                if (
                                    deviation_2_64_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 2_64kw is above KPI: {deviation_2_64_100}",
                                    )

                        # Charging started and 100% charging completed now. 2_76kw charger
                        if (
                            battery_state == 1
                            and lib.cte_estimates.charger_2_76_kw.time_end_soc == 0
                            and charging_2_76_100_completed is False
                        ):
                            soc_end_time_2_76_100 = input_time
                            charging_2_76_100_completed = True
                            actual_charge_time_2_76_100 = (
                                soc_end_time_2_76_100 - soc_start_time_2_76_100
                            )
                            if (
                                expected_charge_time_2_76_100
                                and actual_charge_time_2_76_100
                            ):
                                write_to_log(
                                    log_file,
                                    f"Expected ChargeTime (2_76 End SOC): {expected_charge_time_2_76_100} and Actual ChargeTime: {actual_charge_time_2_76_100}",
                                )
                                deviation_2_76_100 = find_error_rate(
                                    expected_charge_time_2_76_100,
                                    actual_charge_time_2_76_100,
                                )
                                write_to_log(
                                    log_file,
                                    f"Deviation in estimate for 80% capacity 2_76kw: {deviation_2_76_100}",
                                )
                                if (
                                    deviation_2_76_100
                                    > ACCEPTED_CHARGE_TIME_DEVIATION_PERCENTAGE
                                ):
                                    write_to_log(
                                        log_file,
                                        f"Deviation in estimate for 80% capacity for 2_76kw is above KPI: {deviation_2_76_100}",
                                    )

                    break
                else:
                    write_to_log(log_file, f"CTE status : {lib.cte_status & 0xFF}")
            # charging is done and now next charge cycle.
            if battery_state == 0 and charging_started is True:
                write_to_log(log_file, "Resetting after a cycle")
                charging_started = False
                soc_start_time_80 = 0
                soc_start_time_100 = 0
                expected_charge_time_80 = 0
                charging_80_completed = False
                charging_100_completed = False

                soc_start_time_350_80 = 0
                soc_start_time_350_100 = 0
                expected_charge_time_350_80 = 0
                charging_350_80_completed = False
                charging_350_100_completed = False

                soc_start_time_50_80 = 0
                soc_start_time_50_100 = 0
                expected_charge_time_50_80 = 0
                charging_50_80_completed = False
                charging_50_100_completed = False

                soc_start_time_10_9_80 = 0
                soc_start_time_10_9_100 = 0
                expected_charge_time_10_9_80 = 0
                charging_10_9_80_completed = False
                charging_10_9_100_completed = False

                soc_start_time_10_80 = 0
                soc_start_time_10_100 = 0
                expected_charge_time_10_80 = 0
                charging_10_80_completed = False
                charging_10_100_completed = False

                soc_start_time_2_45_80 = 0
                soc_start_time_2_45_100 = 0
                expected_charge_time_2_45_80 = 0
                charging_2_45_80_completed = False
                charging_2_45_100_completed = False

                soc_start_time_3_2_80 = 0
                soc_start_time_3_2_100 = 0
                expected_charge_time_3_2_80 = 0
                charging_3_2_80_completed = False
                charging_3_2_100_completed = False

                soc_start_time_2_88_80 = 0
                soc_start_time_2_88_100 = 0
                expected_charge_time_2_88_80 = 0
                charging_2_88_80_completed = False
                charging_2_88_100_completed = False
                deviation_2_88_80 = 0

                soc_start_time_2_64_80 = 0
                soc_start_time_2_64_100 = 0
                expected_charge_time_2_64_80 = 0
                charging_2_64_80_completed = False
                charging_2_64_100_completed = False

                soc_start_time_2_76_80 = 0
                soc_start_time_2_76_100 = 0
                expected_charge_time_2_76_80 = 0
                charging_2_76_80_completed = False
                charging_2_76_100_completed = False
                cte_first_execution = True

        # Write results into csv
        csv_path = join(output_path, f"processed_CTE_{_FILENAME}")
        write_output_to_excel(results, output_result_path)
        if test_failed:
            pytest.fail("Deviation current charger Failed")
