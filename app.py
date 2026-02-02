import sys
import requests
import pandas as pd
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QFileDialog, QLabel, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt

class DesktopApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Desktop App")
        self.setGeometry(300, 200, 700, 500)

        
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #e0e0e0, stop:1 #ffffff
                );
                color: black;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton {
                padding: 6px;
            }
        """)

        self.selected_file = None
        self.upload_history = []

    
        layout = QVBoxLayout()

        self.label = QLabel("Upload CSV to Generate Summary & PDF")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.summary_label = QLabel("")
        self.summary_label.setAlignment(Qt.AlignLeft)
        layout.addWidget(self.summary_label)

        
        self.btn_upload = QPushButton("Upload CSV")
        self.btn_upload.clicked.connect(self.upload_csv)
        layout.addWidget(self.btn_upload)

       
        self.btn_pdf = QPushButton("Download PDF ")
        self.btn_pdf.clicked.connect(self.download_pdf)
        layout.addWidget(self.btn_pdf)

        
        self.history_label = QLabel("Last 5 Uploads:")
        layout.addWidget(self.history_label)

        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.reload_from_history)
        layout.addWidget(self.history_list)

        self.setLayout(layout)

    
    def upload_csv(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open CSV", "", "CSV Files (*.csv)"
        )
        if not file_path:
            return
        self.selected_file = file_path

        try:
            df = pd.read_csv(file_path)

            
            summary_text = (
                f"Total Equipment: {len(df)}\n"
                f"Average Flowrate: {df['Flowrate'].mean():.2f}\n"
                f"Average Pressure: {df['Pressure'].mean():.2f}\n"
                f"Average Temperature: {df['Temperature'].mean():.2f}"
            )
            self.summary_label.setText(summary_text)

            
            df["Type"].value_counts().plot(kind="bar", color="skyblue")
            plt.title("Equipment Type Distribution")
            plt.show()

            
            if file_path not in self.upload_history:
                self.upload_history.insert(0, file_path)
            self.upload_history = self.upload_history[:5]
            self.refresh_history_list()

        except Exception as e:
            self.summary_label.setText(f"Error reading CSV: {e}")

   
    def download_pdf(self):
        if not self.selected_file:
            self.summary_label.setText("Upload a CSV first!")
            return
        try:
            with open(self.selected_file, "rb") as f:
                res = requests.post(
                    "http://127.0.0.1:8000/api/generate_pdf/",
                    files={"file": f}
                )
            if res.status_code == 200:
                # Save PDF
                pdf_path, _ = QFileDialog.getSaveFileName(
                    self, "Save PDF", "equipment_report.pdf", "PDF Files (*.pdf)"
                )
                if pdf_path:
                    with open(pdf_path, "wb") as pdf:
                        pdf.write(res.content)
                    self.summary_label.setText(f"PDF saved as {pdf_path}")
            else:
                self.summary_label.setText(f"Error generating PDF: {res.text}")
        except Exception as e:
            self.summary_label.setText(f"Error generating PDF: {e}")

    
    def refresh_history_list(self):
        self.history_list.clear()
        for path in self.upload_history:
            item = QListWidgetItem(path.split("\\")[-1])
            item.setToolTip(path)
            self.history_list.addItem(item)

    
    def reload_from_history(self, item):
        file_path = item.toolTip()
        self.selected_file = file_path
        try:
            df = pd.read_csv(file_path)
            summary_text = (
                f"Total Equipment: {len(df)}\n"
                f"Average Flowrate: {df['Flowrate'].mean():.2f}\n"
                f"Average Pressure: {df['Pressure'].mean():.2f}\n"
                f"Average Temperature: {df['Temperature'].mean():.2f}"
            )
            self.summary_label.setText(summary_text)

        
            df["Type"].value_counts().plot(kind="bar", color="skyblue")
            plt.title("Equipment Type Distribution")
            plt.show()
        except Exception as e:
            self.summary_label.setText(f"Error reading CSV: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DesktopApp()
    window.show()
    sys.exit(app.exec_())
