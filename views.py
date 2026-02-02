import pandas as pd
import io
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.http import FileResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image
from reportlab.lib.styles import getSampleStyleSheet
from .models import DatasetHistory
import matplotlib
matplotlib.use('Agg')  # Non-GUI backend
import matplotlib.pyplot as plt


@api_view(['POST'])
def upload_csv(request):
    if 'file' not in request.FILES:
        return Response({"error": "No file uploaded"}, status=400)
    try:
        file = request.FILES['file']
        df = pd.read_csv(file, on_bad_lines='skip', encoding='utf-8')
    except Exception as e:
        return Response({"error": f"Invalid CSV file: {str(e)}"}, status=400)

    summary = {
        "total_equipment": int(len(df)),
        "avg_flowrate": round(df["Flowrate"].mean(), 2),
        "avg_pressure": round(df["Pressure"].mean(), 2),
        "avg_temperature": round(df["Temperature"].mean(), 2),
    }

   
    DatasetHistory.objects.create(**summary)
    while DatasetHistory.objects.count() > 5:
        DatasetHistory.objects.order_by('uploaded_at').first().delete()

    # Chart data
    type_dist = df["Type"].value_counts()
    chart_data = {
        "labels": list(type_dist.index),
        "values": list(type_dist.values)
    }

    return Response({"summary": summary, "chart": chart_data})



@api_view(['GET'])
def history(request):
    records = DatasetHistory.objects.order_by('-uploaded_at')[:5]
    data = []
    for r in records:
        data.append({
            "id": r.id,
            "uploaded_at": r.uploaded_at,
            "total_equipment": r.total_equipment,
            "avg_flowrate": r.avg_flowrate,
            "avg_pressure": r.avg_pressure,
            "avg_temperature": r.avg_temperature,
        })
    return Response(data)


@api_view(['POST'])
def generate_pdf(request):
    if 'file' not in request.FILES:
        return Response({"error": "No file uploaded"}, status=400)
    try:
        file = request.FILES['file']
        df = pd.read_csv(file, on_bad_lines='skip', encoding='utf-8')
    except Exception as e:
        return Response({"error": f"Invalid CSV file: {str(e)}"}, status=400)

    
    total = len(df)
    avg_flow = round(df["Flowrate"].mean(), 2)
    avg_pressure = round(df["Pressure"].mean(), 2)
    avg_temp = round(df["Temperature"].mean(), 2)

   
    buffer_chart = io.BytesIO()
    df["Type"].value_counts().plot(kind="bar", color="skyblue")
    plt.title("Equipment Type Distribution")
    plt.xlabel("Type")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(buffer_chart, format='PNG')
    plt.close()
    buffer_chart.seek(0)

    
    buffer_pdf = io.BytesIO()
    pdf = SimpleDocTemplate(buffer_pdf)
    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("Chemical Equipment Analysis Report", styles["Title"]))
    content.append(Paragraph(f"Total Equipment: {total}", styles["Normal"]))
    content.append(Paragraph(f"Average Flowrate: {avg_flow}", styles["Normal"]))
    content.append(Paragraph(f"Average Pressure: {avg_pressure}", styles["Normal"]))
    content.append(Paragraph(f"Average Temperature: {avg_temp}", styles["Normal"]))
    content.append(Paragraph("Equipment Type Distribution:", styles["Normal"]))
    content.append(Image(buffer_chart, width=350, height=220))

    pdf.build(content)
    buffer_pdf.seek(0)

    return FileResponse(buffer_pdf, as_attachment=True, filename="equipment_report.pdf")
