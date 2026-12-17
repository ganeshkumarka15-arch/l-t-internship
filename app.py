import os
from flask import Flask, render_template, request, send_file
import xlwings as xw

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, "Indexpip.xlsx")
PDF_OUTPUT_PATH = os.path.join(BASE_DIR, "Pipe_Diameter_Calculation.pdf")
SHEET_NAME = "Pipe Dia calc.for Velocity"


def to_float(val, default=0.0):
    try:
        if val is None or str(val).strip() == "":
            return default
        return float(val)
    except (ValueError, TypeError):
        return default


def write_calculate_and_save(form_data: dict):
    defaults = {
        "motor_flow": 273.0,
        "motor_qty": 1.0,
        "diesel_flow": 273.0,
        "diesel_qty": 1.0,
        "jockey_flow": 10.8,
        "jockey_qty": 1.0,
        "suction_vel": 2.0,
        "delivery_vel": 2.5,
        "hydrant_vel": 4.6,
    }
    inputs = {k: to_float(form_data.get(k), v) for k, v in defaults.items()}

    wb = xw.Book(EXCEL_PATH)
    wb.app.visible = True
    ws = wb.sheets[SHEET_NAME]
    ws.activate()

    # Automatic-ah Indexpip.xlsx cells-la store pannum
    ws["F8"].value = inputs["motor_flow"]
    ws["G8"].value = inputs["motor_qty"]

    ws["F9"].value = inputs["diesel_flow"]
    ws["G9"].value = inputs["diesel_qty"]

    ws["F10"].value = inputs["jockey_flow"]
    ws["G10"].value = inputs["jockey_qty"]

    ws["F12"].value = inputs["suction_vel"]
    ws["F13"].value = inputs["delivery_vel"]
    ws["F14"].value = inputs["hydrant_vel"]

    # Formulas calculate panni Indexpip.xlsx-la permanent-ah save pannum
    wb.app.calculate()
    wb.save()

    total_flow_val = round(to_float(ws["F11"].value), 2)

    results = {
        "total_flow": total_flow_val,
        "total_flow_box": f"{total_flow_val} m³/hr",
        "suction_common": round(to_float(ws["F18"].value), 2),
        "suction_motor": round(to_float(ws["F19"].value), 2),
        "suction_diesel": round(to_float(ws["F20"].value), 2),
        "suction_jockey": round(to_float(ws["F21"].value), 2),
        "delivery_common": round(to_float(ws["F24"].value), 2),
        "delivery_motor": round(to_float(ws["F25"].value), 2),
        "delivery_diesel": round(to_float(ws["F26"].value), 2),
        "delivery_jockey": round(to_float(ws["F27"].value), 2),
    }

    # Export calculated Excel sheet directly to PDF
    ws.api.PageSetup.Zoom = False
    ws.api.PageSetup.FitToPagesWide = 1
    ws.api.PageSetup.FitToPagesTall = 1
    ws.api.ExportAsFixedFormat(0, PDF_OUTPUT_PATH)

    return inputs, results


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        values, results = write_calculate_and_save(request.form.to_dict())
        return render_template(
            "index.html",
            values=values,
            results=results,
            sheet_name=SHEET_NAME,
            calculated=True,
        )

    return render_template(
        "index.html",
        values={},
        results=None,
        sheet_name=SHEET_NAME,
        calculated=False,
    )


@app.route("/download-excel")
def download_excel():
    return send_file(
        EXCEL_PATH,
        as_attachment=True,
        download_name="Indexpip_Calculated.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/download-pdf")
def download_pdf():
    if not os.path.exists(PDF_OUTPUT_PATH):
        wb = xw.Book(EXCEL_PATH)
        ws = wb.sheets[SHEET_NAME]
        ws.api.PageSetup.Zoom = False
        ws.api.PageSetup.FitToPagesWide = 1
        ws.api.PageSetup.FitToPagesTall = 1
        ws.api.ExportAsFixedFormat(0, PDF_OUTPUT_PATH)

    return send_file(
        PDF_OUTPUT_PATH,
        as_attachment=True,
        download_name="Pipe_Diameter_Calculation.pdf",
        mimetype="application/pdf",
    )


if __name__ == "__main__":
    app.run(debug=True)
