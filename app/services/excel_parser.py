# Excel
#  ↓
# List[dict]
import os
import re

import numpy as np
import pandas as pd

def parse_excel(file_path):

    xls = pd.ExcelFile(file_path)

    all_records = []

    project_name = None

    # -----------------------------
    # FIND PROJECT NAME
    # -----------------------------

    for sheet in xls.sheet_names:

        raw_df = pd.read_excel(
            file_path,
            sheet_name=sheet,
            header=None,
            dtype=str
        )

        detected_name = extract_project_name(
            raw_df
        )

        if detected_name:

            project_name = detected_name
            break

    if not project_name:

        project_name = os.path.basename(
            file_path
        )

    # -----------------------------
    # PROCESS SHEETS
    # -----------------------------

    for sheet in xls.sheet_names:

        raw_df = pd.read_excel(
            file_path,
            sheet_name=sheet,
            header=None,
            dtype=str
        )

        sheet_upper = sheet.upper()

        # SUMMARY SHEET

        if any(
            keyword in sheet_upper
            for keyword in [
                "SUMMARY",
                "ABSTRACT",
                "ABSTRCT",
                "COST"
            ]
        ):

            summary_records = (
                extract_summary_sheet(
                    raw_df,
                    sheet
                )
            )

            all_records.extend(
                summary_records
            )

            continue

        # STANDARD SHEET

        header_row = find_header_row(
            raw_df
        )

        if header_row is not None:

            cleaned_df = clean_boq_sheet(
                raw_df,
                header_row
            )

        else:

            cleaned_df = extract_simple_sheet(
                raw_df,
                sheet
            )

        records_df = clean_boq_dataframe(
            cleaned_df,
            sheet,
            sheet
        )

        records = records_df.to_dict(
            orient="records"
        )

        all_records.extend(records)

    return all_records, project_name

# =========================================================
# PROJECT NAME EXTRACTION
# =========================================================
def extract_project_name(raw_df):

    for i in range(min(10, len(raw_df))):

        row_text = " ".join(
            [
                str(v).strip()
                for v in raw_df.iloc[i].values
                if pd.notna(v)
            ]
        )

        row_text = re.sub(
            r"\s+",
            " ",
            row_text
        ).strip()

        if not row_text:
            continue

        if "project" in row_text.lower():

            row_text = re.sub(
                r"project\s*[:\-]?\s*",
                "",
                row_text,
                flags=re.I
            )

            return row_text

    # fallback

    for i in range(min(10, len(raw_df))):

        row_text = " ".join(
            [
                str(v).strip()
                for v in raw_df.iloc[i].values
                if pd.notna(v)
            ]
        )

        row_text = re.sub(
            r"\s+",
            " ",
            row_text
        ).strip()

        if len(row_text) > 10:
            return row_text

    return None


# =========================================================
# ABSTRACT / SUMMARY SHEET EXTRACTION
# =========================================================

def extract_summary_sheet(raw_df, sheet_name):

    records = []

    df = raw_df.dropna(
        how="all"
    ).dropna(
        axis=1,
        how="all"
    )

    df = df.reset_index(drop=True)

    # -------------------------------------------------
    # TRY FIXED FORMAT FIRST
    # -------------------------------------------------

    if len(df.columns) >= 3:

        try:

            temp = df.iloc[2:].copy()

            temp = temp.iloc[:, :3]

            temp.columns = [
                "SLNO",
                "DESCRIPTION",
                "TOTAL"
            ]

            for _, row in temp.iterrows():

                description = normalize_text(
                    row["DESCRIPTION"]
                )

                if not description:
                    continue

                amount = normalize_amount(
                    row["TOTAL"]
                )

                records.append({
                    "slno": normalize_text(
                        row["SLNO"]
                    ),
                    "description": description,
                    "unit": None,
                    "quantity": 0,
                    "rate": 0,
                    "amount": amount,
                    "sheet": sheet_name,
                    "category": "SUMMARY"
                })

            if records:
                return records

        except:
            pass

    # -------------------------------------------------
    # FALLBACK DYNAMIC EXTRACTION
    # -------------------------------------------------

    for _, row in df.iterrows():

        values = [
            normalize_text(v)
            for v in row.values
        ]

        values = [
            v for v in values
            if v
        ]

        if len(values) < 2:
            continue

        amount = 0

        for v in reversed(values):

            amt = normalize_amount(v)

            if amt > 0:
                amount = amt
                break

        # First non-numeric text = description
        description = None

        for v in values:

            if normalize_amount(v) == 0:
                description = v
                break

        if not description:
            continue

        records.append({
            "slno": values[0],
            "description": description,
            "unit": None,
            "quantity": 0,
            "rate": 0,
            "amount": amount,
            "sheet": sheet_name,
            "category": "SUMMARY"
        })

    return records

