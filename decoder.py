import file_creation
import json
from io import StringIO
import csv
from pathlib import Path

HEADER_STR = """mouseX_1,mouseY_1,clicked_1,mouseX_2,mouseY_2,clicked_2,mouseX_3,mouseY_3,clicked_3,mouseX_4,mouseY_4,clicked_4,mouseX_5,mouseY_5,clicked_5,mouseX_6,mouseY_6,clicked_6,mouseX_7,mouseY_7,clicked_7,mouseX_8,mouseY_8,clicked_8,mouseX_9,mouseY_9,clicked_9,mouseX_10,mouseY_10,clicked_10,mouseX_11,mouseY_11,clicked_11,mouseX_12,mouseY_12,clicked_12,mouseX_13,mouseY_13,clicked_13,mouseX_14,mouseY_14,clicked_14,mouseX_15,mouseY_15,clicked_15,mouseX_16,mouseY_16,clicked_16,mouseX_17,mouseY_17,clicked_17,mouseX_18,mouseY_18,clicked_18,mouseX_19,mouseY_19,clicked_19,mouseX_20,mouseY_20,clicked_20,mouseX_21,mouseY_21,clicked_21,mouseX_22,mouseY_22,clicked_22,mouseX_23,mouseY_23,clicked_23,mouseX_24,mouseY_24,clicked_24,mouseX_25,mouseY_25,clicked_25,mouseX_26,mouseY_26,clicked_26,mouseX_27,mouseY_27,clicked_27,mouseX_28,mouseY_28,clicked_28,mouseX_29,mouseY_29,clicked_29,mouseX_30,mouseY_30,clicked_30,mouseX_31,mouseY_31,clicked_31,mouseX_32,mouseY_32,clicked_32,mouseX_33,mouseY_33,clicked_33,mouseX_34,mouseY_34,clicked_34,mouseX_35,mouseY_35,clicked_35,mouseX_36,mouseY_36,clicked_36,mouseX_37,mouseY_37,clicked_37,mouseX_38,mouseY_38,clicked_38,mouseX_39,mouseY_39,clicked_39,mouseX_40,mouseY_40,clicked_40,mouseX_41,mouseY_41,clicked_41,mouseX_42,mouseY_42,clicked_42,mouseX_43,mouseY_43,clicked_43,mouseX_44,mouseY_44,clicked_44,mouseX_45,mouseY_45,clicked_45,mouseX_46,mouseY_46,clicked_46,mouseX_47,mouseY_47,clicked_47,mouseX_48,mouseY_48,clicked_48,mouseX_49,mouseY_49,clicked_49,mouseX_50,mouseY_50,clicked_50,mouseX_51,mouseY_51,clicked_51,mouseX_52,mouseY_52,clicked_52,mouseX_53,mouseY_53,clicked_53,mouseX_54,mouseY_54,clicked_54,mouseX_55,mouseY_55,clicked_55,mouseX_56,mouseY_56,clicked_56,mouseX_57,mouseY_57,clicked_57,mouseX_58,mouseY_58,clicked_58,mouseX_59,mouseY_59,clicked_59,mouseX_60,mouseY_60,clicked_60,mouseX_61,mouseY_61,clicked_61,mouseX_62,mouseY_62,clicked_62,mouseX_63,mouseY_63,clicked_63,mouseX_64,mouseY_64,clicked_64,mouseX_65,mouseY_65,clicked_65,mouseX_66,mouseY_66,clicked_66,mouseX_67,mouseY_67,clicked_67,mouseX_68,mouseY_68,clicked_68,mouseX_69,mouseY_69,clicked_69,mouseX_70,mouseY_70,clicked_70,mouseX_71,mouseY_71,clicked_71,mouseX_72,mouseY_72,clicked_72,mouseX_73,mouseY_73,clicked_73,mouseX_74,mouseY_74,clicked_74,mouseX_75,mouseY_75,clicked_75,mouseX_76,mouseY_76,clicked_76,mouseX_77,mouseY_77,clicked_77,mouseX_78,mouseY_78,clicked_78,mouseX_79,mouseY_79,clicked_79,mouseX_80,mouseY_80,clicked_80,dx_1,dx_2,dx_3,dx_4,dx_5,dx_6,dx_7,dx_8,dx_9,dx_10,dx_11,dx_12,dx_13,dx_14,dx_15,dx_16,dx_17,dx_18,dx_19,dx_20,dx_21,dx_22,dx_23,dx_24,dx_25,dx_26,dx_27,dx_28,dx_29,dx_30,dx_31,dx_32,dx_33,dx_34,dx_35,dx_36,dx_37,dx_38,dx_39,dx_40,dx_41,dx_42,dx_43,dx_44,dx_45,dx_46,dx_47,dx_48,dx_49,dx_50,dx_51,dx_52,dx_53,dx_54,dx_55,dx_56,dx_57,dx_58,dx_59,dx_60,dx_61,dx_62,dx_63,dx_64,dx_65,dx_66,dx_67,dx_68,dx_69,dx_70,dx_71,dx_72,dx_73,dx_74,dx_75,dx_76,dx_77,dx_78,dx_79,dy_1,dy_2,dy_3,dy_4,dy_5,dy_6,dy_7,dy_8,dy_9,dy_10,dy_11,dy_12,dy_13,dy_14,dy_15,dy_16,dy_17,dy_18,dy_19,dy_20,dy_21,dy_22,dy_23,dy_24,dy_25,dy_26,dy_27,dy_28,dy_29,dy_30,dy_31,dy_32,dy_33,dy_34,dy_35,dy_36,dy_37,dy_38,dy_39,dy_40,dy_41,dy_42,dy_43,dy_44,dy_45,dy_46,dy_47,dy_48,dy_49,dy_50,dy_51,dy_52,dy_53,dy_54,dy_55,dy_56,dy_57,dy_58,dy_59,dy_60,dy_61,dy_62,dy_63,dy_64,dy_65,dy_66,dy_67,dy_68,dy_69,dy_70,dy_71,dy_72,dy_73,dy_74,dy_75,dy_76,dy_77,dy_78,dy_79,speed_1,speed_2,speed_3,speed_4,speed_5,speed_6,speed_7,speed_8,speed_9,speed_10,speed_11,speed_12,speed_13,speed_14,speed_15,speed_16,speed_17,speed_18,speed_19,speed_20,speed_21,speed_22,speed_23,speed_24,speed_25,speed_26,speed_27,speed_28,speed_29,speed_30,speed_31,speed_32,speed_33,speed_34,speed_35,speed_36,speed_37,speed_38,speed_39,speed_40,speed_41,speed_42,speed_43,speed_44,speed_45,speed_46,speed_47,speed_48,speed_49,speed_50,speed_51,speed_52,speed_53,speed_54,speed_55,speed_56,speed_57,speed_58,speed_59,speed_60,speed_61,speed_62,speed_63,speed_64,speed_65,speed_66,speed_67,speed_68,speed_69,speed_70,speed_71,speed_72,speed_73,speed_74,speed_75,speed_76,speed_77,speed_78,speed_79,dir_sin_1,dir_sin_2,dir_sin_3,dir_sin_4,dir_sin_5,dir_sin_6,dir_sin_7,dir_sin_8,dir_sin_9,dir_sin_10,dir_sin_11,dir_sin_12,dir_sin_13,dir_sin_14,dir_sin_15,dir_sin_16,dir_sin_17,dir_sin_18,dir_sin_19,dir_sin_20,dir_sin_21,dir_sin_22,dir_sin_23,dir_sin_24,dir_sin_25,dir_sin_26,dir_sin_27,dir_sin_28,dir_sin_29,dir_sin_30,dir_sin_31,dir_sin_32,dir_sin_33,dir_sin_34,dir_sin_35,dir_sin_36,dir_sin_37,dir_sin_38,dir_sin_39,dir_sin_40,dir_sin_41,dir_sin_42,dir_sin_43,dir_sin_44,dir_sin_45,dir_sin_46,dir_sin_47,dir_sin_48,dir_sin_49,dir_sin_50,dir_sin_51,dir_sin_52,dir_sin_53,dir_sin_54,dir_sin_55,dir_sin_56,dir_sin_57,dir_sin_58,dir_sin_59,dir_sin_60,dir_sin_61,dir_sin_62,dir_sin_63,dir_sin_64,dir_sin_65,dir_sin_66,dir_sin_67,dir_sin_68,dir_sin_69,dir_sin_70,dir_sin_71,dir_sin_72,dir_sin_73,dir_sin_74,dir_sin_75,dir_sin_76,dir_sin_77,dir_sin_78,dir_sin_79,dir_cos_1,dir_cos_2,dir_cos_3,dir_cos_4,dir_cos_5,dir_cos_6,dir_cos_7,dir_cos_8,dir_cos_9,dir_cos_10,dir_cos_11,dir_cos_12,dir_cos_13,dir_cos_14,dir_cos_15,dir_cos_16,dir_cos_17,dir_cos_18,dir_cos_19,dir_cos_20,dir_cos_21,dir_cos_22,dir_cos_23,dir_cos_24,dir_cos_25,dir_cos_26,dir_cos_27,dir_cos_28,dir_cos_29,dir_cos_30,dir_cos_31,dir_cos_32,dir_cos_33,dir_cos_34,dir_cos_35,dir_cos_36,dir_cos_37,dir_cos_38,dir_cos_39,dir_cos_40,dir_cos_41,dir_cos_42,dir_cos_43,dir_cos_44,dir_cos_45,dir_cos_46,dir_cos_47,dir_cos_48,dir_cos_49,dir_cos_50,dir_cos_51,dir_cos_52,dir_cos_53,dir_cos_54,dir_cos_55,dir_cos_56,dir_cos_57,dir_cos_58,dir_cos_59,dir_cos_60,dir_cos_61,dir_cos_62,dir_cos_63,dir_cos_64,dir_cos_65,dir_cos_66,dir_cos_67,dir_cos_68,dir_cos_69,dir_cos_70,dir_cos_71,dir_cos_72,dir_cos_73,dir_cos_74,dir_cos_75,dir_cos_76,dir_cos_77,dir_cos_78,dir_cos_79,jerk_1,jerk_2,jerk_3,jerk_4,jerk_5,jerk_6,jerk_7,jerk_8,jerk_9,jerk_10,jerk_11,jerk_12,jerk_13,jerk_14,jerk_15,jerk_16,jerk_17,jerk_18,jerk_19,jerk_20,jerk_21,jerk_22,jerk_23,jerk_24,jerk_25,jerk_26,jerk_27,jerk_28,jerk_29,jerk_30,jerk_31,jerk_32,jerk_33,jerk_34,jerk_35,jerk_36,jerk_37,jerk_38,jerk_39,jerk_40,jerk_41,jerk_42,jerk_43,jerk_44,jerk_45,jerk_46,jerk_47,jerk_48,jerk_49,jerk_50,jerk_51,jerk_52,jerk_53,jerk_54,jerk_55,jerk_56,jerk_57,jerk_58,jerk_59,jerk_60,jerk_61,jerk_62,jerk_63,jerk_64,jerk_65,jerk_66,jerk_67,jerk_68,jerk_69,jerk_70,jerk_71,jerk_72,jerk_73,jerk_74,jerk_75,jerk_76,jerk_77,jerk_78,ang_delta_1,ang_delta_2,ang_delta_3,ang_delta_4,ang_delta_5,ang_delta_6,ang_delta_7,ang_delta_8,ang_delta_9,ang_delta_10,ang_delta_11,ang_delta_12,ang_delta_13,ang_delta_14,ang_delta_15,ang_delta_16,ang_delta_17,ang_delta_18,ang_delta_19,ang_delta_20,ang_delta_21,ang_delta_22,ang_delta_23,ang_delta_24,ang_delta_25,ang_delta_26,ang_delta_27,ang_delta_28,ang_delta_29,ang_delta_30,ang_delta_31,ang_delta_32,ang_delta_33,ang_delta_34,ang_delta_35,ang_delta_36,ang_delta_37,ang_delta_38,ang_delta_39,ang_delta_40,ang_delta_41,ang_delta_42,ang_delta_43,ang_delta_44,ang_delta_45,ang_delta_46,ang_delta_47,ang_delta_48,ang_delta_49,ang_delta_50,ang_delta_51,ang_delta_52,ang_delta_53,ang_delta_54,ang_delta_55,ang_delta_56,ang_delta_57,ang_delta_58,ang_delta_59,ang_delta_60,ang_delta_61,ang_delta_62,ang_delta_63,ang_delta_64,ang_delta_65,ang_delta_66,ang_delta_67,ang_delta_68,ang_delta_69,ang_delta_70,ang_delta_71,ang_delta_72,ang_delta_73,ang_delta_74,ang_delta_75,ang_delta_76,ang_delta_77,ang_delta_78,ang_delta_79,click_delta_1,click_delta_2,click_delta_3,click_delta_4,click_delta_5,click_delta_6,click_delta_7,click_delta_8,click_delta_9,click_delta_10,click_delta_11,click_delta_12,click_delta_13,click_delta_14,click_delta_15,click_delta_16,click_delta_17,click_delta_18,click_delta_19,click_delta_20,click_delta_21,click_delta_22,click_delta_23,click_delta_24,click_delta_25,click_delta_26,click_delta_27,click_delta_28,click_delta_29,click_delta_30,click_delta_31,click_delta_32,click_delta_33,click_delta_34,click_delta_35,click_delta_36,click_delta_37,click_delta_38,click_delta_39,click_delta_40,click_delta_41,click_delta_42,click_delta_43,click_delta_44,click_delta_45,click_delta_46,click_delta_47,click_delta_48,click_delta_49,click_delta_50,click_delta_51,click_delta_52,click_delta_53,click_delta_54,click_delta_55,click_delta_56,click_delta_57,click_delta_58,click_delta_59,click_delta_60,click_delta_61,click_delta_62,click_delta_63,click_delta_64,click_delta_65,click_delta_66,click_delta_67,click_delta_68,click_delta_69,click_delta_70,click_delta_71,click_delta_72,click_delta_73,click_delta_74,click_delta_75,click_delta_76,click_delta_77,click_delta_78,click_delta_79,motion_mask_1,motion_mask_2,motion_mask_3,motion_mask_4,motion_mask_5,motion_mask_6,motion_mask_7,motion_mask_8,motion_mask_9,motion_mask_10,motion_mask_11,motion_mask_12,motion_mask_13,motion_mask_14,motion_mask_15,motion_mask_16,motion_mask_17,motion_mask_18,motion_mask_19,motion_mask_20,motion_mask_21,motion_mask_22,motion_mask_23,motion_mask_24,motion_mask_25,motion_mask_26,motion_mask_27,motion_mask_28,motion_mask_29,motion_mask_30,motion_mask_31,motion_mask_32,motion_mask_33,motion_mask_34,motion_mask_35,motion_mask_36,motion_mask_37,motion_mask_38,motion_mask_39,motion_mask_40,motion_mask_41,motion_mask_42,motion_mask_43,motion_mask_44,motion_mask_45,motion_mask_46,motion_mask_47,motion_mask_48,motion_mask_49,motion_mask_50,motion_mask_51,motion_mask_52,motion_mask_53,motion_mask_54,motion_mask_55,motion_mask_56,motion_mask_57,motion_mask_58,motion_mask_59,motion_mask_60,motion_mask_61,motion_mask_62,motion_mask_63,motion_mask_64,motion_mask_65,motion_mask_66,motion_mask_67,motion_mask_68,motion_mask_69,motion_mask_70,motion_mask_71,motion_mask_72,motion_mask_73,motion_mask_74,motion_mask_75,motion_mask_76,motion_mask_77,motion_mask_78,motion_mask_79,dx_mean,dx_std,dx_max,dx_abs_mean,dx_zero_cross,dx_reversals,dy_mean,dy_std,dy_max,dy_abs_mean,dy_zero_cross,dy_reversals,spd_mean,spd_std,spd_p90,spd_max,jerk_mean,jerk_p90,jerk_max,ang_abs_mean,ang_abs_p90,ang_spikes,corr_dx_dy,clicks,click_rate_hz,click_int_mean,click_int_std,click_burst_ratio,aim_pre_fire_ratio,microcorr_rate,overshoot_ratio,label,menuType"""

