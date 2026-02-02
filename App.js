import React, { useState } from "react";
import axios from "axios";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  BarElement,
  CategoryScale,
  LinearScale
} from "chart.js";

ChartJS.register(BarElement, CategoryScale, LinearScale);

function App() {
  const [chartData, setChartData] = useState(null);
  const [summary, setSummary] = useState({});
  const [history, setHistory] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);

  const uploadURL = "http://127.0.0.1:8000/api/upload/";
  const pdfURL = "http://127.0.0.1:8000/api/generate_pdf/";
  const historyURL = "http://127.0.0.1:8000/api/history/";

  
  const uploadCSV = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setSelectedFile(file);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await axios.post(uploadURL, formData);
      setSummary({
        total: res.data.summary.total_equipment,
        avgFlow: res.data.summary.avg_flowrate,
        avgPressure: res.data.summary.avg_pressure,
        avgTemp: res.data.summary.avg_temperature
      });

      setChartData({
        labels: res.data.chart.labels,
        datasets: [
          {
            label: "Equipment Count",
            data: res.data.chart.values,
            backgroundColor: "rgba(50,50,50,0.7)"
          }
        ]
      });

      
      const histRes = await axios.get(historyURL);
      setHistory(histRes.data);
    } catch (err) {
      console.error(err);
      alert("Error uploading CSV. Make sure backend is running!");
    }
  };

  const downloadPDF = async () => {
    if (!selectedFile) {
      alert("Please upload a CSV first!");
      return;
    }
    const formData = new FormData();
    formData.append("file", selectedFile);

    const res = await axios.post(pdfURL, formData, { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.download = "equipment_report.pdf";
    link.click();
  };

  
  const loadHistory = async (recordId) => {
    try {
      const res = await axios.get(historyURL);
      const record = res.data.find(r => r.id === recordId);
      if (!record) return;
      setSummary({
        total: record.total_equipment,
        avgFlow: record.avg_flowrate,
        avgPressure: record.avg_pressure,
        avgTemp: record.avg_temperature
      });
      setChartData(null);
    } catch (err) {
      console.error(err);
      alert("Failed to load history.");
    }
  };

  return (
    <div style={{
      padding: 30,
      background: "linear-gradient(white, silver)",
      minHeight: "100vh",
      fontWeight: "bold",
      color: "black"
    }}>
      <h2>Chemical Equipment Visualizer</h2>
      <input type="file" accept=".csv" onChange={uploadCSV} />
      <button onClick={downloadPDF} style={{ marginLeft: 10 }}>Download PDF</button>

      {summary.total && (
        <div style={{ marginTop: 20 }}>
          <h3>Summary</h3>
          <p>Total Equipment: {summary.total}</p>
          <p>Average Flowrate: {summary.avgFlow}</p>
          <p>Average Pressure: {summary.avgPressure}</p>
          <p>Average Temperature: {summary.avgTemp}</p>
        </div>
      )}

      {chartData && (
        <div style={{ marginTop: 20, width: "500px" }}>
          <Bar data={chartData} />
        </div>
      )}

      {history.length > 0 && (
        <div style={{ marginTop: 20 }}>
          <h4>Last 5 Uploads</h4>
          <ul>
            {history.map(r => (
              <li key={r.id}>
                <button onClick={() => loadHistory(r.id)}>
                  {new Date(r.uploaded_at).toLocaleString()} (Total: {r.total_equipment})
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default App;