def find_header_row(df):

    keywords = {
        "DESCRIPTION": [
            "DESCRIPTION",
            "SPECIFICATION",
            "ITEM DESCRIPTION",
            "SCOPE",
            "DETAILS"
        ],

        "UNIT": [
            "UNIT",
            "UOM"
        ],

        "QTY": [
            "QTY",
            "QUANTITY"
        ],

        "RATE": [
            "RATE",
            "PRICE",
            "UNIT RATE",
            "UNIT PRICE"
        ],

        "AMOUNT": [
            "AMOUNT",
            "TOTAL",
            "VALUE"
        ]
    }

    for i, row in df.iterrows():

        values = [
            str(v).strip().upper()
            for v in row.values
        ]

        matches = 0

        for variants in keywords.values():

            if any(
                any(keyword in value for keyword in variants)
                for value in values
            ):
                matches += 1

        # At least 2 BOQ columns found

        if matches >= 2:
            return i

    return None

# =========================================================
# CLEAN BOQ SHEET
# =========================================================

def clean_boq_sheet(raw_df, header_row):

    header_vals = raw_df.iloc[header_row].values

    col_map = map_header_columns(header_vals) 

    data = raw_df.iloc[header_row + 1:].copy()

    data = data.reset_index(drop=True)

    rename = {
        raw_df.columns[k]: v
        for k, v in col_map.items()
    }

    data = data.rename(columns=rename)

    keep_cols = list(col_map.values())

    keep_cols = [
        c for c in keep_cols
        if c in data.columns
    ]

    data = data[keep_cols]

    data = data.dropna(how="all")

    data = data.reset_index(drop=True)

    if "SLNO" in data.columns:
        data["SLNO"] = data["SLNO"].ffill()

    for col in data.select_dtypes(include="object").columns:
        data[col] = data[col].astype(str).str.strip().replace("nan", np.nan)

    return data

# =========================================================
# EXTRACT SIMPLE SHEET (FALLBACK)
# =========================================================

def extract_simple_sheet(raw_df, sheet_name):

    df = raw_df.dropna(
        how="all"
    ).dropna(
        axis=1,
        how="all"
    )

    df = df.reset_index(drop=True)

    # Convert all values to string
    df = df.astype(str)

    # ---------------------------------------------------
    # Try detecting numeric columns automatically
    # ---------------------------------------------------

    detected_cols = {}

    for col in df.columns:

        sample_values = df[col].dropna().astype(str).head(10)

        numeric_count = 0

        for v in sample_values:

            v = re.sub(r"[₹,\s]", "", str(v))

            if re.match(r"^-?\d*\.?\d+$", v):
                numeric_count += 1

        # Mostly numeric => QTY/RATE/AMOUNT
        if numeric_count >= 5:

            if "QTY" not in detected_cols.values():
                detected_cols[col] = "QTY"

            elif "RATE" not in detected_cols.values():
                detected_cols[col] = "RATE"

            else:
                detected_cols[col] = "AMOUNT"

        else:

            if "DESCRIPTION" not in detected_cols.values():
                detected_cols[col] = "DESCRIPTION"

            elif "UNIT" not in detected_cols.values():
                detected_cols[col] = "UNIT"

            elif "SLNO" not in detected_cols.values():
                detected_cols[col] = "SLNO"

            else:
                # Ignore extra text columns
                continue

    # Keep first occurrence only
    unique_detected = {}

    used = set()

    for old_col, new_col in detected_cols.items():

        if new_col not in used:
            unique_detected[old_col] = new_col
            used.add(new_col)

    # Rename columns
    df = df.rename(columns=detected_cols)

    # Remove duplicate columns
    df = df.loc[:, ~df.columns.duplicated()]

    # Preserve column order
    ordered_cols = []

    for col in [
        "SLNO",
        "DESCRIPTION",
        "UNIT",
        "QTY",
        "RATE",
        "AMOUNT"
    ]:
        if col in df.columns:
            ordered_cols.append(col)

    df = df[ordered_cols]

    # Clean strings
    for col in df.columns:

        if isinstance(df[col], pd.DataFrame):
            df[col] = df[col].iloc[:, 0]

        df[col] = df[col].astype(str).str.strip()

        df[col] = df[col].replace(
            "nan",
            np.nan
        )

    return df