HEADER = HEADER_STR.split(",")

def json_to_csv_row(
    sample: dict,
    menu_type: str = "",
    wasUsingInternal: int = 1,
    default_numeric=0,
) -> str:
    features = sample.get("features", {})

    if not menu_type:
        menu_type = sample.get("menuType", "")

    row_values = []

    for col in HEADER:
        if col == "label":
            value = wasUsingInternal
        elif col == "menuType":
            value = menu_type
        else:
            # everything else is expected inside "features"
            value = features.get(col, default_numeric)

        row_values.append(value)

    buffer = StringIO()
    writer = csv.writer(buffer, lineterminator="")
    writer.writerow(row_values)
    return buffer.getvalue()


def jsonToCSV(json_str: str, menu_type: str = "", default_numeric=0) -> str:
    sample = json.loads(json_str)
    return json_to_csv_row(sample, menu_type=menu_type, default_numeric=default_numeric)


def decode_detection(file_name: str):
    path = Path("decoding") / f"{file_name}.snticd"
    file_data = file_creation.load_snticd(str(path))

    output_dir = Path("decoded")
    output_dir.mkdir(parents=True, exist_ok=True)
    final_path = output_dir / f"{file_name}_decoded.json"
    final_path.write_text(json.dumps(file_data, indent=4), encoding="utf-8")
    return file_data, final_path


def main():
    file_name = input("Enter Detection ID: ")
    file_data, final_path = decode_detection(file_name)
    print(f"Decoded AIICD file saved to: {final_path}")

    wasBadDetection = input("Was this a bad detection? (y/n): ")
    if wasBadDetection.lower() == 'y':
        wasUsingInternal = input("Was using internal cheat? (y/n): ")
        if wasUsingInternal.lower() == 'y':
            whatTypeMenu = input("What type of internal cheat menu was used? (e.g., 'eulen'): ")
            menuType = whatTypeMenu.strip()
            wasUsingInternalFlag = 1
            jsonToCSVRow = json_to_csv_row(file_data, menu_type=menuType, wasUsingInternal=wasUsingInternalFlag)
        else:
            wasUsingInternalFlag = 0
            jsonToCSVRow = json_to_csv_row(file_data, menu_type="none", wasUsingInternal=wasUsingInternalFlag)
        print("Generated CSV Row:")
        print(jsonToCSVRow)
        final_dir = Path("decoded/final")
        final_dir.mkdir(parents=True, exist_ok=True)
        with (final_dir / "data.csv").open("a", encoding="utf-8") as logFile:
            logFile.write(jsonToCSVRow + "\n")
            print("CSV row appended to decoded/final/data.csv")
    else:
        print("No action taken.")
        print("Exiting.")


if __name__ == "__main__":
    main()