# =========================================================
# CLEAN DATAFRAME
# =========================================================

def clean_boq_dataframe(
    df,
    sheet_name,
    category_name
):

    records = []

    for _, row in df.iterrows():

        description = normalize_text(
            row.get("DESCRIPTION")
        )

        if not description:
            continue

        if is_subtotal_row(description):
            continue

        quantity = normalize_amount(
            row.get("QTY", 0)
        )

        rate = normalize_amount(
            row.get("RATE", 0)
        )

        amount = normalize_amount(
            row.get("AMOUNT", 0)
        )

        if amount == 0 and quantity > 0 and rate > 0:
            amount = quantity * rate

        record = {
            "slno": normalize_text(
                row.get("SLNO")
            ),
            "description": description,
            "unit": normalize_text(
                row.get("UNIT")
            ),
            "quantity": quantity,
            "rate": rate,
            "amount": amount,
            "sheet": sheet_name,
            "category": category_name
        }

        records.append(record)

    return pd.DataFrame(records)


# =========================================================
# NORMALIZATION
# =========================================================

def normalize_amount(val):

    if pd.isna(val):
        return 0.0

    val = str(val).strip()

    # Remove commas and currency
    val = re.sub(r"[₹,\s]", "", val)

    # Ignore invalid values
    if val.lower() in ["", "nan", "none", "-"]:
        return 0.0

    # Keep only numeric values
    if not re.match(r"^-?\d*\.?\d+$", val):
        return 0.0

    try:
        return float(val)
    except ValueError:
        # Not a valid number
        return 0.0


def normalize_text(val):

    if pd.isna(val):
        return None

    val = str(val)

    val = re.sub(r"\n+", " ", val)

    val = re.sub(r"\s{2,}", " ", val)

    val = val.strip()

    if val.lower() in ["nan", "none", ""]:
        return None

    return val

# =========================================================
# SUBTOTAL CHECK
# =========================================================

def is_subtotal_row(description):

    if not description:
        return False

    keywords = [
        "TOTAL",
        "SUB TOTAL",
        "SUBTOTAL",
        "GRAND TOTAL"
    ]

    return any(
        kw in description.upper()
        for kw in keywords
    )

# =========================================================
# COLUMN MAPPING
# =========================================================

def map_header_columns(header_row_values):

    mapping = {}

    keywords = {

        "SLNO": [
            "SL",
            "SLNO",
            "S.NO",
            "ITEM NO",
            "NO."
        ],

        "DESCRIPTION": [
            "DESCRIPTION",
            "SPECIFICATION",
            "ITEM DESCRIPTION",
            "SCOPE",
            "DETAILS"
        ],

        "UNIT": [
            "UNIT",
            "UOM"
        ],

        "QTY": [
            "QTY",
            "QUANTITY"
        ],

        "RATE": [
            "RATE",
            "PRICE",
            "UNIT RATE",
            "UNIT PRICE"
        ],

        "AMOUNT": [
            "AMOUNT",
            "TOTAL",
            "VALUE"
        ]
    }

    for idx, val in enumerate(header_row_values):

        val_up = str(val).strip().upper()

        for std_name, variants in keywords.items():

            if any(keyword in val_up for keyword in variants):

                mapping[idx] = std_name

                break

    return mapping